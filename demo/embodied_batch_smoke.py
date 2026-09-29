"""Embodied batch smoke: Top20 skeleton deliverables + one mock SETTLED.

No ROS / MQTT required. Honest settlement_note=mock.
Does NOT settle all 20 vendors.

Run::

    python demo/embodied_batch_smoke.py
"""

from __future__ import annotations

import json
import logging
import sys
from pathlib import Path

_ROOT = Path(__file__).resolve().parents[1]
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from fastapi.testclient import TestClient

from adapters.generic_engine import GenericEmbodiedAdapter, list_embodied_slugs
from novapanda.identity import Identity
from novapanda.node import create_app
from novapanda.reverify import reverify
from novapanda.sdk import NovaPandaClient
from novapanda.surfaces import ProviderAdapter
from novapanda.v3.physical import validate_physical_deliverable

OUT = Path(__file__).parent / "out" / "embodied_batch"
CATALOG = _ROOT / "adapters" / "top20_catalog.json"
# Infrastructure / pointer — not part of Top20 deliverable batch
SKIP_BATCH = frozenset({"generic_engine", "ros2", "unitree_go2"})
SETTLE_SLUG = "agibot_a2"
PRICE = {"amount": 50, "currency": "USD"}
RESOURCE = "actuation.robot.task"
RULE = "R-actuation-task-v1"


def top20_batch_slugs() -> list[str]:
    """All Top20 catalog slugs except the unitree example (own demo)."""
    catalog = json.loads(CATALOG.read_text(encoding="utf-8"))
    slugs = [str(v["slug"]) for v in catalog["vendors"] if v.get("slug")]
    return [s for s in slugs if s != "unitree_go2"]


def _configure_logging() -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s %(message)s",
        stream=sys.stdout,
    )


def smoke_deliverables(log: logging.Logger, slugs: list[str]) -> list[dict]:
    rows = []
    for slug in slugs:
        body = GenericEmbodiedAdapter.from_slug(slug)
        tel = body.extract_telemetry()
        evidence = body.await_physical_completion(f"smoke-{slug}")
        deliverable = body.to_deliverable(evidence)
        errs = validate_physical_deliverable(RESOURCE, deliverable)
        row = {
            "slug": slug,
            "status": body.manifest.get("status"),
            "bus_type": body.bus_type,
            "telemetry_state": tel.get("device_state"),
            "deliverable_keys": sorted(deliverable.keys()),
            "phys_ok": not errs,
            "phys_errors": errs,
        }
        rows.append(row)
        log.info(
            "[batch] %s phys_ok=%s keys=%s",
            slug,
            row["phys_ok"],
            row["deliverable_keys"],
        )
    return rows


def one_settled(log: logging.Logger) -> dict:
    log.info("=== settlement environment: mock (not licensed rails) ===")
    body = GenericEmbodiedAdapter.from_slug(SETTLE_SLUG)
    app = create_app(seed=True, auth=False)
    tc = TestClient(app)
    consumer = NovaPandaClient("http://testserver", Identity.generate(), http=tc)
    provider = NovaPandaClient("http://testserver", Identity.generate(), http=tc)

    ex = consumer.propose(
        provider=provider.agent_id,
        resource_type=RESOURCE,
        quantity=1,
        rule_id=RULE,
        price=PRICE,
        idempotency_key=f"embodied-batch-{SETTLE_SLUG}-1",
    )
    eid = ex["exchange_id"]
    consumer.contract(eid)
    provider.contract(eid)
    consumer.escrow(eid, amount=PRICE["amount"], currency=PRICE["currency"])
    body.set_locked(True)
    body.dispatch_command({"action": "goto", "target": "dock-1"})

    held: dict = {}

    def work(req: dict) -> dict:
        req = dict(req)
        task_id = str(req.get("task_id") or f"settle-{eid}")
        evidence = body.await_physical_completion(task_id, timeout=5.0)
        deliverable = body.to_deliverable(evidence)
        errs = validate_physical_deliverable(RESOURCE, deliverable)
        if errs:
            raise RuntimeError(f"PHYS validate failed: {errs}")
        held["deliverable"] = deliverable
        return deliverable

    ProviderAdapter(provider, work).fulfill(eid)
    log.info("[VDC Created] provider delivered + signed (SDK)")
    consumer.verify(eid)
    settled = consumer.confirm(eid)
    assert settled["state"] == "SETTLED", settled
    checks = reverify(settled["vdc"], held["deliverable"])
    ok = checks.get("settled_valid") is True and checks.get("result_hash_matches") is True
    log.info("[Settled] state=%s reverify_ok=%s", settled["state"], ok)
    return {
        "slug": SETTLE_SLUG,
        "exchange_id": eid,
        "state": settled["state"],
        "reverify_ok": ok,
        "settlement_note": "mock",
    }


def main() -> None:
    _configure_logging()
    log = logging.getLogger("demo.embodied_batch_smoke")
    OUT.mkdir(parents=True, exist_ok=True)

    registered = list_embodied_slugs()
    batch_slugs = top20_batch_slugs()
    log.info("embodied slugs registered: %s", registered)
    log.info("top20 batch (excl unitree example): %s", batch_slugs)
    assert len(batch_slugs) == 19, batch_slugs
    assert SETTLE_SLUG in batch_slugs

    batch = smoke_deliverables(log, batch_slugs)
    settled = one_settled(log)

    report = {
        "batch": batch,
        "batch_count": len(batch),
        "settled_once": settled,
        "registered_embodied": registered,
        "skip_batch": sorted(SKIP_BATCH),
    }
    out_path = OUT / "report.json"
    out_path.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    log.info("wrote %s", out_path)
    assert all(r["phys_ok"] for r in batch), batch
    assert settled["state"] == "SETTLED"
    assert settled["reverify_ok"]
    print(f"OK embodied_batch_smoke batch={len(batch)} settled=1")


if __name__ == "__main__":
    main()

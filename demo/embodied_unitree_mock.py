"""Unitree Go2 embodied mock: Fake Telemetry → deliverable → SETTLED (mock settlement).

No ROS 2 / rclpy required.

Run::

    python demo/embodied_unitree_mock.py

Log chain: [ROS 2 Signal] -> [NovaPanda Adapter] -> [VDC Created] -> [Settled]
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

from adapters.unitree_go2 import MockBackend, UnitreeGo2Adapter
from novapanda.identity import Identity
from novapanda.node import create_app
from novapanda.reverify import reverify
from novapanda.sdk import NovaPandaClient
from novapanda.surfaces import ProviderAdapter
from novapanda.v3.physical import validate_physical_deliverable

OUT = Path(__file__).parent / "out" / "embodied_unitree"
PRICE = {"amount": 100, "currency": "USD"}
RESOURCE = "energy.electric.dc"
RULE = "R-energy-dc-meter-v1"


def _configure_logging() -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s %(message)s",
        stream=sys.stdout,
    )


def main() -> None:
    _configure_logging()
    log = logging.getLogger("demo.embodied_unitree_mock")
    OUT.mkdir(parents=True, exist_ok=True)

    log.info("=== settlement environment: mock (not licensed rails) ===")

    backend = MockBackend(battery_pct=15.0)
    body = UnitreeGo2Adapter(backend)
    tel0 = body.extract_telemetry()
    log.info("[ROS 2 Signal] low battery Go2 consumer telemetry=%s", tel0)

    app = create_app(seed=True, auth=False)
    tc = TestClient(app)
    # Consumer = dog (client); Provider = edge charger agent
    consumer = NovaPandaClient("http://testserver", Identity.generate(), http=tc)
    provider = NovaPandaClient("http://testserver", Identity.generate(), http=tc)

    ex = consumer.propose(
        provider=provider.agent_id,
        resource_type=RESOURCE,
        quantity=1,
        rule_id=RULE,
        price=PRICE,
        idempotency_key="embodied-go2-charge-1",
    )
    eid = ex["exchange_id"]
    log.info("[NovaPanda Adapter] PROPOSED exchange_id=%s", eid)

    consumer.contract(eid)
    provider.contract(eid)
    consumer.escrow(eid, amount=PRICE["amount"], currency=PRICE["currency"])
    log.info("[NovaPanda Adapter] CONTRACT + ESCROW (mock) — locking body commands")
    body.set_locked(True)
    body.dispatch_command({"action": "dock_charge", "exchange_id": eid})

    held: dict = {}

    def work(req: dict) -> dict:
        req = dict(req)
        req["task_id"] = f"charge-{eid}"
        req["task_kind"] = "charge"
        evidence = body.await_physical_completion(req["task_id"], timeout=10.0)
        deliverable = body.to_deliverable(evidence)
        errs = validate_physical_deliverable(RESOURCE, deliverable)
        if errs:
            raise RuntimeError(f"PHYS validate failed: {errs}")
        held["deliverable"] = deliverable
        held["evidence"] = evidence
        log.info("[NovaPanda Adapter] deliverable ready (not a VDC yet)")
        return deliverable

    ProviderAdapter(provider, work).fulfill(eid)
    log.info("[VDC Created] provider delivered + signed (SDK); awaiting client confirm")

    consumer.verify(eid)
    settled = consumer.confirm(eid)
    assert settled["state"] == "SETTLED"
    log.info("[Settled] state=SETTLED settlement=mock vdc_id=%s", settled["vdc"]["vdc_id"])

    checks = reverify(settled["vdc"], held["deliverable"])
    out = {
        "ok": checks.get("settled_valid") is True and checks.get("result_hash_matches") is True,
        "exchange_id": eid,
        "state": settled["state"],
        "adapter": "unitree_go2",
        "backend": "mock",
        "settlement": "mock",
        "consumer_agent_id": consumer.agent_id,
        "provider_agent_id": provider.agent_id,
        "telemetry_before": tel0,
        "deliverable": held["deliverable"],
        "reverify": checks,
    }
    (OUT / "settled_vdc.json").write_text(json.dumps(settled["vdc"], indent=2), encoding="utf-8")
    (OUT / "last_run.json").write_text(
        json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8",
    )
    (OUT / "deliverable.json").write_text(
        json.dumps(held["deliverable"], ensure_ascii=False, indent=2), encoding="utf-8",
    )
    print(json.dumps(out, ensure_ascii=False, indent=2))
    print(f"artifacts: {OUT}")


if __name__ == "__main__":
    main()

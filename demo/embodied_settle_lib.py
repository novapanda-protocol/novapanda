"""Shared helpers: mock-settled exchange for embodied catalog slugs."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from fastapi.testclient import TestClient

from adapters.generic_engine import GenericEmbodiedAdapter
from novapanda.identity import Identity
from novapanda.node import create_app
from novapanda.reverify import reverify
from novapanda.sdk import NovaPandaClient
from novapanda.surfaces import ProviderAdapter
from novapanda.v3.physical import validate_physical_deliverable

ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / "adapters" / "top20_catalog.json"

PRICE = {"amount": 50, "currency": "USD"}

# deliverable_profile → (resource_type, rule_id)
_PROFILE_RULES = {
    "energy.electric.dc": ("energy.electric.dc", "R-energy-dc-meter-v1"),
    "actuation.robot.task": ("actuation.robot.task", "R-actuation-task-v1"),
}


def top20_slugs() -> list[str]:
    catalog = json.loads(CATALOG.read_text(encoding="utf-8"))
    return [str(v["slug"]) for v in catalog["vendors"]]


def settled_slug_schedule(n: int = 30) -> list[str]:
    """Cycle Top20 until length n (default 30 = 20 + first 10 again)."""
    base = top20_slugs()
    if not base:
        raise RuntimeError("empty top20 catalog")
    out: list[str] = []
    i = 0
    while len(out) < n:
        out.append(base[i % len(base)])
        i += 1
    return out


def mock_settle_once(slug: str, *, run_id: int = 0) -> dict[str, Any]:
    """Full propose→…→SETTLED path via generic_engine Mock. settlement=mock."""
    body = GenericEmbodiedAdapter.from_slug(slug)
    profile = str(body.manifest.get("deliverable_profile") or "actuation.robot.task")
    resource, rule = _PROFILE_RULES.get(
        profile, ("actuation.robot.task", "R-actuation-task-v1")
    )

    app = create_app(seed=True, auth=False)
    tc = TestClient(app)
    consumer = NovaPandaClient("http://testserver", Identity.generate(), http=tc)
    provider = NovaPandaClient("http://testserver", Identity.generate(), http=tc)

    ex = consumer.propose(
        provider=provider.agent_id,
        resource_type=resource,
        quantity=1,
        rule_id=rule,
        price=PRICE,
        idempotency_key=f"embodied-settle30-{slug}-{run_id}",
    )
    eid = ex["exchange_id"]
    consumer.contract(eid)
    provider.contract(eid)
    consumer.escrow(eid, amount=PRICE["amount"], currency=PRICE["currency"])
    body.set_locked(True)
    body.dispatch_command({"action": "smoke", "target": f"dock-{run_id}"})

    held: dict[str, Any] = {}

    def work(req: dict) -> dict:
        task_id = str(req.get("task_id") or f"settle30-{slug}-{run_id}")
        evidence = body.await_physical_completion(task_id, timeout=5.0)
        deliverable = body.to_deliverable(evidence)
        errs = validate_physical_deliverable(resource, deliverable)
        if errs:
            raise RuntimeError(f"{slug}: PHYS validate failed: {errs}")
        held["deliverable"] = deliverable
        return deliverable

    ProviderAdapter(provider, work).fulfill(eid)
    consumer.verify(eid)
    settled = consumer.confirm(eid)
    if settled.get("state") != "SETTLED":
        raise RuntimeError(f"{slug}: expected SETTLED got {settled.get('state')}")
    checks = reverify(settled["vdc"], held["deliverable"])
    if not (
        checks.get("settled_valid") is True and checks.get("result_hash_matches") is True
    ):
        raise RuntimeError(f"{slug}: reverify failed {checks}")
    return {
        "slug": slug,
        "run_id": run_id,
        "exchange_id": eid,
        "state": "SETTLED",
        "resource_type": resource,
        "bus_type": body.bus_type,
        "settlement_note": "mock",
        "reverify_ok": True,
    }

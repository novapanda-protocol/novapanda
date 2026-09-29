"""Unitree Go2 embodied adapter — mock backend + deliverable contract."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from adapters.unitree_go2 import MockBackend, UnitreeGo2Adapter, build_deliverable
from novapanda.ecosystem import load_adapter
from novapanda.identity import Identity
from novapanda.node import create_app
from novapanda.reverify import reverify
from novapanda.sdk import NovaPandaClient
from novapanda.surfaces import ProviderAdapter
from novapanda.v3.physical import validate_physical_deliverable

ROOT = Path(__file__).resolve().parents[1]


def test_manifest_registered():
    m = load_adapter("unitree_go2")
    assert m.kind == "robot_bus"
    assert m.settlement_note == "mock"


def test_mock_telemetry_and_charge_deliverable():
    body = UnitreeGo2Adapter(MockBackend(battery_pct=12.0))
    tel = body.extract_telemetry()
    assert tel["backend"] == "mock"
    assert tel["battery_pct"] == 12.0
    evidence = body.await_physical_completion("charge-demo-1", timeout=5.0)
    assert evidence["kind"] == "charge"
    deliverable = body.to_deliverable(evidence)
    assert validate_physical_deliverable("energy.electric.dc", deliverable) == []
    # device_state lives under embodied, not as Exchange state
    assert deliverable["embodied"]["device_state"] == "charging_complete"


def test_dispatch_requires_lock():
    body = UnitreeGo2Adapter(MockBackend())
    with pytest.raises(RuntimeError, match="not locked"):
        body.dispatch_command({"action": "stand_up"})
    body.set_locked(True)
    assert body.dispatch_command({"action": "stand_up"})["ok"] is True


def test_arrive_deliverable_shape():
    body = UnitreeGo2Adapter(MockBackend())
    evidence = body.await_physical_completion("arrive-pad-1", timeout=5.0)
    d = body.to_deliverable(evidence)
    assert validate_physical_deliverable("actuation.robot.task", d) == []


def test_ros2_backend_soft_import_or_skip():
    from adapters.unitree_go2.backend import Ros2Backend

    try:
        Ros2Backend()
    except ImportError as exc:
        assert "rclpy" in str(exc).lower() or "ros" in str(exc).lower()
    except NotImplementedError:
        pytest.fail("constructor should not NotImplementedError")


def test_e2e_settled_via_provider_adapter():
    body = UnitreeGo2Adapter(MockBackend(battery_pct=10.0))
    body.set_locked(True)
    app = create_app(seed=True, auth=False)
    tc = TestClient(app)
    client = NovaPandaClient("http://testserver", Identity.generate(), http=tc)
    provider = NovaPandaClient("http://testserver", Identity.generate(), http=tc)
    ex = client.propose(
        provider=provider.agent_id,
        resource_type="energy.electric.dc",
        quantity=1,
        rule_id="R-energy-dc-meter-v1",
        price={"amount": 100, "currency": "USD"},
        idempotency_key="unitree-e2e-1",
    )
    eid = ex["exchange_id"]
    client.contract(eid)
    provider.contract(eid)
    client.escrow(eid, amount=100, currency="USD")

    held: dict = {}

    def work(req: dict) -> dict:
        d = build_deliverable(
            {**req, "task_id": f"charge-{eid}", "task_kind": "charge"},
            adapter=body,
        )
        held["d"] = d
        return d

    ProviderAdapter(provider, work).fulfill(eid)
    client.verify(eid)
    settled = client.confirm(eid)
    assert settled["state"] == "SETTLED"
    checks = reverify(settled["vdc"], held["d"])
    assert checks["settled_valid"] is True
    assert checks["result_hash_matches"] is True


def test_readme_and_demo_present():
    assert (ROOT / "adapters" / "unitree_go2" / "README.md").is_file()
    assert (ROOT / "demo" / "embodied_unitree_mock.py").is_file()
    man = json.loads(
        (ROOT / "adapters" / "unitree_go2" / "manifest.json").read_text(encoding="utf-8")
    )
    assert man["slug"] == "unitree_go2"

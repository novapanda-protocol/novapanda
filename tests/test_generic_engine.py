"""Tests for adapters/generic_engine + skeleton manifests."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from adapters.generic_engine import (
    GenericEmbodiedAdapter,
    list_embodied_slugs,
)
from novapanda.ecosystem.registry import iter_adapters, load_adapter
from novapanda.v3.physical import validate_physical_deliverable

ROOT = Path(__file__).resolve().parents[1]
SKELETONS = ("agibot_a2", "geekplus_amr", "huawei_mdc", "meituan_delivery")


def test_embodied_design_doc_exists() -> None:
    assert (ROOT / "adapters" / "EMBODIED.md").is_file()


def test_list_embodied_includes_skeletons_and_unitree() -> None:
    slugs = list_embodied_slugs()
    for s in SKELETONS:
        assert s in slugs
    assert "unitree_go2" in slugs
    assert "generic_engine" in slugs


@pytest.mark.parametrize("slug", SKELETONS)
def test_skeleton_manifest_fields(slug: str) -> None:
    m = load_adapter(slug)
    assert m.status == "skeleton"
    assert m.settlement_note == "mock"
    raw = m.raw or {}
    assert raw.get("bus_type")
    assert raw.get("mock_default")
    assert raw.get("deliverable_profile") == "actuation.robot.task"


@pytest.mark.parametrize("slug", SKELETONS)
def test_generic_from_slug_deliverable_c1(slug: str) -> None:
    body = GenericEmbodiedAdapter.from_slug(slug)
    tel = body.extract_telemetry()
    assert tel.get("backend") == "mock"
    evidence = body.await_physical_completion(f"t-{slug}")
    d = body.to_deliverable(evidence)
    errs = validate_physical_deliverable("actuation.robot.task", d)
    assert not errs, errs
    assert "completion_proof" in d or "session_id" in d
    assert d["embodied"]["slug"] == slug
    assert "duration_secs" in d
    # nested telemetry floats must be C1-safe strings after round-trip dump
    json.dumps(d)


def test_dispatch_requires_lock() -> None:
    body = GenericEmbodiedAdapter.from_slug("agibot_a2")
    with pytest.raises(RuntimeError, match="not locked"):
        body.dispatch_command({"action": "goto"})
    body.set_locked(True)
    ack = body.dispatch_command({"action": "goto"})
    assert ack["accepted"] is True


def test_registry_lists_new_adapters() -> None:
    slugs = {m.slug for m in iter_adapters()}
    for s in (*SKELETONS, "generic_engine", "unitree_go2"):
        assert s in slugs


def test_batch_demo_path_exists() -> None:
    assert (ROOT / "demo" / "embodied_batch_smoke.py").is_file()


def test_normalize_min_telemetry_degrades() -> None:
    from adapters.generic_engine import (
        API_DEPRECATED_WARNING,
        normalize_min_telemetry,
    )

    out = normalize_min_telemetry({"device_state": "IDLE"})
    assert out["task_status"] == "IDLE"
    assert out["location"] == "UNKNOWN"
    assert API_DEPRECATED_WARNING in out["warnings"]


def test_compare_evidence_threshold() -> None:
    from adapters.generic_engine import compare_evidence

    ok = compare_evidence(
        {"kwh_delivered": "1.00"},
        {"kwh_delivered": "1.02"},
        threshold=0.05,
    )
    assert ok["comparable"] and not ok["variance_exceeded"]
    bad = compare_evidence(
        {"kwh_delivered": "1.0"},
        {"kwh_delivered": "1.2"},
        threshold=0.05,
    )
    assert bad["variance_exceeded"]


def test_safety_interrupt_not_protocol_breach() -> None:
    from adapters.generic_engine import (
        PHYSICAL_SAFETY_INTERRUPT,
        MockManifestBackend,
    )

    body = GenericEmbodiedAdapter.from_slug("agibot_a2")
    body.backend = MockManifestBackend(
        body.manifest.get("mock_default") or {},
        bus_type=body.bus_type,
        slug=body.slug,
        force_safety_interrupt=True,
    )
    body.set_locked(True)
    ack = body.dispatch_command({"action": "goto"})
    assert ack["accepted"] is False
    assert ack["interrupt_reason"] == PHYSICAL_SAFETY_INTERRUPT
    assert ack["protocol_breach"] is False
    evidence = body.await_physical_completion("estop-1")
    d = body.to_deliverable(evidence)
    assert d["interrupt_reason"] == PHYSICAL_SAFETY_INTERRUPT
    assert d["protocol_breach"] is False
    assert d["embodied"]["protocol_breach"] is False


def test_dual_evidence_annotates_variance() -> None:
    body = GenericEmbodiedAdapter.from_slug("agibot_a2")
    evidence = body.await_physical_completion("dual-1")
    evidence = dict(evidence)
    evidence["kind"] = "charge"
    evidence["session_id"] = "sess-dual"
    evidence["kwh_delivered"] = "1.0"
    evidence["meter_signature"] = "m-prov"
    evidence["counterparty_evidence"] = {"kwh_delivered": "1.2"}
    body.profile = "energy.electric.dc"
    d = body.to_deliverable(evidence)
    assert d["counterparty_evidence"]["kwh_delivered"] == "1.2"
    assert d["variance_exceeded"] is True

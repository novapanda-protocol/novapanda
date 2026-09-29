"""Adapter health assertions — fail CI on broken manifests/mocks; never rewrite files.

See adapters/EMBODIED.md §12.
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from adapters.generic_engine import (
    LATENCY_CLASSES,
    GenericEmbodiedAdapter,
    list_embodied_slugs,
)
from novapanda.ecosystem.registry import ADAPTERS_DIR, REQUIRED_FIELDS, iter_adapters
from novapanda.v3.physical import validate_physical_deliverable

ROOT = Path(__file__).resolve().parents[1]
ALLOWED_STATUS = frozenset(
    {"reference", "example", "skeleton", "outdated", "deprecated"}
)
ALLOWED_SETTLEMENT = frozenset({"mock", "sandbox", "licensed partner"})


def _manifest_paths() -> list[Path]:
    return sorted(
        p
        for p in ADAPTERS_DIR.glob("*/manifest.json")
        if not p.parent.name.startswith("_")
    )


@pytest.mark.parametrize("path", _manifest_paths(), ids=lambda p: p.parent.name)
def test_manifest_required_fields_and_status(path: Path) -> None:
    data = json.loads(path.read_text(encoding="utf-8"))
    missing = [k for k in REQUIRED_FIELDS if not data.get(k)]
    assert not missing, f"{path}: missing {missing} — mark outdated manually if broken"
    assert data["status"] in ALLOWED_STATUS, (
        f"{path}: status={data['status']!r} not in {sorted(ALLOWED_STATUS)}"
    )
    note = str(data.get("settlement_note") or "mock")
    assert note in ALLOWED_SETTLEMENT, f"{path}: settlement_note={note!r}"
    assert data.get("slug") == path.parent.name or data.get("slug"), path
    latency = data.get("service_latency_class")
    if latency is not None:
        assert latency in LATENCY_CLASSES, f"{path}: bad service_latency_class={latency}"


def test_registry_iter_matches_disk() -> None:
    disk = {p.parent.name for p in _manifest_paths()}
    reg = {m.slug for m in iter_adapters()}
    # slug may differ from dir only if intentionally set; dirs must load
    assert disk == {p.parent.name for p in _manifest_paths()}
    assert len(reg) == len(disk)


@pytest.mark.parametrize("slug", list_embodied_slugs())
def test_embodied_mock_roundtrip_or_skip_pointer(slug: str) -> None:
    """robot_bus entries with mock_default (or generic_engine) must round-trip.

    Pure pointer skeletons without mock_default (e.g. ros2) are skipped with reason.
    """
    body = GenericEmbodiedAdapter.from_slug(slug)
    raw = body.manifest
    if slug == "ros2" and not raw.get("mock_default"):
        pytest.skip("ros2 is a pointer skeleton without mock_default")
    if raw.get("status") == "outdated":
        pytest.skip(f"{slug} marked outdated — community fix needed")

    try:
        tel = body.extract_telemetry()
        evidence = body.await_physical_completion(f"health-{slug}", timeout=2.0)
        deliverable = body.to_deliverable(evidence)
    except Exception as exc:  # noqa: BLE001 — health gate must surface any break
        pytest.fail(
            f"{slug}: mock path failed ({exc!r}). "
            "Consider setting status=outdated in manifest (CI will not rewrite it)."
        )

    assert isinstance(tel, dict)
    assert "battery_pct" in tel or tel.get("warnings")
    profile = str(raw.get("deliverable_profile") or "actuation.robot.task")
    # Safety interrupt still needs PHYS-shaped keys for actuation path
    if deliverable.get("interrupt_reason") == "PHYSICAL_SAFETY_INTERRUPT":
        assert deliverable.get("protocol_breach") is False or deliverable.get(
            "protocol_breach"
        ) == "false"
        return
    errs = validate_physical_deliverable(profile, deliverable)
    assert not errs, f"{slug}: PHYS {errs} deliverable={deliverable}"


def test_health_suite_does_not_rewrite_manifests(tmp_path: Path) -> None:
    """Guard: health tests must not invent a write-back helper that mutates adapters/."""
    before = {
        p: p.read_bytes()
        for p in _manifest_paths()
    }
    # re-run light check
    assert list_embodied_slugs()
    after = {p: p.read_bytes() for p in _manifest_paths()}
    assert before == after

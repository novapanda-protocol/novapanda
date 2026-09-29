#!/usr/bin/env python3
"""Generate skeleton vendor manifests under adapters/<slug>/.

Does NOT mark status=example. Topic strings are placeholders.

Usage::

    python scripts/generate_vendor_skeletons.py --dry-run
    python scripts/generate_vendor_skeletons.py --slug foo_bar --bus ROS2_DDS
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ADAPTERS = ROOT / "adapters"

TEMPLATE = {
    "kind": "robot_bus",
    "status": "skeleton",
    "maintainer": "novapanda",
    "binding": "adapters/EMBODIED.md",
    "profiles": ["NP-MIN", "NP-PHYS"],
    "settlement_note": "mock",
    "supported_capabilities": ["physical_transport"],
    "deliverable_profile": "actuation.robot.task",
    "entry": {
        "type": "work_fn",
        "callable": "adapters.generic_engine.plugin:build_deliverable",
    },
}


def build_manifest(slug: str, bus_type: str, title: str | None = None) -> dict:
    m = dict(TEMPLATE)
    m["slug"] = slug
    m["title"] = title or f"{slug} embodied skeleton"
    m["summary"] = (
        f"Skeleton catalog entry ({bus_type}); Mock via generic_engine. "
        "Not a claimed OEM integration."
    )
    m["paths"] = [f"adapters/{slug}/"]
    m["bus_type"] = bus_type
    m["telemetry_mapping"] = {"placeholder": f"{slug}/telemetry"}
    m["mock_default"] = {
        "telemetry": {"battery_pct": 70.0, "device_state": "IDLE"},
        "completion": {
            "kind": "arrive",
            "completion_proof": f"mock-{slug}-arrive",
        },
        "duration_secs": 0.05,
    }
    m["devices"] = [{"vendor": "TBD", "model": slug, "interfaces": ["mock"]}]
    return m


def write_skeleton(slug: str, bus_type: str, *, dry_run: bool) -> Path:
    dest = ADAPTERS / slug
    man_path = dest / "manifest.json"
    readme = dest / "README.md"
    data = build_manifest(slug, bus_type)
    if dry_run:
        print(json.dumps(data, indent=2, ensure_ascii=False))
        return man_path
    if man_path.exists():
        raise SystemExit(f"already exists: {man_path}")
    dest.mkdir(parents=True, exist_ok=True)
    man_path.write_text(
        json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    readme.write_text(
        f"# {slug} · skeleton\n\n"
        f"Status: **skeleton** — Mock via `generic_engine`. "
        f"See [`../EMBODIED.md`](../EMBODIED.md).\n",
        encoding="utf-8",
    )
    print(f"wrote {man_path}")
    return man_path


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--slug", required=True, help="adapters/<slug>/")
    p.add_argument(
        "--bus",
        default="MOCK",
        choices=["ROS2_DDS", "VDA5050_MQTT", "GATEWAY_PROXY", "CLOUD_API", "MOCK"],
    )
    p.add_argument("--dry-run", action="store_true")
    args = p.parse_args()
    write_skeleton(args.slug, args.bus, dry_run=args.dry_run)


if __name__ == "__main__":
    main()

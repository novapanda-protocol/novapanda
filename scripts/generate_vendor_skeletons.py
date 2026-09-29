#!/usr/bin/env python3
"""Generate skeleton vendor manifests under adapters/<slug>/.

Does NOT mark status=example. Topic strings are placeholders.

Usage::

    python scripts/generate_vendor_skeletons.py --dry-run
    python scripts/generate_vendor_skeletons.py --slug foo_bar --bus ROS2_DDS
    python scripts/generate_vendor_skeletons.py --from-catalog
    python scripts/generate_vendor_skeletons.py --from-catalog --dry-run
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ADAPTERS = ROOT / "adapters"
CATALOG = ADAPTERS / "top20_catalog.json"

TEMPLATE = {
    "kind": "robot_bus",
    "status": "skeleton",
    "maintainer": "novapanda",
    "binding": "adapters/EMBODIED.md",
    "profiles": ["NP-MIN", "NP-PHYS"],
    "settlement_note": "mock",
    "supported_capabilities": ["physical_transport"],
    "deliverable_profile": "actuation.robot.task",
    "service_latency_class": "ASYNC_BATCH",
    "variance_threshold": "0.05",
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


def write_skeleton(
    slug: str,
    bus_type: str,
    *,
    title: str | None = None,
    dry_run: bool = False,
    force: bool = False,
) -> Path:
    dest = ADAPTERS / slug
    man_path = dest / "manifest.json"
    readme = dest / "README.md"
    data = build_manifest(slug, bus_type, title=title)
    if dry_run:
        print(json.dumps(data, indent=2, ensure_ascii=False))
        return man_path
    if man_path.exists() and not force:
        print(f"skip exists: {man_path}")
        return man_path
    dest.mkdir(parents=True, exist_ok=True)
    man_path.write_text(
        json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    if not readme.exists() or force:
        readme.write_text(
            f"# {title or slug} · skeleton\n\n"
            f"Status: **skeleton** — Mock via `generic_engine` (`{bus_type}`). "
            f"Not an OEM-claimed integration. "
            f"See [`../EMBODIED.md`](../EMBODIED.md) · "
            f"[`../top20_catalog.json`](../top20_catalog.json).\n",
            encoding="utf-8",
        )
    print(f"wrote {man_path}")
    return man_path


def generate_from_catalog(*, dry_run: bool, force: bool) -> int:
    catalog = json.loads(CATALOG.read_text(encoding="utf-8"))
    vendors = catalog.get("vendors") or []
    n = 0
    for row in vendors:
        if row.get("skip_generate"):
            print(f"skip seeded: {row['slug']}")
            continue
        write_skeleton(
            row["slug"],
            row["bus"],
            title=row.get("title"),
            dry_run=dry_run,
            force=force,
        )
        n += 1
    print(f"catalog rows processed (new/forced): {n} / total vendors {len(vendors)}")
    return 0


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--slug", help="adapters/<slug>/")
    p.add_argument(
        "--bus",
        default="MOCK",
        choices=["ROS2_DDS", "VDA5050_MQTT", "GATEWAY_PROXY", "CLOUD_API", "MOCK"],
    )
    p.add_argument("--title", default=None)
    p.add_argument(
        "--from-catalog",
        action="store_true",
        help=f"Generate missing entries from {CATALOG.relative_to(ROOT)}",
    )
    p.add_argument("--force", action="store_true", help="Overwrite existing skeleton")
    p.add_argument("--dry-run", action="store_true")
    args = p.parse_args()
    if args.from_catalog:
        raise SystemExit(generate_from_catalog(dry_run=args.dry_run, force=args.force))
    if not args.slug:
        p.error("provide --slug or --from-catalog")
    write_skeleton(
        args.slug,
        args.bus,
        title=args.title,
        dry_run=args.dry_run,
        force=args.force,
    )


if __name__ == "__main__":
    main()

"""Run 30 mock SETTLED exchanges over demoed robot_bus vendors (CLI smoke).

    python demo/embodied_settled_30.py
"""

from __future__ import annotations

import json
import logging
import sys
from pathlib import Path

_ROOT = Path(__file__).resolve().parents[1]
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from demo.embodied_settle_lib import mock_settle_once, settled_slug_schedule

OUT = Path(__file__).parent / "out" / "embodied_settled_30"


def main() -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(message)s",
        stream=sys.stdout,
    )
    log = logging.getLogger("demo.embodied_settled_30")
    OUT.mkdir(parents=True, exist_ok=True)
    schedule = settled_slug_schedule(30)
    rows = []
    for i, slug in enumerate(schedule):
        row = mock_settle_once(slug, run_id=i)
        rows.append(row)
        log.info("[%02d/30] SETTLED slug=%s bus=%s eid=%s", i + 1, slug, row["bus_type"], row["exchange_id"])
    path = OUT / "report.json"
    path.write_text(
        json.dumps({"count": len(rows), "settlement": "mock", "rows": rows}, indent=2, ensure_ascii=False)
        + "\n",
        encoding="utf-8",
    )
    assert len(rows) == 30
    assert all(r["state"] == "SETTLED" for r in rows)
    print(f"OK embodied_settled_30 count=30 → {path}")


if __name__ == "__main__":
    main()

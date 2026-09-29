"""30× mock SETTLED across demoed robot_bus vendors (5 slugs × 6 cycles).

Honest: settlement_note=mock; skeleton ≠ OEM integration.
Covers only vendors adapted+demoed in-repo (not expansion stubs).
"""

from __future__ import annotations

import pytest

from demo.embodied_settle_lib import (
    DEMOED_ROBOT_BUS_SLUGS,
    mock_settle_once,
    settled_slug_schedule,
)

SCHEDULE = settled_slug_schedule(30)


@pytest.mark.parametrize(
    "idx,slug",
    list(enumerate(SCHEDULE)),
    ids=[f"{i:02d}-{s}" for i, s in enumerate(SCHEDULE)],
)
def test_embodied_mock_settled_30(idx: int, slug: str) -> None:
    row = mock_settle_once(slug, run_id=idx)
    assert row["state"] == "SETTLED"
    assert row["reverify_ok"] is True
    assert row["settlement_note"] == "mock"
    assert row["slug"] == slug


def test_schedule_only_demoed_vendors() -> None:
    assert len(SCHEDULE) == 30
    assert set(SCHEDULE) <= set(DEMOED_ROBOT_BUS_SLUGS)
    assert set(SCHEDULE) == set(DEMOED_ROBOT_BUS_SLUGS)
    assert SCHEDULE.count("unitree_go2") == 6

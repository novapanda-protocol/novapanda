"""30× mock SETTLED across Top20 embodied catalog (cycles first 10 again).

Honest: settlement_note=mock; skeleton ≠ OEM integration.
"""

from __future__ import annotations

import pytest

from demo.embodied_settle_lib import mock_settle_once, settled_slug_schedule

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


def test_schedule_covers_all_top20_then_repeats() -> None:
    assert len(SCHEDULE) == 30
    assert len(set(SCHEDULE[:20])) == 20
    assert SCHEDULE[20:30] == SCHEDULE[:10]

import datetime as dt
import json
from pathlib import Path

from profilegen.activity import daily_counts, last_7_days, pick_k, weekly_history

FIXTURE = json.loads((Path(__file__).parent / "fixtures" / "calendar.json").read_text())
TODAY = dt.date(2026, 12, 10)


def _expected(day: dt.date) -> int:
    return ((day - dt.date(2025, 12, 7)).days * 7) % 11


def test_last_7_days_sums_inclusive_window():
    counts = daily_counts(FIXTURE)
    want = sum(_expected(TODAY - dt.timedelta(days=i)) for i in range(7))
    assert last_7_days(counts, TODAY) == want


def test_weekly_history_has_52_rolling_sums():
    counts = daily_counts(FIXTURE)
    hist = weekly_history(counts, TODAY)
    assert len(hist) == 52
    first_end = TODAY - dt.timedelta(days=7)
    assert hist[0] == sum(_expected(first_end - dt.timedelta(days=i)) for i in range(7))


def test_missing_days_count_as_zero():
    assert last_7_days({}, TODAY) == 0


def test_pick_k_quartiles():
    hist = list(range(100))
    assert pick_k(10, hist) == 4
    assert pick_k(30, hist) == 8
    assert pick_k(60, hist) == 12
    assert pick_k(90, hist) == 16


def test_pick_k_all_zero_history():
    assert pick_k(0, [0] * 52) == 4
    assert pick_k(5, [0] * 52) == 16


def test_pick_k_empty_history():
    assert pick_k(0, []) == 4

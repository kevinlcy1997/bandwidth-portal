from datetime import date, datetime

from app.time_utils import hours_between, monday_of, week_range


def test_monday_of_monday():
    assert monday_of(date(2026, 6, 15)) == date(2026, 6, 15)  # Monday


def test_monday_of_wednesday():
    assert monday_of(date(2026, 6, 17)) == date(2026, 6, 15)


def test_monday_of_sunday():
    assert monday_of(date(2026, 6, 21)) == date(2026, 6, 15)


def test_monday_of_datetime():
    # A naive UTC datetime on Wednesday 2026-06-17 23:00 UTC → Thu in HKT
    dt = datetime(2026, 6, 17, 23, 0, 0)
    # In HKT this is Thu 2026-06-18 07:00, so monday_of = June 15
    assert monday_of(dt) == date(2026, 6, 15)


def test_week_range_returns_utc_boundaries():
    start, end = week_range(date(2026, 6, 15))
    # Monday 00:00 HKT = Sunday 16:00 UTC
    assert start == datetime(2026, 6, 14, 16, 0, 0)
    # Next Monday 00:00 HKT = Sunday 16:00 UTC
    assert end == datetime(2026, 6, 21, 16, 0, 0)


def test_week_range_from_mid_week():
    # Should snap to monday first
    start, end = week_range(date(2026, 6, 18))
    assert start == datetime(2026, 6, 14, 16, 0, 0)


def test_hours_between():
    s = datetime(2026, 6, 15, 9, 0, 0)
    e = datetime(2026, 6, 15, 10, 30, 0)
    assert hours_between(s, e) == 1.5


def test_hours_between_zero():
    s = datetime(2026, 6, 15, 9, 0, 0)
    assert hours_between(s, s) == 0.0

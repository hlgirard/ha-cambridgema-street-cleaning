"""Tests for the cleaning schedule."""

from datetime import date

from custom_components.cambridge_street_sweeping.schedule import (
    SCHEDULE,
    ScheduleStatus,
    get_next_cleaning_date,
    get_schedule_status,
    side_for_number,
)


def test_side_for_number():
    assert side_for_number(1) == "odd"
    assert side_for_number(118) == "even"


def test_next_date_is_inclusive_of_today():
    assert get_next_cleaning_date("A", "odd", after=date(2026, 6, 3)) == date(2026, 6, 3)
    assert get_next_cleaning_date("A", "odd", after=date(2026, 6, 4)) == date(2026, 7, 1)


def test_side_selects_schedule():
    after = date(2026, 4, 1)
    assert get_next_cleaning_date("A", "odd", after=after) == date(2026, 4, 1)
    assert get_next_cleaning_date("A", "even", after=after) == date(2026, 4, 2)


def test_expired_or_unknown_returns_none():
    assert get_next_cleaning_date("A", "odd", after=date(2026, 12, 3)) is None
    assert get_next_cleaning_date("Z", "odd", after=date(2026, 4, 1)) is None


def test_corrected_dates():
    assert (12, 10) in SCHEDULE[("E", "odd")]
    assert (9, 9) in SCHEDULE[("D", "even")]


def test_schedule_dates_are_valid_and_sorted():
    for key, dates in SCHEDULE.items():
        parsed = [date(2026, m, d) for m, d in dates]
        assert parsed == sorted(parsed), key


def test_status_active_until_last_date():
    lookup = get_schedule_status("A", "odd", date(2026, 12, 2))
    assert lookup.status is ScheduleStatus.ACTIVE
    assert lookup.next_date == date(2026, 12, 2)
    assert lookup.needs_new_schedule is False


def test_status_off_season_after_last_date():
    for today in (date(2026, 12, 3), date(2026, 12, 31), date(2027, 2, 28)):
        lookup = get_schedule_status("A", "odd", today)
        assert lookup.status is ScheduleStatus.OFF_SEASON, today
        assert lookup.next_date is None
        assert lookup.season_resumes == date(2027, 4, 1)
        assert lookup.needs_new_schedule is False, today


def test_status_needs_new_schedule_from_march_first():
    for today in (date(2027, 3, 1), date(2027, 3, 31)):
        lookup = get_schedule_status("A", "odd", today)
        assert lookup.status is ScheduleStatus.OFF_SEASON, today
        assert lookup.season_resumes == date(2027, 4, 1)
        assert lookup.needs_new_schedule is True, today


def test_status_expired_from_april_first():
    for today in (date(2027, 4, 1), date(2028, 1, 15)):
        lookup = get_schedule_status("A", "odd", today)
        assert lookup.status is ScheduleStatus.EXPIRED, today
        assert lookup.season_resumes is None
        assert lookup.needs_new_schedule is True


def test_status_unknown_district_is_not_expired():
    lookup = get_schedule_status("Z", "odd", date(2026, 6, 1))
    assert lookup.status is ScheduleStatus.UNKNOWN_DISTRICT
    assert lookup.needs_new_schedule is False


def test_no_cleaning_in_winter_months():
    for dates in SCHEDULE.values():
        assert all(month >= 4 for month, _ in dates)

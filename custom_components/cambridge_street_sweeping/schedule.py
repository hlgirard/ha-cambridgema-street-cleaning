"""Cambridge street cleaning schedule."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from enum import StrEnum

SCHEDULE_YEAR = 2026

# Cambridge does not clean streets in January, February or March; the
# season resumes on April 1st. The repair issue for a missing schedule is
# held back until March 1st so it does not fire all winter.
SEASON_START: tuple[int, int] = (4, 1)
SCHEDULE_ISSUE_START: tuple[int, int] = (3, 1)

# 2026 Street Cleaning Schedule
# Source: cambridgema.gov/services/streetcleaning (2026 PDF)
# Key: (district, side) -> list of (month, day) tuples
# Dates with * in the original have been adjusted for holidays.
SCHEDULE: dict[tuple[str, str], list[tuple[int, int]]] = {
    ("A", "odd"): [(4, 1), (5, 6), (6, 3), (7, 1), (8, 5), (9, 2), (10, 7), (11, 4), (12, 2)],
    ("A", "even"): [(4, 2), (5, 7), (6, 4), (7, 2), (8, 6), (9, 3), (10, 1), (11, 5), (12, 3)],
    ("B", "odd"): [(4, 6), (5, 4), (6, 1), (7, 6), (8, 3), (8, 31), (10, 5), (11, 2), (12, 7)],
    ("B", "even"): [(4, 7), (5, 5), (6, 2), (7, 7), (8, 4), (9, 8), (10, 6), (11, 3), (12, 1)],
    ("C", "odd"): [(4, 3), (5, 1), (6, 5), (6, 30), (8, 7), (9, 4), (10, 2), (11, 6), (12, 4)],
    ("C", "even"): [(4, 13), (5, 11), (6, 8), (7, 13), (8, 10), (9, 14), (9, 29), (11, 9), (12, 14)],
    ("D", "odd"): [(4, 14), (5, 12), (6, 9), (7, 14), (8, 11), (9, 8), (10, 13), (11, 10), (12, 8)],
    ("D", "even"): [(4, 8), (5, 13), (6, 10), (7, 8), (8, 12), (9, 9), (10, 14), (10, 29), (12, 9)],
    ("E", "odd"): [(4, 9), (5, 14), (6, 11), (7, 9), (8, 13), (9, 10), (10, 8), (11, 12), (12, 10)],
    ("E", "even"): [(4, 10), (5, 8), (6, 12), (7, 10), (8, 14), (9, 11), (10, 9), (11, 13), (12, 11)],
    ("F", "odd"): [(4, 29), (5, 18), (6, 15), (7, 20), (8, 17), (9, 21), (10, 19), (11, 16), (12, 21)],
    ("F", "even"): [(4, 21), (5, 19), (6, 16), (7, 21), (8, 18), (9, 15), (10, 20), (11, 17), (12, 15)],
    ("G", "odd"): [(4, 15), (5, 20), (6, 17), (7, 15), (8, 19), (9, 16), (10, 21), (11, 18), (12, 16)],
    ("G", "even"): [(4, 16), (5, 21), (6, 18), (7, 16), (8, 20), (9, 17), (10, 15), (11, 19), (12, 17)],
    ("H", "odd"): [(4, 17), (5, 15), (6, 29), (7, 17), (8, 21), (9, 18), (10, 16), (11, 20), (12, 18)],
    ("H", "even"): [(4, 27), (5, 29), (6, 22), (7, 27), (8, 24), (9, 28), (10, 26), (11, 23), (12, 28)],
    ("J", "odd"): [(4, 28), (5, 26), (6, 23), (7, 28), (8, 25), (9, 22), (10, 27), (11, 24), (12, 22)],
    ("J", "even"): [(4, 22), (5, 27), (6, 24), (7, 22), (8, 26), (9, 23), (10, 28), (11, 25), (12, 23)],
    ("K", "odd"): [(4, 23), (5, 28), (6, 25), (7, 23), (8, 27), (9, 24), (10, 22), (11, 30), (12, 24)],
    ("K", "even"): [(4, 24), (5, 22), (6, 26), (7, 24), (8, 28), (9, 25), (10, 23), (11, 27), (12, 29)],
}


def side_for_number(number: int) -> str:
    """Return "odd" or "even" for a street number."""
    return "odd" if number % 2 == 1 else "even"


class ScheduleStatus(StrEnum):
    """Where a district+side stands relative to the built-in schedule."""

    ACTIVE = "active"
    OFF_SEASON = "off_season"
    EXPIRED = "expired"
    UNKNOWN_DISTRICT = "unknown_district"


@dataclass(frozen=True)
class ScheduleLookup:
    """Result of a schedule lookup for a district+side on a given day."""

    status: ScheduleStatus
    next_date: date | None = None
    season_resumes: date | None = None
    # True once a missing schedule deserves a repair issue (from March 1st).
    needs_new_schedule: bool = False


def get_next_cleaning_date(district: str, side: str, after: date) -> date | None:
    """Return the next cleaning date (inclusive of `after`) for a district+side.

    Returns None if the district/side is unknown or the schedule has no
    remaining dates.
    """
    for month, day in SCHEDULE.get((district, side), []):
        cleaning_date = date(SCHEDULE_YEAR, month, day)
        if cleaning_date >= after:
            return cleaning_date

    return None


def get_schedule_status(district: str, side: str, today: date) -> ScheduleLookup:
    """Look up the next cleaning date and the schedule status for today.

    After the last date of the built-in schedule, the winter break runs until
    April 1st of the following year. During that break the status is
    OFF_SEASON; from March 1st the built-in schedule is flagged as needing an
    update. From April 1st on, a schedule with no dates left is EXPIRED.
    """
    if (district, side) not in SCHEDULE:
        return ScheduleLookup(ScheduleStatus.UNKNOWN_DISTRICT)

    next_date = get_next_cleaning_date(district, side, today)
    if next_date is not None:
        return ScheduleLookup(ScheduleStatus.ACTIVE, next_date=next_date)

    next_year = SCHEDULE_YEAR + 1
    season_resumes = date(next_year, *SEASON_START)
    needs_new_schedule = today >= date(next_year, *SCHEDULE_ISSUE_START)
    if today < season_resumes:
        return ScheduleLookup(
            ScheduleStatus.OFF_SEASON,
            season_resumes=season_resumes,
            needs_new_schedule=needs_new_schedule,
        )
    return ScheduleLookup(ScheduleStatus.EXPIRED, needs_new_schedule=True)

from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

TZ = ZoneInfo("Asia/Hong_Kong")


def to_local(dt: datetime) -> datetime:
    """Convert a datetime to Asia/Hong_Kong. Naive datetimes are assumed UTC."""
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=ZoneInfo("UTC"))
    return dt.astimezone(TZ)


def monday_of(dt: datetime | date) -> date:
    """Return the Monday of the week containing *dt* (in HKT)."""
    if isinstance(dt, datetime):
        d = to_local(dt).date()
    else:
        d = dt
    return d - timedelta(days=d.weekday())


def week_range(week_of: date) -> tuple[datetime, datetime]:
    """Return (start, end) as naive-UTC datetimes for the Mon-Sun HKT week."""
    mon = monday_of(week_of) if week_of.weekday() != 0 else week_of
    start_local = datetime(mon.year, mon.month, mon.day, 0, 0, 0, tzinfo=TZ)
    end_local = start_local + timedelta(days=7)
    utc = ZoneInfo("UTC")
    return (
        start_local.astimezone(utc).replace(tzinfo=None),
        end_local.astimezone(utc).replace(tzinfo=None),
    )


def hours_between(start: datetime, end: datetime) -> float:
    """Return hours between two datetimes as a float."""
    return (end - start).total_seconds() / 3600

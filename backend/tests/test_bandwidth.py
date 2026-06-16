from datetime import date, datetime

import pytest
from sqlmodel import Session

from app.models import Entry, Project, User, UserWeekCapacity
from app.services.bandwidth import capacity_for, rag, rollup_by_client, team_bandwidth


def _seed(session: Session):
    u1 = User(id="u1", email="alice@test.com", name="Alice", is_active=True)
    u2 = User(id="u2", email="bob@test.com", name="Bob", is_active=True)
    p1 = Project(id="p1", name="Alpha", client="Acme")
    p2 = Project(id="p2", name="Beta", client="Globex")
    session.add_all([u1, u2, p1, p2])
    session.commit()
    return u1, u2, p1, p2


def _add_entry(session, user_id, project_id, start, end, week_of):
    e = Entry(
        user_id=user_id,
        project_id=project_id,
        type="task",
        title="work",
        start=start,
        end=end,
        week_of=week_of,
    )
    session.add(e)
    session.commit()
    return e


# --- rag ---

def test_rag_green():
    assert rag(50.0) == "green"
    assert rag(0.0) == "green"
    assert rag(79.9) == "green"


def test_rag_amber():
    assert rag(80.0) == "amber"
    assert rag(99.9) == "amber"
    assert rag(100.0) == "amber"


def test_rag_red():
    assert rag(100.1) == "red"
    assert rag(150.0) == "red"


# --- capacity_for ---

def test_capacity_default(session: Session):
    _seed(session)
    cap = capacity_for(session, "u1", date(2026, 6, 15))
    assert cap == 40.0  # default


def test_capacity_override(session: Session):
    _seed(session)
    override = UserWeekCapacity(user_id="u1", week_of=date(2026, 6, 15), capacity_hours=20.0)
    session.add(override)
    session.commit()
    cap = capacity_for(session, "u1", date(2026, 6, 15))
    assert cap == 20.0


# --- team_bandwidth ---

def test_team_bandwidth_golden(session: Session):
    u1, u2, p1, p2 = _seed(session)
    week = date(2026, 6, 15)
    # Alice: 8h on Alpha
    _add_entry(session, "u1", "p1", datetime(2026, 6, 15, 1, 0), datetime(2026, 6, 15, 9, 0), week)
    # Bob: 40h on Beta (full capacity)
    _add_entry(session, "u2", "p2", datetime(2026, 6, 15, 0, 0), datetime(2026, 6, 16, 16, 0), week)

    result = team_bandwidth(session, week)
    assert len(result) == 2
    # Sorted by utilization desc → Bob first (100%), Alice second (20%)
    assert result[0]["user_id"] == "u2"
    assert result[0]["committed_hours"] == 40.0
    assert result[0]["utilization_pct"] == 100.0
    assert result[0]["rag"] == "amber"
    assert result[0]["by_project"]["Beta"] == 40.0

    assert result[1]["user_id"] == "u1"
    assert result[1]["committed_hours"] == 8.0
    assert result[1]["utilization_pct"] == 20.0
    assert result[1]["rag"] == "green"


def test_team_bandwidth_zero_capacity(session: Session):
    _seed(session)
    week = date(2026, 6, 15)
    override = UserWeekCapacity(user_id="u1", week_of=week, capacity_hours=0.0)
    session.add(override)
    session.commit()
    _add_entry(session, "u1", "p1", datetime(2026, 6, 15, 1, 0), datetime(2026, 6, 15, 9, 0), week)

    result = team_bandwidth(session, week)
    alice = [r for r in result if r["user_id"] == "u1"][0]
    # Zero capacity → utilization should be 0 (no div by zero)
    assert alice["utilization_pct"] == 0.0
    assert alice["rag"] == "green"


# --- rollup_by_client ---

def test_rollup_by_client(session: Session):
    _seed(session)
    week = date(2026, 6, 15)
    # Alice 8h on Acme, Bob 2h on Globex
    _add_entry(session, "u1", "p1", datetime(2026, 6, 15, 1, 0), datetime(2026, 6, 15, 9, 0), week)
    _add_entry(session, "u2", "p2", datetime(2026, 6, 15, 1, 0), datetime(2026, 6, 15, 3, 0), week)

    rollup = rollup_by_client(session, week)
    assert rollup["total_hours"] == 10.0
    assert len(rollup["clients"]) == 2
    # Sorted by hours desc: Acme(8) first, Globex(2) second
    assert rollup["clients"][0]["client"] == "Acme"
    assert rollup["clients"][0]["hours"] == 8.0
    assert rollup["clients"][0]["people_count"] == 1
    assert rollup["clients"][0]["share_pct"] == 80.0
    assert rollup["clients"][1]["client"] == "Globex"
    assert rollup["clients"][1]["hours"] == 2.0


def test_rollup_empty_week(session: Session):
    _seed(session)
    rollup = rollup_by_client(session, date(2026, 6, 15))
    assert rollup["total_hours"] == 0.0
    assert rollup["clients"] == []

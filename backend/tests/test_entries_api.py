from datetime import date, datetime

from itsdangerous import URLSafeTimedSerializer

from app.config import settings
from app.models import Entry, Project, User


def _sign(user_id: str) -> str:
    s = URLSafeTimedSerializer(settings.session_secret)
    return s.dumps(user_id)


def _seed(session):
    user = User(id="u1", email="alice@test.com", name="Alice", is_active=True)
    project = Project(id="p1", name="Alpha", client="Acme")
    session.add_all([user, project])
    session.commit()
    return user, project


def _auth_cookies(user_id: str = "u1") -> dict:
    return {settings.cookie_name: _sign(user_id)}


# --- create entry ---

def test_create_entry(client, session):
    _seed(session)
    resp = client.post(
        "/api/entries",
        json={
            "project_id": "p1",
            "type": "meeting",
            "title": "Stand-up",
            "start": "2026-06-15T09:00:00",
            "end": "2026-06-15T10:00:00",
        },
        cookies=_auth_cookies(),
    )
    assert resp.status_code == 201
    data = resp.json()
    assert data["title"] == "Stand-up"
    assert data["user_id"] == "u1"
    assert data["week_of"] == "2026-06-15"


def test_create_entry_end_before_start(client, session):
    _seed(session)
    resp = client.post(
        "/api/entries",
        json={
            "project_id": "p1",
            "type": "task",
            "title": "Bad",
            "start": "2026-06-15T10:00:00",
            "end": "2026-06-15T09:00:00",
        },
        cookies=_auth_cookies(),
    )
    assert resp.status_code == 422


def test_create_entry_empty_title(client, session):
    _seed(session)
    resp = client.post(
        "/api/entries",
        json={
            "project_id": "p1",
            "type": "task",
            "title": "   ",
            "start": "2026-06-15T09:00:00",
            "end": "2026-06-15T10:00:00",
        },
        cookies=_auth_cookies(),
    )
    assert resp.status_code == 422


def test_create_entry_bad_type(client, session):
    _seed(session)
    resp = client.post(
        "/api/entries",
        json={
            "project_id": "p1",
            "type": "lunch",
            "title": "Lunch",
            "start": "2026-06-15T09:00:00",
            "end": "2026-06-15T10:00:00",
        },
        cookies=_auth_cookies(),
    )
    assert resp.status_code == 422


# --- list entries ---

def test_list_entries_scoped_to_week(client, session):
    user, project = _seed(session)
    # Entry in week of June 15
    e1 = Entry(
        user_id="u1", project_id="p1", type="task", title="A",
        start=datetime(2026, 6, 15, 9, 0), end=datetime(2026, 6, 15, 10, 0),
        week_of=date(2026, 6, 15),
    )
    # Entry in week of June 22
    e2 = Entry(
        user_id="u1", project_id="p1", type="task", title="B",
        start=datetime(2026, 6, 22, 9, 0), end=datetime(2026, 6, 22, 10, 0),
        week_of=date(2026, 6, 22),
    )
    session.add_all([e1, e2])
    session.commit()

    resp = client.get("/api/entries?week_of=2026-06-15", cookies=_auth_cookies())
    assert resp.status_code == 200
    data = resp.json()
    assert len(data) == 1
    assert data[0]["title"] == "A"


# --- update entry ---

def test_update_entry(client, session):
    _seed(session)
    entry = Entry(
        id="e1", user_id="u1", project_id="p1", type="task", title="Old",
        start=datetime(2026, 6, 15, 9, 0), end=datetime(2026, 6, 15, 10, 0),
        week_of=date(2026, 6, 15),
    )
    session.add(entry)
    session.commit()

    resp = client.patch(
        "/api/entries/e1",
        json={"title": "New Title"},
        cookies=_auth_cookies(),
    )
    assert resp.status_code == 200
    assert resp.json()["title"] == "New Title"


# --- delete entry ---

def test_delete_entry(client, session):
    _seed(session)
    entry = Entry(
        id="e1", user_id="u1", project_id="p1", type="task", title="Del",
        start=datetime(2026, 6, 15, 9, 0), end=datetime(2026, 6, 15, 10, 0),
        week_of=date(2026, 6, 15),
    )
    session.add(entry)
    session.commit()

    resp = client.delete("/api/entries/e1", cookies=_auth_cookies())
    assert resp.status_code == 204

    resp2 = client.get("/api/entries?week_of=2026-06-15", cookies=_auth_cookies())
    assert len(resp2.json()) == 0


# --- auth ---

def test_unauthorized_returns_401(client, session):
    resp = client.get("/api/entries?week_of=2026-06-15")
    assert resp.status_code == 401


def test_team_list_is_public(client, session):
    _seed(session)
    resp = client.get("/api/team-list")
    assert resp.status_code == 200
    data = resp.json()
    assert len(data) == 1
    assert data[0]["name"] == "Alice"


def test_auth_select_and_logout(client, session):
    _seed(session)
    resp = client.post("/auth/select", json={"user_id": "u1"})
    assert resp.status_code == 200
    assert resp.json() == {"ok": True}
    assert settings.cookie_name in resp.cookies

    resp2 = client.post("/auth/logout")
    assert resp2.status_code == 200

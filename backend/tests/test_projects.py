"""Tests for project visibility (public/private) and CRUD."""

from datetime import date, datetime

from itsdangerous import URLSafeTimedSerializer

from app.config import settings
from app.models import Entry, Project, User


def _sign(user_id: str) -> str:
    return URLSafeTimedSerializer(settings.session_secret).dumps(user_id)


def _seed(session):
    u1 = User(id="u1", email="alice@t.com", name="Alice", on_team=True)
    u2 = User(id="u2", email="bob@t.com", name="Bob", on_team=True)
    session.add_all([u1, u2])
    session.commit()
    return u1, u2


def _auth(uid: str = "u1") -> dict:
    return {settings.cookie_name: _sign(uid)}


# ── Create project ──

def test_create_public_project(client, session):
    _seed(session)
    resp = client.post(
        "/api/projects",
        json={"name": "Alpha", "client": "Acme", "visibility": "public"},
        cookies=_auth(),
    )
    assert resp.status_code == 201
    data = resp.json()
    assert data["name"] == "Alpha"
    assert data["visibility"] == "public"
    assert data["created_by"] == "u1"


def test_create_private_project(client, session):
    _seed(session)
    resp = client.post(
        "/api/projects",
        json={"name": "Secret", "visibility": "private"},
        cookies=_auth(),
    )
    assert resp.status_code == 201
    assert resp.json()["visibility"] == "private"


def test_create_project_defaults_public(client, session):
    _seed(session)
    resp = client.post(
        "/api/projects",
        json={"name": "Default"},
        cookies=_auth(),
    )
    assert resp.status_code == 201
    assert resp.json()["visibility"] == "public"


# ── List projects: visibility filtering ──

def test_list_projects_shows_public_to_all(client, session):
    _seed(session)
    # Alice creates a public project
    client.post("/api/projects", json={"name": "Public"}, cookies=_auth("u1"))
    # Bob should see it
    resp = client.get("/api/projects", cookies=_auth("u2"))
    names = [p["name"] for p in resp.json()]
    assert "Public" in names


def test_list_projects_hides_private_from_others(client, session):
    _seed(session)
    # Alice creates a private project
    client.post(
        "/api/projects",
        json={"name": "Secret", "visibility": "private"},
        cookies=_auth("u1"),
    )
    # Bob should NOT see it
    resp = client.get("/api/projects", cookies=_auth("u2"))
    names = [p["name"] for p in resp.json()]
    assert "Secret" not in names


def test_list_projects_shows_private_to_creator(client, session):
    _seed(session)
    # Alice creates a private project
    client.post(
        "/api/projects",
        json={"name": "Secret", "visibility": "private"},
        cookies=_auth("u1"),
    )
    # Alice should see it
    resp = client.get("/api/projects", cookies=_auth("u1"))
    names = [p["name"] for p in resp.json()]
    assert "Secret" in names


# ── Edit project ──

def test_edit_project(client, session):
    _seed(session)
    cr = client.post("/api/projects", json={"name": "Old"}, cookies=_auth())
    pid = cr.json()["id"]
    resp = client.patch(
        f"/api/projects/{pid}",
        json={"name": "New", "visibility": "private"},
        cookies=_auth(),
    )
    assert resp.status_code == 200
    assert resp.json()["name"] == "New"
    assert resp.json()["visibility"] == "private"


def test_edit_project_only_by_creator(client, session):
    _seed(session)
    cr = client.post("/api/projects", json={"name": "AliceProj"}, cookies=_auth("u1"))
    pid = cr.json()["id"]
    # Bob tries to edit
    resp = client.patch(
        f"/api/projects/{pid}",
        json={"name": "BobHijack"},
        cookies=_auth("u2"),
    )
    assert resp.status_code == 403


# ── Bandwidth: private project visibility ──

def test_bandwidth_hides_private_project_breakdown(client, session):
    u1, u2 = _seed(session)
    # Alice creates a private project
    cr = client.post(
        "/api/projects",
        json={"name": "Secret", "visibility": "private"},
        cookies=_auth("u1"),
    )
    pid = cr.json()["id"]
    # Alice logs time on it
    session.add(Entry(
        user_id="u1", project_id=pid, type="task", title="Hidden work",
        start=datetime(2026, 6, 15, 2, 0), end=datetime(2026, 6, 15, 10, 0),
        week_of=date(2026, 6, 15),
    ))
    session.commit()

    # Bob views bandwidth — should NOT see "Secret" in Alice's by_project
    resp = client.get("/api/bandwidth/team?week_of=2026-06-15", cookies=_auth("u2"))
    alice_row = [r for r in resp.json() if r["user_id"] == "u1"][0]
    assert "Secret" not in alice_row["by_project"]
    # But Alice's committed hours should still reflect it (she's busy)
    assert alice_row["committed_hours"] == 8.0


def test_bandwidth_shows_private_to_self(client, session):
    u1, u2 = _seed(session)
    cr = client.post(
        "/api/projects",
        json={"name": "Secret", "visibility": "private"},
        cookies=_auth("u1"),
    )
    pid = cr.json()["id"]
    session.add(Entry(
        user_id="u1", project_id=pid, type="task", title="My work",
        start=datetime(2026, 6, 15, 2, 0), end=datetime(2026, 6, 15, 10, 0),
        week_of=date(2026, 6, 15),
    ))
    session.commit()

    # Alice views her own bandwidth — should see "Secret"
    resp = client.get("/api/bandwidth/team?week_of=2026-06-15", cookies=_auth("u1"))
    alice_row = [r for r in resp.json() if r["user_id"] == "u1"][0]
    assert "Secret" in alice_row["by_project"]

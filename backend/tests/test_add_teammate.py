"""Tests for team roster: adding existing registered users to the team."""

from itsdangerous import URLSafeTimedSerializer

from app.config import settings
from app.models import User


def _sign(user_id: str) -> str:
    s = URLSafeTimedSerializer(settings.session_secret)
    return s.dumps(user_id)


def _seed_team_lead(session):
    """Create a user who is on the team (simulates first registerer)."""
    user = User(id="lead1", email="lead@test.com", name="Lead", role="SC2", on_team=True)
    session.add(user)
    session.commit()
    return user


def _seed_registered_user(session, uid="u2", name="Bob", email="bob@test.com"):
    """Create a registered user NOT on the team yet."""
    user = User(id=uid, email=email, name=name, role="C", on_team=False)
    session.add(user)
    session.commit()
    return user


def _auth(user_id: str = "lead1") -> dict:
    return {settings.cookie_name: _sign(user_id)}


# ── Add to team ──

def test_add_existing_user_to_team(client, session):
    _seed_team_lead(session)
    bob = _seed_registered_user(session)
    resp = client.post(
        "/api/team/add",
        json={"user_id": bob.id},
        cookies=_auth(),
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["name"] == "Bob"
    assert data["on_team"] is True


def test_add_nonexistent_user_fails(client, session):
    _seed_team_lead(session)
    resp = client.post(
        "/api/team/add",
        json={"user_id": "no-such-id"},
        cookies=_auth(),
    )
    assert resp.status_code == 404


def test_add_already_on_team_is_noop(client, session):
    _seed_team_lead(session)
    bob = _seed_registered_user(session)
    # Add once
    client.post("/api/team/add", json={"user_id": bob.id}, cookies=_auth())
    # Add again — should still succeed (idempotent)
    resp = client.post("/api/team/add", json={"user_id": bob.id}, cookies=_auth())
    assert resp.status_code == 200


def test_add_requires_auth(client, session):
    resp = client.post("/api/team/add", json={"user_id": "u2"})
    assert resp.status_code == 401


# ── List available users (not yet on team) ──

def test_list_available_users(client, session):
    _seed_team_lead(session)
    _seed_registered_user(session, "u2", "Bob", "bob@test.com")
    _seed_registered_user(session, "u3", "Carol", "carol@test.com")
    resp = client.get("/api/team/available", cookies=_auth())
    assert resp.status_code == 200
    data = resp.json()
    assert len(data) == 2
    names = [u["name"] for u in data]
    assert "Bob" in names
    assert "Carol" in names
    # Lead should NOT be in available list (already on team)
    assert "Lead" not in names


# ── Bandwidth only shows team members ──

def test_bandwidth_only_shows_team_members(client, session):
    from datetime import date
    _seed_team_lead(session)
    _seed_registered_user(session)  # Bob, on_team=False
    resp = client.get("/api/bandwidth/team?week_of=2026-06-15", cookies=_auth())
    assert resp.status_code == 200
    data = resp.json()
    names = [r["name"] for r in data]
    assert "Lead" in names
    assert "Bob" not in names


# ── First registerer is auto on_team ──

def test_first_register_auto_on_team(client, session):
    resp = client.post(
        "/auth/register",
        json={"name": "First", "email": "first@test.com", "password": "secret123"},
    )
    assert resp.status_code == 201
    # Check the user is on_team
    from sqlmodel import select
    user = session.exec(select(User).where(User.email == "first@test.com")).first()
    assert user.on_team is True


def test_second_register_not_on_team(client, session):
    # First user
    client.post(
        "/auth/register",
        json={"name": "First", "email": "first@test.com", "password": "secret123"},
    )
    # Second user
    client.post(
        "/auth/register",
        json={"name": "Second", "email": "second@test.com", "password": "secret123"},
    )
    from sqlmodel import select
    user = session.exec(select(User).where(User.email == "second@test.com")).first()
    assert user.on_team is False

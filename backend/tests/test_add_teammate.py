"""Tests for adding teammates."""

from itsdangerous import URLSafeTimedSerializer

from app.config import settings
from app.models import User


def _sign(user_id: str) -> str:
    s = URLSafeTimedSerializer(settings.session_secret)
    return s.dumps(user_id)


def _seed_admin(session):
    """Create a user to act as the requester."""
    user = User(id="admin1", email="admin@test.com", name="Admin", role="SC2")
    session.add(user)
    session.commit()
    return user


def _auth(user_id: str = "admin1") -> dict:
    return {settings.cookie_name: _sign(user_id)}


# ── Add Teammate ──

def test_add_teammate(client, session):
    _seed_admin(session)
    resp = client.post(
        "/api/users",
        json={"name": "Bob", "email": "bob@test.com", "role": "C"},
        cookies=_auth(),
    )
    assert resp.status_code == 201
    data = resp.json()
    assert data["name"] == "Bob"
    assert data["email"] == "bob@test.com"
    assert data["role"] == "C"
    assert "password_hash" not in data


def test_add_teammate_duplicate_email(client, session):
    _seed_admin(session)
    client.post(
        "/api/users",
        json={"name": "Bob", "email": "bob@test.com", "role": "C"},
        cookies=_auth(),
    )
    resp = client.post(
        "/api/users",
        json={"name": "Bob2", "email": "bob@test.com", "role": "SC1"},
        cookies=_auth(),
    )
    assert resp.status_code == 409


def test_add_teammate_empty_name(client, session):
    _seed_admin(session)
    resp = client.post(
        "/api/users",
        json={"name": "  ", "email": "bob@test.com", "role": "C"},
        cookies=_auth(),
    )
    assert resp.status_code == 422


def test_add_teammate_requires_auth(client, session):
    resp = client.post(
        "/api/users",
        json={"name": "Bob", "email": "bob@test.com", "role": "C"},
    )
    assert resp.status_code == 401


def test_added_teammate_can_login(client, session):
    """Teammate added with default password can log in."""
    _seed_admin(session)
    client.post(
        "/api/users",
        json={"name": "Bob", "email": "bob@test.com", "role": "C"},
        cookies=_auth(),
    )
    # Should be able to login with the default password "changeme123"
    resp = client.post(
        "/auth/login",
        json={"email": "bob@test.com", "password": "changeme123"},
    )
    assert resp.status_code == 200
    assert resp.json()["name"] == "Bob"

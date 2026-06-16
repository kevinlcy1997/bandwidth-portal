"""Tests for user registration and login auth flow."""

from app.config import settings
from app.models import User


# ── Register ──

def test_register_creates_user(client, session):
    resp = client.post(
        "/auth/register",
        json={"name": "Alice", "email": "alice@test.com", "password": "secret123"},
    )
    assert resp.status_code == 201
    data = resp.json()
    assert data["name"] == "Alice"
    assert data["email"] == "alice@test.com"
    assert "password" not in data
    assert "password_hash" not in data
    # Should set session cookie
    assert settings.cookie_name in resp.cookies


def test_register_duplicate_email_rejected(client, session):
    client.post(
        "/auth/register",
        json={"name": "Alice", "email": "alice@test.com", "password": "secret123"},
    )
    resp = client.post(
        "/auth/register",
        json={"name": "Alice2", "email": "alice@test.com", "password": "other456"},
    )
    assert resp.status_code == 409


def test_register_short_password_rejected(client, session):
    resp = client.post(
        "/auth/register",
        json={"name": "Alice", "email": "alice@test.com", "password": "short"},
    )
    assert resp.status_code == 422


def test_register_empty_name_rejected(client, session):
    resp = client.post(
        "/auth/register",
        json={"name": "  ", "email": "alice@test.com", "password": "secret123"},
    )
    assert resp.status_code == 422


# ── Login ──

def test_login_success(client, session):
    # Register first
    client.post(
        "/auth/register",
        json={"name": "Alice", "email": "alice@test.com", "password": "secret123"},
    )
    # Login
    resp = client.post(
        "/auth/login",
        json={"email": "alice@test.com", "password": "secret123"},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["name"] == "Alice"
    assert settings.cookie_name in resp.cookies


def test_login_wrong_password(client, session):
    client.post(
        "/auth/register",
        json={"name": "Alice", "email": "alice@test.com", "password": "secret123"},
    )
    resp = client.post(
        "/auth/login",
        json={"email": "alice@test.com", "password": "wrong"},
    )
    assert resp.status_code == 401


def test_login_unknown_email(client, session):
    resp = client.post(
        "/auth/login",
        json={"email": "nobody@test.com", "password": "secret123"},
    )
    assert resp.status_code == 401


# ── Session ──

def test_register_then_access_me(client, session):
    reg = client.post(
        "/auth/register",
        json={"name": "Alice", "email": "alice@test.com", "password": "secret123"},
    )
    # Use the cookie from registration to access /api/me
    cookie = reg.cookies[settings.cookie_name]
    resp = client.get("/api/me", cookies={settings.cookie_name: cookie})
    assert resp.status_code == 200
    assert resp.json()["name"] == "Alice"

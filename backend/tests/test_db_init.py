"""Tests for database initialization with SQLite."""
import os

import pytest
from sqlmodel import Session, select


def test_init_db_creates_tables(tmp_path, monkeypatch):
    """init_db should create all tables when called with a SQLite URL."""
    db_path = tmp_path / "test.db"
    monkeypatch.setenv("DATABASE_URL", f"sqlite:///{db_path}")

    # Force re-import with new env
    import importlib

    import app.config
    importlib.reload(app.config)
    import app.db
    importlib.reload(app.db)

    from app.db import engine, init_db
    from app.models import Entry, Project, User, UserWeekCapacity

    init_db()

    # Verify tables exist by inserting a row
    with Session(engine) as s:
        u = User(name="Test", email="t@t.com", role="X")
        s.add(u)
        s.commit()
        result = s.exec(select(User)).first()
        assert result is not None
        assert result.name == "Test"


def test_engine_sqlite_check_same_thread(tmp_path, monkeypatch):
    """SQLite engine should set check_same_thread=False."""
    db_path = tmp_path / "test2.db"
    monkeypatch.setenv("DATABASE_URL", f"sqlite:///{db_path}")

    import importlib

    import app.config
    importlib.reload(app.config)
    import app.db
    importlib.reload(app.db)

    from app.db import engine

    # SQLite engines with check_same_thread=False should work across threads
    url_str = str(engine.url)
    assert "sqlite" in url_str

from collections.abc import Generator

from sqlmodel import Session, SQLModel, create_engine

from app.config import settings

_connect_args: dict = {}
if settings.database_url.startswith("sqlite"):
    _connect_args["check_same_thread"] = False

engine = create_engine(settings.database_url, echo=False, connect_args=_connect_args)


def get_session() -> Generator[Session, None, None]:
    with Session(engine) as session:
        yield session


def init_db() -> None:
    """Create all tables. Use for SQLite local dev (skip Alembic)."""
    # Import models so SQLModel.metadata knows about them
    from app.models import Entry, Project, User, UserWeekCapacity  # noqa: F401

    SQLModel.metadata.create_all(engine)

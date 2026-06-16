from datetime import date, datetime
from typing import Optional
from uuid import uuid4

from sqlmodel import Field, SQLModel


class User(SQLModel, table=True):
    id: str = Field(default_factory=lambda: str(uuid4()), primary_key=True)
    email: str = Field(unique=True, index=True)
    name: str
    role: str = ""
    password_hash: Optional[str] = None
    is_active: bool = True
    on_team: bool = False
    created_at: datetime = Field(default_factory=datetime.utcnow)


class UserWeekCapacity(SQLModel, table=True):
    __tablename__ = "user_week_capacity"

    id: str = Field(default_factory=lambda: str(uuid4()), primary_key=True)
    user_id: str = Field(foreign_key="user.id", index=True)
    week_of: date = Field(index=True)
    capacity_hours: float


class Project(SQLModel, table=True):
    id: str = Field(default_factory=lambda: str(uuid4()), primary_key=True)
    name: str
    client: str = ""
    color: str = "#4f8cff"
    visibility: str = "public"  # "public" | "private"
    created_by: Optional[str] = Field(default=None, foreign_key="user.id")
    active: bool = True


class Entry(SQLModel, table=True):
    id: str = Field(default_factory=lambda: str(uuid4()), primary_key=True)
    user_id: str = Field(foreign_key="user.id", index=True)
    project_id: str = Field(foreign_key="project.id", index=True)
    type: str  # "meeting" | "task"
    title: str
    start: datetime
    end: datetime
    week_of: date = Field(index=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)

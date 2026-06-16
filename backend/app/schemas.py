from datetime import date, datetime
from typing import Optional

from pydantic import BaseModel


class EntryCreate(BaseModel):
    project_id: str
    type: str
    title: str
    start: datetime
    end: datetime


class EntryUpdate(BaseModel):
    project_id: Optional[str] = None
    type: Optional[str] = None
    title: Optional[str] = None
    start: Optional[datetime] = None
    end: Optional[datetime] = None


class ProjectCreate(BaseModel):
    name: str
    client: str = ""
    color: str = "#4f8cff"
    visibility: str = "public"


class ProjectUpdate(BaseModel):
    name: Optional[str] = None
    client: Optional[str] = None
    color: Optional[str] = None
    visibility: Optional[str] = None
    active: Optional[bool] = None


class CapacityPut(BaseModel):
    week_of: date
    capacity_hours: float


class RegisterBody(BaseModel):
    name: str
    email: str
    password: str


class LoginBody(BaseModel):
    email: str
    password: str

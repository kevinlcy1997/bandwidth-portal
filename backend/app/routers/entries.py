from datetime import date

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlmodel import Session, select

from app.db import get_session
from app.deps import get_current_user
from app.models import Entry, Project, User
from app.schemas import EntryCreate, EntryUpdate
from app.time_utils import monday_of, week_range

router = APIRouter(prefix="/api/entries", tags=["entries"])

VALID_TYPES = {"meeting", "task"}


@router.get("")
def list_entries(
    week_of: date = Query(...),
    user: User = Depends(get_current_user),
    session: Session = Depends(get_session),
):
    start_utc, end_utc = week_range(week_of)
    entries = session.exec(
        select(Entry)
        .where(Entry.user_id == user.id)
        .where(Entry.week_of == monday_of(week_of))
    ).all()
    return entries


@router.post("", status_code=201)
def create_entry(
    body: EntryCreate,
    user: User = Depends(get_current_user),
    session: Session = Depends(get_session),
):
    if not body.title.strip():
        raise HTTPException(status_code=422, detail="Title must not be empty")
    if body.end <= body.start:
        raise HTTPException(status_code=422, detail="End must be after start")
    if body.type not in VALID_TYPES:
        raise HTTPException(status_code=422, detail=f"Type must be one of {VALID_TYPES}")
    project = session.get(Project, body.project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    entry = Entry(
        user_id=user.id,
        project_id=body.project_id,
        type=body.type,
        title=body.title.strip(),
        start=body.start,
        end=body.end,
        week_of=monday_of(body.start),
    )
    session.add(entry)
    session.commit()
    session.refresh(entry)
    return entry


@router.patch("/{entry_id}")
def update_entry(
    entry_id: str,
    body: EntryUpdate,
    user: User = Depends(get_current_user),
    session: Session = Depends(get_session),
):
    entry = session.get(Entry, entry_id)
    if not entry:
        raise HTTPException(status_code=404, detail="Entry not found")
    if entry.user_id != user.id:
        raise HTTPException(status_code=403, detail="Not your entry")

    data = body.model_dump(exclude_unset=True)
    if "title" in data and not data["title"].strip():
        raise HTTPException(status_code=422, detail="Title must not be empty")
    if "type" in data and data["type"] not in VALID_TYPES:
        raise HTTPException(status_code=422, detail=f"Type must be one of {VALID_TYPES}")
    if "project_id" in data:
        if not session.get(Project, data["project_id"]):
            raise HTTPException(status_code=404, detail="Project not found")

    for key, val in data.items():
        setattr(entry, key, val)

    new_start = data.get("start", entry.start)
    new_end = data.get("end", entry.end)
    if new_end <= new_start:
        raise HTTPException(status_code=422, detail="End must be after start")
    if "start" in data:
        entry.week_of = monday_of(entry.start)

    session.add(entry)
    session.commit()
    session.refresh(entry)
    return entry


@router.delete("/{entry_id}", status_code=204)
def delete_entry(
    entry_id: str,
    user: User = Depends(get_current_user),
    session: Session = Depends(get_session),
):
    entry = session.get(Entry, entry_id)
    if not entry:
        raise HTTPException(status_code=404, detail="Entry not found")
    if entry.user_id != user.id:
        raise HTTPException(status_code=403, detail="Not your entry")
    session.delete(entry)
    session.commit()

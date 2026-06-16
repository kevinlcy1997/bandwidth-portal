from fastapi import APIRouter, Depends
from sqlmodel import Session, select

from app.db import get_session
from app.deps import get_current_user
from app.models import User, UserWeekCapacity
from app.schemas import CapacityPut
from app.time_utils import monday_of

router = APIRouter(prefix="/api/capacity", tags=["capacity"])


@router.put("")
def set_capacity(
    body: CapacityPut,
    user: User = Depends(get_current_user),
    session: Session = Depends(get_session),
):
    week = monday_of(body.week_of)
    existing = session.exec(
        select(UserWeekCapacity)
        .where(UserWeekCapacity.user_id == user.id)
        .where(UserWeekCapacity.week_of == week)
    ).first()
    if existing:
        existing.capacity_hours = body.capacity_hours
        session.add(existing)
    else:
        cap = UserWeekCapacity(
            user_id=user.id,
            week_of=week,
            capacity_hours=body.capacity_hours,
        )
        session.add(cap)
    session.commit()
    return {"ok": True}

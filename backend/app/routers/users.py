from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlmodel import Session, select

from app.db import get_session
from app.deps import get_current_user
from app.models import User

router = APIRouter(prefix="/api", tags=["users"])


class AddToTeamBody(BaseModel):
    user_id: str


@router.get("/users")
def list_users(
    _user: User = Depends(get_current_user),
    session: Session = Depends(get_session),
):
    users = session.exec(select(User).where(User.is_active == True)).all()  # noqa: E712
    return users


@router.get("/team/available")
def list_available_users(
    _user: User = Depends(get_current_user),
    session: Session = Depends(get_session),
):
    """Users registered but not yet on the team."""
    users = session.exec(
        select(User).where(User.is_active == True, User.on_team == False)  # noqa: E712
    ).all()
    return [{"id": u.id, "name": u.name, "email": u.email, "role": u.role} for u in users]


@router.post("/team/add")
def add_to_team(
    body: AddToTeamBody,
    _user: User = Depends(get_current_user),
    session: Session = Depends(get_session),
):
    """Add a registered user to the team."""
    user = session.get(User, body.user_id)
    if not user or not user.is_active:
        raise HTTPException(status_code=404, detail="User not found")
    user.on_team = True
    session.add(user)
    session.commit()
    session.refresh(user)
    return {"id": user.id, "name": user.name, "email": user.email, "role": user.role, "on_team": True}


@router.get("/me")
def get_me(user: User = Depends(get_current_user)):
    return user

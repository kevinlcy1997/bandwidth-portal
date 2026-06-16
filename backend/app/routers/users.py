from fastapi import APIRouter, Depends
from sqlmodel import Session, select

from app.db import get_session
from app.deps import get_current_user
from app.models import User

router = APIRouter(prefix="/api", tags=["users"])


@router.get("/users")
def list_users(
    _user: User = Depends(get_current_user),
    session: Session = Depends(get_session),
):
    users = session.exec(select(User).where(User.is_active == True)).all()  # noqa: E712
    return users


@router.get("/me")
def get_me(user: User = Depends(get_current_user)):
    return user

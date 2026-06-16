from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select

from app.db import get_session
from app.deps import get_current_user
from app.models import User
from app.routers.auth import _hash_password
from app.schemas import AddTeammateBody

router = APIRouter(prefix="/api", tags=["users"])

DEFAULT_PASSWORD = "changeme123"


@router.get("/users")
def list_users(
    _user: User = Depends(get_current_user),
    session: Session = Depends(get_session),
):
    users = session.exec(select(User).where(User.is_active == True)).all()  # noqa: E712
    return users


@router.post("/users", status_code=201)
def add_teammate(
    body: AddTeammateBody,
    _user: User = Depends(get_current_user),
    session: Session = Depends(get_session),
):
    if not body.name.strip():
        raise HTTPException(status_code=422, detail="Name must not be empty")

    existing = session.exec(select(User).where(User.email == body.email.strip().lower())).first()
    if existing:
        raise HTTPException(status_code=409, detail="Email already registered")

    teammate = User(
        name=body.name.strip(),
        email=body.email.strip().lower(),
        role=body.role.strip(),
        password_hash=_hash_password(DEFAULT_PASSWORD),
    )
    session.add(teammate)
    session.commit()
    session.refresh(teammate)
    return {"id": teammate.id, "name": teammate.name, "email": teammate.email, "role": teammate.role}


@router.get("/me")
def get_me(user: User = Depends(get_current_user)):
    return user

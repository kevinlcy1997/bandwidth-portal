from fastapi import APIRouter, Depends, HTTPException, Response
from itsdangerous import URLSafeTimedSerializer
from pydantic import BaseModel
from sqlmodel import Session, select

from app.config import settings
from app.db import get_session
from app.models import User

router = APIRouter()
_serializer = URLSafeTimedSerializer(settings.session_secret)
_COOKIE_MAX_AGE = 30 * 24 * 3600  # 30 days


class SelectBody(BaseModel):
    user_id: str


@router.get("/api/team-list")
def team_list(session: Session = Depends(get_session)):
    users = session.exec(select(User).where(User.is_active == True)).all()  # noqa: E712
    return [{"id": u.id, "name": u.name, "role": u.role} for u in users]


@router.post("/auth/select")
def auth_select(body: SelectBody, response: Response, session: Session = Depends(get_session)):
    user = session.get(User, body.user_id)
    if not user or not user.is_active:
        raise HTTPException(status_code=404, detail="User not found or inactive")
    token = _serializer.dumps(user.id)
    response.set_cookie(
        key=settings.cookie_name,
        value=token,
        httponly=True,
        samesite="lax",
        max_age=_COOKIE_MAX_AGE,
        path="/",
    )
    return {"ok": True}


@router.post("/auth/logout")
def auth_logout(response: Response):
    response.delete_cookie(key=settings.cookie_name, path="/")
    return {"ok": True}

import hashlib
import secrets

from fastapi import APIRouter, Depends, HTTPException, Response
from itsdangerous import URLSafeTimedSerializer
from sqlmodel import Session, select

from app.config import settings
from app.db import get_session
from app.models import User
from app.schemas import LoginBody, RegisterBody

router = APIRouter()
_serializer = URLSafeTimedSerializer(settings.session_secret)
_COOKIE_MAX_AGE = 30 * 24 * 3600  # 30 days


def _hash_password(password: str) -> str:
    salt = secrets.token_hex(16)
    h = hashlib.pbkdf2_hmac("sha256", password.encode(), salt.encode(), 260_000)
    return f"{salt}${h.hex()}"


def _verify_password(password: str, stored: str) -> bool:
    salt, hashed = stored.split("$", 1)
    h = hashlib.pbkdf2_hmac("sha256", password.encode(), salt.encode(), 260_000)
    return secrets.compare_digest(h.hex(), hashed)


def _set_session_cookie(response: Response, user_id: str) -> None:
    token = _serializer.dumps(user_id)
    response.set_cookie(
        key=settings.cookie_name,
        value=token,
        httponly=True,
        samesite="lax",
        max_age=_COOKIE_MAX_AGE,
        path="/",
    )


@router.post("/auth/register", status_code=201)
def auth_register(body: RegisterBody, response: Response, session: Session = Depends(get_session)):
    if not body.name.strip():
        raise HTTPException(status_code=422, detail="Name must not be empty")
    if len(body.password) < 8:
        raise HTTPException(status_code=422, detail="Password must be at least 8 characters")

    existing = session.exec(select(User).where(User.email == body.email)).first()
    if existing:
        raise HTTPException(status_code=409, detail="Email already registered")

    # First user to register is automatically on the team
    is_first = session.exec(select(User)).first() is None

    user = User(
        name=body.name.strip(),
        email=body.email.strip().lower(),
        password_hash=_hash_password(body.password),
        on_team=is_first,
    )
    session.add(user)
    session.commit()
    session.refresh(user)

    _set_session_cookie(response, user.id)
    return {"id": user.id, "name": user.name, "email": user.email, "role": user.role}


@router.post("/auth/login")
def auth_login(body: LoginBody, response: Response, session: Session = Depends(get_session)):
    user = session.exec(select(User).where(User.email == body.email.strip().lower())).first()
    if not user or not user.password_hash or not _verify_password(body.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid email or password")
    if not user.is_active:
        raise HTTPException(status_code=401, detail="Account is inactive")

    _set_session_cookie(response, user.id)
    return {"id": user.id, "name": user.name, "email": user.email, "role": user.role}


@router.post("/auth/logout")
def auth_logout(response: Response):
    response.delete_cookie(key=settings.cookie_name, path="/")
    return {"ok": True}

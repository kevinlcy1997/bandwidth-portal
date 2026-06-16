from fastapi import APIRouter, Depends, Query
from sqlmodel import Session, select

from app.db import get_session
from app.deps import get_current_user
from app.models import Project, User
from app.schemas import ProjectCreate

router = APIRouter(prefix="/api/projects", tags=["projects"])


@router.get("")
def list_projects(
    active: bool = Query(True),
    _user: User = Depends(get_current_user),
    session: Session = Depends(get_session),
):
    q = select(Project)
    if active:
        q = q.where(Project.active == True)  # noqa: E712
    return session.exec(q).all()


@router.post("", status_code=201)
def create_project(
    body: ProjectCreate,
    _user: User = Depends(get_current_user),
    session: Session = Depends(get_session),
):
    project = Project(name=body.name, client=body.client, color=body.color)
    session.add(project)
    session.commit()
    session.refresh(project)
    return project

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlmodel import Session, or_, select

from app.db import get_session
from app.deps import get_current_user
from app.models import Project, User
from app.schemas import ProjectCreate, ProjectUpdate

router = APIRouter(prefix="/api/projects", tags=["projects"])


@router.get("")
def list_projects(
    active: bool = Query(True),
    user: User = Depends(get_current_user),
    session: Session = Depends(get_session),
):
    q = select(Project)
    if active:
        q = q.where(Project.active == True)  # noqa: E712
    # Show public + user's own private projects
    q = q.where(
        or_(
            Project.visibility == "public",
            Project.created_by == user.id,
            Project.created_by == None,  # noqa: E711 — legacy seeded projects
        )
    )
    return session.exec(q).all()


@router.post("", status_code=201)
def create_project(
    body: ProjectCreate,
    user: User = Depends(get_current_user),
    session: Session = Depends(get_session),
):
    project = Project(
        name=body.name,
        client=body.client,
        color=body.color,
        visibility=body.visibility,
        created_by=user.id,
    )
    session.add(project)
    session.commit()
    session.refresh(project)
    return project


@router.patch("/{project_id}")
def update_project(
    project_id: str,
    body: ProjectUpdate,
    user: User = Depends(get_current_user),
    session: Session = Depends(get_session),
):
    project = session.get(Project, project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    if project.created_by and project.created_by != user.id:
        raise HTTPException(status_code=403, detail="Only the creator can edit this project")

    data = body.model_dump(exclude_unset=True)
    for key, val in data.items():
        setattr(project, key, val)

    session.add(project)
    session.commit()
    session.refresh(project)
    return project

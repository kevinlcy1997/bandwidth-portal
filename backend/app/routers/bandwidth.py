from datetime import date

from fastapi import APIRouter, Depends, Query
from fastapi.responses import PlainTextResponse
from sqlmodel import Session

from app.db import get_session
from app.deps import get_current_user
from app.models import User
from app.services.bandwidth import rollup_by_client, team_bandwidth
from app.services.csv_export import rollup_to_csv

router = APIRouter(prefix="/api/bandwidth", tags=["bandwidth"])


@router.get("/team")
def get_team_bandwidth(
    week_of: date = Query(...),
    user: User = Depends(get_current_user),
    session: Session = Depends(get_session),
):
    return team_bandwidth(session, week_of, viewer_id=user.id)


@router.get("/rollup")
def get_rollup(
    week_of: date = Query(...),
    _user: User = Depends(get_current_user),
    session: Session = Depends(get_session),
):
    return rollup_by_client(session, week_of)


@router.get("/rollup.csv")
def get_rollup_csv(
    week_of: date = Query(...),
    _user: User = Depends(get_current_user),
    session: Session = Depends(get_session),
):
    rollup = rollup_by_client(session, week_of)
    csv_str = rollup_to_csv(rollup)
    return PlainTextResponse(content=csv_str, media_type="text/csv")

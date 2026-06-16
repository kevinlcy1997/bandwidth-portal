from datetime import date

from sqlmodel import Session, select

from app.config import settings
from app.models import Entry, Project, User, UserWeekCapacity
from app.time_utils import hours_between, monday_of, week_range


def capacity_for(s: Session, user_id: str, week_of: date) -> float:
    week = monday_of(week_of)
    override = s.exec(
        select(UserWeekCapacity)
        .where(UserWeekCapacity.user_id == user_id)
        .where(UserWeekCapacity.week_of == week)
    ).first()
    if override:
        return override.capacity_hours
    return settings.default_capacity_hours


def rag(util_pct: float) -> str:
    if util_pct > 100:
        return "red"
    if util_pct >= 80:
        return "amber"
    return "green"


def team_bandwidth(s: Session, week_of: date, viewer_id: str | None = None) -> list[dict]:
    week = monday_of(week_of)
    users = s.exec(select(User).where(User.is_active == True, User.on_team == True)).all()  # noqa: E712

    results = []
    for user in users:
        entries = s.exec(
            select(Entry).where(Entry.user_id == user.id).where(Entry.week_of == week)
        ).all()

        by_project: dict[str, float] = {}
        total_hours = 0.0
        for entry in entries:
            h = hours_between(entry.start, entry.end)
            total_hours += h
            project = s.get(Project, entry.project_id)
            # Hide private project names from non-owners
            if project and project.visibility == "private" and project.created_by != viewer_id:
                continue  # hours count but project name hidden from breakdown
            pname = project.name if project else "Unknown"
            by_project[pname] = by_project.get(pname, 0.0) + h

        cap = capacity_for(s, user.id, week_of)
        util_pct = (total_hours / cap * 100) if cap > 0 else 0.0

        results.append({
            "user_id": user.id,
            "name": user.name,
            "email": user.email,
            "role": user.role,
            "committed_hours": round(total_hours, 2),
            "capacity_hours": cap,
            "utilization_pct": round(util_pct, 1),
            "rag": rag(util_pct),
            "by_project": {k: round(v, 2) for k, v in by_project.items()},
        })

    results.sort(key=lambda r: r["utilization_pct"], reverse=True)
    return results


def rollup_by_client(s: Session, week_of: date) -> dict:
    week = monday_of(week_of)
    entries = s.exec(select(Entry).where(Entry.week_of == week)).all()

    client_data: dict[str, dict] = {}
    total_hours = 0.0

    for entry in entries:
        h = hours_between(entry.start, entry.end)
        total_hours += h
        project = s.get(Project, entry.project_id)
        client_name = project.client if project and project.client else "No Client"

        if client_name not in client_data:
            client_data[client_name] = {"hours": 0.0, "people": set()}
        client_data[client_name]["hours"] += h
        client_data[client_name]["people"].add(entry.user_id)

    rows = []
    for name, data in client_data.items():
        share = (data["hours"] / total_hours * 100) if total_hours > 0 else 0.0
        rows.append({
            "client": name,
            "hours": round(data["hours"], 2),
            "people": len(data["people"]),
            "share_pct": round(share, 1),
        })

    rows.sort(key=lambda c: c["hours"], reverse=True)
    return {"week_of": str(week), "total_hours": round(total_hours, 2), "rows": rows}

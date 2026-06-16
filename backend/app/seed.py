"""Idempotent seed script for development data."""

from datetime import datetime, timedelta
from uuid import uuid4
from zoneinfo import ZoneInfo

from sqlmodel import Session, select

from app.db import engine
from app.models import Entry, Project, User
from app.time_utils import TZ, monday_of

UTC = ZoneInfo("UTC")


def seed() -> None:
    with Session(engine) as session:
        # Idempotent: skip if users already exist
        if session.exec(select(User)).first():
            print("Seed: users already exist, skipping.")
            return

        # ---- Users ----
        users_data = [
            ("Kevin Lam", "kevin.lam@example.com", "SC2"),
            ("Adrian Wong", "adrian.wong@example.com", "SC1"),
            ("Crystal Hui", "crystal.hui@example.com", "SC2"),
            ("Derrick Pang", "derrick.pang@example.com", "C"),
            ("Caius Chun", "caius.chun@example.com", "SC1"),
            ("Phoebe Ng", "phoebe.ng@example.com", "C"),
        ]
        users: dict[str, User] = {}
        for name, email, role in users_data:
            u = User(id=str(uuid4()), name=name, email=email, role=role)
            session.add(u)
            users[name] = u

        # ---- Projects ----
        projects_data = [
            ("Swire PMP", "Swire", "#4f8cff"),
            ("Mitsubishi News", "Mitsubishi", "#e67e22"),
            ("Generali ARO", "Generali", "#9b59b6"),
            ("CIC Feasibility", "CIC", "#1abc9c"),
            ("Internal", "", "#7f8c9a"),
        ]
        projects: dict[str, Project] = {}
        for name, client, color in projects_data:
            p = Project(id=str(uuid4()), name=name, client=client, color=color)
            session.add(p)
            projects[name] = p

        session.flush()

        # ---- Entries for the current week ----
        now_hkt = datetime.now(TZ)
        mon = monday_of(now_hkt)

        def hkt(day_offset: int, hour: int) -> datetime:
            """Naive-UTC datetime for a given HKT hour on mon + day_offset."""
            local = datetime(
                mon.year, mon.month, mon.day, hour, 0, 0, tzinfo=TZ
            ) + timedelta(days=day_offset)
            return local.astimezone(UTC).replace(tzinfo=None)

        # (user, project, type, title, weekday_offset, start_hour, end_hour)
        raw: list[tuple[str, str, str, str, int, int, int]] = [
            # Kevin Lam — heavy on Swire PMP
            ("Kevin Lam", "Swire PMP", "meeting", "Sprint Standup", 0, 9, 10),
            ("Kevin Lam", "Swire PMP", "task", "Feature Development", 0, 10, 17),
            ("Kevin Lam", "Mitsubishi News", "meeting", "Requirements Review", 1, 9, 12),
            ("Kevin Lam", "Swire PMP", "task", "API Integration", 1, 13, 17),
            ("Kevin Lam", "Internal", "meeting", "Team Sync", 2, 10, 11),
            ("Kevin Lam", "Generali ARO", "task", "API Design", 2, 13, 17),
            ("Kevin Lam", "Swire PMP", "task", "Sprint Work", 3, 9, 17),
            ("Kevin Lam", "CIC Feasibility", "task", "Discovery", 4, 9, 12),
            ("Kevin Lam", "Internal", "task", "Admin", 4, 14, 16),
            # Adrian Wong — CIC + Mitsubishi
            ("Adrian Wong", "Mitsubishi News", "task", "Frontend Dev", 0, 9, 12),
            ("Adrian Wong", "Internal", "task", "Documentation", 0, 14, 16),
            ("Adrian Wong", "CIC Feasibility", "meeting", "Client Meeting", 1, 9, 11),
            ("Adrian Wong", "CIC Feasibility", "task", "Analysis", 1, 13, 17),
            ("Adrian Wong", "Mitsubishi News", "task", "Frontend Dev", 2, 9, 17),
            ("Adrian Wong", "Internal", "meeting", "Team Sync", 3, 10, 11),
            ("Adrian Wong", "Mitsubishi News", "task", "Testing", 3, 13, 17),
            ("Adrian Wong", "CIC Feasibility", "task", "Report Writing", 4, 9, 17),
            # Crystal Hui — Generali + Swire
            ("Crystal Hui", "Generali ARO", "task", "Backend Development", 0, 9, 17),
            ("Crystal Hui", "Swire PMP", "meeting", "Design Review", 1, 10, 11),
            ("Crystal Hui", "Swire PMP", "task", "UI Development", 1, 13, 17),
            ("Crystal Hui", "Generali ARO", "task", "API Design", 2, 9, 12),
            ("Crystal Hui", "Internal", "meeting", "Knowledge Sharing", 2, 14, 16),
            ("Crystal Hui", "Swire PMP", "task", "Feature Development", 3, 9, 17),
            ("Crystal Hui", "Generali ARO", "task", "Testing", 4, 9, 12),
            ("Crystal Hui", "Internal", "task", "Code Review", 4, 13, 15),
            # Derrick Pang — Swire + Mitsubishi
            ("Derrick Pang", "Swire PMP", "task", "QA Testing", 0, 9, 12),
            ("Derrick Pang", "Mitsubishi News", "task", "Component Dev", 0, 13, 17),
            ("Derrick Pang", "Swire PMP", "task", "Bug Fixes", 1, 9, 17),
            ("Derrick Pang", "Internal", "meeting", "Standup", 2, 10, 11),
            ("Derrick Pang", "Mitsubishi News", "task", "UI Work", 2, 13, 17),
            ("Derrick Pang", "CIC Feasibility", "task", "Data Entry", 3, 9, 12),
            ("Derrick Pang", "Swire PMP", "task", "Testing", 3, 14, 17),
            ("Derrick Pang", "Mitsubishi News", "task", "Development", 4, 9, 17),
            # Caius Chun — CIC + Generali
            ("Caius Chun", "CIC Feasibility", "task", "Research", 0, 9, 12),
            ("Caius Chun", "Generali ARO", "meeting", "Planning", 0, 14, 16),
            ("Caius Chun", "CIC Feasibility", "task", "Technical Design", 1, 9, 17),
            ("Caius Chun", "Generali ARO", "task", "Development", 2, 9, 12),
            ("Caius Chun", "CIC Feasibility", "task", "Prototyping", 2, 14, 17),
            ("Caius Chun", "Internal", "meeting", "Sprint Review", 3, 10, 11),
            ("Caius Chun", "Generali ARO", "task", "Integration", 3, 13, 17),
            ("Caius Chun", "CIC Feasibility", "task", "Documentation", 4, 9, 12),
            ("Caius Chun", "Internal", "task", "Planning", 4, 14, 16),
            # Phoebe Ng — Swire + Mitsubishi
            ("Phoebe Ng", "Internal", "task", "Onboarding", 0, 9, 12),
            ("Phoebe Ng", "Swire PMP", "task", "Support", 0, 13, 17),
            ("Phoebe Ng", "Swire PMP", "meeting", "Client Call", 1, 9, 11),
            ("Phoebe Ng", "Mitsubishi News", "task", "Content Work", 1, 13, 17),
            ("Phoebe Ng", "Swire PMP", "task", "Development", 2, 9, 17),
            ("Phoebe Ng", "Mitsubishi News", "task", "Testing", 3, 9, 12),
            ("Phoebe Ng", "Internal", "meeting", "Training", 3, 14, 16),
            ("Phoebe Ng", "Swire PMP", "task", "Feature Work", 4, 9, 17),
        ]

        week_of_date = mon
        for user_name, proj_name, typ, title, day, sh, eh in raw:
            entry = Entry(
                id=str(uuid4()),
                user_id=users[user_name].id,
                project_id=projects[proj_name].id,
                type=typ,
                title=title,
                start=hkt(day, sh),
                end=hkt(day, eh),
                week_of=week_of_date,
            )
            session.add(entry)

        session.commit()
        print(
            f"Seed: created {len(users)} users, "
            f"{len(projects)} projects, {len(raw)} entries."
        )


if __name__ == "__main__":
    seed()

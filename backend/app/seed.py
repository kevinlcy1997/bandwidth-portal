"""Idempotent seed script — seeds projects only.

Users register themselves via /auth/register.
"""

from uuid import uuid4

from sqlmodel import Session, select

from app.db import engine
from app.models import Project


def seed() -> None:
    with Session(engine) as session:
        if session.exec(select(Project)).first():
            print("Seed: projects already exist, skipping.")
            return

        projects_data = [
            ("Swire PMP", "Swire", "#4f8cff"),
            ("Mitsubishi News", "Mitsubishi", "#e67e22"),
            ("Generali ARO", "Generali", "#9b59b6"),
            ("CIC Feasibility", "CIC", "#1abc9c"),
            ("Internal", "", "#7f8c9a"),
        ]
        for name, client, color in projects_data:
            session.add(Project(id=str(uuid4()), name=name, client=client, color=color))

        session.commit()
        print(f"Seed: created {len(projects_data)} projects.")


if __name__ == "__main__":
    seed()

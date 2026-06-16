# 2026-06-16 — Team Bandwidth Portal — Implementation Plan (build-ready)

<aside>
🤖

**Handoff brief for the building agent.** This is a complete, self-contained plan to build the Team Bandwidth Portal MVP. Follow it top to bottom. Where a decision was open, it has been **resolved with a default** (marked 🔒 Decision). Companion design spec: [2026-06-16 — Team Bandwidth Portal design](https://app.notion.com/p/2026-06-16-Team-Bandwidth-Portal-design-24c8b28201274eca9bc3301be5533ec6?pvs=21).

</aside>

## 0. Context & resolved decisions

**Product in one line:** an internal portal where a ~5–10 person team logs their weekly pipeline (meetings + task estimates) on a calendar, and a dashboard shows real-time bandwidth (committed vs. capacity) plus a leadership roll-up by client.

**Outcome focus:** Visibility + Reporting (no auto-assignment in MVP).

| **Open item** | **🔒 Decision for MVP** |
| --- | --- |
| Auth | **Pick-your-name + remembered device** (no IT/admin needed). On first visit the user selects their name from the team list; the app stores a signed HTTP-only cookie that remembers them on that laptop. Trust-based, suited to a small internal team. |
| User provisioning & roles | **You own a small team list** (6-10 entries: name/email -> role), maintained in seed data or a tiny admin screen. No directory access required; role is a display label only (no access tiers in MVP). |
| Hosting | **Render** (web service for API, static site for frontend, managed Postgres). Docker Compose for local dev. Render config is portable to Railway/[Fly.io](http://Fly.io). |
| Task estimate granularity | **Time-of-day blocks** with `start`/`end` datetimes (same shape as meetings). Hours are derived from duration. This keeps the calendar coherent and avoids a second input mode. |
| Timezone | **Asia/Hong_Kong** for all week boundaries and display. Store UTC in DB, convert at the edges. |
| Week definition | **Monday–Sunday**, ISO week. `week_of` = the Monday date (HKT) as a `DATE`. |

## 1. Tech stack (pin these versions)

| **Area** | **Choice** |
| --- | --- |
| Backend | Python 3.12, FastAPI 0.115+, SQLModel 0.0.22+, Pydantic v2, Uvicorn, Authlib, python-jose, psycopg[binary], Alembic |
| Frontend | Node 20+, React 18, Vite 5, TypeScript 5, React Router 6, TanStack Query v5, Axios, Recharts, react-big-calendar, date-fns + date-fns-tz, Tailwind + shadcn/ui |
| DB | PostgreSQL 16 (SQLite only for unit tests) |
| Tooling | pytest + httpx, ruff + black (py); vitest + React Testing Library, eslint + prettier (ts); Docker Compose |

## 2. Repository structure

```
bandwidth-portal/
├─ docker-compose.yml          # postgres + api + web for local dev
├─ README.md
├─ backend/
│  ├─ pyproject.toml
│  ├─ alembic.ini
│  ├─ .env.example
│  ├─ app/
│  │  ├─ main.py              # FastAPI app, CORS, router mount
│  │  ├─ config.py            # pydantic-settings
│  │  ├─ db.py                # engine, session dependency
│  │  ├─ models.py            # SQLModel tables
│  │  ├─ schemas.py           # Pydantic request/response models
│  │  ├─ deps.py              # auth/session dependencies
│  │  ├─ time_utils.py        # week math (HKT)
│  │  ├─ services/
│  │  │  ├─ bandwidth.py      # utilization + rollup aggregation
│  │  │  └─ csv_export.py
│  │  ├─ routers/
│  │  │  ├─ auth.py
│  │  │  ├─ users.py
│  │  │  ├─ projects.py
│  │  │  ├─ entries.py
│  │  │  └─ bandwidth.py
│  │  └─ seed.py              # demo data
│  └─ tests/
│     ├─ conftest.py
│     ├─ test_time_utils.py
│     ├─ test_bandwidth.py
│     └─ test_entries_api.py
└─ frontend/
   ├─ package.json
   ├─ vite.config.ts
   ├─ .env.example
   └─ src/
      ├─ main.tsx
      ├─ App.tsx               # router + top nav + week context
      ├─ api/client.ts         # axios instance
      ├─ api/hooks.ts          # TanStack Query hooks
      ├─ lib/week.ts           # HKT week helpers (mirror backend)
      ├─ lib/utilization.ts    # RAG banding
      ├─ context/WeekContext.tsx
      ├─ components/ (MeterBar, UtilizationBar, AddBlockModal, WeekSwitcher, TopNav)
      └─ pages/ (MyWeek.tsx, TeamBandwidth.tsx, LeadershipRollup.tsx)
```

## 3. Backend

### 3.1 Config (`app/config.py`)

```python
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    database_url: str = "postgresql+psycopg://app:app@localhost:5432/bandwidth"
    session_secret: str = "change-me"
    # No external identity provider. Sessions are signed with session_secret.
    cookie_name: str = "bw_session"      # remembers the selected user on a device
    frontend_url: str = "http://localhost:5173"
    default_capacity_hours: float = 40.0
    tz: str = "Asia/Hong_Kong"
    class Config:
        env_file = ".env"

settings = Settings()
```

### 3.2 Models (`app/models.py`)

```python
import uuid
from datetime import datetime, date
from sqlmodel import SQLModel, Field

def _id() -> str:
    return str(uuid.uuid4())

class User(SQLModel, table=True):
    id: str = Field(default_factory=_id, primary_key=True)
    email: str = Field(index=True, unique=True)
    name: str
    role: str = ""                           # display label you set (e.g. "SC2")
    is_active: bool = True
    created_at: datetime = Field(default_factory=datetime.utcnow)

class UserWeekCapacity(SQLModel, table=True):
    # Per-person capacity override for a specific week. Absence => default_capacity_hours.
    id: str = Field(default_factory=_id, primary_key=True)
    user_id: str = Field(foreign_key="user.id", index=True)
    week_of: date = Field(index=True)        # Monday (HKT)
    capacity_hours: float

class Project(SQLModel, table=True):
    id: str = Field(default_factory=_id, primary_key=True)
    name: str
    client: str = ""
    color: str = "#4f8cff"
    active: bool = True

class Entry(SQLModel, table=True):
    id: str = Field(default_factory=_id, primary_key=True)
    user_id: str = Field(foreign_key="user.id", index=True)
    project_id: str = Field(foreign_key="project.id", index=True)
    type: str                                # "meeting" | "task"
    title: str
    start: datetime                          # stored UTC, tz-aware
    end: datetime                            # stored UTC, tz-aware
    week_of: date = Field(index=True)        # Monday (HKT), derived on write
    created_at: datetime = Field(default_factory=datetime.utcnow)
```

### 3.3 Week math (`app/time_utils.py`)

```python
from datetime import datetime, date, timedelta
from zoneinfo import ZoneInfo
from app.config import settings

TZ = ZoneInfo(settings.tz)

def to_local(dt: datetime) -> datetime:
    return dt.astimezone(TZ)

def monday_of(dt: datetime) -> date:
    """Monday (local) of the week containing dt."""
    local = to_local(dt)
    return (local - timedelta(days=local.weekday())).date()

def week_range(week_of: date):
    """Return (start_utc, end_utc) bounds for a HKT Mon..Sun week."""
    start_local = datetime(week_of.year, week_of.month, week_of.day, tzinfo=TZ)
    end_local = start_local + timedelta(days=7)
    return start_local.astimezone(ZoneInfo("UTC")), end_local.astimezone(ZoneInfo("UTC"))

def hours_between(start: datetime, end: datetime) -> float:
    return max(0.0, (end - start).total_seconds() / 3600.0)
```

### 3.4 Bandwidth service (`app/services/bandwidth.py`)

```python
from datetime import date
from collections import defaultdict
from sqlmodel import Session, select
from app.models import User, Entry, Project, UserWeekCapacity
from app.time_utils import hours_between
from app.config import settings

def capacity_for(s: Session, user_id: str, week_of: date) -> float:
    row = s.exec(select(UserWeekCapacity).where(
        UserWeekCapacity.user_id == user_id,
        UserWeekCapacity.week_of == week_of)).first()
    return row.capacity_hours if row else settings.default_capacity_hours

def rag(util_pct: float) -> str:
    if util_pct > 100: return "red"
    if util_pct >= 80: return "amber"
    return "green"

def team_bandwidth(s: Session, week_of: date) -> list[dict]:
    users = s.exec(select(User).where(User.is_active == True)).all()
    entries = s.exec(select(Entry).where(Entry.week_of == week_of)).all()
    by_user = defaultdict(list)
    for e in entries: by_user[e.user_id].append(e)
    out = []
    for u in users:
        committed = sum(hours_between(e.start, e.end) for e in by_user[u.id])
        cap = capacity_for(s, u.id, week_of)
        pct = round(committed / cap * 100) if cap > 0 else None
        mix = defaultdict(float)
        for e in by_user[u.id]: mix[e.project_id] += hours_between(e.start, e.end)
        out.append({"user_id": u.id, "name": u.name, "committed_hours": round(committed,1),
                    "capacity_hours": cap, "utilization_pct": pct,
                    "rag": rag(pct) if pct is not None else "unknown",
                    "by_project": dict(mix)})
    out.sort(key=lambda r: (r["utilization_pct"] or -1), reverse=True)
    return out

def rollup_by_client(s: Session, week_of: date) -> dict:
    entries = s.exec(select(Entry).where(Entry.week_of == week_of)).all()
    projects = {p.id: p for p in s.exec(select(Project)).all()}
    agg = defaultdict(lambda: {"hours": 0.0, "people": set()})
    for e in entries:
        p = projects.get(e.project_id)
        key = p.client or p.name if p else "Unknown"
        agg[key]["hours"] += hours_between(e.start, e.end)
        agg[key]["people"].add(e.user_id)
    total = sum(v["hours"] for v in agg.values()) or 1
    rows = [{"client": k, "hours": round(v["hours"],1), "people": len(v["people"]),
             "share_pct": round(v["hours"]/total*100)} for k,v in agg.items()]
    rows.sort(key=lambda r: r["hours"], reverse=True)
    return {"week_of": str(week_of), "rows": rows, "total_hours": round(total,1)}
```

### 3.5 API contract

All routes require an authenticated session except `/auth/*` and `/health`. Base path `/api`.

| **Method & path** | **Purpose** | **Body / query** | **Response** |
| --- | --- | --- | --- |
| GET /health | liveness | — | `{status:"ok"}` |
| GET /api/team-list | names to choose from at sign-in (public) | — | `{id,name,role}[]` |
| POST /auth/select | pick a user; sets signed session cookie | `{user_id}` | `{ok:true}` |
| POST /auth/logout | clear session | — | `{ok:true}` |
| GET /api/me | current user | — | `User` |
| GET /api/users | list active users | — | `User[]` |
| GET /api/projects | list projects | `?active=true` | `Project[]` |
| POST /api/projects | create project | `ProjectCreate` | `Project` |
| GET /api/entries | my entries for a week | `?week_of=YYYY-MM-DD` | `Entry[]` |
| POST /api/entries | create block | `EntryCreate` | `Entry` |
| PATCH /api/entries/{id} | edit block | `EntryUpdate` | `Entry` |
| DELETE /api/entries/{id} | delete block | — | `{ok:true}` |
| PUT /api/capacity | set my week capacity | `{week_of, capacity_hours}` | `{ok:true}` |
| GET /api/bandwidth/team | team utilization | `?week_of=` | `TeamRow[]` |
| GET /api/bandwidth/rollup | client roll-up | `?week_of=` | `Rollup` |
| GET /api/bandwidth/rollup.csv | CSV export | `?week_of=` | text/csv |

**Schemas (`app/schemas.py`):**

```python
from datetime import datetime, date
from pydantic import BaseModel

class EntryCreate(BaseModel):
    project_id: str
    type: str          # "meeting" | "task"
    title: str
    start: datetime    # ISO 8601 with tz offset
    end: datetime

class EntryUpdate(BaseModel):
    project_id: str | None = None
    type: str | None = None
    title: str | None = None
    start: datetime | None = None
    end: datetime | None = None

class ProjectCreate(BaseModel):
    name: str
    client: str = ""
    color: str = "#4f8cff"

class CapacityPut(BaseModel):
    week_of: date
    capacity_hours: float
```

**Write rule:** on entry create/update, the server computes `week_of = monday_of(start)` (never trust client). Validate `end > start`, `title` non-empty, `type in {meeting, task}`, project exists. `/api/entries` always scopes to the authenticated user; bandwidth/rollup read all users.

### 3.6 Auth & provisioning (`app/routers/auth.py`)

No external identity provider (no IT/admin dependency). Flow: the frontend gate calls `GET /api/team-list`, the user picks their name, and `POST /auth/select {user_id}` issues a signed HTTP-only session cookie (itsdangerous/python-jose, SameSite=Lax, 30-day) holding the user id. `deps.get_current_user` reads + verifies the cookie and 401s if missing/invalid (frontend then shows the name picker). CORS: allow `frontend_url` with credentials. The team list (name -> role) is owned by you via seed/admin; roles are display labels only. **Security note:** this is trust-based (anyone can pick any name) and fine for a small internal team. Upgrade path: magic-link email, or Microsoft Entra SSO once IT can provide an app registration.

### 3.7 Team list & seed (`app/seed.py`)

The team list **is** the source of truth for who can sign in. Seed the real team (6-10 rows: name + email + role), e.g. Kevin Lam SC2, Adrian Wong SC1, Crystal Hui SC2, Derrick Pang C, Caius Chun SC1, Phoebe Ng C, plus 5 projects (Swire PMP, Mitsubishi News, Generali ARO, CIC Feasibility, Internal) and a realistic current-week set of entries so all three screens render immediately. Idempotent (skip if users exist). To add/remove a teammate, edit this list and re-run (or add a tiny admin screen as a fast-follow).

## 4. Frontend

### 4.1 Setup & data layer

- `api/client.ts`: axios with `baseURL=VITE_API_URL`, `withCredentials: true`. 401 → show the name-picker gate (calls `GET /api/team-list`, then `POST /auth/select`).
- `api/hooks.ts` (TanStack Query): `useMe`, `useUsers`, `useProjects`, `useEntries(weekOf)`, `useTeamBandwidth(weekOf)`, `useRollup(weekOf)`; mutations `useCreateEntry / useUpdateEntry / useDeleteEntry / useSetCapacity`. On any entry mutation `onSuccess`, invalidate `entries`, `bandwidth/team`, `bandwidth/rollup` for that week → this is the “realtime” update. Set `refetchOnWindowFocus: true` globally.
- `context/WeekContext.tsx`: holds `weekOf` (Monday, HKT) + prev/next; shared by all pages and the header `WeekSwitcher`.
- `lib/utilization.ts`: `rag(pct)` → green `<80`, amber `80–100`, red `>100`; map to colors `#2ecc71/#f1c40f/#e74c3c`.
- `lib/week.ts`: mirror backend Monday/HKT math with date-fns-tz.

### 4.2 Screens (mirror the approved mockup)

1. **MyWeek.tsx** — `react-big-calendar` (Work Week view, Mon–Fri, 9:00–18:00). Events = my entries colored by project; meetings solid, tasks hatched (CSS). `onSelectSlot` → `AddBlockModal` (type, title, project, start/end prefilled from slot). `MeterBar` on top shows `committed / capacity (pct%)`, RAG colored, recomputed from the entries query. Inline capacity edit calls `useSetCapacity`.
2. **TeamBandwidth.tsx** — maps `useTeamBandwidth` rows to `UtilizationBar` (name, role, RAG bar, `Xh / Yh` + pct chip), sorted most-loaded first; expandable per-project breakdown.
3. **LeadershipRollup.tsx** — summary stat cards (committed, total capacity, overall utilization, # over capacity), a table grouped by client with share-of-time bars (Recharts or CSS), and an Export CSV button hitting `/api/bandwidth/rollup.csv?week_of=`.

Top nav: 3 tabs + `WeekSwitcher`. Use the mockup on the design page as the visual reference for layout, colors, and interactions.

## 5. Local dev (`docker-compose.yml`)

Services: `db` (postgres:16, volume, env app/app), `api` (build backend, runs `alembic upgrade head && python -m app.seed && uvicorn app.main:app --host 0.0.0.0 --port 8000`), `web` (build frontend, `npm run dev -- --host`). One command: `docker compose up`. Document `.env` setup (`SESSION_SECRET`, `DATABASE_URL`) in README. Provide `alembic` initial migration generated from models.

## 6. Deployment (Render)

- **Postgres**: Render managed instance → set `DATABASE_URL`.
- **API**: Render Web Service from `/backend` Dockerfile; start = `alembic upgrade head && uvicorn app.main:app --host 0.0.0.0 --port $PORT`; set all env vars; health check `/health`.
- **Frontend**: Render Static Site from `/frontend`, build `npm ci && npm run build`, publish `dist`, env `VITE_API_URL` = API URL.
- No identity-provider setup needed. Set `SESSION_SECRET`, `FRONTEND_URL`, and CORS. Ensure the session cookie is `Secure` + `SameSite=Lax` in production (HTTPS).

## 7. Build milestones (do in order; each ends green/tested)

| **#** | **Milestone** | **Acceptance criteria** |
| --- | --- | --- |
| M1 | Repo + Docker + DB + models + Alembic + seed | `docker compose up` boots; tables created; seed data present; `/health` returns ok |
| M2 | Entries CRUD API + week logic + tests | pytest green for time_utils + entries API; can create/list/edit/delete entries for current user scoped to a week |
| M3 | Bandwidth + rollup + CSV services + tests | `team` and `rollup` endpoints return correct numbers against golden fixture; CSV downloads |
| M4 | Name-select sign-in + remembered device session | pick name → signed cookie → `/api/me` works; revisits remembered on that device; unauth requests 401 and show the name picker |
| M5 | Frontend shell: nav, WeekContext, API client, auth redirect | app loads, switches weeks, redirects to login when unauthenticated |
| M6 | My Week (calendar + AddBlockModal + MeterBar) | adding a block persists and the meter updates without manual refresh |
| M7 | Team Bandwidth + Leadership Roll-up + CSV button | both screens reflect M6 data live; CSV export works; RAG colors correct |
| M8 | Deploy to Render + README | public URL works end-to-end; a teammate can pick their name and use all three screens |

## 8. Definition of done

- All 8 milestones green; backend tests (utilization math, week boundaries, zero-capacity guard, rollup aggregation) passing.
- A new user can log a full week in <3 minutes; over-allocation shows red; empty week shows 0% (not missing).
- Lint/format clean (ruff+black, eslint+prettier); README covers local + deploy.

## 9. Phase-2 hooks (build MVP so these are easy later)

- Keep `Entry.source` extensible (later `"outlook_calendar"` via Microsoft Graph) for calendar sync.
- Keep utilization/rollup as pure service functions so trend charts can reuse them across weeks.
- Isolate auth so a real provider (magic-link, or Microsoft Entra SSO once IT grants an app registration) can replace name-select without touching business logic.
# Team Bandwidth Portal

A resource planning dashboard for tracking team capacity and project allocations.

## Quick Start

```bash
docker compose up --build
```

- **Frontend**: http://localhost:5173
- **API**: http://localhost:8000
- **API Health**: http://localhost:8000/health

## Tech Stack

- **Backend**: FastAPI + SQLModel + PostgreSQL
- **Frontend**: React + TypeScript + Tailwind CSS + Vite
- **Infrastructure**: Docker Compose

## Development

### Backend

```bash
cd backend
pip install -e ".[dev]"
uvicorn app.main:app --reload
```

### Frontend

```bash
cd frontend
npm install
npm run dev
```

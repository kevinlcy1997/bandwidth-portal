from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.routers import auth, bandwidth, capacity, entries, projects, users


@asynccontextmanager
async def lifespan(application: FastAPI):
    # On startup: create tables (idempotent) and seed
    from app.db import init_db
    from app.seed import seed

    init_db()
    seed()
    yield


app = FastAPI(title="Bandwidth Portal API", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.frontend_url],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(entries.router)
app.include_router(users.router)
app.include_router(projects.router)
app.include_router(capacity.router)
app.include_router(bandwidth.router)


@app.get("/health")
def health():
    return {"status": "ok"}

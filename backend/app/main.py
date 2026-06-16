from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.routers import auth, bandwidth, capacity, entries, projects, users

app = FastAPI(title="Bandwidth Portal API")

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

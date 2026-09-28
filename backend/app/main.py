from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from . import models
from .database import engine
from .routers import analysis

# Create tables if they don't exist yet (fine for a demo app; use Alembic
# migrations instead in a real production system).
models.Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Wellness & Burnout Risk Analyzer API",
    description="Full pipeline: user input -> ML prediction -> Postgres storage -> visualization",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "https://fullstack-well.vercel.app",
        "http://localhost:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(analysis.router)


@app.get("/")
def root():
    return {"status": "ok", "service": "wellness-analyzer-api"}


@app.get("/health")
def health():
    return {"status": "healthy"}

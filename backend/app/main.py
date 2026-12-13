from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .database import storage_ready
from .routers import analysis

app = FastAPI(
    title="Wellness & Burnout Risk Analyzer API",
    description="Synthetic scenario comparison with optional private history",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "https://fullstack-well.vercel.app",
        "http://localhost:5173",
    ],
    allow_origin_regex=r"https://fullstack-well-[a-z0-9-]+-sattu-sai-krishnas-projects\.vercel\.app",
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(analysis.router)


@app.get("/")
def root():
    return {"status": "ok", "service": "wellness-analyzer-api"}


@app.get("/health")
def health():
    return {"status": "healthy", "prediction": "ready", "history": "available" if storage_ready() else "unavailable"}

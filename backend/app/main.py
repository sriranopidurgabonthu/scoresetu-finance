import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import MODEL_VERSION
from app.routers import governance, personas, scoring

app = FastAPI(
    title="ScoreSetu API",
    description="Explainable alternative credit scoring for thin-file users (synthetic prototype).",
    version=MODEL_VERSION,
)

raw_origins = os.getenv("CORS_ORIGINS", "http://localhost:3000,http://127.0.0.1:3000")
allowed_origins = [o.strip() for o in raw_origins.split(",") if o.strip()]

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_origin_regex=r"https://.*\.vercel\.app",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(personas.router)
app.include_router(scoring.router)
app.include_router(governance.router)


@app.get("/api/health")
def health_check() -> dict[str, str]:
    """Return service health and active model version."""
    return {"status": "ok", "model_version": MODEL_VERSION}

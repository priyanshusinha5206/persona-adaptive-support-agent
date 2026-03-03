"""
Persona-Adaptive Customer Support Agent — FastAPI entry point.
"""
import logging
from typing import Union
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

from app.config import OPENAI_MODEL, USE_MOCK
from app.models import QueryIn, SupportResponse, EscalatedResponse, HealthResponse
from app.orchestrator import run_pipeline

# ─── Logging ─────────────────────────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s — %(message)s",
)

# ─── App ─────────────────────────────────────────────────────────────────────
app = FastAPI(
    title="Persona-Adaptive Customer Support Agent",
    description=(
        "Multi-agent AI support system that classifies customer personas, "
        "retrieves relevant KB articles, generates tone-adaptive responses, "
        "evaluates quality via a critic agent, and handles escalation."
    ),
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


# ─── Routes ──────────────────────────────────────────────────────────────────

@app.get("/health", response_model=HealthResponse, tags=["System"])
def health_check() -> HealthResponse:
    """Check API health and current configuration."""
    return HealthResponse(
        status="ok",
        mock_mode=USE_MOCK,
        model=OPENAI_MODEL if not USE_MOCK else "mock",
    )


@app.post(
    "/support",
    response_model=Union[SupportResponse, EscalatedResponse],
    tags=["Support"],
    summary="Submit a customer support query",
    description=(
        "Runs the full multi-agent pipeline: persona detection → KB retrieval → "
        "tone-adaptive response generation → quality critique → escalation check. "
        "Returns either a resolved response with critique scores, or an escalated handoff."
    ),
)
def support(query: QueryIn) -> Union[SupportResponse, EscalatedResponse]:
    return run_pipeline(query.message)


# ─── Static UI ───────────────────────────────────────────────────────────────

import os

_STATIC_DIR = os.path.join(os.path.dirname(__file__), "static")

if os.path.isdir(_STATIC_DIR):
    app.mount("/static", StaticFiles(directory=_STATIC_DIR), name="static")

    @app.get("/", include_in_schema=False)
    def serve_ui() -> FileResponse:
        return FileResponse(os.path.join(_STATIC_DIR, "index.html"))

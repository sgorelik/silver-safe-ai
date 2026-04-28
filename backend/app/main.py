"""FastAPI application entry point for Silver Safe AI core workflow API."""

from __future__ import annotations

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routes.workflows import execution_router
from app.routes.workflows import router as workflow_router

app = FastAPI(
    title="Silver Safe AI - Core Workflow API",
    description="Backend API powering the core workflow system (DRAFT-011 contract).",
    version="0.1.0",
)

# CORS – allow the frontend dev server during local development.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(workflow_router)
app.include_router(execution_router)


@app.get("/api/health")
def health_check() -> dict[str, str]:
    """Simple health-check endpoint used by deployment probes."""
    return {"status": "ok"}

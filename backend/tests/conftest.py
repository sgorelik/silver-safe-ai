"""Shared fixtures for backend tests."""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from app.database import store
from app.main import app


@pytest.fixture(autouse=True)
def _clean_store():
    """Reset the in-memory store before every test."""
    store.clear()
    yield
    store.clear()


@pytest.fixture()
def client() -> TestClient:
    """Return a test client for the FastAPI app."""
    return TestClient(app)

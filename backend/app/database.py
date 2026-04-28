"""In-memory data store for the core workflow system.

This module provides a simple in-memory store that can later be swapped for a
real database.  It is intentionally kept minimal so the service layer owns all
business logic.
"""

from __future__ import annotations

from app.models import Execution, Workflow


class InMemoryStore:
    """Thread-safe (single-process) in-memory store."""

    def __init__(self) -> None:
        self.workflows: dict[str, Workflow] = {}
        self.executions: dict[str, Execution] = {}

    def clear(self) -> None:
        """Reset all data - useful for testing."""
        self.workflows.clear()
        self.executions.clear()


# Singleton used by the application; tests may replace it.
store = InMemoryStore()

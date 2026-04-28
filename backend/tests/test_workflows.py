"""Tests for workflow API endpoints and business logic.

Covers happy paths, edge cases, input validation, and error responses as
required by the acceptance criteria.
"""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

# ── Helpers ───────────────────────────────────────────────────────────────────


def _create_workflow(client: TestClient, **overrides) -> dict:
    payload = {
        "name": "Test Workflow",
        "description": "A test workflow",
        "steps": [
            {"name": "Step 1", "step_type": "action", "config": {}, "order": 0},
        ],
    }
    payload.update(overrides)
    resp = client.post("/api/workflows", json=payload)
    assert resp.status_code == 201
    return resp.json()


def _activate_workflow(client: TestClient, workflow_id: str) -> dict:
    resp = client.put(f"/api/workflows/{workflow_id}", json={"status": "active"})
    assert resp.status_code == 200
    return resp.json()


# ── Health check ──────────────────────────────────────────────────────────────


def test_health_check(client: TestClient):
    resp = client.get("/api/health")
    assert resp.status_code == 200
    assert resp.json() == {"status": "ok"}


# ── Workflow CRUD ─────────────────────────────────────────────────────────────


class TestCreateWorkflow:
    def test_create_workflow_success(self, client: TestClient):
        data = _create_workflow(client)
        assert data["name"] == "Test Workflow"
        assert data["status"] == "draft"
        assert len(data["steps"]) == 1

    def test_create_workflow_without_steps(self, client: TestClient):
        data = _create_workflow(client, steps=[])
        assert data["steps"] == []

    def test_create_workflow_name_required(self, client: TestClient):
        resp = client.post("/api/workflows", json={"description": "no name"})
        assert resp.status_code == 422

    def test_create_workflow_blank_name_rejected(self, client: TestClient):
        resp = client.post("/api/workflows", json={"name": "   "})
        assert resp.status_code == 422

    def test_create_workflow_name_trimmed(self, client: TestClient):
        data = _create_workflow(client, name="  Hello  ")
        assert data["name"] == "Hello"


class TestGetWorkflow:
    def test_get_existing_workflow(self, client: TestClient):
        created = _create_workflow(client)
        resp = client.get(f"/api/workflows/{created['id']}")
        assert resp.status_code == 200
        assert resp.json()["id"] == created["id"]

    def test_get_nonexistent_workflow(self, client: TestClient):
        resp = client.get("/api/workflows/nonexistent-id")
        assert resp.status_code == 404


class TestListWorkflows:
    def test_list_empty(self, client: TestClient):
        resp = client.get("/api/workflows")
        assert resp.status_code == 200
        body = resp.json()
        assert body["items"] == []
        assert body["total"] == 0

    def test_list_multiple(self, client: TestClient):
        _create_workflow(client, name="WF1")
        _create_workflow(client, name="WF2")
        resp = client.get("/api/workflows")
        assert resp.json()["total"] == 2

    def test_list_filter_by_status(self, client: TestClient):
        wf = _create_workflow(client)
        _activate_workflow(client, wf["id"])
        _create_workflow(client, name="Draft WF")

        resp = client.get("/api/workflows", params={"status": "active"})
        assert resp.json()["total"] == 1
        assert resp.json()["items"][0]["status"] == "active"

    def test_list_pagination(self, client: TestClient):
        for i in range(5):
            _create_workflow(client, name=f"WF{i}")
        resp = client.get("/api/workflows", params={"offset": 2, "limit": 2})
        assert len(resp.json()["items"]) == 2
        assert resp.json()["total"] == 5


class TestUpdateWorkflow:
    def test_update_name(self, client: TestClient):
        wf = _create_workflow(client)
        resp = client.put(f"/api/workflows/{wf['id']}", json={"name": "Updated"})
        assert resp.status_code == 200
        assert resp.json()["name"] == "Updated"

    def test_update_status_draft_to_active(self, client: TestClient):
        wf = _create_workflow(client)
        resp = client.put(f"/api/workflows/{wf['id']}", json={"status": "active"})
        assert resp.status_code == 200
        assert resp.json()["status"] == "active"

    def test_update_archived_workflow_rejected(self, client: TestClient):
        wf = _create_workflow(client)
        client.put(f"/api/workflows/{wf['id']}", json={"status": "archived"})
        resp = client.put(f"/api/workflows/{wf['id']}", json={"name": "Nope"})
        assert resp.status_code == 422

    def test_invalid_status_transition(self, client: TestClient):
        wf = _create_workflow(client)
        _activate_workflow(client, wf["id"])
        resp = client.put(f"/api/workflows/{wf['id']}", json={"status": "draft"})
        assert resp.status_code == 422

    def test_update_nonexistent(self, client: TestClient):
        resp = client.put("/api/workflows/fake-id", json={"name": "X"})
        assert resp.status_code == 404


class TestDeleteWorkflow:
    def test_delete_draft(self, client: TestClient):
        wf = _create_workflow(client)
        resp = client.delete(f"/api/workflows/{wf['id']}")
        assert resp.status_code == 204

        resp = client.get(f"/api/workflows/{wf['id']}")
        assert resp.status_code == 404

    def test_delete_active_rejected(self, client: TestClient):
        wf = _create_workflow(client)
        _activate_workflow(client, wf["id"])
        resp = client.delete(f"/api/workflows/{wf['id']}")
        assert resp.status_code == 422

    def test_delete_nonexistent(self, client: TestClient):
        resp = client.delete("/api/workflows/fake-id")
        assert resp.status_code == 404


# ── Executions ────────────────────────────────────────────────────────────────


class TestExecuteWorkflow:
    def test_execute_active_workflow(self, client: TestClient):
        wf = _create_workflow(client)
        _activate_workflow(client, wf["id"])
        resp = client.post(f"/api/workflows/{wf['id']}/execute", json={})
        assert resp.status_code == 201
        body = resp.json()
        assert body["status"] == "completed"
        assert body["workflow_id"] == wf["id"]

    def test_execute_draft_rejected(self, client: TestClient):
        wf = _create_workflow(client)
        resp = client.post(f"/api/workflows/{wf['id']}/execute", json={})
        assert resp.status_code == 422

    def test_execute_with_no_steps_rejected(self, client: TestClient):
        wf = _create_workflow(client, steps=[])
        _activate_workflow(client, wf["id"])
        resp = client.post(f"/api/workflows/{wf['id']}/execute", json={})
        assert resp.status_code == 422

    def test_execute_nonexistent_workflow(self, client: TestClient):
        resp = client.post("/api/workflows/fake-id/execute", json={})
        assert resp.status_code == 404

    def test_execute_with_parameters(self, client: TestClient):
        wf = _create_workflow(client)
        _activate_workflow(client, wf["id"])
        resp = client.post(
            f"/api/workflows/{wf['id']}/execute",
            json={"parameters": {"key": "value"}},
        )
        assert resp.status_code == 201
        assert resp.json()["result"]["parameters"] == {"key": "value"}


class TestListExecutions:
    def test_list_executions_empty(self, client: TestClient):
        wf = _create_workflow(client)
        resp = client.get(f"/api/workflows/{wf['id']}/executions")
        assert resp.status_code == 200
        assert resp.json()["total"] == 0

    def test_list_executions_after_run(self, client: TestClient):
        wf = _create_workflow(client)
        _activate_workflow(client, wf["id"])
        client.post(f"/api/workflows/{wf['id']}/execute", json={})
        client.post(f"/api/workflows/{wf['id']}/execute", json={})

        resp = client.get(f"/api/workflows/{wf['id']}/executions")
        assert resp.json()["total"] == 2

    def test_list_executions_nonexistent_workflow(self, client: TestClient):
        resp = client.get("/api/workflows/fake-id/executions")
        assert resp.status_code == 404


class TestGetExecution:
    def test_get_execution(self, client: TestClient):
        wf = _create_workflow(client)
        _activate_workflow(client, wf["id"])
        ex = client.post(f"/api/workflows/{wf['id']}/execute", json={}).json()

        resp = client.get(f"/api/executions/{ex['id']}")
        assert resp.status_code == 200
        assert resp.json()["id"] == ex["id"]

    def test_get_nonexistent_execution(self, client: TestClient):
        resp = client.get("/api/executions/fake-id")
        assert resp.status_code == 404


# ── Service-level edge cases ─────────────────────────────────────────────────


class TestWorkflowService:
    """Tests that exercise service logic through the API."""

    def test_status_transitions_complete_lifecycle(self, client: TestClient):
        """draft -> active -> archived is the expected lifecycle."""
        wf = _create_workflow(client)
        assert wf["status"] == "draft"

        wf = _activate_workflow(client, wf["id"])
        assert wf["status"] == "active"

        resp = client.put(f"/api/workflows/{wf['id']}", json={"status": "archived"})
        assert resp.status_code == 200
        assert resp.json()["status"] == "archived"

    def test_archived_cannot_transition(self, client: TestClient):
        wf = _create_workflow(client)
        client.put(f"/api/workflows/{wf['id']}", json={"status": "archived"})

        for target in ["draft", "active"]:
            resp = client.put(f"/api/workflows/{wf['id']}", json={"status": target})
            assert resp.status_code == 422


@pytest.mark.parametrize(
    "payload",
    [
        {"name": ""},
        {"name": None},
        {},
    ],
)
def test_create_workflow_invalid_payloads(client: TestClient, payload):
    resp = client.post("/api/workflows", json=payload)
    assert resp.status_code == 422

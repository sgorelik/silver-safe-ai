/**
 * API client for the core workflow endpoints (DRAFT-011 contract).
 *
 * Every function returns a typed result and throws an `ApiError`-shaped
 * object on failure so the UI can display consistent error states.
 */

import type {
  Execution,
  ExecutionListResponse,
  Workflow,
  WorkflowCreatePayload,
  WorkflowListResponse,
  WorkflowStatus,
  WorkflowUpdatePayload,
} from "../types/workflow";

const BASE = "/api";

async function request<T>(url: string, init?: RequestInit): Promise<T> {
  const res = await fetch(url, {
    ...init,
    headers: {
      "Content-Type": "application/json",
      ...init?.headers,
    },
  });

  if (!res.ok) {
    const body = await res.json().catch(() => ({ detail: res.statusText }));
    throw { detail: body.detail ?? res.statusText, code: String(res.status) };
  }

  // 204 No Content
  if (res.status === 204) return undefined as unknown as T;
  return res.json();
}

// ── Workflows ────────────────────────────────────────────────────────────────

export async function listWorkflows(params?: {
  status?: WorkflowStatus;
  offset?: number;
  limit?: number;
}): Promise<WorkflowListResponse> {
  const query = new URLSearchParams();
  if (params?.status) query.set("status", params.status);
  if (params?.offset !== undefined) query.set("offset", String(params.offset));
  if (params?.limit !== undefined) query.set("limit", String(params.limit));
  const qs = query.toString();
  return request<WorkflowListResponse>(`${BASE}/workflows${qs ? `?${qs}` : ""}`);
}

export async function getWorkflow(id: string): Promise<Workflow> {
  return request<Workflow>(`${BASE}/workflows/${id}`);
}

export async function createWorkflow(payload: WorkflowCreatePayload): Promise<Workflow> {
  return request<Workflow>(`${BASE}/workflows`, {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export async function updateWorkflow(
  id: string,
  payload: WorkflowUpdatePayload,
): Promise<Workflow> {
  return request<Workflow>(`${BASE}/workflows/${id}`, {
    method: "PUT",
    body: JSON.stringify(payload),
  });
}

export async function deleteWorkflow(id: string): Promise<void> {
  return request<void>(`${BASE}/workflows/${id}`, { method: "DELETE" });
}

// ── Executions ───────────────────────────────────────────────────────────────

export async function executeWorkflow(
  workflowId: string,
  parameters?: Record<string, unknown>,
): Promise<Execution> {
  return request<Execution>(`${BASE}/workflows/${workflowId}/execute`, {
    method: "POST",
    body: JSON.stringify({ parameters: parameters ?? {} }),
  });
}

export async function listExecutions(
  workflowId: string,
  params?: { offset?: number; limit?: number },
): Promise<ExecutionListResponse> {
  const query = new URLSearchParams();
  if (params?.offset !== undefined) query.set("offset", String(params.offset));
  if (params?.limit !== undefined) query.set("limit", String(params.limit));
  const qs = query.toString();
  return request<ExecutionListResponse>(
    `${BASE}/workflows/${workflowId}/executions${qs ? `?${qs}` : ""}`,
  );
}

export async function getExecution(id: string): Promise<Execution> {
  return request<Execution>(`${BASE}/executions/${id}`);
}

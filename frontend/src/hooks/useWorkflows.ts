/**
 * React hooks for workflow data fetching.
 *
 * These hooks manage loading, error, and empty states so that every
 * component tree has uniform state handling (per DRAFT-014 spec).
 */

import { useCallback, useEffect, useState } from "react";
import * as api from "../api/workflows";
import type {
  ApiError,
  Execution,
  Workflow,
  WorkflowCreatePayload,
  WorkflowUpdatePayload,
} from "../types/workflow";

interface UseListResult<T> {
  items: T[];
  total: number;
  loading: boolean;
  error: ApiError | null;
  refresh: () => void;
}

// ── Workflow list ────────────────────────────────────────────────────────────

export function useWorkflowList(): UseListResult<Workflow> {
  const [items, setItems] = useState<Workflow[]>([]);
  const [total, setTotal] = useState(0);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<ApiError | null>(null);

  const load = useCallback(() => {
    setLoading(true);
    setError(null);
    api
      .listWorkflows()
      .then((res) => {
        setItems(res.items);
        setTotal(res.total);
      })
      .catch((err: ApiError) => setError(err))
      .finally(() => setLoading(false));
  }, []);

  useEffect(() => {
    load();
  }, [load]);

  return { items, total, loading, error, refresh: load };
}

// ── Single workflow ──────────────────────────────────────────────────────────

interface UseWorkflowResult {
  workflow: Workflow | null;
  loading: boolean;
  error: ApiError | null;
  refresh: () => void;
  update: (payload: WorkflowUpdatePayload) => Promise<Workflow>;
  remove: () => Promise<void>;
  execute: (params?: Record<string, unknown>) => Promise<Execution>;
}

export function useWorkflow(id: string | null): UseWorkflowResult {
  const [workflow, setWorkflow] = useState<Workflow | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<ApiError | null>(null);

  const load = useCallback(() => {
    if (!id) return;
    setLoading(true);
    setError(null);
    api
      .getWorkflow(id)
      .then(setWorkflow)
      .catch((err: ApiError) => setError(err))
      .finally(() => setLoading(false));
  }, [id]);

  useEffect(() => {
    load();
  }, [load]);

  const update = useCallback(
    async (payload: WorkflowUpdatePayload) => {
      if (!id) throw new Error("No workflow selected");
      const updated = await api.updateWorkflow(id, payload);
      setWorkflow(updated);
      return updated;
    },
    [id],
  );

  const remove = useCallback(async () => {
    if (!id) throw new Error("No workflow selected");
    await api.deleteWorkflow(id);
    setWorkflow(null);
  }, [id]);

  const execute = useCallback(
    async (params?: Record<string, unknown>) => {
      if (!id) throw new Error("No workflow selected");
      return api.executeWorkflow(id, params);
    },
    [id],
  );

  return { workflow, loading, error, refresh: load, update, remove, execute };
}

// ── Create workflow ──────────────────────────────────────────────────────────

interface UseCreateWorkflowResult {
  create: (payload: WorkflowCreatePayload) => Promise<Workflow>;
  loading: boolean;
  error: ApiError | null;
}

export function useCreateWorkflow(): UseCreateWorkflowResult {
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<ApiError | null>(null);

  const create = useCallback(async (payload: WorkflowCreatePayload) => {
    setLoading(true);
    setError(null);
    try {
      return await api.createWorkflow(payload);
    } catch (err) {
      setError(err as ApiError);
      throw err;
    } finally {
      setLoading(false);
    }
  }, []);

  return { create, loading, error };
}

// ── Executions ───────────────────────────────────────────────────────────────

export function useExecutionList(workflowId: string | null): UseListResult<Execution> {
  const [items, setItems] = useState<Execution[]>([]);
  const [total, setTotal] = useState(0);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<ApiError | null>(null);

  const load = useCallback(() => {
    if (!workflowId) return;
    setLoading(true);
    setError(null);
    api
      .listExecutions(workflowId)
      .then((res) => {
        setItems(res.items);
        setTotal(res.total);
      })
      .catch((err: ApiError) => setError(err))
      .finally(() => setLoading(false));
  }, [workflowId]);

  useEffect(() => {
    load();
  }, [load]);

  return { items, total, loading, error, refresh: load };
}

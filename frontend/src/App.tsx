/**
 * Root application component for the Silver Safe AI workflow manager.
 *
 * Manages top-level view state (list / detail / create) and wires up
 * hooks to the child components.
 */

import { useCallback, useState } from "react";
import WorkflowDetail from "./components/WorkflowDetail";
import WorkflowForm from "./components/WorkflowForm";
import WorkflowList from "./components/WorkflowList";
import { useCreateWorkflow, useWorkflow, useWorkflowList } from "./hooks/useWorkflows";
import type { ApiError, Workflow } from "./types/workflow";

type View = "list" | "detail" | "create";

export default function App() {
  const [view, setView] = useState<View>("list");
  const [selectedId, setSelectedId] = useState<string | null>(null);
  const [actionError, setActionError] = useState<string | null>(null);

  const list = useWorkflowList();
  const detail = useWorkflow(view === "detail" ? selectedId : null);
  const creator = useCreateWorkflow();

  const handleSelect = useCallback((wf: Workflow) => {
    setSelectedId(wf.id);
    setView("detail");
    setActionError(null);
  }, []);

  const handleBack = useCallback(() => {
    setView("list");
    setSelectedId(null);
    setActionError(null);
    list.refresh();
  }, [list]);

  const handleCreateNew = useCallback(() => {
    setView("create");
    setActionError(null);
  }, []);

  const handleCreate = useCallback(
    async (payload: Parameters<typeof creator.create>[0]) => {
      try {
        const wf = await creator.create(payload);
        setSelectedId(wf.id);
        setView("detail");
        list.refresh();
      } catch (err) {
        setActionError((err as ApiError).detail ?? "Failed to create workflow");
      }
    },
    [creator, list],
  );

  const handleUpdate = useCallback(
    async (payload: Parameters<typeof detail.update>[0]) => {
      try {
        await detail.update(payload);
        setActionError(null);
      } catch (err) {
        setActionError((err as ApiError).detail ?? "Failed to update workflow");
      }
    },
    [detail],
  );

  const handleDelete = useCallback(async () => {
    try {
      await detail.remove();
      handleBack();
    } catch (err) {
      setActionError((err as ApiError).detail ?? "Failed to delete workflow");
    }
  }, [detail, handleBack]);

  const handleExecute = useCallback(async () => {
    try {
      await detail.execute();
      detail.refresh();
      setActionError(null);
    } catch (err) {
      setActionError((err as ApiError).detail ?? "Failed to execute workflow");
    }
  }, [detail]);

  return (
    <main className="app-container">
      <h1>Silver Safe AI - Workflow Manager</h1>

      {actionError && (
        <div role="alert" className="action-error" data-testid="action-error">
          {actionError}
        </div>
      )}

      {view === "list" && (
        <WorkflowList
          items={list.items}
          loading={list.loading}
          error={list.error}
          onSelect={handleSelect}
          onCreateNew={handleCreateNew}
          onRefresh={list.refresh}
        />
      )}

      {view === "create" && (
        <WorkflowForm
          onSubmit={handleCreate}
          onCancel={handleBack}
          loading={creator.loading}
          error={creator.error?.detail ?? null}
        />
      )}

      {view === "detail" && (
        <WorkflowDetail
          workflow={detail.workflow}
          loading={detail.loading}
          error={detail.error}
          onBack={handleBack}
          onUpdate={handleUpdate}
          onDelete={handleDelete}
          onExecute={handleExecute}
          onRefresh={detail.refresh}
        />
      )}
    </main>
  );
}

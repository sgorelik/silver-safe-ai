/**
 * Detail view for a single workflow, with actions to activate, archive,
 * execute, and delete.
 *
 * Includes the execution history sub-section so the user has a single
 * screen for the full workflow lifecycle.
 */

import type { ApiError, Workflow, WorkflowStatus } from "../types/workflow";
import ErrorState from "./ErrorState";
import ExecutionHistory from "./ExecutionHistory";
import LoadingState from "./LoadingState";

interface WorkflowDetailProps {
  workflow: Workflow | null;
  loading: boolean;
  error: ApiError | null;
  onBack: () => void;
  onUpdate: (payload: { status?: WorkflowStatus; name?: string }) => Promise<void>;
  onDelete: () => Promise<void>;
  onExecute: () => Promise<void>;
  onRefresh: () => void;
}

const STATUS_ACTIONS: Record<string, { label: string; target: WorkflowStatus }[]> = {
  draft: [
    { label: "Activate", target: "active" },
    { label: "Archive", target: "archived" },
  ],
  active: [{ label: "Archive", target: "archived" }],
  archived: [],
};

export default function WorkflowDetail({
  workflow,
  loading,
  error,
  onBack,
  onUpdate,
  onDelete,
  onExecute,
  onRefresh,
}: WorkflowDetailProps) {
  if (loading) return <LoadingState message="Loading workflow..." />;
  if (error) return <ErrorState message={error.detail} onRetry={onRefresh} />;
  if (!workflow) return null;

  const actions = STATUS_ACTIONS[workflow.status] ?? [];

  return (
    <article data-testid="workflow-detail" aria-label={`Workflow: ${workflow.name}`}>
      <header>
        <button type="button" onClick={onBack} aria-label="Back to list">
          Back
        </button>
        <h2>{workflow.name}</h2>
        <span className={`status-badge status-${workflow.status}`}>{workflow.status}</span>
      </header>

      {workflow.description && <p>{workflow.description}</p>}

      <section aria-label="Workflow steps">
        <h3>Steps ({workflow.steps.length})</h3>
        {workflow.steps.length === 0 ? (
          <p>No steps defined.</p>
        ) : (
          <ol>
            {workflow.steps
              .slice()
              .sort((a, b) => a.order - b.order)
              .map((step) => (
                <li key={step.id}>
                  <strong>{step.name}</strong>{" "}
                  <span className="step-type">({step.step_type})</span>
                </li>
              ))}
          </ol>
        )}
      </section>

      <nav aria-label="Workflow actions" className="workflow-actions">
        {actions.map(({ label, target }) => (
          <button key={target} type="button" onClick={() => onUpdate({ status: target })}>
            {label}
          </button>
        ))}
        {workflow.status === "active" && (
          <button type="button" onClick={onExecute} className="primary">
            Execute
          </button>
        )}
        {workflow.status !== "active" && (
          <button type="button" onClick={onDelete} className="danger">
            Delete
          </button>
        )}
      </nav>

      <ExecutionHistory workflowId={workflow.id} />
    </article>
  );
}

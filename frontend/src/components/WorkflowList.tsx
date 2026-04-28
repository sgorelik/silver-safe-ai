/**
 * Displays a list of workflows with loading, empty, and error states.
 *
 * Accessibility: the list uses semantic HTML (<table>) with proper headers
 * so screen readers can navigate the data.
 */

import type { Workflow } from "../types/workflow";
import EmptyState from "./EmptyState";
import ErrorState from "./ErrorState";
import LoadingState from "./LoadingState";

interface WorkflowListProps {
  items: Workflow[];
  loading: boolean;
  error: { detail: string } | null;
  onSelect: (workflow: Workflow) => void;
  onCreateNew: () => void;
  onRefresh: () => void;
}

const STATUS_LABELS: Record<string, string> = {
  draft: "Draft",
  active: "Active",
  archived: "Archived",
};

export default function WorkflowList({
  items,
  loading,
  error,
  onSelect,
  onCreateNew,
  onRefresh,
}: WorkflowListProps) {
  if (loading) return <LoadingState message="Loading workflows..." />;
  if (error) return <ErrorState message={error.detail} onRetry={onRefresh} />;
  if (items.length === 0) {
    return (
      <EmptyState
        title="No workflows yet"
        description="Create your first workflow to get started."
        actionLabel="Create Workflow"
        onAction={onCreateNew}
      />
    );
  }

  return (
    <div data-testid="workflow-list">
      <table aria-label="Workflows">
        <thead>
          <tr>
            <th scope="col">Name</th>
            <th scope="col">Status</th>
            <th scope="col">Steps</th>
            <th scope="col">Created</th>
          </tr>
        </thead>
        <tbody>
          {items.map((wf) => (
            <tr
              key={wf.id}
              onClick={() => onSelect(wf)}
              role="button"
              tabIndex={0}
              onKeyDown={(e) => {
                if (e.key === "Enter" || e.key === " ") {
                  e.preventDefault();
                  onSelect(wf);
                }
              }}
              aria-label={`Workflow: ${wf.name}`}
              data-testid={`workflow-row-${wf.id}`}
            >
              <td>{wf.name}</td>
              <td>
                <span className={`status-badge status-${wf.status}`}>
                  {STATUS_LABELS[wf.status] ?? wf.status}
                </span>
              </td>
              <td>{wf.steps.length}</td>
              <td>{new Date(wf.created_at).toLocaleDateString()}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

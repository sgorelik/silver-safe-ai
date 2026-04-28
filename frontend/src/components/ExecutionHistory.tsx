/**
 * Displays the execution history for a given workflow.
 * Handles loading, empty, and error states.
 */

import { useExecutionList } from "../hooks/useWorkflows";
import EmptyState from "./EmptyState";
import ErrorState from "./ErrorState";
import LoadingState from "./LoadingState";

interface ExecutionHistoryProps {
  workflowId: string;
}

const STATUS_STYLES: Record<string, string> = {
  completed: "status-active",
  failed: "status-archived",
  running: "status-draft",
  pending: "status-draft",
  cancelled: "status-archived",
};

export default function ExecutionHistory({ workflowId }: ExecutionHistoryProps) {
  const { items, loading, error, refresh } = useExecutionList(workflowId);

  return (
    <section aria-label="Execution history" data-testid="execution-history">
      <h3>Execution History</h3>

      {loading && <LoadingState message="Loading executions..." />}
      {error && <ErrorState message={error.detail} onRetry={refresh} />}
      {!loading && !error && items.length === 0 && (
        <EmptyState title="No executions yet" description="Execute the workflow to see results here." />
      )}
      {!loading && !error && items.length > 0 && (
        <table aria-label="Executions">
          <thead>
            <tr>
              <th scope="col">ID</th>
              <th scope="col">Status</th>
              <th scope="col">Steps Completed</th>
              <th scope="col">Started</th>
              <th scope="col">Completed</th>
            </tr>
          </thead>
          <tbody>
            {items.map((ex) => (
              <tr key={ex.id}>
                <td>{ex.id.slice(0, 8)}</td>
                <td>
                  <span className={`status-badge ${STATUS_STYLES[ex.status] ?? ""}`}>
                    {ex.status}
                  </span>
                </td>
                <td>{ex.current_step}</td>
                <td>{new Date(ex.started_at).toLocaleString()}</td>
                <td>{ex.completed_at ? new Date(ex.completed_at).toLocaleString() : "-"}</td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </section>
  );
}

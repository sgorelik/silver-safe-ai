/**
 * Error state displayed when an API call fails.
 * Accessible: uses role="alert" so screen readers announce errors immediately.
 */
interface ErrorStateProps {
  message: string;
  onRetry?: () => void;
}

export default function ErrorState({ message, onRetry }: ErrorStateProps) {
  return (
    <div role="alert" className="error-state" data-testid="error-state">
      <p>{message}</p>
      {onRetry && (
        <button type="button" onClick={onRetry}>
          Retry
        </button>
      )}
    </div>
  );
}

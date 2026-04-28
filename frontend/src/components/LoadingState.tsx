/**
 * Loading indicator shown while data is being fetched.
 * Accessible: uses role="status" and aria-live so screen readers announce it.
 */
export default function LoadingState({ message = "Loading..." }: { message?: string }) {
  return (
    <div role="status" aria-live="polite" className="loading-state" data-testid="loading-state">
      <div className="spinner" aria-hidden="true" />
      <p>{message}</p>
    </div>
  );
}

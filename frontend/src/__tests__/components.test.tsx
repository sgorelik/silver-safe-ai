/**
 * Component-level tests for the core workflow UI.
 *
 * These verify that loading, empty, and error states render correctly
 * and that user interactions trigger the expected callbacks.
 */

import { render, screen, fireEvent } from "@testing-library/react";
import { describe, it, expect, vi } from "vitest";

import LoadingState from "../components/LoadingState";
import ErrorState from "../components/ErrorState";
import EmptyState from "../components/EmptyState";
import WorkflowList from "../components/WorkflowList";
import WorkflowForm from "../components/WorkflowForm";
import type { Workflow } from "../types/workflow";

// ── Loading state ────────────────────────────────────────────────────────────

describe("LoadingState", () => {
  it("renders default message", () => {
    render(<LoadingState />);
    expect(screen.getByText("Loading...")).toBeInTheDocument();
  });

  it("renders custom message", () => {
    render(<LoadingState message="Fetching data..." />);
    expect(screen.getByText("Fetching data...")).toBeInTheDocument();
  });

  it("has accessible status role", () => {
    render(<LoadingState />);
    expect(screen.getByRole("status")).toBeInTheDocument();
  });
});

// ── Error state ──────────────────────────────────────────────────────────────

describe("ErrorState", () => {
  it("renders error message", () => {
    render(<ErrorState message="Something went wrong" />);
    expect(screen.getByText("Something went wrong")).toBeInTheDocument();
  });

  it("has alert role for accessibility", () => {
    render(<ErrorState message="Oops" />);
    expect(screen.getByRole("alert")).toBeInTheDocument();
  });

  it("shows retry button when onRetry provided", () => {
    const onRetry = vi.fn();
    render(<ErrorState message="Error" onRetry={onRetry} />);
    const btn = screen.getByText("Retry");
    fireEvent.click(btn);
    expect(onRetry).toHaveBeenCalledOnce();
  });

  it("hides retry button when no onRetry", () => {
    render(<ErrorState message="Error" />);
    expect(screen.queryByText("Retry")).not.toBeInTheDocument();
  });
});

// ── Empty state ──────────────────────────────────────────────────────────────

describe("EmptyState", () => {
  it("renders title and description", () => {
    render(<EmptyState title="Nothing here" description="Start by creating one." />);
    expect(screen.getByText("Nothing here")).toBeInTheDocument();
    expect(screen.getByText("Start by creating one.")).toBeInTheDocument();
  });

  it("renders action button when provided", () => {
    const onAction = vi.fn();
    render(<EmptyState title="Empty" actionLabel="Create" onAction={onAction} />);
    const btn = screen.getByText("Create");
    fireEvent.click(btn);
    expect(onAction).toHaveBeenCalledOnce();
  });
});

// ── Workflow list ────────────────────────────────────────────────────────────

const MOCK_WORKFLOW: Workflow = {
  id: "wf-1",
  name: "Test Workflow",
  description: "A test",
  status: "draft",
  steps: [{ id: "s1", name: "Step 1", step_type: "action", config: {}, order: 0 }],
  created_at: "2026-01-01T00:00:00Z",
  updated_at: "2026-01-01T00:00:00Z",
};

describe("WorkflowList", () => {
  const defaults = {
    items: [] as Workflow[],
    loading: false,
    error: null,
    onSelect: vi.fn(),
    onCreateNew: vi.fn(),
    onRefresh: vi.fn(),
  };

  it("shows loading state", () => {
    render(<WorkflowList {...defaults} loading={true} />);
    expect(screen.getByTestId("loading-state")).toBeInTheDocument();
  });

  it("shows error state", () => {
    render(<WorkflowList {...defaults} error={{ detail: "Server error" }} />);
    expect(screen.getByTestId("error-state")).toBeInTheDocument();
    expect(screen.getByText("Server error")).toBeInTheDocument();
  });

  it("shows empty state when no items", () => {
    render(<WorkflowList {...defaults} />);
    expect(screen.getByTestId("empty-state")).toBeInTheDocument();
  });

  it("renders workflow rows", () => {
    render(<WorkflowList {...defaults} items={[MOCK_WORKFLOW]} />);
    expect(screen.getByText("Test Workflow")).toBeInTheDocument();
  });

  it("calls onSelect when row clicked", () => {
    const onSelect = vi.fn();
    render(<WorkflowList {...defaults} items={[MOCK_WORKFLOW]} onSelect={onSelect} />);
    fireEvent.click(screen.getByText("Test Workflow"));
    expect(onSelect).toHaveBeenCalledWith(MOCK_WORKFLOW);
  });

  it("supports keyboard activation on rows", () => {
    const onSelect = vi.fn();
    render(<WorkflowList {...defaults} items={[MOCK_WORKFLOW]} onSelect={onSelect} />);
    const row = screen.getByTestId("workflow-row-wf-1");
    fireEvent.keyDown(row, { key: "Enter" });
    expect(onSelect).toHaveBeenCalledWith(MOCK_WORKFLOW);
  });
});

// ── Workflow form ────────────────────────────────────────────────────────────

describe("WorkflowForm", () => {
  const defaults = {
    onSubmit: vi.fn().mockResolvedValue(undefined),
    onCancel: vi.fn(),
    loading: false,
    error: null,
  };

  it("renders the form", () => {
    render(<WorkflowForm {...defaults} />);
    expect(screen.getByTestId("workflow-form")).toBeInTheDocument();
    expect(screen.getByLabelText("Workflow Name")).toBeInTheDocument();
  });

  it("shows validation error for empty name", async () => {
    render(<WorkflowForm {...defaults} />);
    fireEvent.click(screen.getByText("Create Workflow"));
    expect(await screen.findByText("Workflow name is required")).toBeInTheDocument();
    expect(defaults.onSubmit).not.toHaveBeenCalled();
  });

  it("submits valid form", async () => {
    const onSubmit = vi.fn().mockResolvedValue(undefined);
    render(<WorkflowForm {...defaults} onSubmit={onSubmit} />);
    fireEvent.change(screen.getByLabelText("Workflow Name"), { target: { value: "My WF" } });
    fireEvent.click(screen.getByText("Create Workflow"));
    expect(onSubmit).toHaveBeenCalledWith({
      name: "My WF",
      description: "",
      steps: [],
    });
  });

  it("can add and remove steps", () => {
    render(<WorkflowForm {...defaults} />);
    fireEvent.click(screen.getByText("Add Step"));
    expect(screen.getByTestId("step-row-0")).toBeInTheDocument();

    fireEvent.click(screen.getByLabelText("Remove step 1"));
    expect(screen.queryByTestId("step-row-0")).not.toBeInTheDocument();
  });

  it("calls onCancel", () => {
    const onCancel = vi.fn();
    render(<WorkflowForm {...defaults} onCancel={onCancel} />);
    fireEvent.click(screen.getByText("Cancel"));
    expect(onCancel).toHaveBeenCalledOnce();
  });

  it("shows API error", () => {
    render(<WorkflowForm {...defaults} error="Server exploded" />);
    expect(screen.getByText("Server exploded")).toBeInTheDocument();
  });

  it("disables buttons when loading", () => {
    render(<WorkflowForm {...defaults} loading={true} />);
    expect(screen.getByText("Saving...")).toBeDisabled();
  });
});

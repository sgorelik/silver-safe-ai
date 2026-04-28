/**
 * Type definitions matching the DRAFT-011 API contract.
 */

export type WorkflowStatus = "draft" | "active" | "archived";
export type ExecutionStatus = "pending" | "running" | "completed" | "failed" | "cancelled";
export type StepType = "action" | "condition" | "delay" | "notification";

export interface WorkflowStep {
  id: string;
  name: string;
  step_type: StepType;
  config: Record<string, unknown>;
  order: number;
}

export interface Workflow {
  id: string;
  name: string;
  description: string;
  status: WorkflowStatus;
  steps: WorkflowStep[];
  created_at: string;
  updated_at: string;
}

export interface WorkflowListResponse {
  items: Workflow[];
  total: number;
}

export interface Execution {
  id: string;
  workflow_id: string;
  status: ExecutionStatus;
  current_step: number;
  result: Record<string, unknown>;
  started_at: string;
  completed_at: string | null;
}

export interface ExecutionListResponse {
  items: Execution[];
  total: number;
}

export interface WorkflowCreatePayload {
  name: string;
  description?: string;
  steps?: Array<{
    name: string;
    step_type: StepType;
    config?: Record<string, unknown>;
    order?: number;
  }>;
}

export interface WorkflowUpdatePayload {
  name?: string;
  description?: string;
  status?: WorkflowStatus;
  steps?: Array<{
    name: string;
    step_type: StepType;
    config?: Record<string, unknown>;
    order?: number;
  }>;
}

export interface ApiError {
  detail: string;
  code?: string;
}

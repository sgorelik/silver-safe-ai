/**
 * Form for creating or editing a workflow.
 *
 * Handles its own validation state and surfaces API errors inline.
 * All inputs have associated labels for accessibility (WCAG AA).
 * We use noValidate + aria-required so our custom JS validation runs
 * while screen readers still announce required fields.
 */

import { useState } from "react";
import type { StepType, WorkflowCreatePayload } from "../types/workflow";

interface WorkflowFormProps {
  onSubmit: (payload: WorkflowCreatePayload) => Promise<void>;
  onCancel: () => void;
  loading?: boolean;
  error?: string | null;
}

const STEP_TYPES: StepType[] = ["action", "condition", "delay", "notification"];

export default function WorkflowForm({ onSubmit, onCancel, loading, error }: WorkflowFormProps) {
  const [name, setName] = useState("");
  const [description, setDescription] = useState("");
  const [steps, setSteps] = useState<Array<{ name: string; step_type: StepType }>>([]);
  const [validationError, setValidationError] = useState<string | null>(null);

  const addStep = () => {
    setSteps([...steps, { name: "", step_type: "action" }]);
  };

  const removeStep = (index: number) => {
    setSteps(steps.filter((_, i) => i !== index));
  };

  const updateStep = (index: number, field: string, value: string) => {
    const updated = [...steps];
    updated[index] = { ...updated[index], [field]: value };
    setSteps(updated);
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setValidationError(null);

    if (!name.trim()) {
      setValidationError("Workflow name is required");
      return;
    }

    for (let i = 0; i < steps.length; i++) {
      if (!steps[i].name.trim()) {
        setValidationError(`Step ${i + 1} name is required`);
        return;
      }
    }

    await onSubmit({
      name: name.trim(),
      description: description.trim(),
      steps: steps.map((s, i) => ({
        name: s.name.trim(),
        step_type: s.step_type,
        order: i,
      })),
    });
  };

  const displayError = validationError ?? error;

  return (
    <form onSubmit={handleSubmit} aria-label="Workflow form" data-testid="workflow-form" noValidate>
      {displayError && (
        <div role="alert" className="form-error">
          {displayError}
        </div>
      )}

      <div className="form-field">
        <label htmlFor="wf-name">Workflow Name</label>
        <input
          id="wf-name"
          type="text"
          value={name}
          onChange={(e) => setName(e.target.value)}
          maxLength={200}
          aria-required="true"
        />
      </div>

      <div className="form-field">
        <label htmlFor="wf-desc">Description</label>
        <textarea
          id="wf-desc"
          value={description}
          onChange={(e) => setDescription(e.target.value)}
          maxLength={2000}
          rows={3}
        />
      </div>

      <fieldset>
        <legend>Steps</legend>
        {steps.map((step, index) => (
          <div key={index} className="step-row" data-testid={`step-row-${index}`}>
            <label htmlFor={`step-name-${index}`}>Step {index + 1} Name</label>
            <input
              id={`step-name-${index}`}
              type="text"
              value={step.name}
              onChange={(e) => updateStep(index, "name", e.target.value)}
              aria-required="true"
            />

            <label htmlFor={`step-type-${index}`}>Type</label>
            <select
              id={`step-type-${index}`}
              value={step.step_type}
              onChange={(e) => updateStep(index, "step_type", e.target.value)}
            >
              {STEP_TYPES.map((t) => (
                <option key={t} value={t}>
                  {t}
                </option>
              ))}
            </select>

            <button type="button" onClick={() => removeStep(index)} aria-label={`Remove step ${index + 1}`}>
              Remove
            </button>
          </div>
        ))}
        <button type="button" onClick={addStep}>
          Add Step
        </button>
      </fieldset>

      <div className="form-actions">
        <button type="submit" disabled={loading}>
          {loading ? "Saving..." : "Create Workflow"}
        </button>
        <button type="button" onClick={onCancel} disabled={loading}>
          Cancel
        </button>
      </div>
    </form>
  );
}

# Pump Audit Record

## 1. Purpose

This document defines the permanent audit record for pump-family selection and pump-family validation.

Its purpose is to turn a completed decision session into a traceable, reviewable, and defensible engineering record.

The audit record is not just a log dump. It is the structured decision package that preserves:

- what the user asked
- what context was captured
- how the context was normalized
- which rules were evaluated and triggered
- what each governance layer produced
- what evidence supported the result
- what review posture applied
- what versions of rules, prompts, models, and engines were active

This is the artifact that allows the platform to behave like a governed engineering system rather than an opaque assistant.

## 2. Design Principles

The audit record shall follow these principles:

1. Preserve raw input and normalized context separately.
2. Preserve layer-by-layer reasoning outputs, not only final results.
3. Preserve evidence binding, including standards and clause references where available.
4. Preserve rule and engine versioning.
5. Preserve review lifecycle state, not just a binary review flag.
6. Preserve enough information for replay, inspection, and regulatory review.
7. Avoid hidden transformations.

## 3. Top-Level Structure

The canonical audit object should have the following structure:

```text
PumpDecisionAuditRecord
├── audit_metadata
├── request_snapshot
├── normalized_context_snapshot
├── normalization_trace
├── completeness_snapshot
├── rule_execution_trace
├── governance_layer_outputs
├── decision_outcome
├── evidence_bundle
├── review_lifecycle
├── configuration_snapshot
└── archival_metadata
```

## 4. Audit Metadata

### 4.1 Purpose

This section identifies the decision record and provides system-level traceability.

### 4.2 Required Fields

- `audit_record_id`
- `decision_id`
- `session_id`
- `object_class`
- `decision_type`
- `created_timestamp`
- `completed_timestamp`
- `record_status`

### 4.3 Suggested Values

`record_status` may use:

- `in_progress`
- `completed`
- `review_pending`
- `review_closed`
- `archived`

## 5. Request Snapshot

### 5.1 Purpose

Preserve what the user or client actually submitted.

### 5.2 Required Fields

- `raw_user_request`
- `interaction_mode`
- `request_source`
- `turn_history`
- `questions_asked`
- `answers_given`

### 5.3 Notes

This section should preserve the original decision conversation, not only the final normalized result.

## 6. Normalized Context Snapshot

### 6.1 Purpose

Preserve the exact normalized decision context that was supplied to the rule engine.

### 6.2 Required Fields

- `request_context`
- `decision_context`
- `facility_context`
- `system_context`
- `service_context`
- `process_context`
- `nuclear_constraint_context`

### 6.3 Requirement

This snapshot must reflect the final normalized context used at execution time, not a reconstructed later view.

## 7. Normalization Trace

### 7.1 Purpose

Preserve how raw language was transformed into normalized engineering context.

### 7.2 Required Per-Field Trace Elements

- `field_name`
- `raw_value`
- `normalized_value`
- `normalization_status`
- `normalization_confidence`
- `normalization_notes`

### 7.3 Required Global Trace Elements

- `assumptions_made`
- `unresolved_ambiguities`
- `fields_inferred_not_explicitly_provided`

## 8. Completeness Snapshot

### 8.1 Purpose

Preserve both decision readiness and governance readiness at the moment of output.

### 8.2 Required Fields

- `mandatory_fields_complete`
- `minimum_context_ready`
- `missing_required_fields`
- `decision_blocked_reason`
- `missing_preferred_fields`
- `review_enhancing_fields_missing`
- `qualification_context_incomplete`
- `design_basis_envelope_status`
- `compliance_envelope_status`

## 9. Rule Execution Trace

### 9.1 Purpose

Preserve the full trace of rule evaluation and triggering behavior.

### 9.2 Required Per-Rule Elements

- `rule_id`
- `rule_version`
- `rule_name`
- `rule_layer`
- `rule_type`
- `rule_source`
- `evaluated`
- `triggered`
- `condition_summary`
- `action_summary`
- `trace_text`

### 9.3 Required Per-Layer Elements

- `layer_name`
- `rules_evaluated_count`
- `rules_triggered_count`
- `input_summary`
- `layer_output_summary`
- `governance_effect`

## 10. Governance Layer Outputs

### 10.1 Purpose

Preserve the structured outputs of each rule layer as first-class audit content.

### 10.2 Design Basis Layer Output

Required fields:

- `envelope_status`
- `incompatible_assumptions`
- `mandatory_escalations`
- `notes`

### 10.3 Standards / Compliance Layer Output

Required fields:

- `compliance_envelope_status`
- `standards_flags`
- `compliance_review_requirements`
- `prohibited_families`
- `notes`

### 10.4 Equipment Decision Layer Output

Required fields:

- `decision_mode`
- `candidate_families_considered`
- `candidate_family_assessments`
- `recommended_family` or `validation_assessment`
- `decision_basis`
- `assumptions`

### 10.5 Qualification / Review Layer Output

Required fields:

- `review_required`
- `specialist_review_required`
- `qualification_flags`
- `evidence_gaps`
- `final_governance_posture`
- `notes`

## 11. Decision Outcome

### 11.1 Purpose

Preserve the final governed result that the system produced.

### 11.2 Required Fields For Selection

- `decision_state`
- `recommended_family`
- `alternative_families_considered`
- `selection_basis`
- `assumptions`
- `warnings`
- `next_action`

### 11.3 Required Fields For Validation

- `decision_state`
- `proposed_family`
- `verdict`
- `validation_basis`
- `assumptions`
- `warnings`
- `next_action`

### 11.4 Recommended Decision States

- `recommended`
- `recommended_with_review`
- `conditionally_acceptable`
- `insufficient_data`
- `not_permitted`
- `specialist_review_required`

These states are preferable to vague confidence language because they reflect engineering governance posture.

## 12. Evidence Bundle

### 12.1 Purpose

Preserve structured evidence binding so the output can be traced to source material.

### 12.2 Evidence Object Structure

Each evidence object should include:

- `evidence_id`
- `source_type`
- `standard_name`
- `clause_reference`
- `edition`
- `jurisdiction`
- `supporting_document`
- `evidence_summary`
- `applicability_note`

### 12.3 Evidence Source Types

- `standard_clause`
- `internal_guideline`
- `design_basis_document`
- `qualification_reference`
- `retrieved_document_chunk`
- `engineering_policy`

### 12.4 Evidence Binding Requirement

Where possible, rule outputs should reference evidence objects by ID rather than only free text.

Example:

- `evidence_reference: EVID-ASME-NB-3100`

This allows the final decision output to show what supported the recommendation or governance posture.

## 13. Rule Applicability Trace

### 13.1 Purpose

Preserve the applicability envelope of the rules that materially influenced the decision.

### 13.2 Required Fields

- `facility_types`
- `lifecycle_phases`
- `system_classes`
- `fluid_classes`
- `safety_classes`

### 13.3 Why It Matters

This prevents audit ambiguity around whether a rule was used inside its intended envelope.

## 14. Review Lifecycle

### 14.1 Purpose

Preserve engineering approval workflow state rather than stopping at a simple review flag.

### 14.2 Required Fields

- `review_required`
- `specialist_review_required`
- `review_status`
- `review_engineer`
- `review_timestamp`
- `review_outcome`
- `approval_signature`
- `review_notes`

### 14.3 Suggested Values

`review_status`:

- `not_required`
- `pending`
- `in_review`
- `approved`
- `approved_with_conditions`
- `rejected`

`review_outcome`:

- `accepted`
- `accepted_with_conditions`
- `returned_for_more_data`
- `rejected`

## 15. Configuration Snapshot

### 15.1 Purpose

Preserve the exact configuration state used to generate the decision.

### 15.2 Required Fields

- `ruleset_version`
- `rule_library_version`
- `context_schema_version`
- `decision_model_version`
- `prompt_version`
- `prompt_hash`
- `engine_version`
- `model_version`
- `corpus_version`
- `runtime_environment`

### 15.3 Requirement

This snapshot must make replay and post-hoc inspection possible.

## 16. Archival Metadata

### 16.1 Purpose

Support long-term retention, export, and archive management.

### 16.2 Required Fields

- `retention_category`
- `archive_status`
- `archived_timestamp`
- `archive_location`
- `integrity_hash`

### 16.3 Integrity Requirement

The record should support integrity verification for long-term trust.

## 17. Canonical Output Example

At a high level, a completed audit record should be able to answer these questions directly:

1. What did the user ask?
2. What engineering context was finally understood?
3. What assumptions were made during normalization?
4. Which rules were evaluated and which triggered?
5. What did each governance layer conclude?
6. What family was recommended or what verdict was returned?
7. Why was review required or not required?
8. What evidence supported the result?
9. Which rule, prompt, engine, and corpus versions were active?
10. Who reviewed or approved the output if required?

## 18. Minimal JSON-Like Example

```json
{
  "audit_metadata": {
    "audit_record_id": "AUD-0001",
    "decision_id": "DEC-0001",
    "session_id": "SES-0001",
    "decision_type": "pump_selection",
    "created_timestamp": "2026-03-11T10:00:00Z",
    "completed_timestamp": "2026-03-11T10:02:00Z",
    "record_status": "review_pending"
  },
  "decision_outcome": {
    "decision_state": "recommended_with_review",
    "recommended_family": "diaphragm_metering_pump",
    "selection_basis": "Precision dosing chemical service with low leakage tolerance.",
    "next_action": "Engineering review of qualification assumptions."
  },
  "review_lifecycle": {
    "review_required": true,
    "specialist_review_required": false,
    "review_status": "pending"
  },
  "configuration_snapshot": {
    "ruleset_version": "1.0.0",
    "context_schema_version": "1.0.0",
    "decision_model_version": "1.0.0",
    "engine_version": "1.0.0"
  }
}
```

## 19. What This Record Enables

This audit record enables:

- engineering review workflows
- internal quality assurance
- post-hoc traceability
- standards and evidence inspection
- replayability
- defensible documentation in high-trust settings

Without this artifact, the platform would remain an assistant. With it, the platform begins to behave like governed engineering software.

## 20. Final Position

The pump audit record is the system-of-record artifact for the first workflow.

It is the bridge between dialogue, deterministic reasoning, governance layers, evidence binding, and engineering approval.

If implemented correctly, it allows the platform to produce outputs that can be inspected rather than merely trusted.
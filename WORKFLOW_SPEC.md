# Workflow Specification

## 1. Workflow Name

Guided Equipment Selection and Validation

## 2. Purpose

This workflow defines the first supported end-to-end capability of the engineering intelligence platform.

Its purpose is to help a user:

- describe an equipment need or candidate choice in natural language
- answer guided follow-up questions
- receive either a structured equipment recommendation or a validation verdict
- understand the assumptions, constraints, and next actions
- generate a full audit-ready decision record

This is the first workflow because it is narrow enough to govern and important enough to prove the platform model.

## 3. Supported User Intents

Release one supports only the following intents.

### 3.1 `equipment_selection`

The user wants the system to recommend an equipment family or equipment type based on operating and design conditions.

Example prompts:

- "I need a pump for a chemical service line."
- "What type of pump should be used for this duty?"
- "Help me choose the right equipment for this process condition."

### 3.2 `equipment_validation`

The user wants the system to assess whether a proposed equipment choice is suitable for the described conditions.

Example prompts:

- "Can I use a centrifugal pump for this case?"
- "Validate this equipment choice."
- "Is this pump family acceptable for this fluid and viscosity?"

## 4. Explicitly Unsupported Intents In Release One

The workflow shall not attempt to fully support these intents in release one:

- decommissioning planning
- lifecycle asset retirement decisions
- plant operations advisory
- fault diagnosis
- standards-only open-ended research requests
- regulatory submission drafting
- qualification planning as a standalone workflow
- materials compatibility as a standalone workflow unless required by the first ruleset

These may be recognized and safely deferred.

## 5. Entry Conditions

The workflow may begin from either of two entry modes.

### 5.1 Natural-Language Entry

The user submits an unstructured or partially structured message.

The system must:

- classify the intent
- extract any recognized fields
- identify missing required fields
- begin guided questioning

### 5.2 Structured Entry

The user or client application submits some or all fields in structured form.

The system must:

- validate supplied values
- identify any remaining missing required fields
- continue guided questioning only where needed

## 6. Canonical Workflow Summary

This workflow shall operate as follows:

1. The user asks for equipment recommendation or validation.
2. The system identifies whether the task is `equipment_selection` or `equipment_validation`.
3. The system extracts whatever fields it can from the input.
4. The system identifies missing required fields.
5. The system asks the next best clarifying question.
6. The user answers.
7. Steps 4 through 6 repeat until minimum required data is complete.
8. The deterministic decision engine executes.
9. The system returns a structured result and human-readable explanation.
10. The full session is stored as an audit record.

## 7. Required Fields

Release one should keep the required field set deliberately small and high-value.

### 7.1 Base Required Fields For `equipment_selection`

- `category`
- `fluid`
- `viscosity_cp`
- `temperature_c`
- `duty`

### 7.2 Base Required Fields For `equipment_validation`

- `category`
- `proposed_family`
- `fluid`
- `viscosity_cp`
- `temperature_c`
- `duty`

### 7.3 Optional Fields For Release One

- `pressure_bar`
- `flow_rate`
- `radiation_dose_gy`
- `safety_class`
- `notes`
- `installation_context`
- `material_preference`

### 7.4 Rules For Missing Data

The system shall not produce a final selection or validation verdict if any base required field is missing.

The system may produce a partial status response containing:

- fields captured so far
- fields still needed
- next question to answer

## 8. Field Definitions

### 8.1 `category`

Meaning:

The high-level equipment domain, such as pump.

Release-one note:

The initial workflow may restrict supported categories to a single category such as `pump` if that improves control.

### 8.2 `proposed_family`

Meaning:

The equipment family the user wants validated, such as `centrifugal_pump`.

### 8.3 `fluid`

Meaning:

The medium or service condition relevant to the equipment choice.

Examples:

- water
- coolant
- chemical
- slurry

### 8.4 `viscosity_cp`

Meaning:

Fluid viscosity in centipoise.

### 8.5 `temperature_c`

Meaning:

Operating or relevant process temperature in degrees Celsius.

### 8.6 `duty`

Meaning:

The service profile for the equipment.

Examples:

- continuous
- intermittent
- standby

## 9. Guided Question Policy

The system should ask one question at a time unless a client explicitly requests batch questioning.

### 9.1 Question Ordering Priority

The recommended order is:

1. `category`
2. `proposed_family` if validation workflow
3. `fluid`
4. `viscosity_cp`
5. `temperature_c`
6. `duty`
7. optional review-enhancing fields if needed

### 9.2 Questioning Rules

1. Questions shall be concrete and engineering-specific.
2. The system shall not ask for already confirmed fields.
3. The system shall support correction of earlier answers.
4. The system shall normalize values after each answer where possible.
5. The system shall explicitly state when it has enough data to proceed.

### 9.3 Example Questions

- "What equipment category are you selecting for?"
- "Which equipment family do you want to validate?"
- "What fluid or service medium is involved?"
- "What is the approximate viscosity in cP?"
- "What is the operating temperature in °C?"
- "Is the duty continuous, intermittent, or standby?"

## 10. Session State Model

Each session should maintain at least the following state:

- `session_id`
- `intent`
- `status`
- `captured_fields`
- `missing_fields`
- `question_history`
- `normalized_input`
- `review_required`
- `result`
- `audit_record_id`

### 10.1 Allowed Workflow States

- `new`
- `intent_detected`
- `awaiting_required_fields`
- `ready_for_decision`
- `decision_complete`
- `review_required`
- `closed`

## 11. Deterministic Decision Output

The deterministic layer shall return a structured result.

### 11.1 Output For `equipment_selection`

Minimum fields:

- `intent`
- `recommended_family`
- `decision_basis`
- `rules_triggered`
- `assumptions`
- `warnings`
- `review_required`
- `next_action`

### 11.2 Output For `equipment_validation`

Minimum fields:

- `intent`
- `proposed_family`
- `verdict`
- `decision_basis`
- `rules_triggered`
- `assumptions`
- `warnings`
- `review_required`
- `next_action`

### 11.3 Allowed Validation Verdicts

- `confirmed`
- `rejected`
- `conditionally_acceptable`
- `insufficient_data`
- `requires_review`

## 12. Human-Readable Response Requirements

The user-facing response shall include:

- a concise summary of the result
- a short explanation of why the result was reached
- any assumptions used
- any warnings or limitations
- the next recommended action

The explanation must not contradict the structured result.

## 13. Evidence Attachment Requirements

If retrieval is available for the session, the workflow should attach:

- relevant standards references
- KPI references where applicable
- source metadata or evidence identifiers

If retrieval is not available, the workflow may proceed with deterministic output but must not invent unsupported citations.

## 14. Review-Required Conditions

The workflow shall flag `review_required = true` when any of the following apply:

- optional but important engineering context is missing
- the input falls outside known rule coverage
- the result depends on a boundary or exception condition
- the proposed case is high-risk or low-confidence
- conflicting signals appear in the structured input
- evidence retrieval is insufficient for a standards-sensitive conclusion

When review is required, the system shall still return a structured outcome but must clearly mark it as requiring human review.

## 15. Safe Failure Behavior

The workflow shall fail safely.

This means:

- no final decision when mandatory fields are missing
- no unsupported standards claim when evidence is unavailable
- no silent assumptions for critical fields
- explicit statement when the system is outside supported scope

## 16. Audit Requirements For This Workflow

For every completed session, the audit record shall include:

- session ID
- original user request
- intent
- extracted fields
- normalized fields
- missing fields history
- questions asked
- answers provided
- structured result
- human-readable explanation
- rules triggered
- evidence references used
- prompt version and hash
- model version
- ruleset version
- corpus version
- timestamps
- review-required flag

## 17. API Contract Expectations

The future API for this workflow should support:

- session creation
- message submission
- state retrieval
- final result retrieval
- audit record lookup

The request and response contract shall preserve both structured and conversational interaction modes.

## 18. Example Session: Equipment Selection

User:

"I need a pump for chemical service."

System:

"What is the approximate viscosity in cP?"

User:

"45"

System:

"What is the operating temperature in °C?"

User:

"25"

System:

"Is the duty continuous, intermittent, or standby?"

User:

"Continuous"

System result:

- intent: `equipment_selection`
- recommended_family: `centrifugal_pump`
- review_required: `false`
- next_action: review KPI baseline and qualification assumptions

## 19. Example Session: Equipment Validation

User:

"Can I use a centrifugal pump for this chemical fluid at 45 cP and 25 C?"

System:

"Is the duty continuous, intermittent, or standby?"

User:

"Continuous"

System result:

- intent: `equipment_validation`
- proposed_family: `centrifugal_pump`
- verdict: `confirmed`
- review_required: `false`

## 20. Acceptance Criteria For Workflow Completion

The workflow is considered correctly implemented when:

1. It recognizes supported intents reliably.
2. It does not skip required fields.
3. It produces stable deterministic outputs for repeated inputs.
4. It safely defers unsupported or incomplete cases.
5. It produces an audit-ready record for every completed session.
6. It clearly separates result, explanation, and evidence.

## 21. Immediate Build Priority After This Document

After this workflow spec, the next implementation priority should be:

1. schema definitions
2. dialogue state machine
3. deterministic ruleset
4. audit schema and persistence
5. benchmark cases for this workflow

## 22. Final Definition

The first workflow is successful if a user can begin with a vague engineering request and end with a traceable, explainable, deterministic selection or validation result through a controlled guided dialogue.
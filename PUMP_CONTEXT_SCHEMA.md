# Pump Context Schema

## 1. Purpose

This document defines the formal context schema for pump-family selection and pump-family validation.

It is the canonical schema for the first operational workflow of the platform.

The purpose of this schema is not only to describe data fields. It is to define:

- what information the system needs
- what information is decision-critical
- what information is governance-critical
- what may remain unknown
- what unknown values force escalation, review, or blocked decisions
- how raw user language becomes normalized engineering context

This is therefore an engineering decision context schema, not just a request form.

## 2. Schema Design Principles

The schema shall follow these principles:

1. Separate request capture from decision context.
2. Separate decision completeness from governance completeness.
3. Preserve both raw input and normalized values.
4. Treat unknown values as governed states, not empty placeholders.
5. Make field dependencies explicit.
6. Encode escalation and review behavior in the schema design.
7. Keep the schema extensible beyond pumps, while remaining pump-specific in v1.

## 3. Top-Level Object Structure

The canonical object shall be structured as follows:

```text
PumpDecisionContext
├── request_context
├── decision_context
├── facility_context
├── system_context
├── service_context
├── process_context
├── nuclear_constraint_context
├── decision_completeness
├── governance_completeness
└── normalization_trace
```

## 4. Field Groups

### 4.1 `request_context`

Purpose:

- capture how the request entered the system
- preserve the user's original wording
- support session-level traceability

### 4.2 `decision_context`

Purpose:

- define what engineering decision is being attempted
- constrain the allowed workflow behavior

### 4.3 `facility_context`

Purpose:

- capture the top-level facility and lifecycle environment
- support design-basis and compliance filtering

### 4.4 `system_context`

Purpose:

- capture the system and subsystem role
- support function-driven decision logic

### 4.5 `service_context`

Purpose:

- capture what the pump is supposed to do
- distinguish transfer, circulation, dosing, standby, and similar roles

### 4.6 `process_context`

Purpose:

- capture the process conditions that materially affect family-level suitability

### 4.7 `nuclear_constraint_context`

Purpose:

- capture nuclear-specific governance and qualification context
- surface what may force review even if a family is technically plausible

### 4.8 `decision_completeness`

Purpose:

- track whether enough information exists to execute a decision
- identify decision-blocking gaps

### 4.9 `governance_completeness`

Purpose:

- track whether enough context exists for low-risk autonomous output
- identify missing fields that force review rather than block the decision

### 4.10 `normalization_trace`

Purpose:

- preserve the transformation from raw user language to normalized engineering context
- support traceability, audit, and debugging

## 5. Canonical Field Contract

Each field definition shall specify:

- field name
- purpose
- type
- enum or numeric range where applicable
- required status
- unknown handling behavior
- normalization rule
- dependency behavior

The allowed required-status values are:

- `required`
- `optional`
- `conditionally_required`

The allowed unknown-handling values are:

- `allow_progress`
- `allow_with_review`
- `block_decision`
- `convert_to_insufficient_data`

## 6. Top-Level Field Definitions

### 6.1 `request_context`

| Field | Purpose | Type | Allowed Values / Range | Required Status | Unknown Handling | Normalization Rule | Dependencies |
|---|---|---|---|---|---|---|---|
| `raw_user_request` | preserve original user wording | string | non-empty text | required | block_decision | store exact text | none |
| `session_id` | trace session across turns | string | UUID or equivalent | required | block_decision | system-generated | none |
| `interaction_mode` | identify conversational or structured entry | enum | `natural_language`, `structured`, `hybrid` | required | block_decision | normalize client mode | none |
| `request_source` | identify origin of request | enum | `user_ui`, `api_client`, `batch_import`, `unknown` | optional | allow_progress | normalize from caller context | none |

### 6.2 `decision_context`

| Field | Purpose | Type | Allowed Values / Range | Required Status | Unknown Handling | Normalization Rule | Dependencies |
|---|---|---|---|---|---|---|---|
| `decision_type` | define the decision workflow | enum | `pump_selection`, `pump_validation` | required | block_decision | classify from request | none |
| `object_class` | preserve extensible object identity | enum | `pump` | required | block_decision | fixed to `pump` in v1 | none |
| `proposed_family` | identify candidate family to validate | enum | `centrifugal_pump`, `positive_displacement_pump`, `diaphragm_metering_pump`, `sealless_pump`, `unknown` | conditionally_required | block_decision for validation; allow_progress for selection | normalize synonyms to canonical family | required if `decision_type = pump_validation` |
| `decision_stage` | track progress of workflow | enum | `intake`, `normalization`, `context_completion`, `design_basis_screen`, `compliance_screen`, `family_decision`, `qualification_review`, `complete` | required | block_decision | system-managed | none |
| `autonomous_decision_allowed` | indicate whether the system may finalize without forced review | boolean | true, false | required | allow_with_review | derived from completeness and governance state | depends on review logic |

### 6.3 `facility_context`

| Field | Purpose | Type | Allowed Values / Range | Required Status | Unknown Handling | Normalization Rule | Dependencies |
|---|---|---|---|---|---|---|---|
| `facility_type` | identify facility environment | enum | `nuclear_power_plant`, `research_reactor`, `fuel_cycle_facility`, `waste_management_facility`, `decommissioning_site`, `unknown` | optional in v1 | allow_with_review | normalize user wording to controlled value | may influence standards and review behavior |
| `lifecycle_phase` | identify lifecycle stage | enum | `design`, `operation`, `maintenance`, `modernization`, `decommissioning`, `unknown` | optional in v1 | allow_with_review | infer only if explicit | may affect review or later standards layer |

### 6.4 `system_context`

| Field | Purpose | Type | Allowed Values / Range | Required Status | Unknown Handling | Normalization Rule | Dependencies |
|---|---|---|---|---|---|---|---|
| `system_name` | identify named system if known | string | free text or controlled name | optional | allow_progress | preserve raw and optionally map to canonical name | none |
| `subsystem_name` | identify local subsystem if known | string | free text | optional | allow_progress | preserve raw text | depends on `system_name` if available |
| `system_function` | define system-level engineering role | enum | `primary_cooling`, `auxiliary_cooling`, `chemical_volume_control`, `waste_transfer`, `sampling_support`, `general_service`, `unknown` | conditionally_required | allow_with_review | normalize from system description | may influence design-basis and compliance layers |

### 6.5 `service_context`

| Field | Purpose | Type | Allowed Values / Range | Required Status | Unknown Handling | Normalization Rule | Dependencies |
|---|---|---|---|---|---|---|---|
| `service_function` | define the direct function of the pump | enum | `bulk_transfer`, `circulation`, `cooling_support`, `chemical_injection`, `metered_dosing`, `drain_transfer`, `standby_emergency_support`, `unknown` | required | block_decision | normalize from user wording | none |
| `duty_profile` | define service duty pattern | enum | `continuous`, `intermittent`, `standby`, `precision_dosing`, `unknown` | required | block_decision | normalize from user wording | none |
| `required_flow_behavior` | define behavior expectation of delivered flow | enum | `bulk_flow`, `steady_flow`, `precise_metered_flow`, `unknown` | conditionally_required | allow_with_review | derive from service language where possible | may be derived from `service_function` and `duty_profile` |

### 6.6 `process_context`

| Field | Purpose | Type | Allowed Values / Range | Required Status | Unknown Handling | Normalization Rule | Dependencies |
|---|---|---|---|---|---|---|---|
| `fluid_description_raw` | preserve user-provided medium description | string | free text | required | block_decision | store exact or near-exact wording | none |
| `fluid_class` | normalize fluid category | enum | `water_like`, `coolant_like`, `chemical`, `corrosive_chemical`, `slurry_or_particulate`, `unknown` | required | block_decision | normalize from raw description | depends on `fluid_description_raw` |
| `viscosity_cp` | represent viscosity for family-level logic | number | `>= 0` realistic engineering input | required | block_decision | parse and convert to cP | none |
| `temperature_c` | represent operating temperature | number | engineering temperature range | required | block_decision | parse and convert to C | none |
| `flow_requirement` | represent flow expectation if known | number or structured value | positive engineering value or `unknown` | optional in v1 | allow_with_review | normalize units if supplied | may become conditionally required in borderline cases |
| `pressure_or_head_requirement` | represent pressure or head context if known | number or structured value | positive engineering value or `unknown` | optional in v1 | allow_with_review | normalize units if supplied | may become conditionally required in borderline cases |
| `solids_present` | indicate solids or particulate presence | enum | `yes`, `no`, `unknown` | conditionally_required | allow_with_review for most cases; block_decision if slurry context is suspected | infer from fluid description where possible | if `fluid_class = slurry_or_particulate`, cannot remain `unknown` |

### 6.7 `nuclear_constraint_context`

| Field | Purpose | Type | Allowed Values / Range | Required Status | Unknown Handling | Normalization Rule | Dependencies |
|---|---|---|---|---|---|---|---|
| `safety_class` | represent safety significance | enum | `non_safety`, `safety_related`, `high_safety_significance`, `unknown` | optional in early intake | allow_with_review | normalize from explicit class wording | if high safety significance, review obligations increase |
| `leakage_tolerance` | represent acceptable leakage posture | enum | `normal`, `low`, `very_low`, `unknown` | strongly preferred | allow_with_review | infer from contamination or service language where possible | may influence sealless preference |
| `contamination_control_sensitivity` | capture contamination consequences | enum | `normal`, `elevated`, `high`, `unknown` | optional | allow_with_review | normalize from context | may drive review or sealless preference |
| `radiation_environment` | capture radiation exposure context | enum | `none_or_low`, `moderate`, `high`, `unknown` | optional in v1 | allow_with_review | only normalize from explicit context | if not low and family qualification is unclear, review required |
| `seismic_or_eq_requirement` | capture environmental qualification need | enum | `not_known`, `required`, `not_required`, `unknown` | optional in v1 | allow_with_review | normalize from explicit context | if required, qualification review may be mandatory |
| `material_preference` | capture requested material bias | string or enum | controlled or free text | optional | allow_progress | preserve and normalize if possible | may later affect materials review |
| `maintenance_access_constraint` | capture maintainability/access constraint | enum | `normal_access`, `restricted_access`, `highly_restricted`, `unknown` | optional | allow_with_review | normalize from narrative context | may affect sealless or review posture |

## 7. Enumerations And Numeric Constraints

### 7.1 Enumerations

The schema shall use controlled enums for all decision-driving categorical fields.

The most important controlled enums in v1 are:

- `decision_type`
- `proposed_family`
- `facility_type`
- `lifecycle_phase`
- `system_function`
- `service_function`
- `duty_profile`
- `required_flow_behavior`
- `fluid_class`
- `solids_present`
- `safety_class`
- `leakage_tolerance`
- `contamination_control_sensitivity`
- `radiation_environment`
- `seismic_or_eq_requirement`
- workflow status and stage fields

### 7.2 Numeric Constraints

Initial numeric validation rules should include:

- `viscosity_cp >= 0`
- `temperature_c` must be within a configured engineering sanity range
- `flow_requirement` must be positive if provided
- `pressure_or_head_requirement` must be positive if provided

Exact engineering envelopes should be defined by later ruleset documents, not hard-coded in this schema document.

## 8. Unknown And Null Handling Policy

Unknown handling is a core part of the schema.

### 8.1 Allowed Unknown Behaviors

- `allow_progress`: field may remain unknown without blocking progression or forcing review by itself
- `allow_with_review`: field may remain unknown, but the result may require review
- `block_decision`: field must be known before a final deterministic outcome is allowed
- `convert_to_insufficient_data`: if the field remains unknown at the decision point, the system must return `insufficient_data`

### 8.2 General Policy

The following fields should block final decision if unknown:

- `decision_type`
- `service_function`
- `fluid_description_raw`
- `fluid_class`
- `viscosity_cp`
- `temperature_c`
- `duty_profile`

The following fields usually allow progression but increase review likelihood:

- `facility_type`
- `system_function`
- `flow_requirement`
- `pressure_or_head_requirement`
- `safety_class`
- `leakage_tolerance`
- `radiation_environment`
- `seismic_or_eq_requirement`

### 8.3 Special Cases

If `decision_type = pump_validation`, then unknown `proposed_family` blocks the decision.

If `fluid_class = slurry_or_particulate`, then unknown `solids_present` must not remain unresolved by the final decision point.

If safety significance is elevated and qualification-sensitive fields remain unknown, the system may proceed only in a review-required posture.

## 9. Conditional Dependency Rules

The schema shall encode the following initial dependencies.

### 9.1 Decision-Type Dependencies

- if `decision_type = pump_validation`, then `proposed_family` is required
- if `decision_type = pump_selection`, then `proposed_family` should be null or omitted

### 9.2 Fluid Dependencies

- if `fluid_class = slurry_or_particulate`, then `solids_present` becomes required
- if `fluid_class = corrosive_chemical`, then material-related review likelihood increases

### 9.3 Governance Dependencies

- if `safety_class = high_safety_significance`, then unknown qualification-related context should trigger review-required behavior
- if `radiation_environment != none_or_low`, then review posture may depend on family qualification support
- if `leakage_tolerance = very_low`, then sealless-family preference and review logic become more relevant

### 9.4 Service Dependencies

- if `service_function = chemical_injection` or `metered_dosing`, then `required_flow_behavior` should not remain unresolved if the system cannot confidently infer it
- if `duty_profile = precision_dosing`, then equipment decision rules must treat bulk-transfer families cautiously

## 10. Minimum Required Context By Decision Type

The minimum valid decision context is not the same for selection and validation.

### 10.1 Minimum Context For `pump_selection`

Required minimum fields:

- `decision_type`
- `object_class`
- `service_function`
- `fluid_description_raw`
- `fluid_class`
- `viscosity_cp`
- `temperature_c`
- `duty_profile`

This is the minimum context needed to recommend a family-level outcome.

### 10.2 Minimum Context For `pump_validation`

Required minimum fields:

- `decision_type`
- `object_class`
- `proposed_family`
- `service_function`
- `fluid_description_raw`
- `fluid_class`
- `viscosity_cp`
- `temperature_c`
- `duty_profile`

This is the minimum context needed to validate a proposed family.

### 10.3 Minimum Context Versus Autonomous Completion

Meeting minimum context means the decision engine may run.

It does not automatically mean that autonomous completion without review is appropriate.

That depends on governance completeness.

## 11. Derived And Normalized Fields

The schema shall preserve both raw and normalized content.

### 11.1 Raw-To-Normalized Pattern

For selected fields, the system should store:

- raw input expression
- normalized value
- normalization status
- normalization confidence
- normalization notes

### 11.2 Example

Raw user wording:

`borated water loop`

Possible normalized interpretation:

- `fluid_class = coolant_like`
- `service_function = circulation` or `cooling_support`

This normalization must not be invisible. It must be traceable.

## 12. Decision Completeness And Governance Completeness

The schema shall explicitly separate decision readiness from governance readiness.

### 12.1 `decision_completeness`

Fields:

- `mandatory_fields_complete`: boolean
- `minimum_context_ready`: boolean
- `missing_required_fields`: array of field names
- `decision_blocked_reason`: string or null

Purpose:

- determine whether the engine can execute a family-level decision at all

### 12.2 `governance_completeness`

Fields:

- `missing_preferred_fields`: array of field names
- `review_enhancing_fields_missing`: array of field names
- `qualification_context_incomplete`: boolean
- `review_required_due_to_context`: boolean
- `design_basis_envelope_status`
- `compliance_envelope_status`

### 12.3 Envelope Status Values

Allowed values:

- `within_known_envelope`
- `partially_known_envelope`
- `outside_known_envelope`
- `requires_specialist_review`

Purpose:

- preserve the governance state around the decision, not only the decision result itself

## 13. Normalization Trace Model

The schema shall include a normalization trace that records how normalized values were produced.

### 13.1 Trace Elements

For each normalized field, the trace should support:

- `field_name`
- `raw_value`
- `normalized_value`
- `normalization_status`
- `normalization_confidence`
- `normalization_notes`

### 13.2 Global Trace Elements

The overall context object should also support:

- `assumptions_made`
- `unresolved_ambiguities`
- `fields_inferred_not_explicitly_provided`

## 14. Example Valid Minimal Contexts

### 14.1 Example Minimal Selection Context

```json
{
  "decision_context": {
    "decision_type": "pump_selection",
    "object_class": "pump"
  },
  "service_context": {
    "service_function": "chemical_injection",
    "duty_profile": "precision_dosing"
  },
  "process_context": {
    "fluid_description_raw": "chemical service",
    "fluid_class": "chemical",
    "viscosity_cp": 10,
    "temperature_c": 25
  }
}
```

### 14.2 Example Minimal Validation Context

```json
{
  "decision_context": {
    "decision_type": "pump_validation",
    "object_class": "pump",
    "proposed_family": "centrifugal_pump"
  },
  "service_context": {
    "service_function": "circulation",
    "duty_profile": "continuous"
  },
  "process_context": {
    "fluid_description_raw": "water service",
    "fluid_class": "water_like",
    "viscosity_cp": 2,
    "temperature_c": 30
  }
}
```

## 15. Example Review-Required Context

```json
{
  "decision_context": {
    "decision_type": "pump_selection",
    "object_class": "pump"
  },
  "service_context": {
    "service_function": "cooling_support",
    "duty_profile": "continuous"
  },
  "process_context": {
    "fluid_description_raw": "borated coolant service",
    "fluid_class": "coolant_like",
    "viscosity_cp": 3,
    "temperature_c": 60
  },
  "nuclear_constraint_context": {
    "safety_class": "high_safety_significance",
    "radiation_environment": "moderate",
    "seismic_or_eq_requirement": "unknown"
  }
}
```

This example may be decision-complete but governance-incomplete, and should likely proceed only with review-required output.

## 16. Final Position

The pump context schema is the control surface between user language, deterministic engineering logic, and governed output behavior.

If implemented correctly, it will ensure that:

- the decision engine receives stable normalized inputs
- the dialogue engine knows what to ask next
- the governance layer knows when review is required
- the audit layer can explain how the decision context was formed

That makes this schema a first-class engineering artifact, not just a data definition.
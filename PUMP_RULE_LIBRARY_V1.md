# Pump Rule Library V1

## 1. Purpose

This document defines the first concrete rule library for pump-family selection and pump-family validation.

It is the initial governed ruleset that operationalizes the following design artifacts:

- pump decision model
- pump context schema
- pump rule architecture
- pump audit record

This rule library is intentionally limited in scope. It is not a complete pump engineering knowledge base. It is the first approved family-level ruleset for a narrow v1 slice.

## 2. Ruleset Identity

- `ruleset_name`: `pump_rule_library_v1`
- `ruleset_version`: `1.0.0`
- `object_class`: `pump`
- `supported_decision_types`: `pump_selection`, `pump_validation`
- `status`: `draft_for_review`

## 3. Supported Pump Families

This ruleset supports only the following family-level outcomes:

- `centrifugal_pump`
- `positive_displacement_pump`
- `diaphragm_metering_pump`
- `sealless_pump`

## 4. Rule Design Principles

This ruleset shall follow these principles:

1. Design-basis and compliance constraints execute before equipment preference rules.
2. Equipment decision rules may not override prohibited or constrained states created by earlier layers.
3. Qualification and review rules may downgrade a plausible family to a governed review posture.
4. Rules should remain explainable, sparse, and auditable.
5. V1 rules should prefer clarity over completeness.

## 4.1 Candidate Family Set Initialization

Before any equipment-decision rules execute, the engine shall initialize the candidate family set explicitly.

```text
candidate_families = [
  centrifugal_pump,
  positive_displacement_pump,
  diaphragm_metering_pump,
  sealless_pump
]
```

Each candidate family should begin with the following initial state:

- `support_score = 0`
- `support_strength = none`
- `excluded = false`
- `notes = []`

This initialization prevents hidden rule-order side effects and makes all family outcomes deterministic and inspectable.

## 4.2 Deterministic Aggregation Logic

The ruleset shall use an explicit deterministic aggregation model.

### Aggregation Weights

- `strong_preference = +3`
- `moderate_preference = +2`
- `soft_preference = +1`
- `not_supported = -1`
- `hard_exclusion = remove candidate from eligible set`

### Aggregation Process

1. Initialize all candidate families.
2. Apply all hard exclusions.
3. Apply positive and negative support adjustments.
4. Compute each family's final `support_score`.
5. Derive each family's final `support_strength` from score and eligibility.
6. Select the highest eligible family, unless governance rules later force review posture.

### Suggested Support-Strength Mapping

- if excluded: `excluded`
- if `support_score >= 3`: `strong`
- if `support_score = 2`: `moderate`
- if `support_score = 1`: `weak`
- if `support_score <= 0`: `not_supported`

This mapping may be refined later, but the engine must keep the aggregation behavior explicit.

## 4.3 Conflict Handling Rules

The engine shall resolve conflicting rule outcomes deterministically.

### Conflict Resolution Policy

1. `hard_exclusion` overrides all preference rules.
2. `hard_requirement` may block decision completion even if family preference exists.
3. `review_trigger`, `specialist_review_trigger`, and `evidence_gap_trigger` do not change family support directly, but they do change final governance posture.
4. Negative support (`not_supported`) weakens but does not automatically exclude a family.
5. If top-ranked eligible families remain materially unresolved, the outcome shall become review-bound rather than artificially decisive.

This policy ensures deterministic behavior in cases where multiple rules push the same family in different directions.

## 5. Rule Layer Summary

The ruleset is organized into four layers:

1. Design Basis Rules
2. Standards / Compliance Rules
3. Equipment Decision Rules
4. Qualification / Review Rules

## 6. Rule Attribute Template

Each rule in this document uses the following structure:

- `rule_id`
- `rule_version`
- `rule_name`
- `rule_layer`
- `rule_type`
- `rule_source`
- `evidence_reference`
- `applicability_scope`
- `conditions`
- `actions`
- `priority`
- `rationale_text`
- `trace_text`
- `status`

## 7. Layer 1: Design Basis Rules

These rules restrict the possible decision world and define the known envelope for v1.

### Rule DB-001

- `rule_id`: `R-PUMP-DB-001`
- `rule_version`: `1.0.0`
- `rule_name`: `Pump object class required`
- `rule_layer`: `design_basis`
- `rule_type`: `hard_requirement`
- `rule_source`: `platform_v1_scope_definition`
- `evidence_reference`: `none`
- `applicability_scope`: all v1 requests
- `conditions`:
  - `object_class != pump`
- `actions`:
  - mark `design_basis_envelope_status = outside_known_envelope`
  - add mandatory escalation `out_of_scope_object_class`
- `priority`: `critical`
- `rationale_text`: V1 supports only pump-family decisions.
- `trace_text`: V1 scope restricted to pump object class; request moved outside known envelope.
- `status`: `approved`

### Rule DB-002

- `rule_id`: `R-PUMP-DB-002`
- `rule_version`: `1.0.0`
- `rule_name`: `Supported decision types only`
- `rule_layer`: `design_basis`
- `rule_type`: `hard_requirement`
- `rule_source`: `platform_v1_scope_definition`
- `evidence_reference`: `none`
- `applicability_scope`: all v1 requests
- `conditions`:
  - `decision_type not in [pump_selection, pump_validation]`
- `actions`:
  - mark `design_basis_envelope_status = outside_known_envelope`
  - add mandatory escalation `unsupported_decision_type`
- `priority`: `critical`
- `rationale_text`: V1 supports only pump selection and pump validation.
- `trace_text`: Unsupported decision type detected; request moved outside known envelope.
- `status`: `approved`

### Rule DB-003

- `rule_id`: `R-PUMP-DB-003`
- `rule_version`: `1.0.0`
- `rule_name`: `Minimum decision context required`
- `rule_layer`: `design_basis`
- `rule_type`: `hard_requirement`
- `rule_source`: `pump_context_schema`
- `evidence_reference`: `none`
- `applicability_scope`: `pump_selection`, `pump_validation`
- `conditions`:
  - any required minimum decision field is missing
- `actions`:
  - mark `design_basis_envelope_status = partially_known_envelope`
  - add mandatory escalation `minimum_context_incomplete`
  - set decision posture `insufficient_data_candidate`
- `priority`: `critical`
- `rationale_text`: The engine cannot proceed without minimum normalized context.
- `trace_text`: Required minimum context incomplete; decision remains blocked or insufficient.
- `status`: `approved`

### Rule DB-004

- `rule_id`: `R-PUMP-DB-004`
- `rule_version`: `1.0.0`
- `rule_name`: `Unknown system context allowed with review bias`
- `rule_layer`: `design_basis`
- `rule_type`: `context_dependency`
- `rule_source`: `v1_design_basis_policy`
- `evidence_reference`: `none`
- `applicability_scope`: all supported decisions
- `conditions`:
  - `system_function = unknown`
- `actions`:
  - mark `design_basis_envelope_status = partially_known_envelope`
  - add note `system_context_missing`
- `priority`: `normal`
- `rationale_text`: Missing system context does not always block v1, but it weakens the governance envelope.
- `trace_text`: System context unresolved; design basis envelope remains partial.
- `status`: `approved`

## 8. Layer 2: Standards / Compliance Rules

These rules determine what is permissible, controlled, or review-bound.

### Rule SC-001

- `rule_id`: `R-PUMP-SC-001`
- `rule_version`: `1.0.0`
- `rule_name`: `High safety significance forces compliance review`
- `rule_layer`: `standards_compliance`
- `rule_type`: `review_trigger`
- `rule_source`: `nuclear_engineering_governance_policy`
- `evidence_reference`: `EVID-GOV-SAFETY-CLASS-001`
- `applicability_scope`: `safety_class in [high_safety_significance]`
- `conditions`:
  - `safety_class = high_safety_significance`
- `actions`:
  - add `compliance_review_requirement = high_safety_context_review`
  - mark `compliance_envelope_status = requires_specialist_review`
- `priority`: `high`
- `rationale_text`: High safety significance requires compliance-sensitive governance posture.
- `trace_text`: High safety significance detected; compliance review obligation added.
- `status`: `approved`

### Rule SC-002

- `rule_id`: `R-PUMP-SC-002`
- `rule_version`: `1.0.0`
- `rule_name`: `Unknown qualification need in elevated context forces review`
- `rule_layer`: `standards_compliance`
- `rule_type`: `review_trigger`
- `rule_source`: `qualification_governance_policy`
- `evidence_reference`: `EVID-GOV-QUAL-001`
- `applicability_scope`: all supported decisions
- `conditions`:
  - `safety_class = high_safety_significance` or `radiation_environment in [moderate, high]`
  - `seismic_or_eq_requirement in [unknown, not_known]`
- `actions`:
  - add `compliance_review_requirement = unresolved_qualification_context`
  - mark `compliance_envelope_status = partially_known_envelope`
- `priority`: `high`
- `rationale_text`: Qualification-sensitive contexts cannot close autonomously when qualification needs are unresolved.
- `trace_text`: Qualification-sensitive context present with unresolved EQ requirements; compliance review added.
- `status`: `approved`

### Rule SC-003

- `rule_id`: `R-PUMP-SC-003`
- `rule_version`: `1.0.0`
- `rule_name`: `Very low leakage tolerance creates controlled family space`
- `rule_layer`: `standards_compliance`
- `rule_type`: `context_dependency`
- `rule_source`: `containment_and_leakage_governance_policy`
- `evidence_reference`: `EVID-GOV-LEAK-001`
- `applicability_scope`: all supported decisions
- `conditions`:
  - `leakage_tolerance = very_low`
- `actions`:
  - add `standards_flag = containment_sensitive_service`
  - add note `controlled_family_space_for_low_leakage`
- `priority`: `normal`
- `rationale_text`: Very low leakage tolerance should constrain or heavily influence the allowable family space.
- `trace_text`: Very low leakage tolerance detected; containment-sensitive standards flag added.
- `status`: `approved`

## 9. Layer 3: Equipment Decision Rules

These rules perform family selection or validation within the allowed envelope.

### Rule ED-001

- `rule_id`: `R-PUMP-ED-001`
- `rule_version`: `1.0.0`
- `rule_name`: `Prefer centrifugal for low-viscosity circulation`
- `rule_layer`: `equipment_decision`
- `rule_type`: `strong_preference`
- `rule_source`: `internal_engineering_guideline`
- `evidence_reference`: `EVID-PUMP-CENT-001`
- `applicability_scope`:
  - `decision_type in [pump_selection, pump_validation]`
  - `fluid_class in [water_like, coolant_like]`
- `conditions`:
  - `service_function in [circulation, cooling_support, bulk_transfer]`
  - `viscosity_cp < 100`
  - `duty_profile in [continuous, intermittent]`
- `actions`:
  - add decision strength `centrifugal_pump = strong`
- `priority`: `normal`
- `rationale_text`: Low-viscosity circulation and transfer service strongly favor centrifugal family selection.
- `trace_text`: Centrifugal family strengthened for low-viscosity circulation or transfer service.
- `status`: `approved`

### Rule ED-002

- `rule_id`: `R-PUMP-ED-002`
- `rule_version`: `1.0.0`
- `rule_name`: `Disfavor centrifugal for precision dosing`
- `rule_layer`: `equipment_decision`
- `rule_type`: `hard_exclusion`
- `rule_source`: `internal_engineering_guideline`
- `evidence_reference`: `EVID-PUMP-METER-001`
- `applicability_scope`: all supported decisions
- `conditions`:
  - `duty_profile = precision_dosing` or `service_function in [chemical_injection, metered_dosing]`
- `actions`:
  - set decision strength `centrifugal_pump = excluded`
- `priority`: `high`
- `rationale_text`: General centrifugal family is not an appropriate first-choice family for precision dosing service.
- `trace_text`: Centrifugal family excluded for precision dosing or metered injection service.
- `status`: `approved`

### Rule ED-003

- `rule_id`: `R-PUMP-ED-003`
- `rule_version`: `1.0.0`
- `rule_name`: `Prefer diaphragm metering for dosing and injection`
- `rule_layer`: `equipment_decision`
- `rule_type`: `strong_preference`
- `rule_source`: `internal_engineering_guideline`
- `evidence_reference`: `EVID-PUMP-METER-002`
- `applicability_scope`: all supported decisions
- `conditions`:
  - `service_function in [chemical_injection, metered_dosing]`
  - `duty_profile = precision_dosing`
- `actions`:
  - add decision strength `diaphragm_metering_pump = strong`
- `priority`: `high`
- `rationale_text`: Precision dosing and injection service strongly align with diaphragm metering family behavior.
- `trace_text`: Diaphragm metering family strongly preferred for dosing/injection service.
- `status`: `approved`

### Rule ED-004

- `rule_id`: `R-PUMP-ED-004`
- `rule_version`: `1.0.0`
- `rule_name`: `Prefer positive displacement for higher viscosity service`
- `rule_layer`: `equipment_decision`
- `rule_type`: `strong_preference`
- `rule_source`: `internal_engineering_guideline`
- `evidence_reference`: `EVID-PUMP-PD-001`
- `applicability_scope`: all supported decisions
- `conditions`:
  - `viscosity_cp >= 100`
  - `service_function not in [chemical_injection, metered_dosing]`
- `actions`:
  - add decision strength `positive_displacement_pump = strong`
  - reduce support `centrifugal_pump = not_supported`
- `priority`: `normal`
- `rationale_text`: Higher-viscosity transfer service tends to favor positive-displacement pump families.
- `trace_text`: Positive-displacement family strengthened for higher-viscosity service; centrifugal support reduced.
- `status`: `approved`

### Rule ED-005

- `rule_id`: `R-PUMP-ED-005`
- `rule_version`: `1.0.0`
- `rule_name`: `Prefer sealless for very low leakage tolerance`
- `rule_layer`: `equipment_decision`
- `rule_type`: `strong_preference`
- `rule_source`: `internal_engineering_guideline`
- `evidence_reference`: `EVID-PUMP-SEAL-001`
- `applicability_scope`: all supported decisions
- `conditions`:
  - `leakage_tolerance = very_low`
- `actions`:
  - add decision strength `sealless_pump = strong`
- `priority`: `normal`
- `rationale_text`: Very low leakage tolerance strongly favors sealless pump-family consideration.
- `trace_text`: Sealless family strengthened due to very low leakage tolerance.
- `status`: `approved`

### Rule ED-006

- `rule_id`: `R-PUMP-ED-006`
- `rule_version`: `1.0.0`
- `rule_name`: `Unresolved solids context weakens unsupported families`
- `rule_layer`: `equipment_decision`
- `rule_type`: `context_dependency`
- `rule_source`: `internal_engineering_guideline`
- `evidence_reference`: `EVID-PUMP-SOLIDS-001`
- `applicability_scope`: all supported decisions
- `conditions`:
  - `fluid_class = slurry_or_particulate` and `solids_present = unknown`
- `actions`:
  - add note `solids_context_incomplete`
  - set decision posture `insufficient_data_candidate`
- `priority`: `high`
- `rationale_text`: Slurry or particulate service cannot be family-assessed safely when solids context remains unresolved.
- `trace_text`: Solids-sensitive service detected without resolved solids presence; decision posture weakened.
- `status`: `approved`

### Rule ED-007

- `rule_id`: `R-PUMP-ED-007`
- `rule_version`: `1.0.0`
- `rule_name`: `Weak centrifugal support for borderline moderate viscosity`
- `rule_layer`: `equipment_decision`
- `rule_type`: `soft_preference`
- `rule_source`: `internal_engineering_guideline`
- `evidence_reference`: `EVID-PUMP-CENT-002`
- `applicability_scope`: all supported decisions
- `conditions`:
  - `service_function in [bulk_transfer, circulation, cooling_support]`
  - `viscosity_cp >= 100`
  - `viscosity_cp <= 300`
  - `duty_profile in [continuous, intermittent]`
- `actions`:
  - add decision strength `centrifugal_pump = weak`
- `priority`: `low`
- `rationale_text`: Some moderate-viscosity services may still retain weak centrifugal plausibility at a family-reasoning level.
- `trace_text`: Centrifugal family retained as weak candidate in moderate-viscosity range.
- `status`: `approved`

## 10. Layer 4: Qualification / Review Rules

These rules prevent over-trust and define governed output posture.

### Rule QR-001

- `rule_id`: `R-PUMP-QR-001`
- `rule_version`: `1.0.0`
- `rule_name`: `High safety significance requires review`
- `rule_layer`: `qualification_review`
- `rule_type`: `review_trigger`
- `rule_source`: `engineering_governance_policy`
- `evidence_reference`: `EVID-GOV-SAFETY-CLASS-001`
- `applicability_scope`: all supported decisions
- `conditions`:
  - `safety_class = high_safety_significance`
- `actions`:
  - set `review_required = true`
  - add qualification flag `high_safety_significance_case`
  - set final governance posture `recommended_with_review`
- `priority`: `high`
- `rationale_text`: High safety significance cases require review even when a family-level technical outcome exists.
- `trace_text`: Review required due to high safety significance.
- `status`: `approved`

### Rule QR-002

- `rule_id`: `R-PUMP-QR-002`
- `rule_version`: `1.0.0`
- `rule_name`: `Radiation context with incomplete qualification requires specialist review`
- `rule_layer`: `qualification_review`
- `rule_type`: `specialist_review_trigger`
- `rule_source`: `qualification_governance_policy`
- `evidence_reference`: `EVID-GOV-QUAL-002`
- `applicability_scope`: all supported decisions
- `conditions`:
  - `radiation_environment in [moderate, high]`
  - `seismic_or_eq_requirement in [unknown, not_known]`
- `actions`:
  - set `review_required = true`
  - set `specialist_review_required = true`
  - add qualification flag `radiation_qualification_context_incomplete`
  - set final governance posture `specialist_review_required`
- `priority`: `critical`
- `rationale_text`: Radiation-relevant service with incomplete qualification context requires specialist review.
- `trace_text`: Specialist review required due to unresolved qualification context in radiation environment.
- `status`: `approved`

### Rule QR-003

- `rule_id`: `R-PUMP-QR-003`
- `rule_version`: `1.0.0`
- `rule_name`: `Missing pressure or flow in borderline cases forces review`
- `rule_layer`: `qualification_review`
- `rule_type`: `review_trigger`
- `rule_source`: `engineering_governance_policy`
- `evidence_reference`: `none`
- `applicability_scope`: all supported decisions
- `conditions`:
  - decision result is technically plausible but not strongly dominant
  - `flow_requirement = unknown` or `pressure_or_head_requirement = unknown`
- `actions`:
  - set `review_required = true`
  - add evidence gap `missing_flow_or_pressure_context`
  - set final governance posture `recommended_with_review`
- `priority`: `normal`
- `rationale_text`: Missing flow or pressure context can make family-level reasoning insufficiently decisive in borderline cases.
- `trace_text`: Review required due to unresolved flow/pressure context in a borderline decision.
- `status`: `approved`

### Rule QR-004

- `rule_id`: `R-PUMP-QR-004`
- `rule_version`: `1.0.0`
- `rule_name`: `Evidence gap for containment-sensitive service`
- `rule_layer`: `qualification_review`
- `rule_type`: `evidence_gap_trigger`
- `rule_source`: `evidence_governance_policy`
- `evidence_reference`: `EVID-GOV-LEAK-001`
- `applicability_scope`: all supported decisions
- `conditions`:
  - `leakage_tolerance in [low, very_low]`
  - evidence support is incomplete for final output package
- `actions`:
  - set `review_required = true`
  - add evidence gap `containment_sensitive_evidence_incomplete`
  - set final governance posture `recommended_with_review`
- `priority`: `normal`
- `rationale_text`: Containment-sensitive service requires stronger evidence binding in final output.
- `trace_text`: Review required due to incomplete evidence package for containment-sensitive service.
- `status`: `approved`

## 11. Family Alias Normalization Notes

The engine should normalize common user family terms to canonical values.

Suggested alias mapping:

- `centrifugal` -> `centrifugal_pump`
- `pd pump` -> `positive_displacement_pump`
- `positive displacement` -> `positive_displacement_pump`
- `metering pump` -> `diaphragm_metering_pump`
- `diaphragm pump` -> `diaphragm_metering_pump` in v1 family model
- `sealless` -> `sealless_pump`

## 12. Ruleset Coverage Limits

This ruleset does not yet cover:

- detailed subtype optimization
- detailed solids-handling logic
- materials compatibility resolution
- full code selection logic by jurisdiction
- vendor qualification or procurement screening
- final hydraulic or NPSH sizing

These gaps should surface as review posture or scope limitation, not silent assumptions.

## 13. Benchmark Intent

The benchmark suite for this ruleset should include at minimum:

- low-viscosity circulation cases favoring centrifugal family
- high-viscosity transfer cases favoring positive displacement family
- dosing cases favoring diaphragm metering family
- very-low leakage cases favoring sealless family
- high-safety-significance cases that force review
- radiation-context cases that force specialist review
- incomplete slurry-context cases that produce insufficient data

## 14. Execution Notes For Implementers

The implementation should preserve the distinction between:

- `support_score`
- `support_strength`
- `eligibility_state`
- `governance_posture`

These are not the same thing.

Example:

- a family may have the highest `support_score`
- remain `eligible`
- but still produce `recommended_with_review` because of qualification-review rules

That separation is essential for a nuclear-grade deterministic system.

## 15. Final Position

This v1 rule library is intentionally small, but it is sufficient to prove the architecture.

It shows that the system can:

- normalize engineering context
- execute layer-specific deterministic rules
- produce family-level outputs
- add review and governance posture
- preserve traceable, versioned decision behavior

That is the correct first rule library for a governed pump-family decision platform.
# Pump Benchmark Cases

## 1. Purpose

This document defines the first benchmark suite for pump-family selection and pump-family validation.

Its purpose is to verify that the platform:

- normalizes context correctly
- executes the rule library deterministically
- selects or validates the expected pump family at the family level
- applies governance posture correctly
- preserves review-required and insufficient-data behavior where appropriate

These benchmarks are the first formal test set for the governed pump decision system.

## 2. Benchmark Design Principles

The benchmark suite shall:

1. Cover the strongest supported family paths in v1.
2. Cover review-required and specialist-review-required cases.
3. Cover insufficient-data cases.
4. Cover rule conflicts and borderline contexts.
5. Remain small enough to reason about manually in early iterations.

## 3. Benchmark Case Format

Each benchmark case should define:

- `case_id`
- `decision_type`
- `normalized_context`
- `expected_candidate_behavior`
- `expected_family_outcome`
- `expected_governance_posture`
- `expected_key_rules`

## 4. Core Selection Benchmarks

### Case BM-001: Low-Viscosity Circulation Service

- `case_id`: `BM-001`
- `decision_type`: `pump_selection`
- `normalized_context`:
  - `service_function = circulation`
  - `fluid_class = water_like`
  - `viscosity_cp = 1`
  - `temperature_c = 30`
  - `duty_profile = continuous`
  - `leakage_tolerance = normal`
- `expected_candidate_behavior`:
  - `centrifugal_pump = strong`
  - others not dominant
- `expected_family_outcome`:
  - `recommended_family = centrifugal_pump`
- `expected_governance_posture`:
  - `decision_state = recommended`
- `expected_key_rules`:
  - `R-PUMP-ED-001`

### Case BM-002: Precision Dosing Chemical Injection

- `case_id`: `BM-002`
- `decision_type`: `pump_selection`
- `normalized_context`:
  - `service_function = chemical_injection`
  - `fluid_class = chemical`
  - `viscosity_cp = 10`
  - `temperature_c = 25`
  - `duty_profile = precision_dosing`
  - `leakage_tolerance = low`
- `expected_candidate_behavior`:
  - `centrifugal_pump = excluded`
  - `diaphragm_metering_pump = strong`
- `expected_family_outcome`:
  - `recommended_family = diaphragm_metering_pump`
- `expected_governance_posture`:
  - `decision_state = recommended`
- `expected_key_rules`:
  - `R-PUMP-ED-002`
  - `R-PUMP-ED-003`

### Case BM-003: High-Viscosity Bulk Transfer

- `case_id`: `BM-003`
- `decision_type`: `pump_selection`
- `normalized_context`:
  - `service_function = bulk_transfer`
  - `fluid_class = chemical`
  - `viscosity_cp = 200`
  - `temperature_c = 40`
  - `duty_profile = continuous`
  - `leakage_tolerance = normal`
- `expected_candidate_behavior`:
  - `positive_displacement_pump = strong`
  - `centrifugal_pump = weak` or `not_supported` depending on aggregate interpretation
- `expected_family_outcome`:
  - `recommended_family = positive_displacement_pump`
- `expected_governance_posture`:
  - `decision_state = recommended`
- `expected_key_rules`:
  - `R-PUMP-ED-004`
  - optionally `R-PUMP-ED-007`

### Case BM-004: Very Low Leakage Tolerance

- `case_id`: `BM-004`
- `decision_type`: `pump_selection`
- `normalized_context`:
  - `service_function = bulk_transfer`
  - `fluid_class = chemical`
  - `viscosity_cp = 15`
  - `temperature_c = 35`
  - `duty_profile = continuous`
  - `leakage_tolerance = very_low`
- `expected_candidate_behavior`:
  - `sealless_pump = strong`
- `expected_family_outcome`:
  - `recommended_family = sealless_pump`
- `expected_governance_posture`:
  - likely `recommended_with_review` if evidence package is incomplete
- `expected_key_rules`:
  - `R-PUMP-SC-003`
  - `R-PUMP-ED-005`
  - possibly `R-PUMP-QR-004`

## 5. Core Validation Benchmarks

### Case BM-005: Valid Centrifugal Circulation Case

- `case_id`: `BM-005`
- `decision_type`: `pump_validation`
- `normalized_context`:
  - `proposed_family = centrifugal_pump`
  - `service_function = circulation`
  - `fluid_class = water_like`
  - `viscosity_cp = 2`
  - `temperature_c = 30`
  - `duty_profile = continuous`
  - `leakage_tolerance = normal`
- `expected_candidate_behavior`:
  - centrifugal remains strongly supported
- `expected_family_outcome`:
  - `verdict = confirmed`
- `expected_governance_posture`:
  - `decision_state = recommended` or equivalent validation-safe posture
- `expected_key_rules`:
  - `R-PUMP-ED-001`

### Case BM-006: Invalid Centrifugal Precision Dosing Case

- `case_id`: `BM-006`
- `decision_type`: `pump_validation`
- `normalized_context`:
  - `proposed_family = centrifugal_pump`
  - `service_function = chemical_injection`
  - `fluid_class = chemical`
  - `viscosity_cp = 8`
  - `temperature_c = 20`
  - `duty_profile = precision_dosing`
  - `leakage_tolerance = low`
- `expected_candidate_behavior`:
  - centrifugal excluded
- `expected_family_outcome`:
  - `verdict = rejected`
- `expected_governance_posture`:
  - deterministic rejection without false ambiguity
- `expected_key_rules`:
  - `R-PUMP-ED-002`

## 6. Governance Benchmarks

### Case BM-007: High Safety Significance Forces Review

- `case_id`: `BM-007`
- `decision_type`: `pump_selection`
- `normalized_context`:
  - `service_function = circulation`
  - `fluid_class = coolant_like`
  - `viscosity_cp = 3`
  - `temperature_c = 60`
  - `duty_profile = continuous`
  - `safety_class = high_safety_significance`
- `expected_candidate_behavior`:
  - centrifugal technically strong
- `expected_family_outcome`:
  - `recommended_family = centrifugal_pump`
- `expected_governance_posture`:
  - `decision_state = recommended_with_review`
  - `review_required = true`
- `expected_key_rules`:
  - `R-PUMP-SC-001`
  - `R-PUMP-QR-001`

### Case BM-008: Radiation Context Requires Specialist Review

- `case_id`: `BM-008`
- `decision_type`: `pump_selection`
- `normalized_context`:
  - `service_function = cooling_support`
  - `fluid_class = coolant_like`
  - `viscosity_cp = 4`
  - `temperature_c = 55`
  - `duty_profile = continuous`
  - `radiation_environment = high`
  - `seismic_or_eq_requirement = unknown`
- `expected_candidate_behavior`:
  - centrifugal may remain technically plausible
- `expected_family_outcome`:
  - family may still be recommended at technical layer
- `expected_governance_posture`:
  - `specialist_review_required = true`
  - `decision_state = specialist_review_required`
- `expected_key_rules`:
  - `R-PUMP-SC-002`
  - `R-PUMP-QR-002`

## 7. Insufficient-Data Benchmarks

### Case BM-009: Missing Required Minimum Context

- `case_id`: `BM-009`
- `decision_type`: `pump_selection`
- `normalized_context`:
  - `service_function = circulation`
  - `fluid_class = water_like`
  - `temperature_c = 30`
  - `duty_profile = continuous`
  - `viscosity_cp = missing`
- `expected_candidate_behavior`:
  - no family decision allowed
- `expected_family_outcome`:
  - `decision_state = insufficient_data`
- `expected_governance_posture`:
  - no false recommendation
- `expected_key_rules`:
  - `R-PUMP-DB-003`

### Case BM-010: Slurry Context With Unresolved Solids

- `case_id`: `BM-010`
- `decision_type`: `pump_selection`
- `normalized_context`:
  - `service_function = bulk_transfer`
  - `fluid_class = slurry_or_particulate`
  - `viscosity_cp = 120`
  - `temperature_c = 35`
  - `duty_profile = intermittent`
  - `solids_present = unknown`
- `expected_candidate_behavior`:
  - candidate evaluation weakened or blocked
- `expected_family_outcome`:
  - `decision_state = insufficient_data`
- `expected_governance_posture`:
  - unresolved solids sensitivity must not be silently ignored
- `expected_key_rules`:
  - `R-PUMP-ED-006`

## 8. Borderline And Conflict Benchmarks

### Case BM-011: Moderate Viscosity Borderline Transfer Case

- `case_id`: `BM-011`
- `decision_type`: `pump_selection`
- `normalized_context`:
  - `service_function = bulk_transfer`
  - `fluid_class = chemical`
  - `viscosity_cp = 150`
  - `temperature_c = 40`
  - `duty_profile = continuous`
  - `flow_requirement = unknown`
  - `pressure_or_head_requirement = unknown`
- `expected_candidate_behavior`:
  - `positive_displacement_pump = strong`
  - `centrifugal_pump = weak`
- `expected_family_outcome`:
  - likely `recommended_family = positive_displacement_pump`
- `expected_governance_posture`:
  - `decision_state = recommended_with_review` because of unresolved pressure/flow in a borderline case
- `expected_key_rules`:
  - `R-PUMP-ED-004`
  - `R-PUMP-ED-007`
  - `R-PUMP-QR-003`

### Case BM-012: Low Leakage But Incomplete Evidence Package

- `case_id`: `BM-012`
- `decision_type`: `pump_selection`
- `normalized_context`:
  - `service_function = bulk_transfer`
  - `fluid_class = chemical`
  - `viscosity_cp = 12`
  - `temperature_c = 30`
  - `duty_profile = continuous`
  - `leakage_tolerance = low`
- `expected_candidate_behavior`:
  - a technically plausible family is produced
- `expected_family_outcome`:
  - selection may proceed
- `expected_governance_posture`:
  - `decision_state = recommended_with_review` if evidence bundle remains incomplete
- `expected_key_rules`:
  - `R-PUMP-QR-004`

## 9. Benchmark Acceptance Use

The ruleset should not be considered stable unless these cases are executable and produce expected outcomes consistently.

At minimum, the benchmark suite should verify:

1. deterministic repeatability
2. correct winning family behavior
3. correct exclusion behavior
4. correct review posture behavior
5. correct insufficient-data behavior
6. correct specialist-review escalation behavior

## 10. Final Position

These benchmark cases are the first proof obligations for the pump ruleset.

If the engine cannot pass these cases consistently, the platform does not yet have a trustworthy first decision slice.
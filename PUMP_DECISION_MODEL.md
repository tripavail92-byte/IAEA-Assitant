# Pump Decision Model

## 1. Purpose

This document defines the first deterministic decision model for the platform.

It is intentionally focused on one narrow but valuable slice:

- pump-family selection
- pump-family validation

The model is designed for a guided assistant operating in a nuclear engineering context where users may not initially know all required design data.

This is not a final hydraulic design tool. It is a governed engineering decision-support model for structured family-level recommendation and validation.

## 2. Design Objective

The pump decision model should answer two questions safely:

1. Which pump family is most suitable for this service context?
2. Is the proposed pump family acceptable for this service context?

The model must:

- ask for missing information in a useful order
- avoid premature recommendations
- use deterministic rules for core decisions
- separate recommendation from qualification and review
- explicitly mark cases that require expert review

## 3. Decision Scope

### 3.1 Supported Decisions In V1

- `pump_selection`
- `pump_validation`

### 3.2 Decision Level

The model operates at the level of pump family, not vendor model or full detailed sizing.

### 3.3 Target Output

The model returns one of the following:

- recommended pump family
- validation verdict for a proposed family
- insufficient data status
- requires review status
- out-of-scope status

## 4. Pump Families In Scope For V1

V1 should support only a small number of family-level outcomes.

### 4.1 Recommended Initial Families

- `centrifugal_pump`
- `positive_displacement_pump`
- `diaphragm_metering_pump`
- `sealless_pump`

### 4.2 Why These Families

These families give useful coverage across common engineering distinctions:

- general process transfer
- high-viscosity or constant-flow service
- dosing and controlled injection
- low-leakage or contamination-sensitive service

### 4.3 Out Of Scope In V1

- detailed subtypes such as multistage vs single-stage optimization
- exact NPSH sizing and hydraulic sizing
- cavitation calculations
- full seal system design
- transient performance analysis
- vendor-specific selection

## 5. Nuclear-Relevant Decision Philosophy

The pump decision model must be more context-aware than a generic industrial selector.

It should consider not only fluid and duty, but also nuclear-relevant consequences such as:

- safety significance
- leakage tolerance
- contamination sensitivity
- maintainability and access constraints
- radiation environment
- qualification implications

This means the model is not only asking, "Will it move the fluid?"

It is also asking, "Is this family appropriate in this type of controlled nuclear service?"

## 6. Required Context Layers

The model should gather context in layers.

### 6.1 Layer A: Functional Context

Required questions:

- What system or service is this pump supporting?
- Is the task transfer, circulation, injection, dosing, drain, or standby support?

Why it matters:

- determines whether the service is bulk transfer, precision delivery, containment-sensitive, or safety-relevant

### 6.2 Layer B: Process Context

Required questions:

- What is the fluid or service medium?
- What is the approximate viscosity?
- What is the operating temperature?
- What is the expected flow demand?
- What is the pressure or head requirement if known?

Why it matters:

- determines physical feasibility of a pump family

### 6.3 Layer C: Service Context

Required questions:

- Is the duty continuous, intermittent, standby, or dosing?
- Is steady flow needed or precise metered flow needed?
- Are solids or particulates present?

Why it matters:

- distinguishes between broad transfer service and precise controlled-feed service

### 6.4 Layer D: Nuclear Constraint Context

Required questions when applicable:

- Is leakage tolerance low or very low?
- Is contamination control important?
- Is the pump in a radiation-exposed environment?
- Does the case have high safety significance?
- Does the case likely require environmental or seismic qualification?

Why it matters:

- distinguishes technically workable choices from context-appropriate choices

## 7. Input Model For Pump Decisions

The model should classify inputs into three groups.

### 7.1 Mandatory Inputs For Family-Level Recommendation

- `service_function`
- `fluid_class`
- `viscosity_cp`
- `temperature_c`
- `duty_profile`

### 7.2 Strongly Preferred Inputs

- `flow_requirement`
- `pressure_or_head_requirement`
- `solids_present`
- `leakage_tolerance`
- `safety_class`

### 7.3 Review-Enhancing Inputs

- `radiation_environment`
- `seismic_or_eq_requirement`
- `material_preference`
- `maintenance_access_constraint`
- `contamination_control_sensitivity`

## 8. Normalized Pump Decision Fields

To keep the model controlled, the assistant should normalize user language into a constrained set of fields.

### 8.1 `service_function`

Allowed normalized values:

- `bulk_transfer`
- `circulation`
- `cooling_support`
- `chemical_injection`
- `metered_dosing`
- `drain_transfer`
- `standby_emergency_support`

### 8.2 `fluid_class`

Allowed normalized values:

- `water_like`
- `coolant_like`
- `chemical`
- `corrosive_chemical`
- `slurry_or_particulate`
- `unknown`

### 8.3 `duty_profile`

Allowed normalized values:

- `continuous`
- `intermittent`
- `standby`
- `precision_dosing`

### 8.4 `leakage_tolerance`

Allowed normalized values:

- `normal`
- `low`
- `very_low`

### 8.5 `solids_present`

Allowed normalized values:

- `yes`
- `no`
- `unknown`

## 9. Decision Logic Structure

The pump decision model should work in five deterministic stages.

### 9.1 Stage 1: Scope And Completeness Check

The model first determines:

- whether the request is in pump scope
- whether enough information exists to continue

Possible outcomes:

- `needs_more_data`
- `out_of_scope`
- `ready_for_family_evaluation`

### 9.2 Stage 2: Hard Exclusion Rules

These rules eliminate clearly unsuitable families before scoring.

Examples:

- if `duty_profile = precision_dosing`, do not prefer a general centrifugal family as first recommendation
- if `viscosity_cp` is above a configured threshold, reduce or eliminate centrifugal preference
- if `solids_present = yes`, flag families sensitive to solids depending on rule coverage
- if `leakage_tolerance = very_low`, elevate sealless solutions and flag review if unsupported

### 9.3 Stage 3: Candidate Family Ranking

The model ranks remaining candidate families using deterministic weighted rules.

The ranking dimensions should include:

- service-function fit
- fluid-property fit
- duty-profile fit
- leakage-tolerance fit
- safety-context fit

### 9.4 Stage 4: Review And Qualification Flags

After ranking, the model applies review logic.

Examples:

- insufficient secondary context for a safety-significant case
- radiation or seismic context present but not fully covered by rules
- corrosive or contamination-sensitive case with incomplete material context

### 9.5 Stage 5: Output Packaging

The model returns:

- selected or validated family
- deterministic basis
- rules triggered
- assumptions
- warnings
- review flag
- next action

## 10. Family-Level Decision Heuristics

These are not final numeric rules, but the intended deterministic logic pattern.

### 10.1 `centrifugal_pump`

Prefer when:

- service is bulk transfer or circulation
- fluid is low-to-moderate viscosity
- flow is continuous or regular
- no strong precision dosing requirement exists

Reduce confidence when:

- viscosity is high
- precise metered delivery is required
- solids handling is significant and unsupported by current rules

### 10.2 `positive_displacement_pump`

Prefer when:

- viscosity is high
- flow must remain consistent despite pressure changes
- service is transfer of thicker or harder-to-move media

Reduce confidence when:

- service is clearly best served by high-volume circulation
- process context is incomplete for pulsation or pressure behavior

### 10.3 `diaphragm_metering_pump`

Prefer when:

- service is chemical injection or metered dosing
- controlled low-flow delivery matters more than bulk transfer
- leakage sensitivity is meaningful

Reduce confidence when:

- requested service is broad circulation or large-volume transport

### 10.4 `sealless_pump`

Prefer when:

- leakage tolerance is very low
- contamination sensitivity is high
- the service context makes seal leakage undesirable

Reduce confidence when:

- the case lacks enough context on maintainability, qualification, or service compatibility

## 11. Selection Decision Model

### 11.1 Selection Output Contract

The model should return:

- `recommended_family`
- `alternative_families_considered`
- `selection_basis`
- `rules_triggered`
- `assumptions`
- `warnings`
- `review_required`
- `next_action`

### 11.2 Selection Logic Pattern

1. Confirm request is pump-family selection.
2. Collect and normalize mandatory context.
3. Apply hard exclusions.
4. Rank candidate families.
5. Select the highest-supported family.
6. Add review flags if nuclear-specific context is incomplete.
7. Return result and rationale.

## 12. Validation Decision Model

### 12.1 Validation Output Contract

The model should return:

- `proposed_family`
- `verdict`
- `validation_basis`
- `rules_triggered`
- `assumptions`
- `warnings`
- `review_required`
- `next_action`

### 12.2 Allowed Validation Verdicts

- `confirmed`
- `conditionally_acceptable`
- `rejected`
- `insufficient_data`
- `requires_review`

### 12.3 Validation Logic Pattern

1. Confirm request is pump-family validation.
2. Normalize the proposed family.
3. Collect mandatory context.
4. Apply exclusion rules against the proposed family.
5. Determine whether the family is supported, borderline, or unsuitable.
6. Apply review rules.
7. Return verdict with deterministic basis.

## 13. Review-Required Logic For Pumps

The model should set `review_required = true` when any of the following occur:

- safety class is high and qualification context is incomplete
- leakage tolerance is low or very low and containment implications are unclear
- radiation environment exists but family qualification assumptions are incomplete
- solids, corrosive chemistry, or unusual media exceed the first ruleset confidence
- pressure or flow requirements are missing in a case where family choice may depend on them
- the family is not excluded but confidence is not strong enough for autonomous confirmation

## 14. Suggested Guided Question Order For Pumps

The assistant should ask questions in this order unless strong context is already known.

1. What is the pump supposed to do?
2. What fluid or service medium is being handled?
3. Is the service bulk transfer, circulation, or precise dosing?
4. What is the approximate viscosity?
5. What is the operating temperature?
6. Is the duty continuous, intermittent, standby, or precision dosing?
7. Is low leakage or contamination control especially important?
8. Are pressure, flow, or safety-class details known?

This question order is better than asking generic process values first because it anchors the dialogue in engineering function.

## 15. Example Selection Path

Input pattern:

- service function: `chemical_injection`
- fluid class: `chemical`
- viscosity: low
- temperature: moderate
- duty: `precision_dosing`
- leakage tolerance: `low`

Expected family tendency:

- strong preference for `diaphragm_metering_pump`
- possible review if safety-class or qualification context is missing

## 16. Example Validation Path

Input pattern:

- proposed family: `centrifugal_pump`
- service function: `circulation`
- fluid class: `water_like`
- viscosity: low
- duty: `continuous`
- leakage tolerance: `normal`

Expected verdict tendency:

- likely `confirmed`
- low review burden unless safety or qualification context elevates the case

## 17. What This Model Is Not

This model is not:

- a final hydraulic design calculator
- a seal design or materials engineering solver
- a licensing authority
- a replacement for qualification engineering
- a substitute for detailed pump sizing or procurement specification

It is a first-stage deterministic decision model for governed engineering assistance.

## 18. Immediate Next Design Tasks

The next design tasks after this model should be:

1. define the pump-family taxonomy in exact allowed values
2. define the normalized input schema
3. define explicit hard-exclusion rules
4. define the review-required thresholds
5. define the benchmark cases for each family and verdict path

## 19. Final Position

The pump decision model should be the first operational intelligence layer of the platform.

If it is designed around function, process context, nuclear constraints, and explicit review logic, it will provide a strong and trustworthy first slice for the entire system.
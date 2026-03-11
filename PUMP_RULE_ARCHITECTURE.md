# Pump Rule Architecture

## 1. Purpose

This document defines the formal rule architecture for pump-family selection and pump-family validation.

Its purpose is to turn the pump decision model into an inspectable, governed, deterministic rule system.

This architecture is designed to reflect how high-trust engineering organizations reason about decisions:

- first restrict the possible world
- then determine what is permissible
- then perform equipment reasoning within that envelope
- then apply qualification and review controls

The rule engine is therefore not a flat collection of heuristics. It is an ordered governance pipeline.

## 2. Architectural Principle

Rules shall execute in ordered governance layers, not in one flat pool.

This means:

- each rule layer has a different purpose and output contract
- later layers do not override earlier design-basis or compliance constraints
- equipment preference logic operates only within the envelope established by earlier layers
- qualification and review layers may convert a technically plausible recommendation into a governed review-required outcome
- every layer must emit traceable reasoning for audit output

## 3. Four Rule Layers

The pump rule architecture shall use four first-class layers.

### 3.1 Layer 1: Design Basis Rules

Purpose:

- restrict the possible decision world
- determine whether the request fits a known design context envelope
- identify incompatible or unsupported assumptions early

Typical inputs:

- facility type
- lifecycle phase
- system function
- service function
- safety significance if known

Typical outputs:

- allowed context envelope
- incompatible assumptions
- mandatory escalations
- design-basis envelope status

Examples:

- if the service is clearly outside supported pump-family reasoning, mark `outside_known_envelope`
- if the system function suggests a high-consequence safety role with incomplete basis context, trigger escalation

### 3.2 Layer 2: Standards / Compliance Rules

Purpose:

- determine what is permissible, controlled, or review-bound
- identify standards and qualification obligations at a family-level screening stage

Typical inputs:

- safety class
- facility and system context
- lifecycle phase
- radiation or environmental context where known

Typical outputs:

- standards flags
- compliance review requirements
- prohibited or controlled family states
- compliance envelope status

Examples:

- if safety significance is high, qualification-sensitive outputs must become review-bound
- if environmental qualification need is present but unresolved, do not allow autonomous closure

### 3.3 Layer 3: Equipment Decision Rules

Purpose:

- select or validate a pump family using deterministic engineering logic
- rank or assess families only within the envelope allowed by Layers 1 and 2

Typical inputs:

- normalized service context
- normalized process context
- leakage tolerance
- solids behavior
- any restrictions passed down from earlier layers

Typical outputs:

- family outcome
- alternatives considered
- selection or validation basis
- candidate family strengths

Examples:

- centrifugal preference for low-viscosity circulation service
- positive-displacement preference for high-viscosity service
- metering-family preference for dosing service
- sealless preference for very-low leakage tolerance

### 3.4 Layer 4: Qualification / Review Rules

Purpose:

- prevent over-trust in technically plausible outputs
- convert engineering plausibility into governed output posture

Typical inputs:

- candidate family outcome
- safety class
- radiation context
- environmental or seismic qualification context
- contamination sensitivity
- missing-field profile

Typical outputs:

- `review_required`
- `specialist_review_required`
- `conditionally_acceptable`
- `evidence_gap`
- qualification review obligations

Examples:

- if radiation environment is not low and qualification coverage is incomplete, set review required
- if safety significance is high with missing qualification context, elevate to specialist review

## 4. Rule Execution Order

The execution order shall be fixed.

1. Design Basis Rules
2. Standards / Compliance Rules
3. Equipment Decision Rules
4. Qualification / Review Rules

This order shall not be bypassed for final governed outputs.

## 5. Rule Output Contracts By Layer

Each layer must emit a structured output.

### 5.1 Design Basis Layer Output Contract

Minimum fields:

- `layer_name`
- `envelope_status`
- `rules_evaluated`
- `rules_triggered`
- `incompatible_assumptions`
- `mandatory_escalations`
- `notes`

### 5.2 Standards / Compliance Layer Output Contract

Minimum fields:

- `layer_name`
- `compliance_envelope_status`
- `rules_evaluated`
- `rules_triggered`
- `standards_flags`
- `compliance_review_requirements`
- `prohibited_families`
- `notes`

### 5.3 Equipment Decision Layer Output Contract

Minimum fields:

- `layer_name`
- `decision_mode`
- `candidate_families_considered`
- `candidate_family_assessments`
- `recommended_family` or `validation_assessment`
- `rules_evaluated`
- `rules_triggered`
- `decision_basis`
- `assumptions`

### 5.4 Qualification / Review Layer Output Contract

Minimum fields:

- `layer_name`
- `review_required`
- `specialist_review_required`
- `qualification_flags`
- `evidence_gaps`
- `rules_evaluated`
- `rules_triggered`
- `final_governance_posture`
- `notes`

## 6. Rule Schema

Every rule should be stored in a formal rule structure.

### 6.1 Required Rule Attributes

- `rule_id`
- `rule_version`
- `rule_name`
- `rule_layer`
- `rule_type`
- `rule_source`
- `applicability`
- `conditions`
- `actions`
- `priority`
- `rationale_text`
- `trace_text`
- `status`

### 6.2 Example Conceptual Rule

```text
rule_id: R-PUMP-SEL-001
rule_version: 1.0.0
rule_name: Prefer centrifugal for low-viscosity circulation
rule_layer: equipment_decision
rule_type: strong_preference
rule_source: internal_engineering_guideline
applicability: pump_selection
conditions:
  - service_function = circulation
  - fluid_class in [water_like, coolant_like]
  - viscosity_cp < 100
actions:
  - add_decision_strength(centrifugal_pump, strong)
priority: normal
rationale_text: Low-viscosity continuous circulation favors centrifugal family-level selection.
trace_text: R-PUMP-SEL-001 applied: centrifugal family strengthened for low-viscosity circulation case.
status: approved
```

## 7. Rule Types

The architecture should use explicit rule types rather than vague scoring alone.

### 7.1 Allowed Rule Types

- `hard_exclusion`
- `hard_requirement`
- `strong_preference`
- `moderate_preference`
- `soft_preference`
- `review_trigger`
- `specialist_review_trigger`
- `evidence_gap_trigger`
- `context_dependency`

### 7.2 Rule-Type Meaning

#### `hard_exclusion`

Makes a family unavailable for the current decision path.

#### `hard_requirement`

States that some condition must be satisfied before progression or autonomous completion is allowed.

#### `strong_preference`

Provides a major deterministic push toward a family.

#### `moderate_preference`

Provides a meaningful but not dominant push.

#### `soft_preference`

Provides a weak directional preference.

#### `review_trigger`

Does not change family suitability directly, but forces review posture.

#### `specialist_review_trigger`

Escalates to a stronger engineering-governance requirement.

#### `evidence_gap_trigger`

Marks that technical plausibility exists but traceable support is insufficient.

#### `context_dependency`

Marks additional required context or dependency for continued reasoning.

## 8. Decision Strength Model

The architecture should avoid vague AI-style confidence scoring.

Instead, it should use a deterministic decision-strength model.

### 8.1 Recommended Decision-Strength Levels

- `excluded`
- `strong`
- `moderate`
- `weak`
- `not_supported`

### 8.2 Aggregation Principle

The engine should aggregate family support by combining rule outcomes in a deterministic, explainable way.

A practical pattern is:

- apply hard exclusions first
- accumulate strong, moderate, and soft preferences second
- record the resulting family support state third
- apply review posture afterward

### 8.3 Tie Handling

If two or more families remain meaningfully unresolved:

- do not force a false single winner
- return one preferred family plus alternatives, or
- return `requires_review` if deterministic differentiation is insufficient

## 9. Rule Storage Model

Rules should not be embedded only as scattered conditionals in code.

The rule architecture should support a rule library organized by layer.

```text
Rule Library
├── Design Basis Rules
├── Standards Compliance Rules
├── Equipment Decision Rules
└── Qualification Review Rules
```

Each layer should support versioned rule sets.

## 10. Rule Versioning And Approval

The architecture shall support rule governance.

### 10.1 Versioning Requirements

- each rule has its own version
- each ruleset has its own version
- released decisions record the ruleset version used

### 10.2 Approval Requirements

Rules should have explicit status values such as:

- `draft`
- `review`
- `approved`
- `deprecated`
- `withdrawn`

Only approved rules should participate in production decision execution.

## 11. Execution Behavior By Decision Type

The same layered architecture supports both selection and validation, but not identically.

### 11.1 `pump_selection`

Execution intent:

- determine preferred family among candidates

Layer emphasis:

- equipment decision rules dominate after earlier governance layers permit the case

### 11.2 `pump_validation`

Execution intent:

- determine whether a proposed family remains acceptable under the normalized context

Layer emphasis:

- hard exclusions and qualification review are especially important

Validation must not behave like disguised selection.

## 12. Trace Output Model

Every rule layer must emit traceable outputs suitable for audit.

### 12.1 Minimum Trace Elements Per Rule Evaluation

- `rule_id`
- `rule_version`
- `rule_layer`
- `rule_type`
- `evaluated` boolean
- `triggered` boolean
- `condition_summary`
- `action_summary`
- `trace_text`

### 12.2 Minimum Trace Elements Per Layer

- `layer_name`
- `input_summary`
- `rules_evaluated_count`
- `rules_triggered_count`
- `layer_output_summary`
- `governance_effect`

## 13. Interaction With Context Schema

The rule architecture depends directly on the pump context schema.

Rules shall operate only on normalized schema fields.

Raw user text may inform normalization, but rules themselves should not reason over unstructured text directly.

This keeps execution deterministic and inspectable.

## 14. Interaction With Audit Record

The rule architecture must produce outputs compatible with the audit record.

The audit layer should be able to capture:

- which rules were evaluated
- which rules were triggered
- which layer changed the decision posture
- what final governance status was produced
- which assumptions and evidence gaps remained

## 15. Example Layered Outcome

Example case:

- decision type: `pump_selection`
- service function: `chemical_injection`
- fluid class: `chemical`
- duty profile: `precision_dosing`
- leakage tolerance: `low`
- safety class: `high_safety_significance`

Expected layered behavior:

1. Design Basis Layer
   - case remains within known pump-selection envelope

2. Standards / Compliance Layer
   - high-safety-significance context triggers compliance review obligations

3. Equipment Decision Layer
   - `diaphragm_metering_pump` receives strong preference
   - `centrifugal_pump` is weakened or effectively disfavored

4. Qualification / Review Layer
   - final result becomes `review_required = true`
   - recommendation remains technically meaningful but governance-bound

This is the intended architecture behavior.

## 16. What This Architecture Prevents

This architecture is specifically designed to prevent:

- flat rule-spaghetti logic
- equipment preference overriding compliance constraints
- technically plausible results appearing more authoritative than they should
- hidden reasoning that cannot be audited
- false certainty in high-consequence cases

## 17. Immediate Next Design Tasks

After this document, the next design tasks should be:

1. define the exact pump-family taxonomy and aliases
2. define initial rule examples for each of the four layers
3. define the pump audit record structure
4. define benchmark cases mapped to rule-layer behavior

## 18. Final Position

The pump rule architecture should be treated as a first-class engineering governance architecture.

It is not merely a rule engine for equipment preference. It is the ordered mechanism that turns normalized engineering context into a traceable, governed, and reviewable pump-family decision.
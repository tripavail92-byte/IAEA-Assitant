# Technical Architecture

## 1. Purpose

This document defines the technical architecture for the engineering intelligence platform, with the first implemented workflow focused on pump-family selection and pump-family validation.

Its purpose is to translate the design artifacts into an implementation architecture that is:

- deterministic
- traceable
- offline-capable
- governance-aware
- extensible beyond the first workflow

This architecture assumes the platform is being built as a governed engineering decision system rather than a generic AI assistant.

## 2. Architecture Goals

The architecture shall support the following goals:

1. Support guided multi-turn engineering dialogue.
2. Normalize user input into controlled engineering context.
3. Execute layered deterministic rule logic.
4. Bind outputs to evidence and standards references where available.
5. Preserve a complete audit and review record.
6. Support local, offline, or restricted-network deployment.
7. Keep AI usage bounded to interaction and explanation, not uncontrolled decision authority.

## 3. Architectural Style

The platform should use a layered service-oriented architecture with explicit state transitions.

The preferred style is:

- API-driven
- workflow/state-machine centered
- deterministic decision core
- retrieval and evidence support as a separate subsystem
- audit and governance as first-class services

This architecture should favor visible state and explicit contracts over hidden orchestration.

## 4. Top-Level Components

The platform should consist of the following major components.

### 4.1 Interface Layer

Responsibilities:

- receive requests from user interface or API clients
- present questions, results, review states, and audit records

Initial forms:

- REST API
- optional lightweight engineering UI later

### 4.2 Dialogue Orchestrator

Responsibilities:

- accept raw user requests
- classify supported intent
- manage session state
- determine missing required fields
- ask next-best questions
- hand off normalized context to the decision engine when minimum context is complete

### 4.3 Normalization Engine

Responsibilities:

- convert raw user language into normalized schema fields
- preserve raw values and normalization trace
- surface ambiguities and inferred assumptions

This component must operate against the formal context schema.

### 4.4 Decision Engine

Responsibilities:

- coordinate deterministic family-level decision execution
- request rule execution in fixed governance-layer order
- assemble structured family-level decision outcomes from rule execution results

This is the core engineering reasoning service.

### 4.5 Rule Execution Service

Responsibilities:

- load approved rulesets
- execute rules in fixed layer order
- initialize candidate family state
- apply deterministic aggregation logic
- resolve rule conflicts deterministically
- return traceable per-rule and per-layer execution outputs

This service isolates rule behavior from orchestration logic and should remain inspectable and testable as its own subsystem, even if early implementations keep it close to the Decision Engine.

### 4.6 Evidence Engine

Responsibilities:

- retrieve supporting standards or reference material where available
- attach evidence objects to outputs and audit records
- record evidence gaps when traceable support is incomplete

### 4.7 Governance Service

Responsibilities:

- manage rule approval status
- validate active ruleset versions
- enforce prompt/model/ruleset/corpus compatibility
- manage review-state transitions

### 4.8 Audit Service

Responsibilities:

- assemble the full decision record
- persist the audit package
- support replay, retrieval, export, and archive

### 4.9 Benchmark And Evaluation Service

Responsibilities:

- execute benchmark cases against the active ruleset
- detect regressions
- produce engineering test summaries

## 5. First Workflow Execution Flow

The first workflow should execute as follows:

1. User submits a request.
2. Interface layer forwards request to Dialogue Orchestrator.
3. Dialogue Orchestrator identifies intent and opens or updates the session.
4. Normalization Engine extracts and normalizes fields.
5. Dialogue Orchestrator checks completeness using the context schema.
6. If required fields are missing, the next question is returned.
7. If minimum context is complete, the Decision Engine invokes the Rule Execution Service.
8. Rule Execution Service runs the four rule layers in order and returns traceable outputs.
9. Evidence Engine attaches evidence objects or evidence-gap records.
10. Governance Service determines final review posture.
11. Audit Service writes the audit record.
12. Interface layer returns the structured result and explanation.

## 6. Internal Execution Pipeline

The deterministic execution path should follow this internal pipeline:

```text
Raw Request
  -> Session Initialization
  -> Intent Classification
  -> Context Normalization
  -> Completeness Check
  -> Rule Execution Service
  -> Design Basis Rules
  -> Standards / Compliance Rules
  -> Equipment Decision Rules
  -> Qualification / Review Rules
  -> Evidence Attachment
  -> Final Decision Packaging
  -> Audit Record Assembly
  -> Response Delivery
```

## 7. Canonical Runtime Data Objects

The system should use the following primary runtime objects.

### 7.1 `PumpDecisionContext`

Source:

- `PUMP_CONTEXT_SCHEMA.md`

Use:

- normalized decision input object

### 7.2 `PumpRuleLibrary`

Source:

- `PUMP_RULE_ARCHITECTURE.md`
- `PUMP_RULE_LIBRARY_V1.md`

Use:

- active ruleset for deterministic decision execution

### 7.3 `PumpDecisionResult`

Use:

- structured output produced by the decision engine and governance layer

### 7.4 `EvidenceBundle`

Use:

- structured supporting evidence attached to outputs and audit records

### 7.5 `PumpDecisionAuditRecord`

Source:

- `PUMP_AUDIT_RECORD.md`

Use:

- permanent traceable system-of-record artifact

## 8. Service Boundaries

### 8.1 Dialogue Orchestrator Boundary

Should own:

- session state
- question sequencing
- completeness determination requests

Should not own:

- family-level engineering logic
- rule storage
- final governance policy

### 8.2 Normalization Engine Boundary

Should own:

- raw-to-normalized field mapping
- normalization confidence
- trace output

Should not own:

- final family selection
- review-state decisions

### 8.3 Decision Engine Boundary

Should own:

- deterministic decision orchestration
- interaction with the Rule Execution Service
- decision packaging

Should not own:

- document retrieval
- UI behavior
- review-approval workflow persistence

### 8.4 Rule Execution Service Boundary

Should own:

- rule loading and approval-state filtering
- candidate family initialization
- fixed four-layer rule execution
- aggregation logic
- conflict resolution
- per-rule and per-layer trace generation

Should not own:

- session management
- user questioning behavior
- evidence retrieval
- final review workflow persistence

### 8.5 Evidence Engine Boundary

Should own:

- evidence retrieval
- evidence object assembly
- evidence-gap detection

Should not own:

- family selection logic
- rule prioritization

### 8.6 Governance Service Boundary

Should own:

- rule approval validation
- version compatibility checks
- review-state rules
- controlled deployment policy

Should not own:

- conversational UX
- raw text normalization

### 8.7 Audit Service Boundary

Should own:

- audit package assembly
- persistence
- archival state
- replay support

Should not own:

- live decision logic

## 9. Storage Architecture

The platform should maintain separate storage domains.

### 9.1 Transactional Storage

For:

- sessions
- normalized context snapshots
- decision results
- review states
- audit metadata

Recommended early option:

- SQLite for prototype

Recommended production option:

- PostgreSQL

### 9.2 Rule Storage

For:

- rule libraries
- ruleset versions
- approval status
- applicability metadata

This may begin as version-controlled structured files and later move to governed registry storage.

### 9.3 Evidence / Corpus Storage

For:

- standards excerpts
- document chunks
- evidence objects
- corpus metadata

Recommended options:

- filesystem plus index for prototype
- local vector or hybrid retrieval index for production

### 9.4 Archive Storage

For:

- exported decision packages
- immutable audit artifacts
- long-term retention copies

## 10. API Architecture

The first API layer should be simple and explicit.

### 10.1 Suggested Initial Endpoints

- `POST /sessions`
- `POST /sessions/{id}/messages`
- `GET /sessions/{id}`
- `GET /sessions/{id}/result`
- `GET /audit/{id}`
- `GET /health`

### 10.2 Future Endpoints

- ruleset inspection endpoints
- benchmark execution endpoints
- review workflow endpoints
- evidence inspection endpoints

## 11. State Machine Architecture

The workflow should be implemented as an explicit state machine.

### 11.1 Suggested Session States

- `new`
- `intent_detected`
- `awaiting_required_fields`
- `ready_for_decision`
- `decision_executed`
- `review_required`
- `complete`
- `archived`

### 11.2 Why State Machines Matter

They prevent hidden agent behavior and make session progression inspectable.

## 12. Decision Engine Internal Design

The Decision Engine should include these subcomponents.

### 12.1 Candidate Initializer

Responsibilities:

- initialize supported pump-family candidates
- set initial support and eligibility states

### 12.2 Layer Executor

Responsibilities:

- execute rule layers in fixed order
- stop or downgrade when earlier layers require it

### 12.3 Aggregation Module

Responsibilities:

- combine rule outcomes into support scores and support strengths
- apply conflict resolution logic

### 12.4 Governance Posture Resolver

Responsibilities:

- convert technical outcome into final decision posture
- apply review and specialist-review logic

### 12.5 Decision Packager

Responsibilities:

- assemble family outcome, assumptions, warnings, alternatives, and next actions

### 12.6 Recommended Aggregation Strategy

The initial implementation should use the deterministic aggregation strategy defined by the active ruleset.

For v1, the recommended pattern is:

- `strong_preference = +3`
- `moderate_preference = +2`
- `soft_preference = +1`
- `not_supported = -1`
- `hard_exclusion = remove candidate from eligible set`

The Decision Engine should treat this aggregation behavior as ruleset-defined behavior, not as hidden application logic.

## 13. Evidence Architecture

The Evidence Engine should not be required for the earliest deterministic core, but the architecture must support it from the beginning.

### 13.1 Evidence Sources

- standards clauses
- internal engineering guidance
- design basis documents
- qualification references
- retrieved document chunks

### 13.2 Evidence Object Requirements

- evidence identity
- source type
- source reference
- clause reference where applicable
- edition and jurisdiction where applicable
- applicability note
- summary text

### 13.3 Failure Behavior

If evidence cannot be attached where governance expects it, the final posture should reflect that through evidence-gap handling.

## 14. Review Workflow Architecture

The architecture must support engineering review as a first-class path.

### 14.1 Review States

- `not_required`
- `pending`
- `in_review`
- `approved`
- `approved_with_conditions`
- `rejected`

### 14.2 Review Data

- assigned reviewer
- review timestamp
- review outcome
- review notes
- approval signature or equivalent approval marker

## 15. Versioning Architecture

Every final decision should be bound to the following versions:

- context schema version
- decision model version
- ruleset version
- rule library version
- prompt version and hash
- engine version
- model version if AI assistance was used
- evidence corpus version

This is essential for replayability and defensible traceability.

## 16. Offline Deployment Architecture

The architecture should assume offline or restricted-network deployment is a first-class requirement.

### 16.1 Offline-Capable Components

- API service
- dialogue orchestrator
- normalization engine
- decision engine
- governance service
- audit service
- local evidence retrieval
- local model runtime if used for explanation

### 16.2 Deployment Modes

- developer local mode
- on-prem engineering mode
- restricted-network or air-gapped institutional mode

## 17. Benchmark And Regression Architecture

The platform should include a benchmark runner that executes the active ruleset against the benchmark cases.

### 17.1 Benchmark Inputs

- normalized context cases
- expected rule triggers
- expected family outcomes
- expected governance posture

### 17.2 Benchmark Outputs

- pass/fail result
- mismatched rules
- mismatched decision posture
- regression summary by ruleset version

## 18. Observability

The architecture should include minimum production observability from the beginning.

### 18.1 Minimum Metrics

- decision latency
- rule execution latency
- rule trigger counts by ruleset version
- review-required frequency
- specialist-review frequency
- evidence-gap frequency
- benchmark pass/fail trend
- session completion rate vs insufficient-data rate

### 18.2 Operational Value

These metrics help detect:

- rule regressions
- abnormal growth in review-required outcomes
- decision bottlenecks
- evidence attachment failures
- performance degradation across versions

## 19. Security And Governance Considerations

The architecture should support:

- controlled access to rules and evidence sources
- separate administrative authority for rule approval
- secure access to audit records
- protection of internal engineering references
- integrity checks for exported audit packages

## 20. Suggested Initial Project Structure

```text
docs/
  PROJECT_VISION.md
  SYSTEM_REQUIREMENTS.md
  DATA_STRATEGY.md
  DOMAIN_FOUNDATION.md
  WORKFLOW_SPEC.md
  PUMP_DECISION_MODEL.md
  PUMP_CONTEXT_SCHEMA.md
  PUMP_RULE_ARCHITECTURE.md
  PUMP_RULE_LIBRARY_V1.md
  PUMP_AUDIT_RECORD.md
  PUMP_BENCHMARK_CASES.md
  TECHNICAL_ARCHITECTURE.md

src/
  api/
  dialogue/
  normalization/
  decision/
  rule_execution/
  governance/
  evidence/
  audit/
  benchmarks/
  models/
  storage/

data/
  corpora/
  structured/
  benchmarks/
  audit_exports/
```

## 21. Implementation Order

Recommended order:

1. models and schema enforcement
2. dialogue/session state machine
3. normalization engine
4. rule execution service and decision engine
5. audit record assembly
6. benchmark runner
7. evidence integration
8. review workflow integration

## 22. Final Position

This architecture is designed to turn the current document set into a working governed engineering system.

It connects:

- dialogue
- normalization
- deterministic rules
- governance posture
- evidence binding
- audit traceability
- review workflow

If implemented in this form, the platform will not behave like a generic AI assistant. It will behave like a traceable, layered engineering decision platform built for high-trust environments.
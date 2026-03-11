# Execution Plan

## 1. Current Fresh-Start State

The workspace has been intentionally reduced to the minimum assets worth keeping:

- `PROJECT_VISION.md`
- `SYSTEM_REQUIREMENTS.md`
- `DATA_STRATEGY.md`
- `uploads/` with source PDF material
- environment-related files such as `.env`, `env.example`, and `.venv`

All legacy prototype code, generated databases, unused tests, and duplicate project trees have been removed.

This plan assumes the project will now be rebuilt deliberately from first principles.

## 2. Project Outcome

The target outcome is an offline-capable, governed engineering intelligence platform for nuclear equipment selection and validation that:

- accepts natural-language requests
- asks structured follow-up questions
- runs deterministic engineering logic
- retrieves standards and technical evidence from trusted sources
- produces explainable results
- stores a complete audit record

## 3. Build Strategy

The project should be built in layers, in this order:

1. Product and workflow definition
2. Data and document foundation
3. Deterministic engineering core
4. Guided dialogue orchestration
5. Retrieval and evidence support
6. Audit and governance
7. Evaluation and hardening
8. Delivery and deployment

## 4. Target Workspace Structure

The rebuilt project should use a clean structure like this:

```text
docs/
  PROJECT_VISION.md
  SYSTEM_REQUIREMENTS.md
  DATA_STRATEGY.md
  execution_steps.md
  WORKFLOW_SPEC.md
  TECHNICAL_ARCHITECTURE.md
  EVALUATION_PLAN.md

src/
  api/
  core/
  dialogue/
  retrieval/
  governance/
  models/
  storage/
  utils/

data/
  raw/
  processed/
  structured/
  benchmarks/
  corpora/

tests/
  unit/
  integration/
  regression/

scripts/
```

This structure should be created only when Step 3 is complete.

## 5. Step-By-Step Execution

### Step 1: Freeze The First Use Case

Actions:

- define exactly one supported workflow for version one
- make that workflow guided equipment selection and validation
- define what counts as an input, output, and acceptable result
- define the boundary of what the system will not yet do

Deliverables:

- `WORKFLOW_SPEC.md`
- list of supported intents for release one
- list of unsupported intents for release one

Goal at the end of this step:

The team can explain the first workflow in one paragraph without ambiguity.

### Step 2: Define The Canonical Data Schema

Actions:

- define the structured input schema for the first workflow
- define required fields and optional fields
- define the output schema
- define the audit record schema
- define the evidence reference schema

Deliverables:

- schema definitions in documentation
- initial Pydantic or equivalent model plan
- field glossary

Goal at the end of this step:

Every important object in the first workflow has a stable structure.

### Step 3: Create The New Project Skeleton

Actions:

- create the clean project folder structure
- initialize the source package layout
- set up the Python environment specification
- create a minimal README describing the new build direction
- create placeholder modules for each major subsystem

Deliverables:

- new source tree
- new dependency file
- minimal run entrypoint
- minimal README

Goal at the end of this step:

The project has a clean and intentional skeleton with no legacy ambiguity.

### Step 4: Build The Deterministic Decision Core

Actions:

- implement equipment taxonomy
- implement parameter validation
- implement deterministic selection logic for the first workflow
- implement deterministic validation logic for the first workflow
- implement rule tracing so triggered rules are recorded

Deliverables:

- decision engine module
- rule definitions
- deterministic selection and validation outputs

Goal at the end of this step:

The system can produce the same structured result for the same structured input every time.

### Step 5: Build The Guided Dialogue Engine

Actions:

- implement intent detection for release-one intents
- implement session state tracking
- implement required-field completion logic
- implement question ordering policy
- implement answer correction and overwrite behavior

Deliverables:

- dialogue state machine
- question policy configuration
- request and response session contract

Goal at the end of this step:

The system can collect missing engineering information through a controlled multi-turn flow.

### Step 6: Build The Audit And Provenance Layer

Actions:

- define audit record persistence
- store questions asked and answers given
- store structured inputs and structured outputs
- store prompt version, model version, ruleset version, and corpus version
- implement JSON export for complete session records

Deliverables:

- audit storage module
- export format
- retrieval endpoint or read mechanism for prior sessions

Goal at the end of this step:

Every completed decision session becomes replayable and reviewable.

### Step 7: Prepare The Initial Structured Data Assets

Actions:

- create equipment family dataset
- create process parameter field catalog
- create KPI baseline seed data if needed for the first workflow
- create compatibility or envelope tables needed by the rules
- assign versions to structured data assets

Deliverables:

- `data/structured/` contents
- versioned structured datasets
- validation scripts for structured data integrity

Goal at the end of this step:

The deterministic core is backed by explicit, governed data instead of hard-coded guesses.

### Step 8: Build The Initial Benchmark Suite

Actions:

- create valid cases
- create invalid cases
- create ambiguous cases
- create review-required cases
- create regression fixtures for expected outputs

Deliverables:

- `data/benchmarks/`
- benchmark documentation
- expected result fixtures

Goal at the end of this step:

The project has a trusted way to judge whether it is improving or regressing.

### Step 9: Build The Retrieval Foundation

Actions:

- move the PDF sources into a controlled raw-data area
- define the ingestion metadata model
- implement text extraction and chunking pipeline
- create corpus versioning rules
- build local search or vector indexing for the first corpus

Deliverables:

- ingestion scripts
- processed corpus artifacts
- searchable local corpus

Goal at the end of this step:

The system can retrieve trusted supporting references from local documents.

### Step 10: Add Evidence-Aware Explanations

Actions:

- generate human-readable explanations from structured results
- attach assumptions and warnings
- attach evidence references from local retrieval where available
- clearly separate deterministic findings from explanatory language

Deliverables:

- explanation generator
- output templates
- evidence-linked response format

Goal at the end of this step:

The system can explain its outputs without inventing unsupported technical claims.

### Step 11: Build The API Layer

Actions:

- create an API for multi-turn dialogue sessions
- create an API for submitting structured or partially structured user input
- create an API for result retrieval
- create an API for audit record lookup
- create a health endpoint and configuration endpoint where appropriate

Deliverables:

- API routes
- request and response contracts
- local run path for testing

Goal at the end of this step:

The platform can be driven programmatically and is no longer just a collection of modules.

### Step 12: Add Governance Controls

Actions:

- define prompt versioning rules
- define ruleset versioning rules
- define corpus versioning rules
- implement configuration capture for every decision session
- block unsupported runtime combinations where needed

Deliverables:

- governance configuration files
- version registry format
- runtime validation checks

Goal at the end of this step:

No important result can be produced without traceable configuration context.

### Step 13: Add Review Mode

Actions:

- define what makes a case review-required
- create a review-facing result format
- expose assumptions, warnings, and supporting evidence clearly
- prepare exportable decision packages for technical review

Deliverables:

- review result schema
- review/export templates
- review decision flags

Goal at the end of this step:

The system supports engineering accountability rather than only end-user convenience.

### Step 14: Build The Test Suite

Actions:

- implement unit tests for rules and validation
- implement integration tests for the workflow
- implement regression tests against benchmark cases
- implement safe-failure tests for missing or ambiguous input
- implement audit completeness tests

Deliverables:

- `tests/unit/`
- `tests/integration/`
- `tests/regression/`
- automated local test command

Goal at the end of this step:

The platform can prove that its first workflow is stable and reviewable.

### Step 15: Prepare Offline-Capable Runtime

Actions:

- select local model runtime for explanation and dialogue support
- select local embedding model if semantic retrieval is used
- verify the workflow works without internet dependency
- define deployment configuration for offline mode

Deliverables:

- offline runtime configuration
- local model integration
- documented offline execution path

Goal at the end of this step:

The first workflow operates in a controlled environment without cloud dependence.

### Step 16: Create The Technical Architecture Document

Actions:

- document the subsystems and interfaces
- document runtime data flow
- document storage, audit, retrieval, and governance interactions
- document offline deployment topology

Deliverables:

- `TECHNICAL_ARCHITECTURE.md`
- system diagrams
- component responsibility map

Goal at the end of this step:

The platform design is understandable to engineers, developers, and reviewers.

### Step 17: Create The Evaluation Plan

Actions:

- define evaluation metrics
- define SME review process
- define release criteria for the first workflow
- define what claims can and cannot be made after the first release

Deliverables:

- `EVALUATION_PLAN.md`
- release readiness checklist
- benchmark review protocol

Goal at the end of this step:

The project has an honest, measurable standard for success.

### Step 18: Deliver Release 0.1

Actions:

- package the first supported workflow
- validate the end-to-end path
- verify audit, explanation, and review outputs
- document known limitations
- prepare a demo script and usage example

Deliverables:

- first internal release
- demo scenario set
- limitation log

Goal at the end of this step:

The project has a real, defensible first release instead of a prototype with undefined boundaries.

## 6. Execution Discipline

Follow these working rules during implementation:

1. Do not add a second workflow before the first one is stable.
2. Do not rely on model behavior for deterministic safety-critical conclusions.
3. Do not ingest licensed or internal material without metadata and access controls.
4. Do not claim intelligence where the system only has placeholder logic.
5. Do not expand scope until benchmarked behavior is stable.

## 7. Immediate Recommended Next Move

The most productive next action is:

**Create `WORKFLOW_SPEC.md` for guided equipment selection and validation.**

That document should define:

- supported user intent
- required fields
- follow-up question logic
- output schema
- review-required conditions
- example sessions

## 8. Final Note

This plan is designed to turn ambition into execution.

The project should not try to become world-class by doing everything immediately.
It should become world-class by making the first workflow trustworthy, explainable, governed, and expandable.
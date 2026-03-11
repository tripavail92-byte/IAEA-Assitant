# IAEA Engineering Decision Platform

Offline-first governed engineering decision platform focused on pump selection and pump validation.

This repository contains a complete vertical slice of a deterministic, audit-first engineering decision system with:

- dialogue and intake handling
- normalization and context construction
- deterministic rule execution from external YAML rule libraries
- persistent SQL-backed audit records
- migration-controlled schema evolution with Alembic
- free-text and structured audit search
- JSON and PDF export packages
- operator-facing audit dashboard
- benchmark regression coverage

## Release State

This repository is the first governed platform v1 snapshot.

Current platform capabilities:

- Pump selection and pump validation workflows
- Layered governance execution:
  - Design Basis
  - Standards Compliance
  - Equipment Decision
  - Qualification Review
- YAML-based ruleset loading from [rules/pump_v1.yaml](rules/pump_v1.yaml)
- Persistent audit browsing and retrieval APIs
- Paginated, filtered, searchable audit operations UI
- Migration-backed denormalized audit search fields and PostgreSQL-ready full-text support

## Repository Layout

- [src/iaea_engineering](src/iaea_engineering): application package
- [src/iaea_engineering/api](src/iaea_engineering/api): FastAPI routes for decisions, audit, and dashboard
- [src/iaea_engineering/audit](src/iaea_engineering/audit): audit assembly, repository, export serialization
- [src/iaea_engineering/rule_execution](src/iaea_engineering/rule_execution): deterministic rule engine
- [src/iaea_engineering/ui](src/iaea_engineering/ui): dashboard HTML, CSS, and JavaScript assets
- [rules](rules): external rulesets
- [benchmarks](benchmarks): benchmark fixtures
- [migrations](migrations): Alembic revisions for schema evolution and backfill
- [tests](tests): regression coverage

## Quick Start

Install dependencies:

```bash
pip install -e .
```

Run the test suite:

```bash
python -m pytest
```

Run the application:

```bash
uvicorn iaea_engineering.main:app --reload
```

Open key interfaces:

- API health: `GET /health`
- Metrics: `GET /metrics`
- Pump decision: `POST /pump/decision`
- Audit list: `GET /audit`
- Audit detail: `GET /audit/{decision_id}`
- Audit export: `GET /audit/{decision_id}/export`
- Dashboard: `GET /dashboard/audit`

## Audit and Search

The audit subsystem supports:

- lookup by decision id
- pagination
- sorting
- date filtering
- governance posture filtering
- recommended family filtering
- free-text search over denormalized request text, rule ids, review notes, and recommended family

SQLite uses tokenized `LIKE` fallback search for local development.
PostgreSQL migrations include a `tsvector` + GIN index path for production full-text search.

## Export Package

Audit exports are available in:

- JSON
- PDF

The PDF export is formatted as an engineering decision package with structured sections for context, outcome, evidence, review status, and metadata.

## Migration Workflow

Schema changes are managed through Alembic.

Key revisions currently included:

- `001_initial_tables`
- `002_add_audit_search_fields`
- `003_add_postgres_search_vector`
- `004_backfill_audit_search_content`

## Scope

The current production scope is intentionally narrow:

- `pump_selection`
- `pump_validation`

Additional equipment classes should only be added after PostgreSQL validation, migration stability, operator feedback, and continued governance hardening.
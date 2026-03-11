from __future__ import annotations

import json
from pathlib import Path

from sqlalchemy import create_engine, inspect, text

from iaea_engineering.storage.migrations import upgrade_database


def test_alembic_upgrade_creates_audit_schema(tmp_path: Path) -> None:
    database_url = f"sqlite:///{tmp_path / 'migrations.db'}"

    upgrade_database(database_url)

    engine = create_engine(database_url, future=True)
    inspector = inspect(engine)
    audit_columns = {column["name"] for column in inspector.get_columns("audit_records")}
    tables = set(inspector.get_table_names())

    assert {"audit_records", "decision_contexts", "rule_traces", "layer_traces"}.issubset(tables)
    assert {"request_text", "rule_ids_text", "review_notes_text", "search_text"}.issubset(audit_columns)

    with engine.connect() as connection:
        version = connection.execute(text("SELECT version_num FROM alembic_version")).scalar_one()

    assert version == "004_backfill_audit_search_content"


def test_alembic_backfills_existing_audit_search_fields(tmp_path: Path) -> None:
    database_url = f"sqlite:///{tmp_path / 'backfill.db'}"
    upgrade_database(database_url, revision="001_initial_tables")

    engine = create_engine(database_url, future=True)
    with engine.begin() as connection:
        connection.execute(
            text(
                """
                INSERT INTO audit_records (
                    audit_record_id,
                    decision_id,
                    session_id,
                    object_class,
                    decision_type,
                    ruleset_version,
                    governance_posture,
                    recommended_family,
                    created_timestamp,
                    completed_timestamp,
                    record_status,
                    request_snapshot_json,
                    completeness_snapshot_json,
                    governance_layer_outputs_json,
                    decision_outcome_json,
                    evidence_bundle_json,
                    review_lifecycle_json,
                    configuration_snapshot_json,
                    archival_metadata_json
                ) VALUES (
                    :audit_record_id,
                    :decision_id,
                    :session_id,
                    :object_class,
                    :decision_type,
                    :ruleset_version,
                    :governance_posture,
                    :recommended_family,
                    :created_timestamp,
                    :completed_timestamp,
                    :record_status,
                    :request_snapshot_json,
                    :completeness_snapshot_json,
                    :governance_layer_outputs_json,
                    :decision_outcome_json,
                    :evidence_bundle_json,
                    :review_lifecycle_json,
                    :configuration_snapshot_json,
                    :archival_metadata_json
                )
                """
            ),
            {
                "audit_record_id": "audit-1",
                "decision_id": "decision-1",
                "session_id": "session-1",
                "object_class": "pump",
                "decision_type": "pump_selection",
                "ruleset_version": "1.0.0",
                "governance_posture": "review_required",
                "recommended_family": "diaphragm_metering_pump",
                "created_timestamp": "2026-03-11 00:00:00+00:00",
                "completed_timestamp": None,
                "record_status": "completed",
                "request_snapshot_json": json.dumps(
                    {
                        "raw_user_request": "Validate dosing package for boron injection.",
                        "interaction_mode": "structured",
                        "request_source": "api_client",
                        "turn_history": [],
                        "questions_asked": [],
                        "answers_given": [],
                        "missing_fields_history": [],
                    }
                ),
                "completeness_snapshot_json": json.dumps(
                    {
                        "mandatory_fields_complete": True,
                        "minimum_context_ready": True,
                        "missing_required_fields": [],
                        "decision_blocked_reason": None,
                        "missing_preferred_fields": [],
                        "review_enhancing_fields_missing": [],
                        "qualification_context_incomplete": False,
                        "design_basis_envelope_status": None,
                        "compliance_envelope_status": None,
                    }
                ),
                "governance_layer_outputs_json": json.dumps(
                    {
                        "design_basis": {
                            "layer_name": "design_basis",
                            "envelope_status": "within_known_envelope",
                            "rules_evaluated": [],
                            "rules_triggered": [],
                            "incompatible_assumptions": [],
                            "mandatory_escalations": [],
                            "notes": [],
                        },
                        "standards_compliance": {
                            "layer_name": "standards_compliance",
                            "compliance_envelope_status": "within_known_envelope",
                            "rules_evaluated": [],
                            "rules_triggered": [],
                            "standards_flags": [],
                            "compliance_review_requirements": [],
                            "prohibited_families": [],
                            "notes": [],
                        },
                        "equipment_decision": {
                            "layer_name": "equipment_decision",
                            "decision_mode": "pump_selection",
                            "candidate_families_considered": [],
                            "candidate_family_assessments": [],
                            "recommended_family": "diaphragm_metering_pump",
                            "rules_evaluated": [],
                            "rules_triggered": [],
                            "decision_basis": [],
                            "assumptions": [],
                        },
                        "qualification_review": {
                            "layer_name": "qualification_review",
                            "review_required": True,
                            "specialist_review_required": False,
                            "qualification_flags": [],
                            "evidence_gaps": [],
                            "rules_evaluated": [],
                            "rules_triggered": [],
                            "final_governance_posture": "review_required",
                            "notes": [],
                        },
                    }
                ),
                "decision_outcome_json": json.dumps(
                    {
                        "decision_state": "review_required",
                        "recommended_family": "diaphragm_metering_pump",
                        "alternative_families_considered": [],
                        "selection_basis": [],
                        "proposed_family": None,
                        "verdict": None,
                        "validation_basis": [],
                        "assumptions": [],
                        "warnings": [],
                        "next_action": "specialist review",
                        "governance_posture": "review_required",
                    }
                ),
                "evidence_bundle_json": json.dumps({"evidence_objects": [], "evidence_gaps": []}),
                "review_lifecycle_json": json.dumps(
                    {
                        "review_state": "pending",
                        "review_required": True,
                        "specialist_review_required": False,
                        "assigned_reviewer": None,
                        "review_notes": ["Containment-sensitive dosing package."],
                        "closed_timestamp": None,
                    }
                ),
                "configuration_snapshot_json": json.dumps(
                    {
                        "ruleset_version": "1.0.0",
                        "prompt_version": None,
                        "model_version": None,
                        "normalization_engine_version": None,
                        "decision_engine_version": "0.1.0",
                    }
                ),
                "archival_metadata_json": json.dumps(
                    {"archived": False, "archive_location": None, "retention_class": None}
                ),
            },
        )
        connection.execute(
            text(
                """
                INSERT INTO rule_traces (
                    audit_record_id,
                    rule_id,
                    rule_version,
                    rule_name,
                    rule_layer,
                    rule_type,
                    rule_source,
                    evaluated,
                    triggered,
                    condition_summary_json,
                    action_summary_json,
                    trace_text,
                    status
                ) VALUES (
                    :audit_record_id,
                    :rule_id,
                    :rule_version,
                    :rule_name,
                    :rule_layer,
                    :rule_type,
                    :rule_source,
                    :evaluated,
                    :triggered,
                    :condition_summary_json,
                    :action_summary_json,
                    :trace_text,
                    :status
                )
                """
            ),
            {
                "audit_record_id": "audit-1",
                "rule_id": "R-PUMP-QR-004",
                "rule_version": "1.0.0",
                "rule_name": "dosing review",
                "rule_layer": "qualification_review",
                "rule_type": "review_trigger",
                "rule_source": "rules/pump_v1.yaml",
                "evaluated": True,
                "triggered": True,
                "condition_summary_json": json.dumps([]),
                "action_summary_json": json.dumps([]),
                "trace_text": "review required",
                "status": "approved",
            },
        )

    upgrade_database(database_url)

    with engine.connect() as connection:
        row = connection.execute(
            text(
                "SELECT request_text, rule_ids_text, review_notes_text, search_text FROM audit_records WHERE audit_record_id = 'audit-1'"
            )
        ).mappings().one()

    assert row["request_text"] == "Validate dosing package for boron injection."
    assert row["rule_ids_text"] == "R-PUMP-QR-004"
    assert row["review_notes_text"] == "Containment-sensitive dosing package."
    assert "diaphragm_metering_pump" in row["search_text"]
    assert "R-PUMP-QR-004" in row["search_text"]
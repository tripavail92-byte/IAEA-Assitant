"""initial audit tables

Revision ID: 001_initial_tables
Revises:
Create Date: 2026-03-11 00:00:00
"""

from __future__ import annotations

from alembic import op
import sqlalchemy as sa


revision = "001_initial_tables"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "audit_records",
        sa.Column("audit_record_id", sa.String(), primary_key=True),
        sa.Column("decision_id", sa.String(), nullable=False),
        sa.Column("session_id", sa.String(), nullable=False),
        sa.Column("object_class", sa.String(), nullable=False),
        sa.Column("decision_type", sa.String(), nullable=False),
        sa.Column("ruleset_version", sa.String(), nullable=False),
        sa.Column("governance_posture", sa.String(), nullable=False),
        sa.Column("recommended_family", sa.String(), nullable=True),
        sa.Column("created_timestamp", sa.DateTime(timezone=True), nullable=False),
        sa.Column("completed_timestamp", sa.DateTime(timezone=True), nullable=True),
        sa.Column("record_status", sa.String(), nullable=False),
        sa.Column("request_snapshot_json", sa.JSON(), nullable=False),
        sa.Column("completeness_snapshot_json", sa.JSON(), nullable=False),
        sa.Column("governance_layer_outputs_json", sa.JSON(), nullable=False),
        sa.Column("decision_outcome_json", sa.JSON(), nullable=False),
        sa.Column("evidence_bundle_json", sa.JSON(), nullable=False),
        sa.Column("review_lifecycle_json", sa.JSON(), nullable=False),
        sa.Column("configuration_snapshot_json", sa.JSON(), nullable=False),
        sa.Column("archival_metadata_json", sa.JSON(), nullable=False),
        sa.UniqueConstraint("decision_id", name="uq_audit_records_decision_id"),
    )
    op.create_index("idx_audit_created_timestamp", "audit_records", ["created_timestamp"])
    op.create_index("idx_audit_ruleset_version", "audit_records", ["ruleset_version"])
    op.create_index("idx_audit_governance_posture", "audit_records", ["governance_posture"])
    op.create_index("idx_audit_decision_id", "audit_records", ["decision_id"])
    op.create_index("idx_audit_recommended_family", "audit_records", ["recommended_family"])

    op.create_table(
        "decision_contexts",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("audit_record_id", sa.String(), sa.ForeignKey("audit_records.audit_record_id"), nullable=False),
        sa.Column("normalized_context_json", sa.JSON(), nullable=False),
        sa.Column("normalization_trace_json", sa.JSON(), nullable=False),
        sa.UniqueConstraint("audit_record_id", name="uq_decision_contexts_audit_record_id"),
    )
    op.create_index("idx_decision_contexts_audit_record_id", "decision_contexts", ["audit_record_id"])

    op.create_table(
        "rule_traces",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("audit_record_id", sa.String(), sa.ForeignKey("audit_records.audit_record_id"), nullable=False),
        sa.Column("rule_id", sa.String(), nullable=False),
        sa.Column("rule_version", sa.String(), nullable=False),
        sa.Column("rule_name", sa.String(), nullable=False),
        sa.Column("rule_layer", sa.String(), nullable=False),
        sa.Column("rule_type", sa.String(), nullable=False),
        sa.Column("rule_source", sa.String(), nullable=False),
        sa.Column("evaluated", sa.Boolean(), nullable=False),
        sa.Column("triggered", sa.Boolean(), nullable=False),
        sa.Column("condition_summary_json", sa.JSON(), nullable=False),
        sa.Column("action_summary_json", sa.JSON(), nullable=False),
        sa.Column("trace_text", sa.String(), nullable=False),
        sa.Column("status", sa.String(), nullable=False),
    )
    op.create_index("idx_rule_traces_audit_record_id", "rule_traces", ["audit_record_id"])
    op.create_index("idx_rule_traces_rule_id", "rule_traces", ["rule_id"])

    op.create_table(
        "layer_traces",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("audit_record_id", sa.String(), sa.ForeignKey("audit_records.audit_record_id"), nullable=False),
        sa.Column("layer_name", sa.String(), nullable=False),
        sa.Column("rules_evaluated_count", sa.Integer(), nullable=False),
        sa.Column("rules_triggered_count", sa.Integer(), nullable=False),
        sa.Column("input_summary_json", sa.JSON(), nullable=False),
        sa.Column("layer_output_summary_json", sa.JSON(), nullable=False),
        sa.Column("governance_effect_json", sa.JSON(), nullable=False),
    )
    op.create_index("idx_layer_traces_audit_record_id", "layer_traces", ["audit_record_id"])


def downgrade() -> None:
    op.drop_index("idx_layer_traces_audit_record_id", table_name="layer_traces")
    op.drop_table("layer_traces")
    op.drop_index("idx_rule_traces_rule_id", table_name="rule_traces")
    op.drop_index("idx_rule_traces_audit_record_id", table_name="rule_traces")
    op.drop_table("rule_traces")
    op.drop_index("idx_decision_contexts_audit_record_id", table_name="decision_contexts")
    op.drop_table("decision_contexts")
    op.drop_index("idx_audit_recommended_family", table_name="audit_records")
    op.drop_index("idx_audit_decision_id", table_name="audit_records")
    op.drop_index("idx_audit_governance_posture", table_name="audit_records")
    op.drop_index("idx_audit_ruleset_version", table_name="audit_records")
    op.drop_index("idx_audit_created_timestamp", table_name="audit_records")
    op.drop_table("audit_records")
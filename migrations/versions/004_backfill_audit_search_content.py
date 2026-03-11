"""backfill audit search content

Revision ID: 004_backfill_audit_search_content
Revises: 003_add_postgres_search_vector
Create Date: 2026-03-11 01:00:00
"""

from __future__ import annotations

import json

from alembic import op
import sqlalchemy as sa


revision = "004_backfill_audit_search_content"
down_revision = "003_add_postgres_search_vector"
branch_labels = None
depends_on = None


audit_records = sa.table(
    "audit_records",
    sa.column("audit_record_id", sa.String()),
    sa.column("request_snapshot_json", sa.JSON()),
    sa.column("review_lifecycle_json", sa.JSON()),
    sa.column("recommended_family", sa.String()),
    sa.column("request_text", sa.String()),
    sa.column("rule_ids_text", sa.String()),
    sa.column("review_notes_text", sa.String()),
    sa.column("search_text", sa.String()),
)

rule_traces = sa.table(
    "rule_traces",
    sa.column("audit_record_id", sa.String()),
    sa.column("rule_id", sa.String()),
)


def upgrade() -> None:
    bind = op.get_bind()

    trace_rows = bind.execute(
        sa.select(rule_traces.c.audit_record_id, rule_traces.c.rule_id).order_by(rule_traces.c.audit_record_id)
    ).mappings()
    rule_ids_by_record: dict[str, list[str]] = {}
    for row in trace_rows:
        rule_ids_by_record.setdefault(row["audit_record_id"], []).append(row["rule_id"])

    record_rows = bind.execute(
        sa.select(
            audit_records.c.audit_record_id,
            audit_records.c.request_snapshot_json,
            audit_records.c.review_lifecycle_json,
            audit_records.c.recommended_family,
        )
    ).mappings()

    for row in record_rows:
        request_snapshot = _as_dict(row["request_snapshot_json"])
        review_lifecycle = _as_dict(row["review_lifecycle_json"])
        request_text = str(request_snapshot.get("raw_user_request") or "")
        review_notes = review_lifecycle.get("review_notes") or []
        review_notes_text = " ".join(str(note) for note in review_notes)
        rule_ids_text = " ".join(rule_ids_by_record.get(row["audit_record_id"], []))
        recommended_family = row["recommended_family"] or ""
        search_text = " ".join(
            part for part in [request_text, rule_ids_text, review_notes_text, recommended_family] if part
        )

        bind.execute(
            audit_records.update()
            .where(audit_records.c.audit_record_id == row["audit_record_id"])
            .values(
                request_text=request_text,
                rule_ids_text=rule_ids_text,
                review_notes_text=review_notes_text,
                search_text=search_text,
            )
        )


def downgrade() -> None:
    bind = op.get_bind()
    bind.execute(
        audit_records.update().values(
            request_text="",
            rule_ids_text="",
            review_notes_text="",
            search_text="",
        )
    )


def _as_dict(value: object) -> dict:
    if value is None:
        return {}
    if isinstance(value, dict):
        return value
    if isinstance(value, str):
        return json.loads(value)
    return dict(value)
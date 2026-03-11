"""add audit search fields

Revision ID: 002_add_audit_search_fields
Revises: 001_initial_tables
Create Date: 2026-03-11 00:10:00
"""

from __future__ import annotations

from alembic import op
import sqlalchemy as sa


revision = "002_add_audit_search_fields"
down_revision = "001_initial_tables"
branch_labels = None
depends_on = None


def upgrade() -> None:
    bind = op.get_bind()
    op.add_column("audit_records", sa.Column("request_text", sa.String(), nullable=False, server_default=""))
    op.add_column("audit_records", sa.Column("rule_ids_text", sa.String(), nullable=False, server_default=""))
    op.add_column("audit_records", sa.Column("review_notes_text", sa.String(), nullable=False, server_default=""))
    op.add_column("audit_records", sa.Column("search_text", sa.String(), nullable=False, server_default=""))
    op.create_index("idx_audit_search_text", "audit_records", ["search_text"])

    if bind.dialect.name != "sqlite":
        op.alter_column("audit_records", "request_text", server_default=None)
        op.alter_column("audit_records", "rule_ids_text", server_default=None)
        op.alter_column("audit_records", "review_notes_text", server_default=None)
        op.alter_column("audit_records", "search_text", server_default=None)


def downgrade() -> None:
    op.drop_index("idx_audit_search_text", table_name="audit_records")
    op.drop_column("audit_records", "search_text")
    op.drop_column("audit_records", "review_notes_text")
    op.drop_column("audit_records", "rule_ids_text")
    op.drop_column("audit_records", "request_text")
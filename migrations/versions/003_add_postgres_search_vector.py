"""add postgres search vector

Revision ID: 003_add_postgres_search_vector
Revises: 002_add_audit_search_fields
Create Date: 2026-03-11 00:20:00
"""

from __future__ import annotations

from alembic import op


revision = "003_add_postgres_search_vector"
down_revision = "002_add_audit_search_fields"
branch_labels = None
depends_on = None


def upgrade() -> None:
    bind = op.get_bind()
    if bind.dialect.name != "postgresql":
        return

    op.execute("ALTER TABLE audit_records ADD COLUMN search_vector tsvector")
    op.execute(
        """
        UPDATE audit_records
        SET search_vector = to_tsvector(
            'simple',
            coalesce(request_text, '') || ' ' ||
            coalesce(rule_ids_text, '') || ' ' ||
            coalesce(review_notes_text, '') || ' ' ||
            coalesce(recommended_family, '')
        )
        """
    )
    op.execute(
        """
        CREATE FUNCTION audit_records_search_vector_update() RETURNS trigger AS $$
        BEGIN
            NEW.search_vector := to_tsvector(
                'simple',
                coalesce(NEW.request_text, '') || ' ' ||
                coalesce(NEW.rule_ids_text, '') || ' ' ||
                coalesce(NEW.review_notes_text, '') || ' ' ||
                coalesce(NEW.recommended_family, '')
            );
            RETURN NEW;
        END
        $$ LANGUAGE plpgsql
        """
    )
    op.execute(
        """
        CREATE TRIGGER audit_records_search_vector_trigger
        BEFORE INSERT OR UPDATE ON audit_records
        FOR EACH ROW EXECUTE FUNCTION audit_records_search_vector_update()
        """
    )
    op.execute("CREATE INDEX idx_audit_search_gin ON audit_records USING GIN(search_vector)")


def downgrade() -> None:
    bind = op.get_bind()
    if bind.dialect.name != "postgresql":
        return

    op.execute("DROP INDEX IF EXISTS idx_audit_search_gin")
    op.execute("DROP TRIGGER IF EXISTS audit_records_search_vector_trigger ON audit_records")
    op.execute("DROP FUNCTION IF EXISTS audit_records_search_vector_update()")
    op.execute("ALTER TABLE audit_records DROP COLUMN IF EXISTS search_vector")
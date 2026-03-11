from __future__ import annotations

import os
from datetime import datetime
from typing import Protocol
from uuid import UUID

from sqlalchemy import Boolean, DateTime, ForeignKey, Index, Integer, String, and_, create_engine, func, literal_column, select
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship, sessionmaker
from sqlalchemy.types import JSON

from iaea_engineering.models.audit import ArchivalMetadata, AuditMetadata, AuditRecordSummary, AuditRecordSummaryPage, CompletenessSnapshot, ConfigurationSnapshot, EvidenceBundle, GovernanceLayerAuditOutputs, PumpDecisionAuditRecord, RequestSnapshot, ReviewLifecycle
from iaea_engineering.models.context import NormalizationTrace, PumpDecisionContext
from iaea_engineering.models.decision import DecisionOutcome
from iaea_engineering.models.enums import AuditSortField, GovernancePosture, PumpFamily, SortOrder
from iaea_engineering.storage.migrations import upgrade_database
from iaea_engineering.models.trace import RuleLayerTrace, RuleTraceEntry


class AuditRepository(Protocol):
    def save(self, record: PumpDecisionAuditRecord) -> PumpDecisionAuditRecord: ...
    def get(self, audit_record_id: UUID) -> PumpDecisionAuditRecord | None: ...
    def get_by_decision_id(self, decision_id: UUID) -> PumpDecisionAuditRecord | None: ...
    def list(
        self,
        *,
        q: str | None = None,
        ruleset_version: str | None = None,
        governance_posture: GovernancePosture | None = None,
        recommended_family: PumpFamily | None = None,
        created_after: datetime | None = None,
        created_before: datetime | None = None,
        sort_by: AuditSortField = AuditSortField.CREATED_TIMESTAMP,
        sort_order: SortOrder = SortOrder.DESC,
    ) -> list[PumpDecisionAuditRecord]: ...
    def list_summaries(
        self,
        *,
        q: str | None = None,
        ruleset_version: str | None = None,
        governance_posture: GovernancePosture | None = None,
        recommended_family: PumpFamily | None = None,
        created_after: datetime | None = None,
        created_before: datetime | None = None,
        sort_by: AuditSortField = AuditSortField.CREATED_TIMESTAMP,
        sort_order: SortOrder = SortOrder.DESC,
        page: int = 1,
        page_size: int = 20,
    ) -> AuditRecordSummaryPage: ...
    def list_all(self) -> list[PumpDecisionAuditRecord]: ...


class Base(DeclarativeBase):
    pass


class AuditRecordRow(Base):
    __tablename__ = "audit_records"
    __table_args__ = (
        Index("idx_audit_created_timestamp", "created_timestamp"),
        Index("idx_audit_ruleset_version", "ruleset_version"),
        Index("idx_audit_governance_posture", "governance_posture"),
        Index("idx_audit_decision_id", "decision_id"),
        Index("idx_audit_recommended_family", "recommended_family"),
        Index("idx_audit_search_text", "search_text"),
    )

    audit_record_id: Mapped[str] = mapped_column(String, primary_key=True)
    decision_id: Mapped[str] = mapped_column(String, unique=True)
    session_id: Mapped[str] = mapped_column(String, index=True)
    object_class: Mapped[str] = mapped_column(String)
    decision_type: Mapped[str] = mapped_column(String)
    ruleset_version: Mapped[str] = mapped_column(String)
    governance_posture: Mapped[str] = mapped_column(String)
    recommended_family: Mapped[str] = mapped_column(String, nullable=True)
    request_text: Mapped[str] = mapped_column(String)
    rule_ids_text: Mapped[str] = mapped_column(String)
    review_notes_text: Mapped[str] = mapped_column(String)
    search_text: Mapped[str] = mapped_column(String)
    created_timestamp: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    completed_timestamp: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=True)
    record_status: Mapped[str] = mapped_column(String)
    request_snapshot_json: Mapped[dict] = mapped_column(JSON)
    completeness_snapshot_json: Mapped[dict] = mapped_column(JSON)
    governance_layer_outputs_json: Mapped[dict] = mapped_column(JSON)
    decision_outcome_json: Mapped[dict] = mapped_column(JSON)
    evidence_bundle_json: Mapped[dict] = mapped_column(JSON)
    review_lifecycle_json: Mapped[dict] = mapped_column(JSON)
    configuration_snapshot_json: Mapped[dict] = mapped_column(JSON)
    archival_metadata_json: Mapped[dict] = mapped_column(JSON)

    decision_context: Mapped["DecisionContextRow"] = relationship(back_populates="audit_record", cascade="all, delete-orphan", single_parent=True)
    rule_traces: Mapped[list["RuleTraceRow"]] = relationship(back_populates="audit_record", cascade="all, delete-orphan", order_by="RuleTraceRow.id")
    layer_traces: Mapped[list["LayerTraceRow"]] = relationship(back_populates="audit_record", cascade="all, delete-orphan", order_by="LayerTraceRow.id")


class DecisionContextRow(Base):
    __tablename__ = "decision_contexts"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    audit_record_id: Mapped[str] = mapped_column(ForeignKey("audit_records.audit_record_id"), unique=True, index=True)
    normalized_context_json: Mapped[dict] = mapped_column(JSON)
    normalization_trace_json: Mapped[dict] = mapped_column(JSON)

    audit_record: Mapped[AuditRecordRow] = relationship(back_populates="decision_context")


class RuleTraceRow(Base):
    __tablename__ = "rule_traces"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    audit_record_id: Mapped[str] = mapped_column(ForeignKey("audit_records.audit_record_id"), index=True)
    rule_id: Mapped[str] = mapped_column(String, index=True)
    rule_version: Mapped[str] = mapped_column(String)
    rule_name: Mapped[str] = mapped_column(String)
    rule_layer: Mapped[str] = mapped_column(String)
    rule_type: Mapped[str] = mapped_column(String)
    rule_source: Mapped[str] = mapped_column(String)
    evaluated: Mapped[bool] = mapped_column(Boolean)
    triggered: Mapped[bool] = mapped_column(Boolean)
    condition_summary_json: Mapped[list] = mapped_column(JSON)
    action_summary_json: Mapped[list] = mapped_column(JSON)
    trace_text: Mapped[str] = mapped_column(String)
    status: Mapped[str] = mapped_column(String)

    audit_record: Mapped[AuditRecordRow] = relationship(back_populates="rule_traces")


class LayerTraceRow(Base):
    __tablename__ = "layer_traces"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    audit_record_id: Mapped[str] = mapped_column(ForeignKey("audit_records.audit_record_id"), index=True)
    layer_name: Mapped[str] = mapped_column(String)
    rules_evaluated_count: Mapped[int] = mapped_column(Integer)
    rules_triggered_count: Mapped[int] = mapped_column(Integer)
    input_summary_json: Mapped[list] = mapped_column(JSON)
    layer_output_summary_json: Mapped[list] = mapped_column(JSON)
    governance_effect_json: Mapped[list] = mapped_column(JSON)

    audit_record: Mapped[AuditRecordRow] = relationship(back_populates="layer_traces")


class SQLAuditRepository:
    def __init__(self, database_url: str | None = None, *, run_migrations: bool = True) -> None:
        self.database_url = database_url or os.getenv("IAEA_DATABASE_URL") or "sqlite:///./iaea_engineering.db"
        if run_migrations:
            upgrade_database(self.database_url)
        self.engine = create_engine(self.database_url, future=True)
        self.session_factory = sessionmaker(bind=self.engine, future=True)

    def save(self, record: PumpDecisionAuditRecord) -> PumpDecisionAuditRecord:
        with self.session_factory() as session:
            existing = session.get(AuditRecordRow, str(record.audit_metadata.audit_record_id))
            if existing is not None:
                session.delete(existing)
                session.flush()
            row = AuditRecordRow(
                audit_record_id=str(record.audit_metadata.audit_record_id),
                decision_id=str(record.audit_metadata.decision_id),
                session_id=str(record.audit_metadata.session_id),
                object_class=record.audit_metadata.object_class.value,
                decision_type=record.audit_metadata.decision_type.value,
                ruleset_version=record.configuration_snapshot.ruleset_version,
                governance_posture=record.decision_outcome.governance_posture.value,
                recommended_family=(
                    None
                    if record.decision_outcome.recommended_family is None
                    else record.decision_outcome.recommended_family.value
                ),
                request_text=record.request_snapshot.raw_user_request,
                rule_ids_text=" ".join(trace.rule_id for trace in record.rule_execution_trace),
                review_notes_text=" ".join(record.review_lifecycle.review_notes),
                search_text=self._build_search_text(record),
                created_timestamp=record.audit_metadata.created_timestamp,
                completed_timestamp=record.audit_metadata.completed_timestamp,
                record_status=record.audit_metadata.record_status.value,
                request_snapshot_json=record.request_snapshot.model_dump(mode="json"),
                completeness_snapshot_json=record.completeness_snapshot.model_dump(mode="json"),
                governance_layer_outputs_json=record.governance_layer_outputs.model_dump(mode="json"),
                decision_outcome_json=record.decision_outcome.model_dump(mode="json"),
                evidence_bundle_json=record.evidence_bundle.model_dump(mode="json"),
                review_lifecycle_json=record.review_lifecycle.model_dump(mode="json"),
                configuration_snapshot_json=record.configuration_snapshot.model_dump(mode="json"),
                archival_metadata_json=record.archival_metadata.model_dump(mode="json"),
            )
            row.decision_context = DecisionContextRow(
                normalized_context_json=record.normalized_context_snapshot.model_dump(mode="json"),
                normalization_trace_json=record.normalization_trace.model_dump(mode="json"),
            )
            row.rule_traces = [
                RuleTraceRow(
                    rule_id=trace.rule_id,
                    rule_version=trace.rule_version,
                    rule_name=trace.rule_name,
                    rule_layer=trace.rule_layer.value,
                    rule_type=trace.rule_type.value,
                    rule_source=trace.rule_source,
                    evaluated=trace.evaluated,
                    triggered=trace.triggered,
                    condition_summary_json=trace.condition_summary,
                    action_summary_json=trace.action_summary,
                    trace_text=trace.trace_text,
                    status=trace.status.value,
                )
                for trace in record.rule_execution_trace
            ]
            row.layer_traces = [
                LayerTraceRow(
                    layer_name=trace.layer_name.value,
                    rules_evaluated_count=trace.rules_evaluated_count,
                    rules_triggered_count=trace.rules_triggered_count,
                    input_summary_json=trace.input_summary,
                    layer_output_summary_json=trace.layer_output_summary,
                    governance_effect_json=trace.governance_effect,
                )
                for trace in record.layer_execution_trace
            ]
            session.add(row)
            session.commit()
        return record

    def get(self, audit_record_id: UUID) -> PumpDecisionAuditRecord | None:
        with self.session_factory() as session:
            row = session.get(AuditRecordRow, str(audit_record_id))
            return None if row is None else self._to_model(row)

    def get_by_decision_id(self, decision_id: UUID) -> PumpDecisionAuditRecord | None:
        with self.session_factory() as session:
            row = session.scalars(
                select(AuditRecordRow).where(AuditRecordRow.decision_id == str(decision_id))
            ).first()
            return None if row is None else self._to_model(row)

    def list(
        self,
        *,
        q: str | None = None,
        ruleset_version: str | None = None,
        governance_posture: GovernancePosture | None = None,
        recommended_family: PumpFamily | None = None,
        created_after: datetime | None = None,
        created_before: datetime | None = None,
        sort_by: AuditSortField = AuditSortField.CREATED_TIMESTAMP,
        sort_order: SortOrder = SortOrder.DESC,
    ) -> list[PumpDecisionAuditRecord]:
        with self.session_factory() as session:
            filters = self._build_filters(
                q=q,
                ruleset_version=ruleset_version,
                governance_posture=governance_posture,
                recommended_family=recommended_family,
                created_after=created_after,
                created_before=created_before,
            )
            statement = self._apply_sorting(
                select(AuditRecordRow).where(*filters),
                sort_by=sort_by,
                sort_order=sort_order,
            )
            rows = session.scalars(statement).all()
            return [self._to_model(row) for row in rows]

    def list_summaries(
        self,
        *,
        q: str | None = None,
        ruleset_version: str | None = None,
        governance_posture: GovernancePosture | None = None,
        recommended_family: PumpFamily | None = None,
        created_after: datetime | None = None,
        created_before: datetime | None = None,
        sort_by: AuditSortField = AuditSortField.CREATED_TIMESTAMP,
        sort_order: SortOrder = SortOrder.DESC,
        page: int = 1,
        page_size: int = 20,
    ) -> AuditRecordSummaryPage:
        with self.session_factory() as session:
            filters = self._build_filters(
                q=q,
                ruleset_version=ruleset_version,
                governance_posture=governance_posture,
                recommended_family=recommended_family,
                created_after=created_after,
                created_before=created_before,
            )
            total_count = session.scalar(select(func.count()).select_from(AuditRecordRow).where(*filters)) or 0
            offset = (page - 1) * page_size
            statement = self._apply_sorting(
                select(AuditRecordRow).where(*filters),
                sort_by=sort_by,
                sort_order=sort_order,
            )
            statement = statement.offset(offset).limit(page_size)
            rows = session.scalars(statement).all()
            total_pages = 0 if total_count == 0 else (total_count + page_size - 1) // page_size
            return AuditRecordSummaryPage(
                page=page,
                page_size=page_size,
                total_count=total_count,
                total_pages=total_pages,
                items=[self._to_summary(row) for row in rows],
            )

    def list_all(self) -> list[PumpDecisionAuditRecord]:
        return self.list()

    def _build_filters(
        self,
        *,
        q: str | None,
        ruleset_version: str | None,
        governance_posture: GovernancePosture | None,
        recommended_family: PumpFamily | None,
        created_after: datetime | None,
        created_before: datetime | None,
    ) -> list[object]:
        filters: list[object] = []
        if ruleset_version is not None:
            filters.append(AuditRecordRow.ruleset_version == ruleset_version)
        if governance_posture is not None:
            filters.append(AuditRecordRow.governance_posture == governance_posture.value)
        if recommended_family is not None:
            filters.append(AuditRecordRow.recommended_family == recommended_family.value)
        if q is not None:
            normalized_query = q.strip()
            if normalized_query:
                filters.append(self._build_search_filter(normalized_query))
        if created_after is not None:
            filters.append(AuditRecordRow.created_timestamp >= created_after)
        if created_before is not None:
            filters.append(AuditRecordRow.created_timestamp <= created_before)
        return filters

    def _build_search_filter(self, query: str):
        if self.engine.dialect.name == "postgresql":
            return literal_column("search_vector").op("@@")(
                func.plainto_tsquery("simple", query)
            )

        tokens = [token for token in query.lower().split() if token]
        return and_(*(func.lower(AuditRecordRow.search_text).like(f"%{token}%") for token in tokens))

    def _apply_sorting(
        self,
        statement,
        *,
        sort_by: AuditSortField,
        sort_order: SortOrder,
    ):
        sort_column = {
            AuditSortField.CREATED_TIMESTAMP: AuditRecordRow.created_timestamp,
            AuditSortField.RULESET_VERSION: AuditRecordRow.ruleset_version,
            AuditSortField.GOVERNANCE_POSTURE: AuditRecordRow.governance_posture,
            AuditSortField.DECISION_TYPE: AuditRecordRow.decision_type,
            AuditSortField.RECOMMENDED_FAMILY: AuditRecordRow.recommended_family,
        }[sort_by]
        ordered_column = sort_column.asc() if sort_order == SortOrder.ASC else sort_column.desc()
        return statement.order_by(ordered_column, AuditRecordRow.created_timestamp.desc())

    def _to_summary(self, row: AuditRecordRow) -> AuditRecordSummary:
        decision_outcome = row.decision_outcome_json
        review_lifecycle = row.review_lifecycle_json
        return AuditRecordSummary.model_validate(
            {
                "audit_record_id": row.audit_record_id,
                "decision_id": row.decision_id,
                "session_id": row.session_id,
                "object_class": row.object_class,
                "decision_type": row.decision_type,
                "record_status": row.record_status,
                "ruleset_version": row.ruleset_version,
                "governance_posture": row.governance_posture,
                "decision_state": decision_outcome["decision_state"],
                "recommended_family": decision_outcome.get("recommended_family"),
                "created_timestamp": row.created_timestamp,
                "completed_timestamp": row.completed_timestamp,
                "review_required": review_lifecycle["review_required"],
                "specialist_review_required": review_lifecycle["specialist_review_required"],
            }
        )

    def _build_search_text(self, record: PumpDecisionAuditRecord) -> str:
        parts = [
            record.request_snapshot.raw_user_request,
            " ".join(trace.rule_id for trace in record.rule_execution_trace),
            " ".join(record.review_lifecycle.review_notes),
        ]
        if record.decision_outcome.recommended_family is not None:
            parts.append(record.decision_outcome.recommended_family.value)
        return " ".join(part for part in parts if part)

    def _to_model(self, row: AuditRecordRow) -> PumpDecisionAuditRecord:
        return PumpDecisionAuditRecord(
            audit_metadata=AuditMetadata.model_validate(
                {
                    "audit_record_id": row.audit_record_id,
                    "decision_id": row.decision_id,
                    "session_id": row.session_id,
                    "object_class": row.object_class,
                    "decision_type": row.decision_type,
                    "created_timestamp": row.created_timestamp,
                    "completed_timestamp": row.completed_timestamp,
                    "record_status": row.record_status,
                }
            ),
            request_snapshot=RequestSnapshot.model_validate(row.request_snapshot_json),
            normalized_context_snapshot=PumpDecisionContext.model_validate(row.decision_context.normalized_context_json),
            normalization_trace=NormalizationTrace.model_validate(row.decision_context.normalization_trace_json),
            completeness_snapshot=CompletenessSnapshot.model_validate(row.completeness_snapshot_json),
            rule_execution_trace=[
                RuleTraceEntry.model_validate(
                    {
                        "rule_id": trace.rule_id,
                        "rule_version": trace.rule_version,
                        "rule_name": trace.rule_name,
                        "rule_layer": trace.rule_layer,
                        "rule_type": trace.rule_type,
                        "rule_source": trace.rule_source,
                        "evaluated": trace.evaluated,
                        "triggered": trace.triggered,
                        "condition_summary": trace.condition_summary_json,
                        "action_summary": trace.action_summary_json,
                        "trace_text": trace.trace_text,
                        "status": trace.status,
                    }
                )
                for trace in row.rule_traces
            ],
            layer_execution_trace=[
                RuleLayerTrace.model_validate(
                    {
                        "layer_name": trace.layer_name,
                        "rules_evaluated_count": trace.rules_evaluated_count,
                        "rules_triggered_count": trace.rules_triggered_count,
                        "input_summary": trace.input_summary_json,
                        "layer_output_summary": trace.layer_output_summary_json,
                        "governance_effect": trace.governance_effect_json,
                    }
                )
                for trace in row.layer_traces
            ],
            governance_layer_outputs=GovernanceLayerAuditOutputs.model_validate(row.governance_layer_outputs_json),
            decision_outcome=DecisionOutcome.model_validate(row.decision_outcome_json),
            evidence_bundle=EvidenceBundle.model_validate(row.evidence_bundle_json),
            review_lifecycle=ReviewLifecycle.model_validate(row.review_lifecycle_json),
            configuration_snapshot=ConfigurationSnapshot.model_validate(row.configuration_snapshot_json),
            archival_metadata=ArchivalMetadata.model_validate(row.archival_metadata_json),
        )
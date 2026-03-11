from __future__ import annotations

from datetime import datetime
from uuid import UUID

from iaea_engineering.models.audit import AuditRecordSummary, AuditRecordSummaryPage, PumpDecisionAuditRecord
from iaea_engineering.models.enums import AuditSortField, GovernancePosture, PumpFamily, SortOrder


class InMemoryAuditRepository:
    def __init__(self) -> None:
        self._records: dict[UUID, PumpDecisionAuditRecord] = {}

    def save(self, record: PumpDecisionAuditRecord) -> PumpDecisionAuditRecord:
        self._records[record.audit_metadata.audit_record_id] = record
        return record

    def get(self, audit_record_id: UUID) -> PumpDecisionAuditRecord | None:
        return self._records.get(audit_record_id)

    def get_by_decision_id(self, decision_id: UUID) -> PumpDecisionAuditRecord | None:
        for record in self._records.values():
            if record.audit_metadata.decision_id == decision_id:
                return record
        return None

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
        records = list(self._records.values())
        if q is not None:
            normalized_query = q.strip().lower()
            if normalized_query:
                tokens = [token for token in normalized_query.split() if token]
                records = [
                    record
                    for record in records
                    if all(token in self._search_text(record) for token in tokens)
                ]
        if ruleset_version is not None:
            records = [record for record in records if record.configuration_snapshot.ruleset_version == ruleset_version]
        if governance_posture is not None:
            records = [record for record in records if record.decision_outcome.governance_posture == governance_posture]
        if recommended_family is not None:
            records = [
                record
                for record in records
                if record.decision_outcome.recommended_family == recommended_family
            ]
        if created_after is not None:
            records = [record for record in records if record.audit_metadata.created_timestamp >= created_after]
        if created_before is not None:
            records = [record for record in records if record.audit_metadata.created_timestamp <= created_before]
        records.sort(
            key=lambda record: self._sort_value(record, sort_by),
            reverse=sort_order == SortOrder.DESC,
        )
        return records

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
        records = self.list(
            q=q,
            ruleset_version=ruleset_version,
            governance_posture=governance_posture,
            recommended_family=recommended_family,
            created_after=created_after,
            created_before=created_before,
            sort_by=sort_by,
            sort_order=sort_order,
        )
        total_count = len(records)
        offset = (page - 1) * page_size
        items = records[offset : offset + page_size]
        total_pages = 0 if total_count == 0 else (total_count + page_size - 1) // page_size
        return AuditRecordSummaryPage(
            page=page,
            page_size=page_size,
            total_count=total_count,
            total_pages=total_pages,
            items=[
                AuditRecordSummary(
                    audit_record_id=record.audit_metadata.audit_record_id,
                    decision_id=record.audit_metadata.decision_id,
                    session_id=record.audit_metadata.session_id,
                    object_class=record.audit_metadata.object_class,
                    decision_type=record.audit_metadata.decision_type,
                    record_status=record.audit_metadata.record_status,
                    ruleset_version=record.configuration_snapshot.ruleset_version,
                    governance_posture=record.decision_outcome.governance_posture,
                    decision_state=record.decision_outcome.decision_state.value,
                    recommended_family=(
                        None
                        if record.decision_outcome.recommended_family is None
                        else record.decision_outcome.recommended_family.value
                    ),
                    created_timestamp=record.audit_metadata.created_timestamp,
                    completed_timestamp=record.audit_metadata.completed_timestamp,
                    review_required=record.review_lifecycle.review_required,
                    specialist_review_required=record.review_lifecycle.specialist_review_required,
                )
                for record in items
            ],
        )

    def list_all(self) -> list[PumpDecisionAuditRecord]:
        return self.list()

    def _sort_value(self, record: PumpDecisionAuditRecord, sort_by: AuditSortField):
        if sort_by == AuditSortField.CREATED_TIMESTAMP:
            return record.audit_metadata.created_timestamp
        if sort_by == AuditSortField.RULESET_VERSION:
            return record.configuration_snapshot.ruleset_version
        if sort_by == AuditSortField.GOVERNANCE_POSTURE:
            return record.decision_outcome.governance_posture.value
        if sort_by == AuditSortField.DECISION_TYPE:
            return record.audit_metadata.decision_type.value
        return "" if record.decision_outcome.recommended_family is None else record.decision_outcome.recommended_family.value

    def _search_text(self, record: PumpDecisionAuditRecord) -> str:
        values = [
            record.request_snapshot.raw_user_request,
            " ".join(trace.rule_id for trace in record.rule_execution_trace),
            " ".join(record.review_lifecycle.review_notes),
        ]
        if record.decision_outcome.recommended_family is not None:
            values.append(record.decision_outcome.recommended_family.value)
        return " ".join(values).lower()
from __future__ import annotations

from datetime import datetime
from uuid import UUID, uuid4

from pydantic import Field

from iaea_engineering.models.base import EngineeringModel, NonEmptyStr, utc_now
from iaea_engineering.models.context import (
    DecisionCompleteness,
    GovernanceCompleteness,
    NormalizationTrace,
    PumpDecisionContext,
)
from iaea_engineering.models.decision import (
    DecisionOutcome,
    DesignBasisLayerOutput,
    EquipmentDecisionLayerOutput,
    QualificationReviewLayerOutput,
    StandardsComplianceLayerOutput,
)
from iaea_engineering.models.enums import (
    AuditRecordStatus,
    DecisionType,
    GovernancePosture,
    ObjectClass,
    ReviewState,
)
from iaea_engineering.models.trace import RuleLayerTrace, RuleTraceEntry


class AuditMetadata(EngineeringModel):
    audit_record_id: UUID = Field(default_factory=uuid4)
    decision_id: UUID
    session_id: UUID
    object_class: ObjectClass = ObjectClass.PUMP
    decision_type: DecisionType
    created_timestamp: datetime = Field(default_factory=utc_now)
    completed_timestamp: datetime | None = None
    record_status: AuditRecordStatus = AuditRecordStatus.IN_PROGRESS


class RequestSnapshot(EngineeringModel):
    raw_user_request: NonEmptyStr
    interaction_mode: str
    request_source: str
    turn_history: list[str] = Field(default_factory=list)
    questions_asked: list[str] = Field(default_factory=list)
    answers_given: list[str] = Field(default_factory=list)
    missing_fields_history: list[list[str]] = Field(default_factory=list)


class CompletenessSnapshot(EngineeringModel):
    mandatory_fields_complete: bool
    minimum_context_ready: bool
    missing_required_fields: list[str] = Field(default_factory=list)
    decision_blocked_reason: str | None = None
    missing_preferred_fields: list[str] = Field(default_factory=list)
    review_enhancing_fields_missing: list[str] = Field(default_factory=list)
    qualification_context_incomplete: bool = False
    design_basis_envelope_status: str | None = None
    compliance_envelope_status: str | None = None

    @classmethod
    def from_context(cls, decision: DecisionCompleteness, governance: GovernanceCompleteness) -> "CompletenessSnapshot":
        return cls(
            mandatory_fields_complete=decision.mandatory_fields_complete,
            minimum_context_ready=decision.minimum_context_ready,
            missing_required_fields=decision.missing_required_fields,
            decision_blocked_reason=decision.decision_blocked_reason,
            missing_preferred_fields=governance.missing_preferred_fields,
            review_enhancing_fields_missing=governance.review_enhancing_fields_missing,
            qualification_context_incomplete=governance.qualification_context_incomplete,
            design_basis_envelope_status=governance.design_basis_envelope_status,
            compliance_envelope_status=governance.compliance_envelope_status,
        )


class EvidenceObject(EngineeringModel):
    evidence_id: UUID = Field(default_factory=uuid4)
    source_document: NonEmptyStr
    citation_locator: str | None = None
    excerpt: str | None = None
    relevance_notes: list[str] = Field(default_factory=list)


class EvidenceGap(EngineeringModel):
    gap_id: UUID = Field(default_factory=uuid4)
    description: NonEmptyStr
    impact: GovernancePosture = GovernancePosture.REVIEW_REQUIRED


class EvidenceBundle(EngineeringModel):
    evidence_objects: list[EvidenceObject] = Field(default_factory=list)
    evidence_gaps: list[EvidenceGap] = Field(default_factory=list)


class ReviewLifecycle(EngineeringModel):
    review_state: ReviewState = ReviewState.NOT_REQUIRED
    review_required: bool = False
    specialist_review_required: bool = False
    assigned_reviewer: str | None = None
    review_notes: list[str] = Field(default_factory=list)
    closed_timestamp: datetime | None = None


class ConfigurationSnapshot(EngineeringModel):
    ruleset_version: NonEmptyStr
    prompt_version: str | None = None
    model_version: str | None = None
    normalization_engine_version: str | None = None
    decision_engine_version: str | None = None


class ArchivalMetadata(EngineeringModel):
    archived: bool = False
    archive_location: str | None = None
    retention_class: str | None = None


class GovernanceLayerAuditOutputs(EngineeringModel):
    design_basis: DesignBasisLayerOutput
    standards_compliance: StandardsComplianceLayerOutput
    equipment_decision: EquipmentDecisionLayerOutput
    qualification_review: QualificationReviewLayerOutput


class PumpDecisionAuditRecord(EngineeringModel):
    audit_metadata: AuditMetadata
    request_snapshot: RequestSnapshot
    normalized_context_snapshot: PumpDecisionContext
    normalization_trace: NormalizationTrace
    completeness_snapshot: CompletenessSnapshot
    rule_execution_trace: list[RuleTraceEntry] = Field(default_factory=list)
    layer_execution_trace: list[RuleLayerTrace] = Field(default_factory=list)
    governance_layer_outputs: GovernanceLayerAuditOutputs
    decision_outcome: DecisionOutcome
    evidence_bundle: EvidenceBundle = Field(default_factory=EvidenceBundle)
    review_lifecycle: ReviewLifecycle = Field(default_factory=ReviewLifecycle)
    configuration_snapshot: ConfigurationSnapshot
    archival_metadata: ArchivalMetadata = Field(default_factory=ArchivalMetadata)


class AuditRecordSummary(EngineeringModel):
    audit_record_id: UUID
    decision_id: UUID
    session_id: UUID
    object_class: ObjectClass
    decision_type: DecisionType
    record_status: AuditRecordStatus
    ruleset_version: NonEmptyStr
    governance_posture: GovernancePosture
    decision_state: str
    recommended_family: str | None = None
    created_timestamp: datetime
    completed_timestamp: datetime | None = None
    review_required: bool = False
    specialist_review_required: bool = False


class AuditRecordSummaryPage(EngineeringModel):
    page: int = Field(ge=1)
    page_size: int = Field(ge=1)
    total_count: int = Field(ge=0)
    total_pages: int = Field(ge=0)
    items: list[AuditRecordSummary] = Field(default_factory=list)


class AuditExportPackage(EngineeringModel):
    export_format: NonEmptyStr = "json"
    exported_at: datetime = Field(default_factory=utc_now)
    record: PumpDecisionAuditRecord

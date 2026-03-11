from __future__ import annotations

from iaea_engineering.models.audit import (
    ArchivalMetadata,
    AuditMetadata,
    CompletenessSnapshot,
    ConfigurationSnapshot,
    EvidenceBundle,
    EvidenceObject,
    GovernanceLayerAuditOutputs,
    PumpDecisionAuditRecord,
    RequestSnapshot,
    ReviewLifecycle,
)
from iaea_engineering.models.context import PumpDecisionContext
from iaea_engineering.models.decision import PumpDecisionResult
from iaea_engineering.models.enums import AuditRecordStatus, GovernancePosture, ReviewState
from iaea_engineering.models.session import SessionMetadata


class AuditAssembler:
    def __init__(
        self,
        *,
        normalization_engine_version: str = "0.1.0",
        model_version: str | None = None,
        prompt_version: str | None = None,
    ) -> None:
        self.normalization_engine_version = normalization_engine_version
        self.model_version = model_version
        self.prompt_version = prompt_version

    def assemble(
        self,
        *,
        context: PumpDecisionContext,
        result: PumpDecisionResult,
        session_metadata: SessionMetadata,
    ) -> PumpDecisionAuditRecord:
        governance_posture = result.decision_outcome.governance_posture
        review_state = self._review_state_for_posture(governance_posture)
        record_status = self._record_status_for_posture(governance_posture)

        evidence_objects = [
            EvidenceObject(
                source_document=evidence_reference,
                relevance_notes=["Triggered evidence reference captured from executed ruleset."],
            )
            for evidence_reference in result.evidence_references
            if evidence_reference and evidence_reference != "none"
        ]

        return PumpDecisionAuditRecord(
            audit_metadata=AuditMetadata(
                decision_id=result.decision_id,
                session_id=result.session_id,
                decision_type=result.decision_type,
                completed_timestamp=result.completed_timestamp,
                record_status=record_status,
            ),
            request_snapshot=RequestSnapshot(
                raw_user_request=context.request_context.raw_user_request,
                interaction_mode=context.request_context.interaction_mode.value,
                request_source=context.request_context.request_source.value,
                turn_history=session_metadata.turn_history,
                questions_asked=session_metadata.questions_asked,
                answers_given=session_metadata.answers_given,
                missing_fields_history=session_metadata.missing_fields_history,
            ),
            normalized_context_snapshot=context,
            normalization_trace=context.normalization_trace,
            completeness_snapshot=CompletenessSnapshot.from_context(
                context.decision_completeness,
                context.governance_completeness,
            ),
            rule_execution_trace=result.rule_execution_trace,
            layer_execution_trace=result.layer_execution_trace,
            governance_layer_outputs=GovernanceLayerAuditOutputs(
                design_basis=result.governance_layer_outputs.design_basis,
                standards_compliance=result.governance_layer_outputs.standards_compliance,
                equipment_decision=result.governance_layer_outputs.equipment_decision,
                qualification_review=result.governance_layer_outputs.qualification_review,
            ),
            decision_outcome=result.decision_outcome,
            evidence_bundle=EvidenceBundle(evidence_objects=evidence_objects),
            review_lifecycle=ReviewLifecycle(
                review_state=review_state,
                review_required=governance_posture in {
                    GovernancePosture.REVIEW_REQUIRED,
                    GovernancePosture.SPECIALIST_REVIEW_REQUIRED,
                },
                specialist_review_required=governance_posture == GovernancePosture.SPECIALIST_REVIEW_REQUIRED,
            ),
            configuration_snapshot=ConfigurationSnapshot(
                ruleset_version=result.ruleset_version,
                prompt_version=self.prompt_version,
                model_version=self.model_version,
                normalization_engine_version=self.normalization_engine_version,
                decision_engine_version=result.decision_engine_version,
            ),
            archival_metadata=ArchivalMetadata(),
        )

    def _review_state_for_posture(self, posture: GovernancePosture) -> ReviewState:
        if posture in {GovernancePosture.REVIEW_REQUIRED, GovernancePosture.SPECIALIST_REVIEW_REQUIRED}:
            return ReviewState.PENDING
        return ReviewState.NOT_REQUIRED

    def _record_status_for_posture(self, posture: GovernancePosture) -> AuditRecordStatus:
        if posture in {GovernancePosture.REVIEW_REQUIRED, GovernancePosture.SPECIALIST_REVIEW_REQUIRED}:
            return AuditRecordStatus.REVIEW_PENDING
        return AuditRecordStatus.COMPLETED
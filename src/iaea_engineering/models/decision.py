from __future__ import annotations

from datetime import datetime
from uuid import UUID, uuid4

from pydantic import Field, model_validator

from iaea_engineering.models.base import EngineeringModel, NonEmptyStr, utc_now
from iaea_engineering.models.context import PumpDecisionContext
from iaea_engineering.models.enums import (
    DecisionState,
    DecisionType,
    EnvelopeStatus,
    GovernancePosture,
    ObjectClass,
    PumpFamily,
    RuleLayer,
    SupportStrength,
    ValidationVerdict,
)
from iaea_engineering.models.trace import RuleLayerTrace, RuleTraceEntry


class CandidateFamilyAssessment(EngineeringModel):
    family: PumpFamily
    eligible: bool = True
    excluded: bool = False
    support_score: int = 0
    support_strength: SupportStrength = SupportStrength.NONE
    triggered_rules: list[str] = Field(default_factory=list)
    blocked_reasons: list[str] = Field(default_factory=list)
    notes: list[str] = Field(default_factory=list)


class DesignBasisLayerOutput(EngineeringModel):
    layer_name: RuleLayer = RuleLayer.DESIGN_BASIS
    envelope_status: EnvelopeStatus = EnvelopeStatus.WITHIN_KNOWN_ENVELOPE
    rules_evaluated: list[str] = Field(default_factory=list)
    rules_triggered: list[str] = Field(default_factory=list)
    incompatible_assumptions: list[str] = Field(default_factory=list)
    mandatory_escalations: list[str] = Field(default_factory=list)
    notes: list[str] = Field(default_factory=list)


class StandardsComplianceLayerOutput(EngineeringModel):
    layer_name: RuleLayer = RuleLayer.STANDARDS_COMPLIANCE
    compliance_envelope_status: EnvelopeStatus = EnvelopeStatus.WITHIN_KNOWN_ENVELOPE
    rules_evaluated: list[str] = Field(default_factory=list)
    rules_triggered: list[str] = Field(default_factory=list)
    standards_flags: list[str] = Field(default_factory=list)
    compliance_review_requirements: list[str] = Field(default_factory=list)
    prohibited_families: list[PumpFamily] = Field(default_factory=list)
    notes: list[str] = Field(default_factory=list)


class EquipmentDecisionLayerOutput(EngineeringModel):
    layer_name: RuleLayer = RuleLayer.EQUIPMENT_DECISION
    decision_mode: DecisionType
    candidate_families_considered: list[PumpFamily] = Field(default_factory=list)
    candidate_family_assessments: list[CandidateFamilyAssessment] = Field(default_factory=list)
    recommended_family: PumpFamily | None = None
    validation_assessment: ValidationVerdict | None = None
    rules_evaluated: list[str] = Field(default_factory=list)
    rules_triggered: list[str] = Field(default_factory=list)
    decision_basis: list[str] = Field(default_factory=list)
    assumptions: list[str] = Field(default_factory=list)

    @model_validator(mode="after")
    def ensure_mode_specific_output(self) -> "EquipmentDecisionLayerOutput":
        if self.decision_mode == DecisionType.PUMP_SELECTION and self.recommended_family is None:
            raise ValueError("recommended_family is required for pump selection output")
        if self.decision_mode == DecisionType.PUMP_VALIDATION and self.validation_assessment is None:
            raise ValueError("validation_assessment is required for pump validation output")
        return self


class QualificationReviewLayerOutput(EngineeringModel):
    layer_name: RuleLayer = RuleLayer.QUALIFICATION_REVIEW
    review_required: bool = False
    specialist_review_required: bool = False
    qualification_flags: list[str] = Field(default_factory=list)
    evidence_gaps: list[str] = Field(default_factory=list)
    rules_evaluated: list[str] = Field(default_factory=list)
    rules_triggered: list[str] = Field(default_factory=list)
    final_governance_posture: GovernancePosture = GovernancePosture.AUTONOMOUS
    notes: list[str] = Field(default_factory=list)


class DecisionOutcome(EngineeringModel):
    decision_state: DecisionState
    recommended_family: PumpFamily | None = None
    alternative_families_considered: list[PumpFamily] = Field(default_factory=list)
    selection_basis: list[str] = Field(default_factory=list)
    proposed_family: PumpFamily | None = None
    verdict: ValidationVerdict | None = None
    validation_basis: list[str] = Field(default_factory=list)
    assumptions: list[str] = Field(default_factory=list)
    warnings: list[str] = Field(default_factory=list)
    next_action: NonEmptyStr | None = None
    governance_posture: GovernancePosture = GovernancePosture.AUTONOMOUS


class GovernanceLayerOutputs(EngineeringModel):
    design_basis: DesignBasisLayerOutput
    standards_compliance: StandardsComplianceLayerOutput
    equipment_decision: EquipmentDecisionLayerOutput
    qualification_review: QualificationReviewLayerOutput


class PumpDecisionResult(EngineeringModel):
    decision_id: UUID = Field(default_factory=uuid4)
    session_id: UUID
    object_class: ObjectClass = ObjectClass.PUMP
    decision_type: DecisionType
    ruleset_version: NonEmptyStr
    decision_engine_version: NonEmptyStr
    evidence_references: list[str] = Field(default_factory=list)
    created_timestamp: datetime = Field(default_factory=utc_now)
    completed_timestamp: datetime | None = None
    context: PumpDecisionContext
    governance_layer_outputs: GovernanceLayerOutputs
    rule_execution_trace: list[RuleTraceEntry] = Field(default_factory=list)
    layer_execution_trace: list[RuleLayerTrace] = Field(default_factory=list)
    rules_triggered: list[str] = Field(default_factory=list)
    decision_outcome: DecisionOutcome

    @model_validator(mode="after")
    def validate_session_consistency(self) -> "PumpDecisionResult":
        if self.session_id != self.context.request_context.session_id:
            raise ValueError("session_id must match context.request_context.session_id")
        return self

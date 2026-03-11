from __future__ import annotations

from datetime import UTC, datetime
from time import perf_counter

from iaea_engineering.models.context import PumpDecisionContext
from iaea_engineering.models.decision import (
    DecisionOutcome,
    DesignBasisLayerOutput,
    EquipmentDecisionLayerOutput,
    GovernanceLayerOutputs,
    PumpDecisionResult,
    QualificationReviewLayerOutput,
    StandardsComplianceLayerOutput,
)
from iaea_engineering.models.enums import DecisionState, DecisionType, EnvelopeStatus, GovernancePosture, PumpFamily, RuleLayer, ValidationVerdict
from iaea_engineering.rule_execution.aggregation import finalize_candidate_assessments
from iaea_engineering.rule_execution.candidate_initializer import initialize_candidates
from iaea_engineering.rule_execution.conflict_resolution import choose_recommended_family, ranked_candidates
from iaea_engineering.rule_execution.layer_executor import LayerExecutor
from iaea_engineering.rule_execution.models import ExecutionArtifacts, RuleSet
from iaea_engineering.rule_execution.rule_loader import load_pump_rule_library_v1


class RuleExecutionEngine:
    def __init__(self, ruleset: RuleSet | None = None) -> None:
        self.ruleset = ruleset or load_pump_rule_library_v1()
        self.layer_executor = LayerExecutor()

    def execute(self, context: PumpDecisionContext) -> PumpDecisionResult:
        started_at = perf_counter()
        artifacts = ExecutionArtifacts(candidates=initialize_candidates(self.ruleset.supported_families))

        for layer in (
            RuleLayer.DESIGN_BASIS,
            RuleLayer.STANDARDS_COMPLIANCE,
            RuleLayer.EQUIPMENT_DECISION,
            RuleLayer.QUALIFICATION_REVIEW,
        ):
            layer_rules = [rule for rule in self.ruleset.rules if rule.rule_layer == layer]
            self.layer_executor.execute_layer(layer=layer, context=context, rules=layer_rules, artifacts=artifacts)

        candidate_assessments = ranked_candidates(finalize_candidate_assessments(artifacts.candidates))
        recommended_family, alternatives = choose_recommended_family(candidate_assessments)
        evidence_references = list(
            dict.fromkeys(
                rule.evidence_reference
                for rule in self.ruleset.rules
                if rule.evidence_reference and rule.evidence_reference != "none"
                and any(trace.rule_id == rule.rule_id and trace.triggered for trace in artifacts.rule_trace)
            )
        )
        decision_outcome = self._build_decision_outcome(
            context=context,
            artifacts=artifacts,
            recommended_family=recommended_family,
            alternatives=alternatives,
        )
        decision_outcome.warnings.append(f"rule_execution_latency_ms={round((perf_counter() - started_at) * 1000, 3)}")

        governance_outputs = self._build_governance_layer_outputs(
            context=context,
            artifacts=artifacts,
            candidate_assessments=candidate_assessments,
            recommended_family=recommended_family,
            decision_outcome=decision_outcome,
        )

        completed_timestamp = datetime.now(UTC)
        return PumpDecisionResult(
            session_id=context.request_context.session_id,
            decision_type=context.decision_context.decision_type,
            ruleset_version=self.ruleset.ruleset_version,
            decision_engine_version="0.1.0",
            evidence_references=evidence_references,
            created_timestamp=completed_timestamp,
            completed_timestamp=completed_timestamp,
            context=context,
            governance_layer_outputs=governance_outputs,
            rule_execution_trace=artifacts.rule_trace,
            layer_execution_trace=artifacts.layer_trace,
            rules_triggered=[trace.rule_id for trace in artifacts.rule_trace if trace.triggered],
            decision_outcome=decision_outcome,
        )

    def _build_decision_outcome(
        self,
        *,
        context: PumpDecisionContext,
        artifacts: ExecutionArtifacts,
        recommended_family: PumpFamily | None,
        alternatives: list[PumpFamily],
    ) -> DecisionOutcome:
        if artifacts.outside_known_envelope:
            return DecisionOutcome(
                decision_state=DecisionState.BLOCKED,
                warnings=["Request falls outside the supported v1 envelope."],
                next_action="Refine the request to the supported pump-family decision scope.",
                governance_posture=GovernancePosture.BLOCKED,
            )

        if artifacts.insufficient_data:
            return DecisionOutcome(
                decision_state=DecisionState.INSUFFICIENT_DATA,
                warnings=list(dict.fromkeys(artifacts.warnings)),
                assumptions=list(dict.fromkeys(artifacts.assumptions)),
                next_action="Provide the missing engineering context to continue the decision.",
                governance_posture=GovernancePosture.BLOCKED,
            )

        posture = GovernancePosture.AUTONOMOUS
        state = DecisionState.COMPLETE
        if artifacts.specialist_review_required:
            posture = GovernancePosture.SPECIALIST_REVIEW_REQUIRED
            state = DecisionState.REVIEW_REQUIRED
        elif artifacts.review_required:
            posture = GovernancePosture.REVIEW_REQUIRED
            state = DecisionState.REVIEW_REQUIRED

        if context.decision_context.decision_type == DecisionType.PUMP_SELECTION:
            return DecisionOutcome(
                decision_state=state,
                recommended_family=recommended_family,
                alternative_families_considered=alternatives,
                selection_basis=[trace.trace_text for trace in artifacts.rule_trace if trace.triggered and trace.rule_layer == RuleLayer.EQUIPMENT_DECISION],
                assumptions=list(dict.fromkeys(artifacts.assumptions)),
                warnings=list(dict.fromkeys(artifacts.warnings)),
                next_action=self._next_action_for_posture(posture),
                governance_posture=posture,
            )

        proposed_family = context.decision_context.proposed_family
        candidate = artifacts.candidates[proposed_family] if proposed_family is not None else None
        if candidate is None:
            verdict = ValidationVerdict.REVIEW_REQUIRED
        elif candidate.excluded:
            verdict = ValidationVerdict.NOT_ACCEPTABLE
        elif posture != GovernancePosture.AUTONOMOUS:
            verdict = ValidationVerdict.REVIEW_REQUIRED
        else:
            verdict = ValidationVerdict.ACCEPTABLE

        return DecisionOutcome(
            decision_state=state,
            proposed_family=proposed_family,
            verdict=verdict,
            validation_basis=[trace.trace_text for trace in artifacts.rule_trace if trace.triggered],
            assumptions=list(dict.fromkeys(artifacts.assumptions)),
            warnings=list(dict.fromkeys(artifacts.warnings)),
            next_action=self._next_action_for_posture(posture),
            governance_posture=posture,
        )

    def _build_governance_layer_outputs(
        self,
        *,
        context: PumpDecisionContext,
        artifacts: ExecutionArtifacts,
        candidate_assessments,
        recommended_family: PumpFamily | None,
        decision_outcome: DecisionOutcome,
    ) -> GovernanceLayerOutputs:
        rules_by_layer = self._triggered_rules_by_layer(artifacts)

        design_basis_output = DesignBasisLayerOutput(
            envelope_status=(
                EnvelopeStatus.OUTSIDE_KNOWN_ENVELOPE
                if artifacts.outside_known_envelope
                else EnvelopeStatus.REVIEW_BOUND if any("system_context_missing" in warning for warning in artifacts.warnings)
                else EnvelopeStatus.WITHIN_KNOWN_ENVELOPE
            ),
            rules_evaluated=self._evaluated_rule_ids(artifacts, RuleLayer.DESIGN_BASIS),
            rules_triggered=rules_by_layer[RuleLayer.DESIGN_BASIS],
            incompatible_assumptions=[],
            mandatory_escalations=[warning for warning in artifacts.warnings if "scope" in warning or "unsupported" in warning],
            notes=[warning for warning in artifacts.warnings if warning == "system_context_missing"],
        )

        standards_output = StandardsComplianceLayerOutput(
            compliance_envelope_status=(
                EnvelopeStatus.REVIEW_BOUND if artifacts.review_required or artifacts.specialist_review_required else EnvelopeStatus.WITHIN_KNOWN_ENVELOPE
            ),
            rules_evaluated=self._evaluated_rule_ids(artifacts, RuleLayer.STANDARDS_COMPLIANCE),
            rules_triggered=rules_by_layer[RuleLayer.STANDARDS_COMPLIANCE],
            standards_flags=[warning for warning in artifacts.warnings if "containment_sensitive_service" in warning],
            compliance_review_requirements=[note for note in artifacts.governance_notes if note.startswith("compliance_review:")],
            prohibited_families=[candidate.family for candidate in candidate_assessments if candidate.excluded],
            notes=[note for note in artifacts.governance_notes if note.startswith("standards_note:")],
        )

        equipment_output = EquipmentDecisionLayerOutput(
            decision_mode=context.decision_context.decision_type,
            candidate_families_considered=[candidate.family for candidate in candidate_assessments],
            candidate_family_assessments=candidate_assessments,
            recommended_family=recommended_family if context.decision_context.decision_type == DecisionType.PUMP_SELECTION else None,
            validation_assessment=(
                decision_outcome.verdict if context.decision_context.decision_type == DecisionType.PUMP_VALIDATION else None
            ),
            rules_evaluated=self._evaluated_rule_ids(artifacts, RuleLayer.EQUIPMENT_DECISION),
            rules_triggered=rules_by_layer[RuleLayer.EQUIPMENT_DECISION],
            decision_basis=decision_outcome.selection_basis or decision_outcome.validation_basis,
            assumptions=decision_outcome.assumptions,
        )

        qualification_output = QualificationReviewLayerOutput(
            review_required=artifacts.review_required,
            specialist_review_required=artifacts.specialist_review_required,
            qualification_flags=[note for note in artifacts.governance_notes if note.startswith("qualification_flag:")],
            evidence_gaps=artifacts.evidence_gaps,
            rules_evaluated=self._evaluated_rule_ids(artifacts, RuleLayer.QUALIFICATION_REVIEW),
            rules_triggered=rules_by_layer[RuleLayer.QUALIFICATION_REVIEW],
            final_governance_posture=decision_outcome.governance_posture,
            notes=[note for note in artifacts.governance_notes if note.startswith("qualification_note:")],
        )

        return GovernanceLayerOutputs(
            design_basis=design_basis_output,
            standards_compliance=standards_output,
            equipment_decision=equipment_output,
            qualification_review=qualification_output,
        )

    def _evaluated_rule_ids(self, artifacts: ExecutionArtifacts, layer: RuleLayer) -> list[str]:
        return [trace.rule_id for trace in artifacts.rule_trace if trace.rule_layer == layer]

    def _triggered_rules_by_layer(self, artifacts: ExecutionArtifacts) -> dict[RuleLayer, list[str]]:
        return {
            layer: [trace.rule_id for trace in artifacts.rule_trace if trace.rule_layer == layer and trace.triggered]
            for layer in RuleLayer
        }

    def _next_action_for_posture(self, posture: GovernancePosture) -> str:
        if posture == GovernancePosture.SPECIALIST_REVIEW_REQUIRED:
            return "Route this case to specialist engineering review with qualification context."
        if posture == GovernancePosture.REVIEW_REQUIRED:
            return "Route this case to engineering review before accepting the outcome."
        return "Proceed to audit assembly for the governed decision record."

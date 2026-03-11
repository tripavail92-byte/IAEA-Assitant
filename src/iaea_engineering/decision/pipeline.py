from __future__ import annotations

from dataclasses import dataclass
from time import perf_counter

from iaea_engineering.audit.assembler import AuditAssembler
from iaea_engineering.audit.repository import AuditRepository, SQLAuditRepository
from iaea_engineering.dialogue.service import DialogueSessionService
from iaea_engineering.models.audit import PumpDecisionAuditRecord
from iaea_engineering.models.context import PumpDecisionContext
from iaea_engineering.models.decision import PumpDecisionResult
from iaea_engineering.models.enums import DecisionType, InteractionMode, MessageRole, SessionState
from iaea_engineering.models.intake import PartialPumpDecisionInput
from iaea_engineering.models.session import DialogueSession, SessionMessage
from iaea_engineering.normalization.context_builder import build_pump_decision_context
from iaea_engineering.normalization.pump import KeywordIntentClassifier, PumpInputNormalizer, PumpQuestionPolicy
from iaea_engineering.observability.metrics import PipelineMetricsCollector
from iaea_engineering.rule_execution.engine import RuleExecutionEngine


@dataclass(frozen=True)
class DecisionPipelineOutcome:
    session: DialogueSession
    context: PumpDecisionContext | None
    result: PumpDecisionResult | None
    audit_record: PumpDecisionAuditRecord | None


class PumpDecisionPipeline:
    def __init__(
        self,
        *,
        dialogue_service: DialogueSessionService | None = None,
        rule_engine: RuleExecutionEngine | None = None,
        audit_assembler: AuditAssembler | None = None,
        audit_repository: AuditRepository | None = None,
        metrics_collector: PipelineMetricsCollector | None = None,
    ) -> None:
        self.dialogue_service = dialogue_service or DialogueSessionService(
            intent_classifier=KeywordIntentClassifier(),
            input_normalizer=PumpInputNormalizer(),
            question_policy=PumpQuestionPolicy(),
        )
        self.rule_engine = rule_engine or RuleExecutionEngine()
        self.audit_assembler = audit_assembler or AuditAssembler()
        self.audit_repository = audit_repository or SQLAuditRepository()
        self.metrics_collector = metrics_collector or PipelineMetricsCollector()

    def run_from_message(self, message: str) -> DecisionPipelineOutcome:
        session = self.dialogue_service.create_session()
        session = self.dialogue_service.process_user_message(session, message, interaction_mode=InteractionMode.NATURAL_LANGUAGE)
        if not session.progress.ready_for_decision or session.progress.decision_type is None:
            return DecisionPipelineOutcome(session=session, context=None, result=None, audit_record=None)

        context = build_pump_decision_context(
            raw_user_request=message,
            session_id=session.session_id,
            decision_type=session.progress.decision_type,
            intake=session.current_input,
            field_traces=session.normalization_traces,
            interaction_mode=InteractionMode.NATURAL_LANGUAGE,
        )
        return self._execute_and_assemble(session=session, context=context)

    def run_from_structured_intake(
        self,
        *,
        decision_type: DecisionType,
        intake: PartialPumpDecisionInput,
        raw_user_request: str | None = None,
    ) -> DecisionPipelineOutcome:
        session = self.dialogue_service.create_session()
        message_text = raw_user_request or "structured pump decision request"
        session.messages.append(SessionMessage(role=MessageRole.USER, content=message_text))
        missing_required_fields = intake.missing_required_fields(decision_type)
        session.missing_fields_history.append(list(missing_required_fields))
        session.current_input = intake
        session.progress.decision_type = decision_type
        session.progress.missing_required_fields = missing_required_fields
        session.progress.ready_for_decision = not missing_required_fields
        session.state = SessionState.READY_FOR_DECISION if not missing_required_fields else SessionState.AWAITING_REQUIRED_FIELDS

        if missing_required_fields:
            return DecisionPipelineOutcome(session=session, context=None, result=None, audit_record=None)

        context = build_pump_decision_context(
            raw_user_request=message_text,
            session_id=session.session_id,
            decision_type=decision_type,
            intake=intake,
            field_traces=session.normalization_traces,
            interaction_mode=InteractionMode.STRUCTURED,
        )
        return self._execute_and_assemble(session=session, context=context)

    def _execute_and_assemble(self, *, session: DialogueSession, context: PumpDecisionContext) -> DecisionPipelineOutcome:
        started_at = perf_counter()
        result = self.rule_engine.execute(context)
        session.state = SessionState.DECISION_EXECUTED
        audit_record = self.audit_assembler.assemble(
            context=context,
            result=result,
            session_metadata=session.to_metadata(),
        )
        self.audit_repository.save(audit_record)
        self.metrics_collector.record_decision(latency_ms=(perf_counter() - started_at) * 1000, result=result)
        return DecisionPipelineOutcome(session=session, context=context, result=result, audit_record=audit_record)
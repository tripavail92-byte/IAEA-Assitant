from __future__ import annotations

from iaea_engineering.audit.assembler import AuditAssembler
from iaea_engineering.models.context import (
    DecisionCompleteness,
    DecisionContext,
    ProcessContext,
    PumpDecisionContext,
    RequestContext,
    ServiceContext,
)
from iaea_engineering.models.enums import DecisionType, DutyProfile, FluidClass, MessageRole, ServiceFunction
from iaea_engineering.models.session import DialogueSession, SessionMessage
from iaea_engineering.rule_execution.engine import RuleExecutionEngine


def test_audit_assembler_creates_replayable_record() -> None:
    context = PumpDecisionContext(
        request_context=RequestContext(raw_user_request="Select a pump for coolant circulation at 30 C and 1 cP."),
        decision_context=DecisionContext(decision_type=DecisionType.PUMP_SELECTION),
        service_context=ServiceContext(
            service_function=ServiceFunction.CIRCULATION,
            duty_profile=DutyProfile.CONTINUOUS,
        ),
        process_context=ProcessContext(
            fluid_description_raw="coolant",
            fluid_class=FluidClass.COOLANT_LIKE,
            viscosity_cp=1.0,
            temperature_c=30.0,
        ),
        decision_completeness=DecisionCompleteness(
            mandatory_fields_complete=True,
            minimum_context_ready=True,
            missing_required_fields=[],
        ),
    )
    session = DialogueSession(session_id=context.request_context.session_id)
    session.messages.append(SessionMessage(role=MessageRole.USER, content=context.request_context.raw_user_request))
    session.missing_fields_history.append([])

    result = RuleExecutionEngine().execute(context)
    record = AuditAssembler().assemble(context=context, result=result, session_metadata=session.to_metadata())

    assert record.audit_metadata.decision_id == result.decision_id
    assert record.request_snapshot.raw_user_request == context.request_context.raw_user_request
    assert record.request_snapshot.missing_fields_history == [[]]
    assert record.configuration_snapshot.ruleset_version == "1.0.0"
    assert record.configuration_snapshot.decision_engine_version == "0.1.0"
    assert "R-PUMP-ED-001" in [trace.rule_id for trace in record.rule_execution_trace if trace.triggered]
    assert record.layer_execution_trace

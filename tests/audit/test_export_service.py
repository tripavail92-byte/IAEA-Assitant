from __future__ import annotations

from iaea_engineering.audit.assembler import AuditAssembler
from iaea_engineering.audit.export_service import AuditExportSerializer
from iaea_engineering.models.context import DecisionCompleteness, DecisionContext, ProcessContext, PumpDecisionContext, RequestContext, ServiceContext
from iaea_engineering.models.enums import DecisionType, DutyProfile, FluidClass, MessageRole, ServiceFunction
from iaea_engineering.models.session import DialogueSession, SessionMessage
from iaea_engineering.rule_execution.engine import RuleExecutionEngine


def test_pdf_export_contains_structured_sections() -> None:
    context = PumpDecisionContext(
        request_context=RequestContext(raw_user_request="Select a pump for coolant circulation at 30 C and 1 cP."),
        decision_context=DecisionContext(decision_type=DecisionType.PUMP_SELECTION),
        service_context=ServiceContext(service_function=ServiceFunction.CIRCULATION, duty_profile=DutyProfile.CONTINUOUS),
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

    artifact = AuditExportSerializer().serialize_pdf(record)

    assert artifact.media_type == "application/pdf"
    assert artifact.content.startswith(b"%PDF")
    assert b"Engineering Decision Package" in artifact.content
    assert b"Normalized Engineering Context" in artifact.content
    assert b"Decision Outcome" in artifact.content
    assert b"Rule Trace Summary" in artifact.content
    assert b"Evidence Section" in artifact.content
    assert b"Metadata Footer" in artifact.content
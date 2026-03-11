from __future__ import annotations

from datetime import UTC, datetime, timedelta
from pathlib import Path

from iaea_engineering.audit.assembler import AuditAssembler
from iaea_engineering.audit.repository import SQLAuditRepository
from iaea_engineering.models.context import DecisionCompleteness, DecisionContext, ProcessContext, PumpDecisionContext, RequestContext, ServiceContext
from iaea_engineering.models.enums import AuditSortField, DecisionType, DutyProfile, FluidClass, GovernancePosture, LeakageTolerance, PumpFamily, ServiceFunction, SortOrder
from iaea_engineering.models.session import DialogueSession
from iaea_engineering.rule_execution.engine import RuleExecutionEngine


def test_sql_repository_round_trips_audit_record(tmp_path: Path) -> None:
    repository = SQLAuditRepository(database_url=f"sqlite:///{tmp_path / 'audit.db'}")

    record = _build_record(
        service_function=ServiceFunction.CIRCULATION,
        fluid_class=FluidClass.COOLANT_LIKE,
        viscosity_cp=1.0,
        temperature_c=30.0,
        duty_profile=DutyProfile.CONTINUOUS,
    )

    repository.save(record)
    stored = repository.get(record.audit_metadata.audit_record_id)

    assert stored is not None
    assert stored.audit_metadata.audit_record_id == record.audit_metadata.audit_record_id
    assert stored.decision_outcome.recommended_family == record.decision_outcome.recommended_family
    assert stored.rule_execution_trace


def test_sql_repository_supports_decision_and_filter_queries(tmp_path: Path) -> None:
    repository = SQLAuditRepository(database_url=f"sqlite:///{tmp_path / 'audit_filters.db'}")

    autonomous_record = _build_record(
        service_function=ServiceFunction.CIRCULATION,
        fluid_class=FluidClass.COOLANT_LIKE,
        viscosity_cp=1.0,
        temperature_c=30.0,
        duty_profile=DutyProfile.CONTINUOUS,
    )
    review_record = _build_record(
        service_function=ServiceFunction.CHEMICAL_INJECTION,
        fluid_class=FluidClass.CHEMICAL,
        viscosity_cp=10.0,
        temperature_c=25.0,
        duty_profile=DutyProfile.PRECISION_DOSING,
        leakage_tolerance=LeakageTolerance.LOW,
    )

    repository.save(autonomous_record)
    repository.save(review_record)

    stored = repository.get_by_decision_id(review_record.audit_metadata.decision_id)
    review_filtered = repository.list(governance_posture=GovernancePosture.REVIEW_REQUIRED)
    version_filtered = repository.list(ruleset_version="1.0.0")
    summary_page = repository.list_summaries(page=1, page_size=1)

    assert stored is not None
    assert stored.audit_metadata.decision_id == review_record.audit_metadata.decision_id
    assert [record.audit_metadata.decision_id for record in review_filtered] == [review_record.audit_metadata.decision_id]
    assert {record.audit_metadata.decision_id for record in version_filtered} == {
        autonomous_record.audit_metadata.decision_id,
        review_record.audit_metadata.decision_id,
    }
    assert summary_page.total_count == 2
    assert summary_page.total_pages == 2
    assert summary_page.page == 1
    assert summary_page.page_size == 1
    assert len(summary_page.items) == 1
    assert summary_page.items[0].decision_id in {
        autonomous_record.audit_metadata.decision_id,
        review_record.audit_metadata.decision_id,
    }


def test_sql_repository_supports_sorting_and_time_filters(tmp_path: Path) -> None:
    repository = SQLAuditRepository(database_url=f"sqlite:///{tmp_path / 'audit_sorting.db'}")

    older_record = _build_record(
        service_function=ServiceFunction.CIRCULATION,
        fluid_class=FluidClass.COOLANT_LIKE,
        viscosity_cp=1.0,
        temperature_c=30.0,
        duty_profile=DutyProfile.CONTINUOUS,
        created_timestamp=datetime(2026, 3, 1, 9, 0, tzinfo=UTC),
    )
    newer_record = _build_record(
        service_function=ServiceFunction.BULK_TRANSFER,
        fluid_class=FluidClass.CHEMICAL,
        viscosity_cp=120.0,
        temperature_c=35.0,
        duty_profile=DutyProfile.CONTINUOUS,
        created_timestamp=datetime(2026, 3, 5, 18, 0, tzinfo=UTC),
    )

    repository.save(older_record)
    repository.save(newer_record)

    ascending = repository.list_summaries(
        sort_by=AuditSortField.CREATED_TIMESTAMP,
        sort_order=SortOrder.ASC,
    )
    filtered = repository.list_summaries(
        recommended_family=PumpFamily.POSITIVE_DISPLACEMENT,
        created_after=datetime(2026, 3, 4, 0, 0, tzinfo=UTC),
    )

    assert [item.decision_id for item in ascending.items] == [
        older_record.audit_metadata.decision_id,
        newer_record.audit_metadata.decision_id,
    ]
    assert [item.decision_id for item in filtered.items] == [newer_record.audit_metadata.decision_id]


def test_sql_repository_supports_free_text_search(tmp_path: Path) -> None:
    repository = SQLAuditRepository(database_url=f"sqlite:///{tmp_path / 'audit_search.db'}")

    circulation_record = _build_record(
        service_function=ServiceFunction.CIRCULATION,
        fluid_class=FluidClass.COOLANT_LIKE,
        viscosity_cp=1.0,
        temperature_c=30.0,
        duty_profile=DutyProfile.CONTINUOUS,
        raw_user_request="Select a circulation pump for coolant service.",
    )
    review_record = _build_record(
        service_function=ServiceFunction.CHEMICAL_INJECTION,
        fluid_class=FluidClass.CHEMICAL,
        viscosity_cp=10.0,
        temperature_c=25.0,
        duty_profile=DutyProfile.PRECISION_DOSING,
        leakage_tolerance=LeakageTolerance.LOW,
        raw_user_request="Validate a dosing train for boron injection.",
        review_notes=["Specialist review required for containment-sensitive dosing service."],
    )

    repository.save(circulation_record)
    repository.save(review_record)

    by_request = repository.list_summaries(q="coolant circulation")
    by_rule = repository.list_summaries(q="R-PUMP-ED-002 boron")
    by_review_note = repository.list_summaries(q="containment-sensitive")

    assert [item.decision_id for item in by_request.items] == [circulation_record.audit_metadata.decision_id]
    assert [item.decision_id for item in by_rule.items] == [review_record.audit_metadata.decision_id]
    assert [item.decision_id for item in by_review_note.items] == [review_record.audit_metadata.decision_id]


def _build_record(
    *,
    service_function: ServiceFunction,
    fluid_class: FluidClass,
    viscosity_cp: float,
    temperature_c: float,
    duty_profile: DutyProfile,
    leakage_tolerance: LeakageTolerance = LeakageTolerance.NORMAL,
    created_timestamp: datetime | None = None,
    raw_user_request: str = "Select a pump for coolant circulation at 30 C and 1 cP.",
    review_notes: list[str] | None = None,
):
    context = PumpDecisionContext(
        request_context=RequestContext(raw_user_request=raw_user_request),
        decision_context=DecisionContext(decision_type=DecisionType.PUMP_SELECTION),
        service_context=ServiceContext(service_function=service_function, duty_profile=duty_profile),
        process_context=ProcessContext(
            fluid_description_raw=fluid_class.value,
            fluid_class=fluid_class,
            viscosity_cp=viscosity_cp,
            temperature_c=temperature_c,
        ),
        nuclear_constraint_context={"leakage_tolerance": leakage_tolerance},
        decision_completeness=DecisionCompleteness(mandatory_fields_complete=True, minimum_context_ready=True, missing_required_fields=[]),
    )
    result = RuleExecutionEngine().execute(context)
    session = DialogueSession(session_id=context.request_context.session_id)
    record = AuditAssembler().assemble(context=context, result=result, session_metadata=session.to_metadata())
    if created_timestamp is not None:
        record.audit_metadata.created_timestamp = created_timestamp
    if review_notes is not None:
        record.review_lifecycle.review_notes = review_notes
        record.review_lifecycle.review_required = True
    return record

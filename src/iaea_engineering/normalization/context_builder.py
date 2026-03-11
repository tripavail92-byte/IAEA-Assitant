from __future__ import annotations

from iaea_engineering.models.context import (
    DecisionCompleteness,
    DecisionContext,
    FacilityContext,
    GovernanceCompleteness,
    NormalizationTrace,
    NuclearConstraintContext,
    ProcessContext,
    PumpDecisionContext,
    RequestContext,
    ServiceContext,
    SystemContext,
)
from iaea_engineering.models.enums import InteractionMode, RequestSource
from iaea_engineering.models.intake import PartialPumpDecisionInput


def build_pump_decision_context(
    *,
    raw_user_request: str,
    session_id: str,
    decision_type,
    intake: PartialPumpDecisionInput,
    field_traces,
    interaction_mode: InteractionMode = InteractionMode.NATURAL_LANGUAGE,
    request_source: RequestSource = RequestSource.USER_UI,
) -> PumpDecisionContext:
    missing_required_fields = intake.missing_required_fields(decision_type)
    if missing_required_fields:
        raise ValueError(f"cannot build PumpDecisionContext; missing required fields: {', '.join(missing_required_fields)}")

    return PumpDecisionContext(
        request_context=RequestContext(
            raw_user_request=raw_user_request,
            session_id=session_id,
            interaction_mode=interaction_mode,
            request_source=request_source,
        ),
        decision_context=DecisionContext(
            decision_type=decision_type,
            proposed_family=intake.proposed_family,
            autonomous_decision_allowed=False,
        ),
        facility_context=FacilityContext(
            facility_type=intake.facility_type,
            lifecycle_phase=intake.lifecycle_phase,
        ),
        system_context=SystemContext(
            system_name=intake.system_name,
            subsystem_name=intake.subsystem_name,
            system_function=intake.system_function,
        ),
        service_context=ServiceContext(
            service_function=intake.service_function,
            duty_profile=intake.duty_profile,
            required_flow_behavior=intake.required_flow_behavior,
        ),
        process_context=ProcessContext(
            fluid_description_raw=intake.fluid_description_raw,
            fluid_class=intake.fluid_class,
            viscosity_cp=intake.viscosity_cp,
            temperature_c=intake.temperature_c,
            flow_requirement=intake.flow_requirement,
            pressure_or_head_requirement=intake.pressure_or_head_requirement,
            solids_present=intake.solids_present,
        ),
        nuclear_constraint_context=NuclearConstraintContext(
            safety_class=intake.safety_class,
            leakage_tolerance=intake.leakage_tolerance,
            contamination_control_sensitivity=intake.contamination_control_sensitivity,
            radiation_environment=intake.radiation_environment,
            seismic_or_eq_requirement=intake.seismic_or_eq_requirement,
            material_preference=intake.material_preference,
            maintenance_access_constraint=intake.maintenance_access_constraint,
        ),
        decision_completeness=DecisionCompleteness(
            mandatory_fields_complete=True,
            minimum_context_ready=True,
            missing_required_fields=[],
        ),
        governance_completeness=GovernanceCompleteness(),
        normalization_trace=NormalizationTrace(field_traces=list(field_traces)),
    )

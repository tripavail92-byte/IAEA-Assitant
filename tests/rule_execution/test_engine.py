from __future__ import annotations

from iaea_engineering.models.context import (
    DecisionCompleteness,
    DecisionContext,
    NuclearConstraintContext,
    ProcessContext,
    PumpDecisionContext,
    RequestContext,
    ServiceContext,
)
from iaea_engineering.models.enums import (
    ContaminationControlSensitivity,
    DecisionState,
    DecisionType,
    DutyProfile,
    FluidClass,
    GovernancePosture,
    LeakageTolerance,
    PumpFamily,
    RadiationEnvironment,
    SafetyClass,
    SeismicEQRequirement,
    ServiceFunction,
)
from iaea_engineering.rule_execution.engine import RuleExecutionEngine


def build_context(
    *,
    decision_type: DecisionType,
    service_function: ServiceFunction,
    fluid_class: FluidClass,
    viscosity_cp: float,
    temperature_c: float,
    duty_profile: DutyProfile,
    proposed_family: PumpFamily | None = None,
    leakage_tolerance: LeakageTolerance = LeakageTolerance.NORMAL,
    safety_class: SafetyClass = SafetyClass.NON_SAFETY,
    radiation_environment: RadiationEnvironment = RadiationEnvironment.NONE_OR_LOW,
    seismic_or_eq_requirement: SeismicEQRequirement = SeismicEQRequirement.NOT_REQUIRED,
) -> PumpDecisionContext:
    return PumpDecisionContext(
        request_context=RequestContext(raw_user_request="test request"),
        decision_context=DecisionContext(
            decision_type=decision_type,
            proposed_family=proposed_family,
        ),
        service_context=ServiceContext(
            service_function=service_function,
            duty_profile=duty_profile,
        ),
        process_context=ProcessContext(
            fluid_description_raw=fluid_class.value,
            fluid_class=fluid_class,
            viscosity_cp=viscosity_cp,
            temperature_c=temperature_c,
        ),
        nuclear_constraint_context=NuclearConstraintContext(
            leakage_tolerance=leakage_tolerance,
            safety_class=safety_class,
            contamination_control_sensitivity=ContaminationControlSensitivity.NORMAL,
            radiation_environment=radiation_environment,
            seismic_or_eq_requirement=seismic_or_eq_requirement,
        ),
        decision_completeness=DecisionCompleteness(
            mandatory_fields_complete=True,
            minimum_context_ready=True,
            missing_required_fields=[],
        ),
    )


def test_engine_recommends_centrifugal_for_low_viscosity_circulation() -> None:
    engine = RuleExecutionEngine()
    context = build_context(
        decision_type=DecisionType.PUMP_SELECTION,
        service_function=ServiceFunction.CIRCULATION,
        fluid_class=FluidClass.WATER_LIKE,
        viscosity_cp=1.0,
        temperature_c=30,
        duty_profile=DutyProfile.CONTINUOUS,
    )

    result = engine.execute(context)

    assert result.decision_outcome.recommended_family == PumpFamily.CENTRIFUGAL
    assert result.decision_outcome.decision_state == DecisionState.COMPLETE
    assert "R-PUMP-ED-001" in result.rules_triggered


def test_engine_rejects_centrifugal_for_precision_dosing_validation() -> None:
    engine = RuleExecutionEngine()
    context = build_context(
        decision_type=DecisionType.PUMP_VALIDATION,
        proposed_family=PumpFamily.CENTRIFUGAL,
        service_function=ServiceFunction.CHEMICAL_INJECTION,
        fluid_class=FluidClass.CHEMICAL,
        viscosity_cp=8.0,
        temperature_c=20,
        duty_profile=DutyProfile.PRECISION_DOSING,
        leakage_tolerance=LeakageTolerance.LOW,
    )

    result = engine.execute(context)

    assert result.decision_outcome.proposed_family == PumpFamily.CENTRIFUGAL
    assert result.decision_outcome.verdict is not None
    assert result.governance_layer_outputs.equipment_decision.candidate_family_assessments[0].family is not None
    centrifugal = next(
        candidate
        for candidate in result.governance_layer_outputs.equipment_decision.candidate_family_assessments
        if candidate.family == PumpFamily.CENTRIFUGAL
    )
    assert centrifugal.excluded is True
    assert "R-PUMP-ED-002" in result.rules_triggered


def test_engine_requires_specialist_review_in_radiation_context() -> None:
    engine = RuleExecutionEngine()
    context = build_context(
        decision_type=DecisionType.PUMP_SELECTION,
        service_function=ServiceFunction.COOLING_SUPPORT,
        fluid_class=FluidClass.COOLANT_LIKE,
        viscosity_cp=4.0,
        temperature_c=55,
        duty_profile=DutyProfile.CONTINUOUS,
        safety_class=SafetyClass.HIGH_SAFETY_SIGNIFICANCE,
        radiation_environment=RadiationEnvironment.HIGH,
        seismic_or_eq_requirement=SeismicEQRequirement.UNKNOWN,
    )

    result = engine.execute(context)

    assert result.decision_outcome.governance_posture == GovernancePosture.SPECIALIST_REVIEW_REQUIRED
    assert result.decision_outcome.decision_state == DecisionState.REVIEW_REQUIRED
    assert "R-PUMP-QR-002" in result.rules_triggered

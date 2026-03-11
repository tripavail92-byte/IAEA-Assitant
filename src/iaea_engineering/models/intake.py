from __future__ import annotations

from pydantic import Field

from iaea_engineering.models.base import EngineeringModel, NonEmptyStr
from iaea_engineering.models.enums import (
    ContaminationControlSensitivity,
    DecisionType,
    DutyProfile,
    FacilityType,
    FluidClass,
    LeakageTolerance,
    LifecyclePhase,
    MaintenanceAccessConstraint,
    PumpFamily,
    RadiationEnvironment,
    RequiredFlowBehavior,
    SafetyClass,
    SeismicEQRequirement,
    ServiceFunction,
    SystemFunction,
    TernaryChoice,
)


class PartialPumpDecisionInput(EngineeringModel):
    proposed_family: PumpFamily | None = None
    facility_type: FacilityType = FacilityType.UNKNOWN
    lifecycle_phase: LifecyclePhase = LifecyclePhase.UNKNOWN
    system_name: str | None = None
    subsystem_name: str | None = None
    system_function: SystemFunction = SystemFunction.UNKNOWN
    service_function: ServiceFunction | None = None
    duty_profile: DutyProfile | None = None
    required_flow_behavior: RequiredFlowBehavior = RequiredFlowBehavior.UNKNOWN
    fluid_description_raw: NonEmptyStr | None = None
    fluid_class: FluidClass | None = None
    viscosity_cp: float | None = Field(default=None, ge=0)
    temperature_c: float | None = Field(default=None, ge=-273.15, le=2000)
    flow_requirement: float | None = Field(default=None, gt=0)
    pressure_or_head_requirement: float | None = Field(default=None, gt=0)
    solids_present: TernaryChoice = TernaryChoice.UNKNOWN
    safety_class: SafetyClass = SafetyClass.UNKNOWN
    leakage_tolerance: LeakageTolerance = LeakageTolerance.UNKNOWN
    contamination_control_sensitivity: ContaminationControlSensitivity = (
        ContaminationControlSensitivity.UNKNOWN
    )
    radiation_environment: RadiationEnvironment = RadiationEnvironment.UNKNOWN
    seismic_or_eq_requirement: SeismicEQRequirement = SeismicEQRequirement.UNKNOWN
    material_preference: str | None = None
    maintenance_access_constraint: MaintenanceAccessConstraint = MaintenanceAccessConstraint.UNKNOWN

    def missing_required_fields(self, decision_type: DecisionType | None) -> list[str]:
        required_fields = [
            "service_function",
            "fluid_description_raw",
            "fluid_class",
            "viscosity_cp",
            "temperature_c",
            "duty_profile",
        ]
        if decision_type == DecisionType.PUMP_VALIDATION:
            required_fields.insert(0, "proposed_family")

        missing: list[str] = []
        for field_name in required_fields:
            value = getattr(self, field_name)
            if value is None:
                missing.append(field_name)
        return missing

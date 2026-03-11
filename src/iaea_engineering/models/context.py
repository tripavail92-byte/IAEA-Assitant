from __future__ import annotations

from typing import Any
from uuid import UUID, uuid4

from pydantic import Field, model_validator

from iaea_engineering.models.base import EngineeringModel, NonEmptyStr
from iaea_engineering.models.enums import (
    ContaminationControlSensitivity,
    DecisionStage,
    DecisionType,
    DutyProfile,
    FacilityType,
    FluidClass,
    InteractionMode,
    LeakageTolerance,
    LifecyclePhase,
    MaintenanceAccessConstraint,
    NormalizationStatus,
    ObjectClass,
    PumpFamily,
    RadiationEnvironment,
    RequestSource,
    RequiredFlowBehavior,
    SafetyClass,
    SeismicEQRequirement,
    ServiceFunction,
    SystemFunction,
    TernaryChoice,
)


class RequestContext(EngineeringModel):
    raw_user_request: NonEmptyStr
    session_id: UUID = Field(default_factory=uuid4)
    interaction_mode: InteractionMode = InteractionMode.NATURAL_LANGUAGE
    request_source: RequestSource = RequestSource.USER_UI


class DecisionContext(EngineeringModel):
    decision_type: DecisionType
    object_class: ObjectClass = ObjectClass.PUMP
    proposed_family: PumpFamily | None = None
    decision_stage: DecisionStage = DecisionStage.INTAKE
    autonomous_decision_allowed: bool = False

    @model_validator(mode="after")
    def validate_validation_inputs(self) -> "DecisionContext":
        if self.decision_type == DecisionType.PUMP_VALIDATION and self.proposed_family is None:
            raise ValueError("proposed_family is required for pump validation")
        return self


class FacilityContext(EngineeringModel):
    facility_type: FacilityType = FacilityType.UNKNOWN
    lifecycle_phase: LifecyclePhase = LifecyclePhase.UNKNOWN


class SystemContext(EngineeringModel):
    system_name: str | None = None
    subsystem_name: str | None = None
    system_function: SystemFunction = SystemFunction.UNKNOWN


class ServiceContext(EngineeringModel):
    service_function: ServiceFunction
    duty_profile: DutyProfile
    required_flow_behavior: RequiredFlowBehavior = RequiredFlowBehavior.UNKNOWN


class ProcessContext(EngineeringModel):
    fluid_description_raw: NonEmptyStr
    fluid_class: FluidClass
    viscosity_cp: float = Field(ge=0)
    temperature_c: float = Field(ge=-273.15, le=2000)
    flow_requirement: float | None = Field(default=None, gt=0)
    pressure_or_head_requirement: float | None = Field(default=None, gt=0)
    solids_present: TernaryChoice = TernaryChoice.UNKNOWN

    @model_validator(mode="after")
    def validate_solids_context(self) -> "ProcessContext":
        if (
            self.fluid_class == FluidClass.SLURRY_OR_PARTICULATE
            and self.solids_present == TernaryChoice.UNKNOWN
        ):
            raise ValueError("solids_present cannot be unknown for slurry_or_particulate fluid_class")
        return self


class NuclearConstraintContext(EngineeringModel):
    safety_class: SafetyClass = SafetyClass.UNKNOWN
    leakage_tolerance: LeakageTolerance = LeakageTolerance.UNKNOWN
    contamination_control_sensitivity: ContaminationControlSensitivity = (
        ContaminationControlSensitivity.UNKNOWN
    )
    radiation_environment: RadiationEnvironment = RadiationEnvironment.UNKNOWN
    seismic_or_eq_requirement: SeismicEQRequirement = SeismicEQRequirement.UNKNOWN
    material_preference: str | None = None
    maintenance_access_constraint: MaintenanceAccessConstraint = MaintenanceAccessConstraint.UNKNOWN


class DecisionCompleteness(EngineeringModel):
    mandatory_fields_complete: bool = False
    minimum_context_ready: bool = False
    missing_required_fields: list[str] = Field(default_factory=list)
    decision_blocked_reason: str | None = None


class GovernanceCompleteness(EngineeringModel):
    missing_preferred_fields: list[str] = Field(default_factory=list)
    review_enhancing_fields_missing: list[str] = Field(default_factory=list)
    qualification_context_incomplete: bool = False
    design_basis_envelope_status: str | None = None
    compliance_envelope_status: str | None = None


class FieldNormalizationTrace(EngineeringModel):
    field_name: NonEmptyStr
    raw_value: Any | None = None
    normalized_value: Any | None = None
    normalization_status: NormalizationStatus = NormalizationStatus.UNKNOWN
    normalization_confidence: float = Field(default=1.0, ge=0.0, le=1.0)
    normalization_notes: list[str] = Field(default_factory=list)


class NormalizationTrace(EngineeringModel):
    field_traces: list[FieldNormalizationTrace] = Field(default_factory=list)
    assumptions_made: list[str] = Field(default_factory=list)
    unresolved_ambiguities: list[str] = Field(default_factory=list)
    fields_inferred_not_explicitly_provided: list[str] = Field(default_factory=list)


class PumpDecisionContext(EngineeringModel):
    request_context: RequestContext
    decision_context: DecisionContext
    facility_context: FacilityContext = Field(default_factory=FacilityContext)
    system_context: SystemContext = Field(default_factory=SystemContext)
    service_context: ServiceContext
    process_context: ProcessContext
    nuclear_constraint_context: NuclearConstraintContext = Field(default_factory=NuclearConstraintContext)
    decision_completeness: DecisionCompleteness = Field(default_factory=DecisionCompleteness)
    governance_completeness: GovernanceCompleteness = Field(default_factory=GovernanceCompleteness)
    normalization_trace: NormalizationTrace = Field(default_factory=NormalizationTrace)

    @property
    def is_ready_for_decision(self) -> bool:
        return self.decision_completeness.minimum_context_ready

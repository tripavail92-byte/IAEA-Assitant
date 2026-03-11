from __future__ import annotations

from enum import StrEnum


class InteractionMode(StrEnum):
    NATURAL_LANGUAGE = "natural_language"
    STRUCTURED = "structured"
    HYBRID = "hybrid"


class MessageRole(StrEnum):
    USER = "user"
    SYSTEM = "system"
    ASSISTANT = "assistant"


class RequestSource(StrEnum):
    USER_UI = "user_ui"
    API_CLIENT = "api_client"
    BATCH_IMPORT = "batch_import"
    UNKNOWN = "unknown"


class DecisionType(StrEnum):
    PUMP_SELECTION = "pump_selection"
    PUMP_VALIDATION = "pump_validation"


class ObjectClass(StrEnum):
    PUMP = "pump"


class PumpFamily(StrEnum):
    CENTRIFUGAL = "centrifugal_pump"
    POSITIVE_DISPLACEMENT = "positive_displacement_pump"
    DIAPHRAGM_METERING = "diaphragm_metering_pump"
    SEALLESS = "sealless_pump"


class DecisionStage(StrEnum):
    INTAKE = "intake"
    NORMALIZATION = "normalization"
    CONTEXT_COMPLETION = "context_completion"
    DESIGN_BASIS_SCREEN = "design_basis_screen"
    COMPLIANCE_SCREEN = "compliance_screen"
    FAMILY_DECISION = "family_decision"
    QUALIFICATION_REVIEW = "qualification_review"
    COMPLETE = "complete"


class SessionState(StrEnum):
    NEW = "new"
    INTENT_DETECTED = "intent_detected"
    AWAITING_REQUIRED_FIELDS = "awaiting_required_fields"
    READY_FOR_DECISION = "ready_for_decision"
    DECISION_EXECUTED = "decision_executed"
    REVIEW_REQUIRED = "review_required"
    COMPLETE = "complete"
    ARCHIVED = "archived"


class FacilityType(StrEnum):
    NUCLEAR_POWER_PLANT = "nuclear_power_plant"
    RESEARCH_REACTOR = "research_reactor"
    FUEL_CYCLE_FACILITY = "fuel_cycle_facility"
    WASTE_MANAGEMENT_FACILITY = "waste_management_facility"
    DECOMMISSIONING_SITE = "decommissioning_site"
    UNKNOWN = "unknown"


class LifecyclePhase(StrEnum):
    DESIGN = "design"
    OPERATION = "operation"
    MAINTENANCE = "maintenance"
    MODERNIZATION = "modernization"
    DECOMMISSIONING = "decommissioning"
    UNKNOWN = "unknown"


class SystemFunction(StrEnum):
    PRIMARY_COOLING = "primary_cooling"
    AUXILIARY_COOLING = "auxiliary_cooling"
    CHEMICAL_VOLUME_CONTROL = "chemical_volume_control"
    WASTE_TRANSFER = "waste_transfer"
    SAMPLING_SUPPORT = "sampling_support"
    GENERAL_SERVICE = "general_service"
    UNKNOWN = "unknown"


class ServiceFunction(StrEnum):
    BULK_TRANSFER = "bulk_transfer"
    CIRCULATION = "circulation"
    COOLING_SUPPORT = "cooling_support"
    CHEMICAL_INJECTION = "chemical_injection"
    METERED_DOSING = "metered_dosing"
    DRAIN_TRANSFER = "drain_transfer"
    STANDBY_EMERGENCY_SUPPORT = "standby_emergency_support"
    UNKNOWN = "unknown"


class DutyProfile(StrEnum):
    CONTINUOUS = "continuous"
    INTERMITTENT = "intermittent"
    STANDBY = "standby"
    PRECISION_DOSING = "precision_dosing"
    UNKNOWN = "unknown"


class RequiredFlowBehavior(StrEnum):
    BULK_FLOW = "bulk_flow"
    STEADY_FLOW = "steady_flow"
    PRECISE_METERED_FLOW = "precise_metered_flow"
    UNKNOWN = "unknown"


class FluidClass(StrEnum):
    WATER_LIKE = "water_like"
    COOLANT_LIKE = "coolant_like"
    CHEMICAL = "chemical"
    CORROSIVE_CHEMICAL = "corrosive_chemical"
    SLURRY_OR_PARTICULATE = "slurry_or_particulate"
    UNKNOWN = "unknown"


class TernaryChoice(StrEnum):
    YES = "yes"
    NO = "no"
    UNKNOWN = "unknown"


class SafetyClass(StrEnum):
    NON_SAFETY = "non_safety"
    SAFETY_RELATED = "safety_related"
    HIGH_SAFETY_SIGNIFICANCE = "high_safety_significance"
    UNKNOWN = "unknown"


class LeakageTolerance(StrEnum):
    NORMAL = "normal"
    LOW = "low"
    VERY_LOW = "very_low"
    UNKNOWN = "unknown"


class ContaminationControlSensitivity(StrEnum):
    NORMAL = "normal"
    ELEVATED = "elevated"
    HIGH = "high"
    UNKNOWN = "unknown"


class RadiationEnvironment(StrEnum):
    NONE_OR_LOW = "none_or_low"
    MODERATE = "moderate"
    HIGH = "high"
    UNKNOWN = "unknown"


class SeismicEQRequirement(StrEnum):
    NOT_KNOWN = "not_known"
    REQUIRED = "required"
    NOT_REQUIRED = "not_required"
    UNKNOWN = "unknown"


class MaintenanceAccessConstraint(StrEnum):
    NORMAL_ACCESS = "normal_access"
    RESTRICTED_ACCESS = "restricted_access"
    HIGHLY_RESTRICTED = "highly_restricted"
    UNKNOWN = "unknown"


class NormalizationStatus(StrEnum):
    PRESERVED_RAW = "preserved_raw"
    NORMALIZED = "normalized"
    INFERRED = "inferred"
    AMBIGUOUS = "ambiguous"
    UNKNOWN = "unknown"


class SupportStrength(StrEnum):
    NONE = "none"
    WEAK = "weak"
    MODERATE = "moderate"
    STRONG = "strong"
    NOT_SUPPORTED = "not_supported"
    EXCLUDED = "excluded"


class EnvelopeStatus(StrEnum):
    WITHIN_KNOWN_ENVELOPE = "within_known_envelope"
    REVIEW_BOUND = "review_bound"
    OUTSIDE_KNOWN_ENVELOPE = "outside_known_envelope"
    INSUFFICIENT_DATA = "insufficient_data"


class GovernancePosture(StrEnum):
    AUTONOMOUS = "autonomous"
    REVIEW_REQUIRED = "review_required"
    SPECIALIST_REVIEW_REQUIRED = "specialist_review_required"
    BLOCKED = "blocked"


class DecisionState(StrEnum):
    READY = "ready"
    REVIEW_REQUIRED = "review_required"
    INSUFFICIENT_DATA = "insufficient_data"
    BLOCKED = "blocked"
    COMPLETE = "complete"


class ValidationVerdict(StrEnum):
    ACCEPTABLE = "acceptable"
    CONDITIONALLY_ACCEPTABLE = "conditionally_acceptable"
    NOT_ACCEPTABLE = "not_acceptable"
    REVIEW_REQUIRED = "review_required"


class RuleLayer(StrEnum):
    DESIGN_BASIS = "design_basis"
    STANDARDS_COMPLIANCE = "standards_compliance"
    EQUIPMENT_DECISION = "equipment_decision"
    QUALIFICATION_REVIEW = "qualification_review"


class RuleType(StrEnum):
    HARD_REQUIREMENT = "hard_requirement"
    STRONG_PREFERENCE = "strong_preference"
    MODERATE_PREFERENCE = "moderate_preference"
    SOFT_PREFERENCE = "soft_preference"
    NOT_SUPPORTED = "not_supported"
    HARD_EXCLUSION = "hard_exclusion"
    REVIEW_TRIGGER = "review_trigger"
    SPECIALIST_REVIEW_TRIGGER = "specialist_review_trigger"
    EVIDENCE_GAP_TRIGGER = "evidence_gap_trigger"
    CONTEXT_DEPENDENCY = "context_dependency"
    ESCALATION = "escalation"


class RuleStatus(StrEnum):
    DRAFT = "draft"
    APPROVED = "approved"
    RETIRED = "retired"


class AuditRecordStatus(StrEnum):
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    REVIEW_PENDING = "review_pending"
    REVIEW_CLOSED = "review_closed"
    ARCHIVED = "archived"


class ReviewState(StrEnum):
    NOT_REQUIRED = "not_required"
    PENDING = "pending"
    IN_REVIEW = "in_review"
    APPROVED = "approved"
    REJECTED = "rejected"
    CLOSED = "closed"


class SortOrder(StrEnum):
    ASC = "asc"
    DESC = "desc"


class AuditSortField(StrEnum):
    CREATED_TIMESTAMP = "created_timestamp"
    RULESET_VERSION = "ruleset_version"
    GOVERNANCE_POSTURE = "governance_posture"
    DECISION_TYPE = "decision_type"
    RECOMMENDED_FAMILY = "recommended_family"

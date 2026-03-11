from __future__ import annotations

from typing import Any

from pydantic import Field

from iaea_engineering.models.base import EngineeringModel, NonEmptyStr
from iaea_engineering.models.decision import CandidateFamilyAssessment
from iaea_engineering.models.enums import PumpFamily, RuleLayer, RuleStatus, RuleType
from iaea_engineering.models.trace import RuleLayerTrace, RuleTraceEntry


class RuleCondition(EngineeringModel):
    path: NonEmptyStr
    operator: NonEmptyStr
    value: Any | None = None


class RuleEffect(EngineeringModel):
    kind: NonEmptyStr
    target: str | None = None
    value: Any | None = None
    note: str | None = None


class RuleDefinition(EngineeringModel):
    rule_id: NonEmptyStr
    rule_version: NonEmptyStr
    rule_name: NonEmptyStr
    rule_layer: RuleLayer
    rule_type: RuleType
    rule_source: NonEmptyStr
    evidence_reference: str | None = None
    applicability_scope: list[str] = Field(default_factory=list)
    condition_summary: list[str] = Field(default_factory=list)
    action_summary: list[str] = Field(default_factory=list)
    conditions_all: list[RuleCondition] = Field(default_factory=list)
    conditions_any: list[RuleCondition] = Field(default_factory=list)
    effects: list[RuleEffect] = Field(default_factory=list)
    priority: NonEmptyStr
    rationale_text: NonEmptyStr
    trace_text: NonEmptyStr
    status: RuleStatus = RuleStatus.APPROVED


class RuleSet(EngineeringModel):
    ruleset_name: NonEmptyStr
    ruleset_version: NonEmptyStr
    supported_families: list[PumpFamily]
    rules: list[RuleDefinition]


class ExecutionContext(EngineeringModel):
    context: object


class ExecutionArtifacts(EngineeringModel):
    candidates: dict[PumpFamily, CandidateFamilyAssessment]
    rule_trace: list[RuleTraceEntry] = Field(default_factory=list)
    layer_trace: list[RuleLayerTrace] = Field(default_factory=list)
    assumptions: list[str] = Field(default_factory=list)
    warnings: list[str] = Field(default_factory=list)
    governance_notes: list[str] = Field(default_factory=list)
    evidence_gaps: list[str] = Field(default_factory=list)
    review_required: bool = False
    specialist_review_required: bool = False
    insufficient_data: bool = False
    outside_known_envelope: bool = False


class LayerExecutionOutcome(EngineeringModel):
    layer: RuleLayer
    triggered_rule_ids: list[str] = Field(default_factory=list)
    layer_output_summary: list[str] = Field(default_factory=list)
    governance_effect: list[str] = Field(default_factory=list)

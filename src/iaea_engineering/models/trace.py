from __future__ import annotations

from pydantic import Field

from iaea_engineering.models.base import EngineeringModel, NonEmptyStr
from iaea_engineering.models.enums import RuleLayer, RuleStatus, RuleType


class RuleTraceEntry(EngineeringModel):
    rule_id: NonEmptyStr
    rule_version: NonEmptyStr
    rule_name: NonEmptyStr
    rule_layer: RuleLayer
    rule_type: RuleType
    rule_source: NonEmptyStr
    evaluated: bool = True
    triggered: bool = False
    condition_summary: list[str] = Field(default_factory=list)
    action_summary: list[str] = Field(default_factory=list)
    trace_text: NonEmptyStr
    status: RuleStatus = RuleStatus.APPROVED


class RuleLayerTrace(EngineeringModel):
    layer_name: RuleLayer
    rules_evaluated_count: int = Field(ge=0)
    rules_triggered_count: int = Field(ge=0)
    input_summary: list[str] = Field(default_factory=list)
    layer_output_summary: list[str] = Field(default_factory=list)
    governance_effect: list[str] = Field(default_factory=list)

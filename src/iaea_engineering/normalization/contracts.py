from __future__ import annotations

from typing import Protocol

from pydantic import Field

from iaea_engineering.models.base import EngineeringModel
from iaea_engineering.models.context import FieldNormalizationTrace
from iaea_engineering.models.enums import DecisionType
from iaea_engineering.models.intake import PartialPumpDecisionInput


class IntentClassification(EngineeringModel):
    decision_type: DecisionType | None = None
    confidence: float = Field(default=0.0, ge=0.0, le=1.0)
    rationale: list[str] = Field(default_factory=list)


class IntakeNormalizationResult(EngineeringModel):
    decision_type: DecisionType | None = None
    normalized_input: PartialPumpDecisionInput = Field(default_factory=PartialPumpDecisionInput)
    field_traces: list[FieldNormalizationTrace] = Field(default_factory=list)
    assumptions_made: list[str] = Field(default_factory=list)
    unresolved_ambiguities: list[str] = Field(default_factory=list)


class IntentClassifier(Protocol):
    def classify(self, raw_message: str) -> IntentClassification: ...


class InputNormalizer(Protocol):
    def normalize(
        self,
        raw_message: str,
        *,
        existing_input: PartialPumpDecisionInput,
        existing_decision_type: DecisionType | None,
    ) -> IntakeNormalizationResult: ...


class InputQuestionPolicy(Protocol):
    def next_question(self, decision_type: DecisionType | None, missing_fields: list[str]) -> str | None: ...

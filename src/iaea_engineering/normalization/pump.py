from __future__ import annotations

import re

from iaea_engineering.models.context import FieldNormalizationTrace
from iaea_engineering.models.enums import (
    DecisionType,
    DutyProfile,
    FluidClass,
    NormalizationStatus,
    PumpFamily,
    ServiceFunction,
)
from iaea_engineering.models.intake import PartialPumpDecisionInput
from iaea_engineering.normalization.contracts import (
    IntakeNormalizationResult,
    IntentClassification,
)


class KeywordIntentClassifier:
    def classify(self, raw_message: str) -> IntentClassification:
        text = raw_message.lower()
        rationale: list[str] = []

        validation_signals = ["validate", "can i use", "is this acceptable", "is this suitable"]
        selection_signals = ["select", "choose", "recommend", "need a pump", "what pump"]

        if any(signal in text for signal in validation_signals):
            rationale.append("validation keyword detected")
            return IntentClassification(
                decision_type=DecisionType.PUMP_VALIDATION,
                confidence=0.9,
                rationale=rationale,
            )
        if any(signal in text for signal in selection_signals):
            rationale.append("selection keyword detected")
            return IntentClassification(
                decision_type=DecisionType.PUMP_SELECTION,
                confidence=0.85,
                rationale=rationale,
            )
        return IntentClassification(rationale=["no supported decision keyword detected"])


class PumpInputNormalizer:
    _family_keywords = {
        "centrifugal": PumpFamily.CENTRIFUGAL,
        "positive displacement": PumpFamily.POSITIVE_DISPLACEMENT,
        "diaphragm": PumpFamily.DIAPHRAGM_METERING,
        "metering": PumpFamily.DIAPHRAGM_METERING,
        "sealless": PumpFamily.SEALLESS,
    }

    _service_keywords = {
        "circulation": ServiceFunction.CIRCULATION,
        "cooling": ServiceFunction.COOLING_SUPPORT,
        "inject": ServiceFunction.CHEMICAL_INJECTION,
        "dosing": ServiceFunction.METERED_DOSING,
        "metered": ServiceFunction.METERED_DOSING,
        "drain": ServiceFunction.DRAIN_TRANSFER,
        "standby": ServiceFunction.STANDBY_EMERGENCY_SUPPORT,
        "transfer": ServiceFunction.BULK_TRANSFER,
    }

    _duty_keywords = {
        "continuous": DutyProfile.CONTINUOUS,
        "intermittent": DutyProfile.INTERMITTENT,
        "standby": DutyProfile.STANDBY,
        "precision dosing": DutyProfile.PRECISION_DOSING,
        "dosing": DutyProfile.PRECISION_DOSING,
    }

    _fluid_keywords = {
        "coolant": FluidClass.COOLANT_LIKE,
        "water": FluidClass.WATER_LIKE,
        "chemical": FluidClass.CHEMICAL,
        "corrosive": FluidClass.CORROSIVE_CHEMICAL,
        "slurry": FluidClass.SLURRY_OR_PARTICULATE,
        "particulate": FluidClass.SLURRY_OR_PARTICULATE,
    }

    _viscosity_pattern = re.compile(r"(?P<value>\d+(?:\.\d+)?)\s*c\s*p\b|(?P<value_alt>\d+(?:\.\d+)?)\s*cp\b", re.IGNORECASE)
    _temperature_pattern = re.compile(r"(?P<value>-?\d+(?:\.\d+)?)\s*(?:°\s*)?c\b|(?P<value_alt>-?\d+(?:\.\d+)?)\s*celsius\b", re.IGNORECASE)

    def normalize(
        self,
        raw_message: str,
        *,
        existing_input: PartialPumpDecisionInput,
        existing_decision_type: DecisionType | None,
    ) -> IntakeNormalizationResult:
        text = raw_message.lower()
        updated_input = existing_input.model_copy(deep=True)
        field_traces: list[FieldNormalizationTrace] = []

        decision_type = existing_decision_type
        if decision_type is None:
            if any(signal in text for signal in ["validate", "can i use", "is this acceptable"]):
                decision_type = DecisionType.PUMP_VALIDATION
            elif any(signal in text for signal in ["select", "choose", "recommend", "need a pump", "what pump"]):
                decision_type = DecisionType.PUMP_SELECTION

        for keyword, family in self._family_keywords.items():
            if keyword in text:
                updated_input.proposed_family = family
                field_traces.append(
                    FieldNormalizationTrace(
                        field_name="proposed_family",
                        raw_value=keyword,
                        normalized_value=family.value,
                        normalization_status=NormalizationStatus.NORMALIZED,
                        normalization_confidence=0.95,
                    )
                )
                break

        for keyword, service_function in self._service_keywords.items():
            if keyword in text:
                updated_input.service_function = service_function
                field_traces.append(
                    FieldNormalizationTrace(
                        field_name="service_function",
                        raw_value=keyword,
                        normalized_value=service_function.value,
                        normalization_status=NormalizationStatus.NORMALIZED,
                        normalization_confidence=0.85,
                    )
                )
                break

        for keyword, duty_profile in self._duty_keywords.items():
            if keyword in text:
                updated_input.duty_profile = duty_profile
                field_traces.append(
                    FieldNormalizationTrace(
                        field_name="duty_profile",
                        raw_value=keyword,
                        normalized_value=duty_profile.value,
                        normalization_status=NormalizationStatus.NORMALIZED,
                        normalization_confidence=0.85,
                    )
                )
                break

        for keyword, fluid_class in self._fluid_keywords.items():
            if keyword in text:
                updated_input.fluid_class = fluid_class
                updated_input.fluid_description_raw = raw_message
                field_traces.append(
                    FieldNormalizationTrace(
                        field_name="fluid_class",
                        raw_value=keyword,
                        normalized_value=fluid_class.value,
                        normalization_status=NormalizationStatus.NORMALIZED,
                        normalization_confidence=0.8,
                    )
                )
                field_traces.append(
                    FieldNormalizationTrace(
                        field_name="fluid_description_raw",
                        raw_value=raw_message,
                        normalized_value=raw_message,
                        normalization_status=NormalizationStatus.PRESERVED_RAW,
                        normalization_confidence=1.0,
                    )
                )
                break

        viscosity_match = self._viscosity_pattern.search(text)
        if viscosity_match:
            viscosity_value = viscosity_match.group("value") or viscosity_match.group("value_alt")
            if viscosity_value is not None:
                updated_input.viscosity_cp = float(viscosity_value)
                field_traces.append(
                    FieldNormalizationTrace(
                        field_name="viscosity_cp",
                        raw_value=viscosity_value,
                        normalized_value=float(viscosity_value),
                        normalization_status=NormalizationStatus.NORMALIZED,
                        normalization_confidence=0.95,
                    )
                )

        temperature_match = self._temperature_pattern.search(text)
        if temperature_match:
            temperature_value = temperature_match.group("value") or temperature_match.group("value_alt")
            if temperature_value is not None:
                updated_input.temperature_c = float(temperature_value)
                field_traces.append(
                    FieldNormalizationTrace(
                        field_name="temperature_c",
                        raw_value=temperature_value,
                        normalized_value=float(temperature_value),
                        normalization_status=NormalizationStatus.NORMALIZED,
                        normalization_confidence=0.95,
                    )
                )

        return IntakeNormalizationResult(
            decision_type=decision_type,
            normalized_input=updated_input,
            field_traces=field_traces,
        )


class PumpQuestionPolicy:
    _questions = {
        "proposed_family": "Which pump family do you want to validate: centrifugal, positive displacement, diaphragm metering, or sealless?",
        "service_function": "What is the pump service function: transfer, circulation, cooling support, chemical injection, dosing, drain transfer, or standby support?",
        "fluid_description_raw": "What fluid or service medium is the pump handling?",
        "fluid_class": "Is the fluid best described as water-like, coolant-like, chemical, corrosive chemical, or slurry/particulate?",
        "viscosity_cp": "What is the approximate fluid viscosity in cP?",
        "temperature_c": "What is the operating temperature in Celsius?",
        "duty_profile": "Is the duty continuous, intermittent, standby, or precision dosing?",
    }

    def next_question(self, decision_type: DecisionType | None, missing_fields: list[str]) -> str | None:
        if decision_type is None:
            return "Do you want pump selection or pump validation?"
        if not missing_fields:
            return None
        return self._questions.get(missing_fields[0], f"Please provide {missing_fields[0]}.")

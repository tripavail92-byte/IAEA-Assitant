from __future__ import annotations

from iaea_engineering.models.enums import DecisionType, DutyProfile, FluidClass, PumpFamily, ServiceFunction, SessionState
from iaea_engineering.models.session import DialogueSession
from iaea_engineering.dialogue.service import DialogueSessionService
from iaea_engineering.normalization.pump import KeywordIntentClassifier, PumpInputNormalizer, PumpQuestionPolicy


def test_pump_normalizer_extracts_core_fields() -> None:
    normalizer = PumpInputNormalizer()
    result = normalizer.normalize(
        "Select a pump for continuous coolant circulation at 80 C and 1.5 cP.",
        existing_input=DialogueSession().current_input,
        existing_decision_type=None,
    )

    assert result.decision_type == DecisionType.PUMP_SELECTION
    assert result.normalized_input.service_function == ServiceFunction.CIRCULATION
    assert result.normalized_input.duty_profile == DutyProfile.CONTINUOUS
    assert result.normalized_input.fluid_class == FluidClass.COOLANT_LIKE
    assert result.normalized_input.temperature_c == 80.0
    assert result.normalized_input.viscosity_cp == 1.5


def test_dialogue_service_advances_to_ready_state_when_required_fields_exist() -> None:
    service = DialogueSessionService(
        intent_classifier=KeywordIntentClassifier(),
        input_normalizer=PumpInputNormalizer(),
        question_policy=PumpQuestionPolicy(),
    )
    session = service.create_session()

    updated = service.process_user_message(
        session,
        "Select a pump for continuous coolant circulation at 80 C and 1.5 cP.",
    )

    assert updated.progress.decision_type == DecisionType.PUMP_SELECTION
    assert updated.state == SessionState.READY_FOR_DECISION
    assert updated.progress.next_question is None


def test_dialogue_service_requests_missing_field_for_validation() -> None:
    service = DialogueSessionService(
        intent_classifier=KeywordIntentClassifier(),
        input_normalizer=PumpInputNormalizer(),
        question_policy=PumpQuestionPolicy(),
    )
    session = service.create_session()

    updated = service.process_user_message(
        session,
        "Validate a pump for chemical dosing at 30 C and 10 cP.",
    )

    assert updated.progress.decision_type == DecisionType.PUMP_VALIDATION
    assert updated.state in {SessionState.INTENT_DETECTED, SessionState.AWAITING_REQUIRED_FIELDS}
    assert updated.progress.missing_required_fields[0] == "proposed_family"
    assert "Which pump family" in (updated.progress.next_question or "")

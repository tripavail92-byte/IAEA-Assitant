from __future__ import annotations

from datetime import datetime

from iaea_engineering.dialogue.state_machine import SessionStateMachine
from iaea_engineering.models.base import utc_now
from iaea_engineering.models.enums import InteractionMode, MessageRole, SessionState
from iaea_engineering.models.session import DialogueSession, SessionMessage, SessionProgress
from iaea_engineering.normalization.contracts import (
    InputNormalizer,
    InputQuestionPolicy,
    IntentClassifier,
)


class DialogueSessionService:
    def __init__(
        self,
        *,
        intent_classifier: IntentClassifier,
        input_normalizer: InputNormalizer,
        question_policy: InputQuestionPolicy,
        state_machine: SessionStateMachine | None = None,
    ) -> None:
        self.intent_classifier = intent_classifier
        self.input_normalizer = input_normalizer
        self.question_policy = question_policy
        self.state_machine = state_machine or SessionStateMachine()

    def create_session(self) -> DialogueSession:
        return DialogueSession()

    def process_user_message(
        self,
        session: DialogueSession,
        message: str,
        *,
        interaction_mode: InteractionMode = InteractionMode.NATURAL_LANGUAGE,
    ) -> DialogueSession:
        user_message = SessionMessage(role=MessageRole.USER, content=message)
        session.messages.append(user_message)

        intent = self.intent_classifier.classify(message)
        normalization = self.input_normalizer.normalize(
            message,
            existing_input=session.current_input,
            existing_decision_type=session.progress.decision_type,
        )

        session.current_input = normalization.normalized_input
        session.normalization_traces.extend(normalization.field_traces)

        decision_type = normalization.decision_type or intent.decision_type or session.progress.decision_type
        missing_required_fields = session.current_input.missing_required_fields(decision_type)
        next_question = self.question_policy.next_question(decision_type, missing_required_fields)
        session.missing_fields_history.append(list(missing_required_fields))

        current_state = session.state
        if decision_type is None:
            target_state = current_state
        elif not missing_required_fields:
            if current_state == SessionState.NEW:
                intermediate_state = self.state_machine.transition(current_state, SessionState.INTENT_DETECTED)
                target_state = self.state_machine.transition(intermediate_state, SessionState.READY_FOR_DECISION)
            else:
                target_state = self.state_machine.transition(current_state, SessionState.READY_FOR_DECISION)
        elif current_state == SessionState.NEW:
            target_state = self.state_machine.transition(current_state, SessionState.INTENT_DETECTED)
        else:
            target_state = self.state_machine.transition(current_state, SessionState.AWAITING_REQUIRED_FIELDS)

        progress = SessionProgress(
            state=target_state,
            decision_type=decision_type,
            missing_required_fields=missing_required_fields,
            next_question=next_question,
            ready_for_decision=decision_type is not None and not missing_required_fields,
        )

        if next_question:
            session.messages.append(SessionMessage(role=MessageRole.SYSTEM, content=next_question))

        session.state = target_state
        session.progress = progress
        session.updated_timestamp = utc_now()
        return session

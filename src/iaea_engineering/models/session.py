from __future__ import annotations

from datetime import datetime
from uuid import UUID, uuid4

from pydantic import Field

from iaea_engineering.models.base import EngineeringModel, NonEmptyStr, utc_now
from iaea_engineering.models.context import FieldNormalizationTrace
from iaea_engineering.models.enums import DecisionType, MessageRole, SessionState
from iaea_engineering.models.intake import PartialPumpDecisionInput


class SessionMessage(EngineeringModel):
    message_id: UUID = Field(default_factory=uuid4)
    role: MessageRole
    content: NonEmptyStr
    created_timestamp: datetime = Field(default_factory=utc_now)


class SessionProgress(EngineeringModel):
    state: SessionState = SessionState.NEW
    decision_type: DecisionType | None = None
    missing_required_fields: list[str] = Field(default_factory=list)
    next_question: str | None = None
    ready_for_decision: bool = False


class SessionMetadata(EngineeringModel):
    session_id: UUID
    created_timestamp: datetime
    updated_timestamp: datetime
    turn_history: list[str] = Field(default_factory=list)
    questions_asked: list[str] = Field(default_factory=list)
    answers_given: list[str] = Field(default_factory=list)
    missing_fields_history: list[list[str]] = Field(default_factory=list)


class DialogueSession(EngineeringModel):
    session_id: UUID = Field(default_factory=uuid4)
    state: SessionState = SessionState.NEW
    created_timestamp: datetime = Field(default_factory=utc_now)
    updated_timestamp: datetime = Field(default_factory=utc_now)
    messages: list[SessionMessage] = Field(default_factory=list)
    current_input: PartialPumpDecisionInput = Field(default_factory=PartialPumpDecisionInput)
    normalization_traces: list[FieldNormalizationTrace] = Field(default_factory=list)
    missing_fields_history: list[list[str]] = Field(default_factory=list)
    progress: SessionProgress = Field(default_factory=SessionProgress)

    def to_metadata(self) -> SessionMetadata:
        turn_history = [message.content for message in self.messages]
        questions_asked = [message.content for message in self.messages if message.role == MessageRole.SYSTEM]
        answers_given = [message.content for message in self.messages if message.role == MessageRole.USER]
        return SessionMetadata(
            session_id=self.session_id,
            created_timestamp=self.created_timestamp,
            updated_timestamp=self.updated_timestamp,
            turn_history=turn_history,
            questions_asked=questions_asked,
            answers_given=answers_given,
            missing_fields_history=self.missing_fields_history,
        )

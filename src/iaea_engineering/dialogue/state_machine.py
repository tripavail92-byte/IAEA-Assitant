from __future__ import annotations

from dataclasses import dataclass

from iaea_engineering.models.enums import SessionState


class SessionTransitionError(ValueError):
    pass


@dataclass(frozen=True)
class SessionStateMachine:
    _allowed_transitions: dict[SessionState, set[SessionState]] = None  # type: ignore[assignment]

    def __post_init__(self) -> None:
        if self._allowed_transitions is None:
            object.__setattr__(
                self,
                "_allowed_transitions",
                {
                    SessionState.NEW: {
                        SessionState.INTENT_DETECTED,
                        SessionState.AWAITING_REQUIRED_FIELDS,
                    },
                    SessionState.INTENT_DETECTED: {
                        SessionState.AWAITING_REQUIRED_FIELDS,
                        SessionState.READY_FOR_DECISION,
                    },
                    SessionState.AWAITING_REQUIRED_FIELDS: {
                        SessionState.AWAITING_REQUIRED_FIELDS,
                        SessionState.READY_FOR_DECISION,
                        SessionState.ARCHIVED,
                    },
                    SessionState.READY_FOR_DECISION: {
                        SessionState.DECISION_EXECUTED,
                        SessionState.REVIEW_REQUIRED,
                        SessionState.AWAITING_REQUIRED_FIELDS,
                    },
                    SessionState.DECISION_EXECUTED: {
                        SessionState.REVIEW_REQUIRED,
                        SessionState.COMPLETE,
                    },
                    SessionState.REVIEW_REQUIRED: {
                        SessionState.COMPLETE,
                        SessionState.ARCHIVED,
                    },
                    SessionState.COMPLETE: {SessionState.ARCHIVED},
                    SessionState.ARCHIVED: set(),
                },
            )

    def transition(self, current_state: SessionState, new_state: SessionState) -> SessionState:
        if current_state == new_state:
            return current_state
        if new_state not in self._allowed_transitions[current_state]:
            raise SessionTransitionError(f"invalid transition: {current_state} -> {new_state}")
        return new_state

    def derive_post_intake_state(
        self,
        *,
        current_state: SessionState,
        decision_type_detected: bool,
        missing_required_fields: list[str],
    ) -> SessionState:
        if not decision_type_detected:
            return current_state
        if missing_required_fields:
            target_state = (
                SessionState.AWAITING_REQUIRED_FIELDS
                if current_state != SessionState.NEW
                else SessionState.INTENT_DETECTED
            )
            return self.transition(current_state, target_state)
        return self.transition(current_state, SessionState.READY_FOR_DECISION)

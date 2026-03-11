from __future__ import annotations

import pytest

from iaea_engineering.dialogue.state_machine import SessionStateMachine, SessionTransitionError
from iaea_engineering.models.enums import SessionState


def test_state_machine_allows_expected_transitions() -> None:
    machine = SessionStateMachine()

    state = machine.transition(SessionState.NEW, SessionState.INTENT_DETECTED)
    state = machine.transition(state, SessionState.AWAITING_REQUIRED_FIELDS)
    state = machine.transition(state, SessionState.READY_FOR_DECISION)

    assert state == SessionState.READY_FOR_DECISION


def test_state_machine_rejects_invalid_transition() -> None:
    machine = SessionStateMachine()

    with pytest.raises(SessionTransitionError):
        machine.transition(SessionState.NEW, SessionState.COMPLETE)

from __future__ import annotations

import pytest

from iaea_engineering.models.context import (
    DecisionContext,
    ProcessContext,
    PumpDecisionContext,
    RequestContext,
    ServiceContext,
)
from iaea_engineering.models.enums import (
    DecisionType,
    DutyProfile,
    FluidClass,
    ServiceFunction,
    TernaryChoice,
)


def test_pump_selection_context_builds() -> None:
    context = PumpDecisionContext(
        request_context=RequestContext(raw_user_request="Select a pump for continuous coolant circulation."),
        decision_context=DecisionContext(decision_type=DecisionType.PUMP_SELECTION),
        service_context=ServiceContext(
            service_function=ServiceFunction.CIRCULATION,
            duty_profile=DutyProfile.CONTINUOUS,
        ),
        process_context=ProcessContext(
            fluid_description_raw="Light water coolant",
            fluid_class=FluidClass.COOLANT_LIKE,
            viscosity_cp=1.2,
            temperature_c=80,
        ),
    )

    assert context.decision_context.decision_type == DecisionType.PUMP_SELECTION
    assert context.process_context.viscosity_cp == pytest.approx(1.2)


def test_validation_requires_proposed_family() -> None:
    with pytest.raises(ValueError, match="proposed_family"):
        DecisionContext(decision_type=DecisionType.PUMP_VALIDATION)


def test_slurry_requires_known_solids_state() -> None:
    with pytest.raises(ValueError, match="solids_present"):
        ProcessContext(
            fluid_description_raw="Slurry waste stream",
            fluid_class=FluidClass.SLURRY_OR_PARTICULATE,
            viscosity_cp=200,
            temperature_c=40,
        )

    process = ProcessContext(
        fluid_description_raw="Slurry waste stream",
        fluid_class=FluidClass.SLURRY_OR_PARTICULATE,
        viscosity_cp=200,
        temperature_c=40,
        solids_present=TernaryChoice.YES,
    )

    assert process.solids_present == TernaryChoice.YES

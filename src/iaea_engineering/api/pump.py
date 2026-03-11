from __future__ import annotations

from fastapi import APIRouter, HTTPException, Request, status
from pydantic import model_validator

from iaea_engineering.decision.pipeline import PumpDecisionPipeline
from iaea_engineering.models.base import EngineeringModel, NonEmptyStr
from iaea_engineering.models.decision import PumpDecisionResult
from iaea_engineering.models.enums import DecisionType
from iaea_engineering.models.intake import PartialPumpDecisionInput


class PumpDecisionRequest(EngineeringModel):
    user_message: NonEmptyStr | None = None
    decision_type: DecisionType | None = None
    structured_intake: PartialPumpDecisionInput | None = None

    @model_validator(mode="after")
    def validate_input_mode(self) -> "PumpDecisionRequest":
        if self.user_message is None and self.structured_intake is None:
            raise ValueError("either user_message or structured_intake must be provided")
        if self.structured_intake is not None and self.decision_type is None:
            raise ValueError("decision_type is required when structured_intake is provided")
        return self


def create_pump_router() -> APIRouter:
    router = APIRouter(prefix="/pump", tags=["pump"])

    @router.post("/decision", response_model=PumpDecisionResult)
    def pump_decision(payload: PumpDecisionRequest, request: Request) -> PumpDecisionResult:
        pipeline: PumpDecisionPipeline = request.app.state.pump_pipeline

        if payload.user_message is not None:
            outcome = pipeline.run_from_message(payload.user_message)
        else:
            outcome = pipeline.run_from_structured_intake(
                decision_type=payload.decision_type,
                intake=payload.structured_intake,
                raw_user_request=payload.user_message,
            )

        if outcome.result is None:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail={
                    "message": "decision context is incomplete",
                    "missing_required_fields": outcome.session.progress.missing_required_fields,
                    "next_question": outcome.session.progress.next_question,
                },
            )

        return outcome.result

    return router
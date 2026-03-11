from __future__ import annotations

from iaea_engineering.models.decision import CandidateFamilyAssessment
from iaea_engineering.models.enums import PumpFamily, SupportStrength


def initialize_candidates(families: list[PumpFamily]) -> dict[PumpFamily, CandidateFamilyAssessment]:
    return {
        family: CandidateFamilyAssessment(
            family=family,
            eligible=True,
            excluded=False,
            support_score=0,
            support_strength=SupportStrength.NONE,
        )
        for family in families
    }

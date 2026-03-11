from __future__ import annotations

from iaea_engineering.models.decision import CandidateFamilyAssessment
from iaea_engineering.models.enums import PumpFamily, SupportStrength


def ranked_candidates(
    candidates: list[CandidateFamilyAssessment],
) -> list[CandidateFamilyAssessment]:
    return sorted(
        candidates,
        key=lambda candidate: (
            candidate.excluded,
            -candidate.support_score,
            candidate.family.value,
        ),
    )


def top_eligible_candidates(
    candidates: list[CandidateFamilyAssessment],
) -> list[CandidateFamilyAssessment]:
    eligible = [candidate for candidate in ranked_candidates(candidates) if not candidate.excluded]
    if not eligible:
        return []
    top_score = eligible[0].support_score
    return [candidate for candidate in eligible if candidate.support_score == top_score]


def borderline_decision(candidates: list[CandidateFamilyAssessment]) -> bool:
    top_candidates = top_eligible_candidates(candidates)
    if len(top_candidates) != 2:
        return False
    return top_candidates[0].support_score == top_candidates[1].support_score


def choose_recommended_family(
    candidates: list[CandidateFamilyAssessment],
) -> tuple[PumpFamily | None, list[PumpFamily]]:
    eligible_ranked = [candidate for candidate in ranked_candidates(candidates) if not candidate.excluded]
    if not eligible_ranked:
        return None, []
    recommended = eligible_ranked[0].family
    alternatives = [candidate.family for candidate in eligible_ranked[1:3]]
    return recommended, alternatives


def is_strongly_dominant(candidates: list[CandidateFamilyAssessment]) -> bool:
    eligible_ranked = [candidate for candidate in ranked_candidates(candidates) if not candidate.excluded]
    if not eligible_ranked:
        return False
    leader = eligible_ranked[0]
    if leader.support_strength != SupportStrength.STRONG:
        return False
    if len(eligible_ranked) == 1:
        return True
    return leader.support_score > eligible_ranked[1].support_score

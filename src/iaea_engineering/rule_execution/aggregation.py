from __future__ import annotations

from iaea_engineering.models.decision import CandidateFamilyAssessment
from iaea_engineering.models.enums import PumpFamily, SupportStrength


AGGREGATION_WEIGHTS = {
    "strong": 3,
    "moderate": 2,
    "weak": 1,
    "not_supported": -1,
}


def apply_support_delta(
    candidate: CandidateFamilyAssessment,
    *,
    rule_id: str,
    delta_name: str,
    note: str | None = None,
) -> None:
    if candidate.excluded:
        return
    candidate.support_score += AGGREGATION_WEIGHTS[delta_name]
    candidate.triggered_rules.append(rule_id)
    if note:
        candidate.notes.append(note)


def exclude_candidate(candidate: CandidateFamilyAssessment, *, rule_id: str, reason: str) -> None:
    candidate.eligible = False
    candidate.excluded = True
    candidate.support_strength = SupportStrength.EXCLUDED
    candidate.triggered_rules.append(rule_id)
    candidate.blocked_reasons.append(reason)
    candidate.notes.append(reason)


def derive_support_strength(candidate: CandidateFamilyAssessment) -> CandidateFamilyAssessment:
    if candidate.excluded:
        candidate.support_strength = SupportStrength.EXCLUDED
        return candidate
    if candidate.support_score >= 3:
        candidate.support_strength = SupportStrength.STRONG
    elif candidate.support_score == 2:
        candidate.support_strength = SupportStrength.MODERATE
    elif candidate.support_score == 1:
        candidate.support_strength = SupportStrength.WEAK
    elif candidate.support_score <= 0:
        candidate.support_strength = SupportStrength.NOT_SUPPORTED
    return candidate


def finalize_candidate_assessments(
    candidates: dict[PumpFamily, CandidateFamilyAssessment],
) -> list[CandidateFamilyAssessment]:
    return [derive_support_strength(candidate) for candidate in candidates.values()]

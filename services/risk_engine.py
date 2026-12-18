from __future__ import annotations

from typing import Tuple

from config import RISK_MATRIX, DATA_SENSITIVITY_WEIGHTS


def risk_rating(likelihood: int, impact: int) -> str:
    likelihood = max(1, min(5, int(likelihood)))
    impact = max(1, min(5, int(impact)))
    return RISK_MATRIX[likelihood][impact]


def calculate_inherent(likelihood: int, impact: int) -> Tuple[float, str]:
    score = float(likelihood * impact)
    return score, risk_rating(likelihood, impact)


def calculate_residual(residual_likelihood: int, residual_impact: int) -> Tuple[float, str]:
    score = float(residual_likelihood * residual_impact)
    return score, risk_rating(residual_likelihood, residual_impact)


def derive_likelihood(sensitivity: str, volume_records: int, third_party_sharing: bool,
                      access_controls_strength: str, retention_months: int,
                      safeguards_strength: str) -> int:
    score = DATA_SENSITIVITY_WEIGHTS.get(sensitivity, 3)
    if volume_records > 1_000_000:
        score += 2
    elif volume_records > 100_000:
        score += 1
    if third_party_sharing:
        score += 1
    if access_controls_strength.lower() in {"weak", "none"}:
        score += 1
    if retention_months > 36:
        score += 1
    if safeguards_strength.lower() in {"weak", "none"}:
        score += 1
    return max(1, min(5, score))


def derive_impact(sensitivity: str, volume_records: int,
                  contains_special_category: bool) -> int:
    score = DATA_SENSITIVITY_WEIGHTS.get(sensitivity, 3)
    if volume_records > 1_000_000:
        score += 1
    if contains_special_category:
        score += 1
    return max(1, min(5, score))

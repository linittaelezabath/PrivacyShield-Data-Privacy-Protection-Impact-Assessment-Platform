from __future__ import annotations

from typing import Dict, Any, Tuple

from database.models import PrivacyAssessment
from services.risk_engine import calculate_inherent, calculate_residual


def dpia_criteria_met(description: str, data_categories: str, data_volume: int,
                      systematic_monitoring: bool = False,
                      large_scale_sensitive: bool = False,
                      profiling: bool = False) -> Tuple[bool, str]:
    reasons = []
    if systematic_monitoring:
        reasons.append("systematic monitoring of a publicly accessible area")
    if large_scale_sensitive:
        reasons.append("large-scale processing of special category or highly sensitive data")
    if profiling:
        reasons.append("automated decision-making or profiling with legal/significant effects")
    if data_volume >= 100_000:
        reasons.append("large volume of data subjects (≥100,000)")
    if any(token in (data_categories or "").lower() for token in
           ("biometric", "health", "financial", "criminal", "children")):
        reasons.append("sensitive or financial data categories present")
    if reasons:
        return True, "High-risk indicators: " + "; ".join(reasons)
    return False, "No mandatory GDPR Art. 35 high-risk trigger identified on the facts provided. A general PIA may still be appropriate."


def score_assessment(assessment: PrivacyAssessment) -> Dict[str, Any]:
    sensitivity = "Sensitive Personal Data" if "sensitive" in (assessment.data_categories or "").lower() else "Confidential"
    volume = assessment.data_volume or 0
    sharing = bool(assessment.sharing and assessment.sharing.strip())
    third_party = "third" in (assessment.sharing or "").lower() or "vendor" in (assessment.sharing or "").lower()
    access = "weak" if "no access control" in (assessment.security_controls or "").lower() else "moderate"
    safeguards = "weak" if "no encryption" in (assessment.security_controls or "").lower() else "moderate"

    likelihood = 3
    impact = 3
    if sensitivity == "Sensitive Personal Data":
        impact = 4
    if volume >= 100_000:
        likelihood += 1
        impact += 1
    if third_party or sharing:
        likelihood += 1
    if access == "weak":
        likelihood += 1
    if safeguards == "weak":
        likelihood += 1

    likelihood = max(1, min(5, likelihood))
    impact = max(1, min(5, impact))
    inherent_score, inherent_rating = calculate_inherent(likelihood, impact)

    residual_likelihood = max(1, likelihood - 1)
    residual_impact = max(1, impact - 1)
    residual_score, residual_rating = calculate_residual(residual_likelihood, residual_impact)

    return {
        "inherent_score": inherent_score,
        "inherent_rating": inherent_rating,
        "residual_score": residual_score,
        "residual_rating": residual_rating,
        "dpia_criteria_met": dpia_criteria_met(
            assessment.description, assessment.data_categories, volume
        ),
    }


def assessment_completion_percentage(assessments) -> float:
    if not assessments:
        return 0.0
    completed = sum(1 for a in assessments if a.status.lower() in {"completed", "approved", "closed"})
    return round((completed / len(assessments)) * 100, 1)

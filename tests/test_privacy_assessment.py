from database.models import PrivacyAssessment
from services.privacy_engine import score_assessment


def _assessment(**kwargs):
    defaults = dict(
        title="Test", description="", purpose="", data_categories="",
        data_subject_categories="Customers", data_volume=0,
        sharing="", necessity="", proportionality="", privacy_risks="",
        security_controls="", mitigation="",
    )
    defaults.update(kwargs)
    return PrivacyAssessment(**defaults)


def test_scores_and_rating():
    a = _assessment(data_categories="Sensitive personal data", data_volume=250000,
                    sharing="Vendor; Regulator", security_controls="Encryption at rest")
    result = score_assessment(a)
    assert result["inherent_score"] >= 9
    assert result["residual_score"] < result["inherent_score"]
    assert result["residual_rating"] in {"Low", "Medium", "High", "Critical"}


def test_dpia_criteria_flag():
    a = _assessment(data_categories="Health data", data_volume=150000)
    result = score_assessment(a)
    assert result["dpia_criteria_met"][0] is True

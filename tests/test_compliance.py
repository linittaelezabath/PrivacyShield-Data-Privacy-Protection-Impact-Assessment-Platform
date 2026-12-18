from services.compliance_engine import DPDP_REQUIREMENTS, GDPR_REQUIREMENTS


def test_dpdp_has_core_obligations():
    ids = {r["requirement_id"] for r in DPDP_REQUIREMENTS}
    assert "DPDP-01" in ids
    assert "DPDP-06" in ids
    assert "DPDP-09" in ids
    assert len(ids) == 9


def test_gdpr_has_article_35_and_33():
    articles = {r["article_or_section"] for r in GDPR_REQUIREMENTS}
    assert "Article 35" in articles
    assert "Articles 33-34" in articles
    assert len(GDPR_REQUIREMENTS) == 10


def test_sdf_applicability_is_conditional():
    sdf = next(r for r in DPDP_REQUIREMENTS if r["requirement_id"] == "DPDP-09")
    assert "only if notified" in sdf["applicability"].lower()

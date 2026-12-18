"""End-to-end checks against a temporary SQLite database."""
import importlib
import sys

import pytest


@pytest.fixture()
def fresh_db(tmp_path, monkeypatch):
    monkeypatch.setenv("PRIVACYSHIELD_DB", str(tmp_path / "test.db"))
    for name in [m for m in sys.modules if m.split(".")[0] in {"config", "database", "services"}]:
        del sys.modules[name]
    db = importlib.import_module("database.db")
    seed = importlib.import_module("database.seed")
    db.init_db()
    seed.seed_all()
    return db


def test_seed_login_and_audit(fresh_db):
    from sqlalchemy import select, func
    from database.models import DataAsset, AuditLog, ComplianceRequirement
    from services.auth import authenticate, write_audit

    assert authenticate("admin", "Admin@123")["role"] == "Admin"
    assert authenticate("admin", "nope") is None

    with fresh_db.session_scope() as s:
        assert s.scalar(select(func.count(DataAsset.id))) == 4
        assert s.scalar(select(func.count(ComplianceRequirement.id))) == 19

    # Audit write inside an open write transaction must not deadlock SQLite.
    with fresh_db.session_scope() as ws:
        ws.add(DataAsset(asset_name="X", data_category="c", data_subject_type="s",
                         data_owner="o", processing_purpose="p", collection_source="src",
                         storage_location="loc", sensitivity="Internal"))
        ws.flush()
        write_audit("tester", "CREATE", "DataAsset", 99, new_value={"a": 1})
    with fresh_db.session_scope() as s:
        assert s.scalar(select(func.count(AuditLog.id))) == 1


def test_pdf_reports_build(fresh_db):
    from services.report_generator import pdf_dpdp_report, pdf_breach_report
    assert pdf_dpdp_report([{"requirement_id": "DPDP-01", "title": "A & B <x>", "status": "Compliant"}])[:4] == b"%PDF"
    assert pdf_breach_report({"incident_ref": "INC-1"})[:4] == b"%PDF"

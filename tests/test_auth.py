from services.auth import hash_password, verify_password, has_permission
from config import ROLE_PERMISSIONS


def test_password_hash_roundtrip():
    hashed = hash_password("StrongPass!23")
    assert hashed != "StrongPass!23"
    assert verify_password("StrongPass!23", hashed)
    assert not verify_password("wrong", hashed)


def test_role_permissions():
    assert has_permission("Admin", "manage_users")
    assert has_permission("Privacy Analyst", "write")
    assert not has_permission("Auditor", "write")
    assert has_permission("Auditor", "read")
    assert "delete" not in ROLE_PERMISSIONS["Privacy Analyst"]

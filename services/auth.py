from __future__ import annotations

import json
from typing import Optional, Dict, Any

import bcrypt
from sqlalchemy import select

from config import ROLE_PERMISSIONS, DEMO_USERS
from database.db import session_scope, current_session
from database.models import User, AuditLog, utcnow


def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def verify_password(password: str, password_hash: str) -> bool:
    try:
        return bcrypt.checkpw(password.encode("utf-8"), password_hash.encode("utf-8"))
    except (ValueError, TypeError):
        return False


def authenticate(username: str, password: str) -> Optional[Dict[str, Any]]:
    with session_scope() as session:
        user = session.scalar(select(User).where(User.username == username, User.is_active.is_(True)))
        if not user or not verify_password(password, user.password_hash):
            return None
        return {"id": user.id, "username": user.username, "full_name": user.full_name,
                "role": user.role, "email": user.email}


def has_permission(role: str, permission: str) -> bool:
    return permission in ROLE_PERMISSIONS.get(role, set())


def ensure_demo_users() -> None:
    with session_scope() as session:
        for username, details in DEMO_USERS.items():
            existing = session.scalar(select(User).where(User.username == username))
            if existing:
                continue
            session.add(User(
                username=username,
                full_name=details["full_name"],
                email=details["email"],
                password_hash=hash_password(details["password"]),
                role=details["role"],
            ))


def _serialise(value: Any) -> Optional[str]:
    if value is None:
        return None
    if isinstance(value, str):
        return value[:5000]
    return json.dumps(value, default=str)[:5000]


def write_audit(username: str, action: str, entity_type: str,
                entity_id: Optional[str] = None,
                previous_value: Optional[Any] = None,
                new_value: Optional[Any] = None) -> None:
    """Append an audit entry. Joins the caller's open transaction when there is one
    (avoids SQLite writer deadlocks); otherwise uses its own session."""
    entry = AuditLog(
        username=username,
        timestamp=utcnow(),
        action=action,
        entity_type=entity_type,
        entity_id=str(entity_id) if entity_id is not None else None,
        previous_value=_serialise(previous_value),
        new_value=_serialise(new_value),
    )
    active = current_session()
    if active is not None:
        active.add(entry)
        return
    with session_scope() as session:
        session.add(entry)

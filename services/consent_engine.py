from __future__ import annotations

from typing import List

from sqlalchemy import select
from sqlalchemy.orm import Session

from database.models import ConsentRecord, utcnow


def record_consent(session: Session, data_principal_ref: str, purpose: str,
                   lawful_basis: str = "Consent", source: str = "Web form",
                   notes: str = "") -> ConsentRecord:
    record = ConsentRecord(
        data_principal_ref=data_principal_ref,
        purpose=purpose,
        lawful_basis=lawful_basis,
        status="Granted",
        consent_timestamp=utcnow(),
        source=source,
        notes=notes,
    )
    session.add(record)
    session.flush()
    return record


def withdraw_consent(session: Session, consent_id: int, reason: str = "") -> ConsentRecord:
    record = session.get(ConsentRecord, consent_id)
    if not record:
        raise ValueError("Consent record not found")
    record.status = "Withdrawn"
    record.withdrawal_timestamp = utcnow()
    record.notes = (record.notes + f"\nWithdrawal reason: {reason}").strip()
    return record


def consent_compliance_percentage(session: Session) -> float:
    records = list(session.scalars(select(ConsentRecord)).all())
    if not records:
        return 0.0
    compliant = sum(1 for r in records if r.status == "Granted" and r.consent_timestamp is not None)
    return round((compliant / len(records)) * 100, 1)


def consent_history(session: Session, data_principal_ref: str) -> List[ConsentRecord]:
    return list(session.scalars(
        select(ConsentRecord)
        .where(ConsentRecord.data_principal_ref == data_principal_ref)
        .order_by(ConsentRecord.consent_timestamp.desc())
    ).all())

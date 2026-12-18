from __future__ import annotations

import streamlit as st
import pandas as pd
from sqlalchemy import select

from config import ROLE_PERMISSIONS
from database.db import session_scope
from database.models import ConsentRecord
from services.auth import write_audit
from services.consent_engine import record_consent, withdraw_consent, consent_compliance_percentage


def render(user: dict) -> None:
    st.header("Consent Management")
    st.caption("Consent is one lawful basis; it is not the only lawful basis under GDPR or DPDP.")

    with session_scope() as session:
        records = list(session.scalars(select(ConsentRecord).order_by(
            ConsentRecord.consent_timestamp.desc())).all())
        st.metric("Consent compliance", f"{consent_compliance_percentage(session)}%")
        if records:
            df = pd.DataFrame([{
                "ID": r.id, "Data principal": r.data_principal_ref, "Purpose": r.purpose,
                "Lawful basis": r.lawful_basis, "Status": r.status,
                "Consent timestamp": r.consent_timestamp,
                "Withdrawal timestamp": r.withdrawal_timestamp,
                "Source": r.source, "Notes": r.notes,
            } for r in records])
            st.dataframe(df, width="stretch", hide_index=True)
        else:
            st.info("No consent records.")

        if "write" not in ROLE_PERMISSIONS.get(user["role"], set()):
            return

        st.subheader("Record consent")
        with st.form("consent_form"):
            ref = st.text_input("Data principal reference *", placeholder="CUST-0004")
            purpose = st.text_input("Purpose *")
            basis = st.selectbox("Lawful basis", ["Consent", "Contract", "Legal obligation"])
            source = st.text_input("Source", value="Web form")
            notes = st.text_area("Notes")
            submitted = st.form_submit_button("Record consent")
            if submitted:
                if not ref or not purpose:
                    st.error("Reference and purpose are required.")
                else:
                    with session_scope() as ws:
                        rec = record_consent(ws, ref, purpose, basis, source, notes)
                        write_audit(user["username"], "CREATE", "ConsentRecord", rec.id,
                                    new_value={"reference": ref, "purpose": purpose})
                    st.success("Consent recorded.")
                    st.rerun()

        st.subheader("Withdraw consent")
        granted = [r for r in records if r.status == "Granted"]
        if granted:
            options = {f"#{r.id} — {r.data_principal_ref} — {r.purpose}": r.id for r in granted}
            label = st.selectbox("Select consent", list(options.keys()))
            reason = st.text_input("Withdrawal reason")
            if st.button("Withdraw consent"):
                with session_scope() as ws:
                    withdraw_consent(ws, options[label], reason)
                    write_audit(user["username"], "WITHDRAW", "ConsentRecord", options[label],
                                new_value={"reason": reason})
                st.success("Consent withdrawn.")
                st.rerun()
        else:
            st.info("No granted consents available to withdraw.")

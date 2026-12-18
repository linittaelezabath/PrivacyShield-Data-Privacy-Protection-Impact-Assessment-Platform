from __future__ import annotations

import streamlit as st
import pandas as pd
from sqlalchemy import select

from config import ROLE_PERMISSIONS
from database.db import session_scope
from database.models import PrivacyRisk
from services.auth import write_audit
from services.report_generator import pdf_risk_report
from services.risk_engine import calculate_inherent, calculate_residual


def render(user: dict) -> None:
    st.header("Privacy Risk Register")
    st.caption("Inherent Risk = Likelihood × Impact. Residual Risk = Residual Likelihood × Residual Impact. "
               "Configurable 5×5 matrix.")

    with session_scope() as session:
        risks = list(session.scalars(select(PrivacyRisk).order_by(
            PrivacyRisk.residual_score.desc())).all())
        if risks:
            df = pd.DataFrame([{
                "ID": r.id, "Risk": r.risk_title, "Asset / activity": r.asset_or_activity,
                "Inherent L": r.inherent_likelihood, "Inherent I": r.inherent_impact,
                "Inherent score": r.inherent_score, "Inherent rating": r.inherent_rating,
                "Residual L": r.residual_likelihood, "Residual I": r.residual_impact,
                "Residual score": r.residual_score, "Residual rating": r.residual_rating,
                "Owner": r.risk_owner, "Treatment": r.treatment_strategy,
                "Status": r.status, "Mitigation": r.mitigation_plan,
            } for r in risks])
            st.dataframe(df, width="stretch", hide_index=True)
            st.download_button(
                "Download risk register PDF",
                data=pdf_risk_report([{
                    "risk_title": r.risk_title,
                    "inherent_score": r.inherent_score, "inherent_rating": r.inherent_rating,
                    "residual_score": r.residual_score, "residual_rating": r.residual_rating,
                    "risk_owner": r.risk_owner, "status": r.status,
                    "mitigation_plan": r.mitigation_plan,
                } for r in risks]),
                file_name="privacy_risk_report.pdf", mime="application/pdf",
            )
        else:
            st.info("No risks recorded.")

        if "write" not in ROLE_PERMISSIONS.get(user["role"], set()):
            return

        st.subheader("Add a risk")
        with st.form("risk_form"):
            title = st.text_input("Risk title *")
            description = st.text_area("Risk description *")
            asset = st.text_input("Asset or processing activity")
            cols = st.columns(4)
            il = cols[0].slider("Inherent likelihood", 1, 5, 3)
            ii = cols[1].slider("Inherent impact", 1, 5, 3)
            rl = cols[2].slider("Residual likelihood", 1, 5, 2)
            ri = cols[3].slider("Residual impact", 1, 5, 2)
            controls = st.text_area("Existing controls")
            strategy = st.selectbox("Treatment strategy", ["Mitigate", "Accept", "Transfer", "Avoid"])
            mitigation = st.text_area("Mitigation plan")
            owner = st.text_input("Risk owner")
            status = st.selectbox("Status", ["Open", "In Progress", "Treated", "Accepted", "Closed"])
            submitted = st.form_submit_button("Save risk")
            if submitted:
                if not title or not description:
                    st.error("Title and description are required.")
                else:
                    with session_scope() as ws:
                        risk = PrivacyRisk(
                            risk_title=title, description=description, asset_or_activity=asset,
                            inherent_likelihood=il, inherent_impact=ii,
                            residual_likelihood=rl, residual_impact=ri,
                            existing_controls=controls, treatment_strategy=strategy,
                            mitigation_plan=mitigation, risk_owner=owner, status=status,
                        )
                        risk.inherent_score, risk.inherent_rating = calculate_inherent(il, ii)
                        risk.residual_score, risk.residual_rating = calculate_residual(rl, ri)
                        ws.add(risk)
                        ws.flush()
                        write_audit(user["username"], "CREATE", "PrivacyRisk", risk.id,
                                    new_value={"risk_title": title, "residual_rating": risk.residual_rating})
                    st.success("Risk saved.")
                    st.rerun()

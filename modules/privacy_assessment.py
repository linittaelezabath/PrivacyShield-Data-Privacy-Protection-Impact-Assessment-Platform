from __future__ import annotations

import streamlit as st
import pandas as pd
from sqlalchemy import select

from config import ROLE_PERMISSIONS
from database.db import session_scope
from database.models import PrivacyAssessment
from services.auth import write_audit
from services.privacy_engine import score_assessment


def render(user: dict) -> None:
    st.header("Privacy Impact Assessment (PIA / DPIA)")
    st.warning(
        "A general PIA is a broader privacy risk assessment. A formal GDPR DPIA is legally required only "
        "for processing likely to result in a high risk to the rights and freedoms of natural persons "
        "(Art. 35). The application records the criteria met but does not make the legal determination."
    )

    with session_scope() as session:
        assessments = list(session.scalars(select(PrivacyAssessment).order_by(
            PrivacyAssessment.id.desc())).all())
        if assessments:
            df = pd.DataFrame([{
                "ID": a.id, "Title": a.title, "Type": a.assessment_type,
                "Status": a.status, "Inherent": a.inherent_risk_score,
                "Residual": a.residual_risk_score, "Rating": a.risk_rating,
                "DPIA criteria": a.dpia_criteria_met,
            } for a in assessments])
            st.dataframe(df, width="stretch", hide_index=True)
        else:
            st.info("No assessments yet.")

        if "write" not in ROLE_PERMISSIONS.get(user["role"], set()):
            return

        st.subheader("Create an assessment")
        with st.form("pia_form"):
            title = st.text_input("Assessment title *")
            atype = st.selectbox("Assessment type", ["PIA", "DPIA"])
            description = st.text_area("Processing activity description *")
            purpose = st.text_area("Purpose of processing *")
            categories = st.text_input("Categories of personal data *")
            subjects = st.text_input("Categories of data principals", value="Customers")
            volume = st.number_input("Data volume", min_value=0, value=1000, step=1000)
            sharing = st.text_area("Data sharing recipients")
            necessity = st.text_area("Necessity assessment")
            proportionality = st.text_area("Proportionality assessment")
            risks = st.text_area("Privacy risks identified")
            controls = st.text_area("Existing security controls")
            mitigation = st.text_area("Mitigation recommendations")
            submitted = st.form_submit_button("Save assessment")

            if submitted:
                if not all([title, description, purpose, categories]):
                    st.error("Title, description, purpose and data categories are required.")
                else:
                    with session_scope() as ws:
                        a = PrivacyAssessment(
                            title=title, assessment_type=atype, description=description,
                            purpose=purpose, data_categories=categories,
                            data_subject_categories=subjects, data_volume=int(volume),
                            sharing=sharing, necessity=necessity, proportionality=proportionality,
                            privacy_risks=risks, security_controls=controls, mitigation=mitigation,
                            status="Draft", assessed_by=user["username"],
                        )
                        scores = score_assessment(a)
                        a.inherent_risk_score = scores["inherent_score"]
                        a.residual_risk_score = scores["residual_score"]
                        a.risk_rating = scores["residual_rating"]
                        a.dpia_criteria_met = scores["dpia_criteria_met"][0]
                        ws.add(a)
                        ws.flush()
                        write_audit(user["username"], "CREATE", "PrivacyAssessment", a.id,
                                    new_value={"title": title, "risk_rating": a.risk_rating})
                    st.success(f"Assessment saved. Residual rating: {scores['residual_rating']}")
                    st.rerun()

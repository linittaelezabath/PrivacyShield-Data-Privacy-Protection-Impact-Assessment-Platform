from __future__ import annotations

import streamlit as st
import pandas as pd
import plotly.express as px
from sqlalchemy import select, func

from database.db import session_scope
from database.models import (
    DataAsset, PrivacyRisk, PrivacyAssessment, VendorAssessment, DataBreach,
)
from services.privacy_engine import assessment_completion_percentage
from services.consent_engine import consent_compliance_percentage


def render(user: dict | None = None) -> None:
    st.header("Executive Privacy Dashboard")
    with session_scope() as session:
        total_assets = session.scalar(select(func.count(DataAsset.id))) or 0
        total_risks = session.scalar(select(func.count(PrivacyRisk.id))) or 0
        critical_high = session.scalar(select(func.count(PrivacyRisk.id)).where(
            PrivacyRisk.inherent_rating.in_(["Critical", "High"]))) or 0
        assessments = list(session.scalars(select(PrivacyAssessment)).all())
        completion = assessment_completion_percentage(assessments)
        consent_pct = consent_compliance_percentage(session)
        vendors_assessed = session.scalar(select(func.count(VendorAssessment.id))) or 0
        open_breaches = session.scalar(select(func.count(DataBreach.id)).where(
            DataBreach.investigation_status.notin_(["Closed", "Contained"]))) or 0

        cols = st.columns(4)
        cols[0].metric("Personal data assets", total_assets)
        cols[1].metric("Privacy risks", total_risks)
        cols[2].metric("Critical / high risks", critical_high)
        cols[3].metric("Assessment completion", f"{completion}%")
        cols = st.columns(3)
        cols[0].metric("Consent compliance", f"{consent_pct}%")
        cols[1].metric("Vendors assessed", vendors_assessed)
        cols[2].metric("Open breach incidents", open_breaches)

        st.divider()
        left, right = st.columns(2)

        risks = list(session.scalars(select(PrivacyRisk)).all())
        if risks:
            risk_df = pd.DataFrame([{"Rating": r.inherent_rating, "Risk": r.risk_title} for r in risks])
            fig = px.histogram(risk_df, x="Rating", color="Rating",
                               color_discrete_map={"Low": "#2e7d32", "Medium": "#f9a825",
                                                   "High": "#ef6c00", "Critical": "#c62828"},
                               title="Privacy risk distribution")
            left.plotly_chart(fig, width="stretch")
        else:
            left.info("No risk records yet.")

        assets = list(session.scalars(select(DataAsset)).all())
        if assets:
            asset_df = pd.DataFrame([{"Sensitivity": a.sensitivity, "Asset": a.asset_name} for a in assets])
            fig = px.pie(asset_df, names="Sensitivity", title="Data classification")
            right.plotly_chart(fig, width="stretch")

        st.subheader("Privacy assessment summary")
        if assessments:
            df = pd.DataFrame([{
                "Title": a.title, "Type": a.assessment_type, "Status": a.status,
                "Inherent risk": a.inherent_risk_score, "Rating": a.risk_rating,
                "DPIA criteria met": a.dpia_criteria_met,
            } for a in assessments])
            st.dataframe(df, width="stretch", hide_index=True)
        else:
            st.info("No assessments yet.")

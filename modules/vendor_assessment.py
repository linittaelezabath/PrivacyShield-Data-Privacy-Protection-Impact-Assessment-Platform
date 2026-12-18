from __future__ import annotations

import streamlit as st
import pandas as pd
from sqlalchemy import select

from config import ROLE_PERMISSIONS
from database.db import session_scope
from database.models import Vendor, VendorAssessment
from services.auth import write_audit
from services.report_generator import pdf_vendor_report


def _rating(score: float) -> str:
    if score >= 36:
        return "Low"
    if score >= 27:
        return "Medium"
    if score >= 18:
        return "High"
    return "Critical"


def render(user: dict) -> None:
    st.header("Third-Party Privacy Assessment")
    st.caption("Questionnaire scores are 1–5 per domain (max 45). Higher scores indicate stronger privacy controls; "
               "the risk rating reflects residual vendor risk (high score → Low risk).")

    with session_scope() as session:
        assessments = list(session.scalars(select(VendorAssessment).order_by(
            VendorAssessment.id.desc())).all())
        if assessments:
            df = pd.DataFrame([{
                "Vendor": a.vendor.vendor_name, "Score": a.total_score,
                "Rating": a.risk_rating, "DPA": a.vendor.dpa_in_place,
                "Assessor": a.assessor, "Date": a.assessment_date,
            } for a in assessments])
            st.dataframe(df, width="stretch", hide_index=True)
            st.download_button(
                "Download vendor assessment PDF",
                data=pdf_vendor_report([{
                    "vendor_name": a.vendor.vendor_name, "total_score": a.total_score,
                    "risk_rating": a.risk_rating, "dpa_in_place": a.vendor.dpa_in_place,
                    "assessor": a.assessor, "notes": a.notes,
                } for a in assessments]),
                file_name="vendor_assessment_report.pdf", mime="application/pdf",
            )
        else:
            st.info("No vendor assessments.")

        if "write" not in ROLE_PERMISSIONS.get(user["role"], set()):
            return

        st.subheader("Run a vendor assessment")
        with st.form("vendor_form"):
            name = st.text_input("Vendor name *")
            service = st.text_input("Service description")
            access = st.text_input("Data access")
            country = st.text_input("Country", value="India")
            dpa = st.checkbox("Data processing agreement in place")
            scores = {}
            domains = [
                ("data_access_score", "Data access controls"),
                ("dpa_score", "DPA quality"),
                ("safeguards_score", "Data protection safeguards"),
                ("encryption_score", "Encryption"),
                ("access_management_score", "Access management"),
                ("retention_score", "Data retention"),
                ("incident_response_score", "Incident response"),
                ("subprocessor_score", "Subprocessor management"),
                ("transfer_score", "International transfer safeguards"),
            ]
            cols = st.columns(3)
            for i, (key, label) in enumerate(domains):
                scores[key] = cols[i % 3].slider(label, 1, 5, 3, key=key)
            assessor = st.text_input("Assessor", value=user["full_name"])
            notes = st.text_area("Notes")
            submitted = st.form_submit_button("Save assessment")
            if submitted:
                if not name:
                    st.error("Vendor name is required.")
                else:
                    total = sum(scores.values())
                    with session_scope() as ws:
                        vendor = ws.scalar(select(Vendor).where(Vendor.vendor_name == name))
                        if not vendor:
                            vendor = Vendor(vendor_name=name, service_description=service,
                                            data_access=access, country=country,
                                            dpa_in_place=dpa)
                            ws.add(vendor)
                            ws.flush()
                        va = VendorAssessment(vendor_id=vendor.id, total_score=total,
                                              risk_rating=_rating(total), assessor=assessor,
                                              notes=notes, **scores)
                        ws.add(va)
                        ws.flush()
                        write_audit(user["username"], "CREATE", "VendorAssessment", va.id,
                                    new_value={"vendor": name, "score": total, "rating": _rating(total)})
                    st.success(f"Vendor assessment saved. Rating: {_rating(total)}")
                    st.rerun()

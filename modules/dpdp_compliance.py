from __future__ import annotations

import streamlit as st
import pandas as pd

from config import ROLE_PERMISSIONS
from database.db import session_scope
from services.auth import write_audit
from services.compliance_engine import (
    list_requirements, compliance_score, update_requirement, add_finding,
)
from services.report_generator import pdf_dpdp_report

STATUSES = ["Not Assessed", "Compliant", "Partially Compliant", "Not Compliant", "Not Applicable"]


def render(user: dict) -> None:
    st.header("DPDP Act 2023 Compliance")
    st.caption("Mapped to the Digital Personal Data Protection Act, 2023 and DPDP Rules, 2025. "
               "Assessment date: 2026-12-18. Obligations are phased; not every obligation applies to every organisation.")

    with session_scope() as session:
        reqs = list_requirements(session, "DPDP")
        score = compliance_score(session, "DPDP")
        st.metric("DPDP compliance score", f"{score}%")

        if reqs:
            df = pd.DataFrame([{
                "ID": r.requirement_id, "Reference": r.article_or_section,
                "Requirement": r.title, "Applicability": r.applicability,
                "Status": r.status, "Evidence": r.evidence,
                "Gap": r.gap, "Remediation": r.remediation,
            } for r in reqs])
            st.dataframe(df, width="stretch", hide_index=True)

        st.download_button(
            "Download DPDP compliance PDF",
            data=pdf_dpdp_report([{
                "requirement_id": r.requirement_id,
                "article_or_section": r.article_or_section,
                "title": r.title, "status": r.status,
                "gap": r.gap, "remediation": r.remediation,
            } for r in reqs]),
            file_name="dpdp_compliance_report.pdf",
            mime="application/pdf",
        )

        if "write" not in ROLE_PERMISSIONS.get(user["role"], set()):
            return

        st.subheader("Update requirement assessment")
        ids = [r.requirement_id for r in reqs]
        selected = st.selectbox("Requirement", ids, key="dpdp_req_select")
        req = next(r for r in reqs if r.requirement_id == selected)
        status = st.selectbox("Status", STATUSES, index=STATUSES.index(req.status),
                              key=f"dpdp_status_{selected}")
        evidence = st.text_area("Evidence", value=req.evidence, key=f"dpdp_ev_{selected}")
        gap = st.text_area("Identified gap", value=req.gap, key=f"dpdp_gap_{selected}")
        remediation = st.text_area("Recommended remediation", value=req.remediation,
                                   key=f"dpdp_rem_{selected}")
        if st.button("Update DPDP requirement"):
            previous_status = req.status
            with session_scope() as ws:
                update_requirement(ws, selected, status=status, evidence=evidence,
                                   gap=gap, remediation=remediation)
                write_audit(user["username"], "UPDATE", "ComplianceRequirement", selected,
                            previous_value={"status": previous_status}, new_value={"status": status})
            st.success("Requirement updated.")
            st.rerun()

        st.subheader("Add a compliance finding")
        with st.form("dpdp_finding"):
            finding = st.text_area("Finding")
            severity = st.selectbox("Severity", ["Low", "Medium", "High", "Critical"])
            owner = st.text_input("Owner")
            submitted = st.form_submit_button("Add finding")
            if submitted and finding:
                with session_scope() as ws:
                    add_finding(ws, selected, finding, severity, owner)
                    write_audit(user["username"], "CREATE", "ComplianceFinding", selected,
                                new_value={"finding": finding, "severity": severity})
                st.success("Finding added.")

from __future__ import annotations

import streamlit as st
import pandas as pd
from sqlalchemy import select

from config import ROLE_PERMISSIONS
from database.db import session_scope
from database.models import DataBreach, utcnow
from services.auth import write_audit
from services.report_generator import pdf_breach_report

NOTIFY_STATUSES = ["Not Assessed", "Assessment Pending", "Notified", "Not Required"]


def render(user: dict) -> None:
    st.header("Data Breach Management")
    st.caption("GDPR and DPDP notification workflows are assessed separately. Not every breach triggers the same notification obligations.")

    with session_scope() as session:
        breaches = list(session.scalars(select(DataBreach).order_by(
            DataBreach.discovery_date.desc())).all())
        if breaches:
            df = pd.DataFrame([{
                "Ref": b.incident_ref, "Title": b.title, "Type": b.incident_type,
                "Classification": b.classification, "Individuals": b.affected_individuals,
                "Status": b.investigation_status,
                "GDPR notify": b.gdpr_notification_required,
                "GDPR status": b.gdpr_notification_status,
                "DPDP notify": b.dpdp_notification_required,
                "DPDP status": b.dpdp_notification_status,
            } for b in breaches])
            st.dataframe(df, width="stretch", hide_index=True)

            selected_ref = st.selectbox("Select incident for report", [b.incident_ref for b in breaches])
            b = next(x for x in breaches if x.incident_ref == selected_ref)
            st.download_button(
                "Download breach incident PDF",
                data=pdf_breach_report({
                    "incident_ref": b.incident_ref, "title": b.title,
                    "description": b.description, "classification": b.classification,
                    "affected_individuals": b.affected_individuals,
                    "potential_impact": b.potential_impact,
                    "containment_measures": b.containment_measures,
                    "gdpr_notification_required": b.gdpr_notification_required,
                    "gdpr_notification_status": b.gdpr_notification_status,
                    "gdpr_notification_reason": b.gdpr_notification_reason,
                    "dpdp_notification_required": b.dpdp_notification_required,
                    "dpdp_notification_status": b.dpdp_notification_status,
                    "dpdp_notification_reason": b.dpdp_notification_reason,
                }),
                file_name=f"{b.incident_ref}_breach_report.pdf", mime="application/pdf",
            )
        else:
            st.info("No breach incidents recorded.")

        if "write" not in ROLE_PERMISSIONS.get(user["role"], set()):
            return

        st.subheader("Record or update a breach")
        st.caption("Enter an existing incident reference to update that incident.")
        with st.form("breach_form"):
            ref = st.text_input("Incident reference *", placeholder="INC-2026-002")
            title = st.text_input("Title *")
            description = st.text_area("Description *")
            itype = st.selectbox("Incident type", ["Confidentiality breach", "Integrity breach",
                                                   "Availability breach", "Combined"])
            classification = st.selectbox("Classification", ["Low", "Medium", "High", "Critical"])
            individuals = st.number_input("Affected individuals", min_value=0, value=0, step=1)
            data_involved = st.text_area("Personal data involved")
            impact = st.text_area("Potential impact")
            containment = st.text_area("Containment measures")
            status = st.selectbox("Investigation status", ["Open", "Contained", "Investigating", "Closed"])
            remediation = st.text_area("Remediation actions")

            st.markdown("**GDPR notification assessment (Arts. 33–34)**")
            gdpr_required = st.checkbox("GDPR notification required?")
            gdpr_status = st.selectbox("GDPR notification status", NOTIFY_STATUSES)
            gdpr_reason = st.text_area("GDPR notification rationale")

            st.markdown("**DPDP notification assessment (Section 8(6), Rule 7)**")
            dpdp_required = st.checkbox("DPDP notification required?")
            dpdp_status = st.selectbox("DPDP notification status", NOTIFY_STATUSES)
            dpdp_reason = st.text_area("DPDP notification rationale")

            submitted = st.form_submit_button("Save incident")
            if submitted:
                if not all([ref, title, description]):
                    st.error("Reference, title and description are required.")
                else:
                    with session_scope() as ws:
                        existing = ws.scalar(select(DataBreach).where(DataBreach.incident_ref == ref))
                        if existing:
                            existing.title = title
                            existing.description = description
                            existing.incident_type = itype
                            existing.classification = classification
                            existing.affected_individuals = int(individuals)
                            existing.personal_data_involved = data_involved
                            existing.potential_impact = impact
                            existing.containment_measures = containment
                            existing.investigation_status = status
                            existing.remediation_actions = remediation
                            existing.closed_at = utcnow() if status == "Closed" else None
                            existing.gdpr_notification_required = gdpr_required
                            existing.gdpr_notification_status = gdpr_status
                            existing.gdpr_notification_reason = gdpr_reason
                            existing.dpdp_notification_required = dpdp_required
                            existing.dpdp_notification_status = dpdp_status
                            existing.dpdp_notification_reason = dpdp_reason
                            action = "UPDATE"
                            entity_id = existing.id
                        else:
                            breach = DataBreach(
                                incident_ref=ref, title=title, description=description,
                                incident_type=itype, classification=classification,
                                personal_data_involved=data_involved,
                                affected_individuals=int(individuals), potential_impact=impact,
                                containment_measures=containment, investigation_status=status,
                                remediation_actions=remediation,
                                gdpr_notification_required=gdpr_required,
                                gdpr_notification_status=gdpr_status,
                                gdpr_notification_reason=gdpr_reason,
                                dpdp_notification_required=dpdp_required,
                                dpdp_notification_status=dpdp_status,
                                dpdp_notification_reason=dpdp_reason,
                            )
                            ws.add(breach)
                            ws.flush()
                            action = "CREATE"
                            entity_id = breach.id
                        write_audit(user["username"], action, "DataBreach", entity_id,
                                    new_value={"incident_ref": ref, "classification": classification})
                    st.success("Incident saved.")
                    st.rerun()

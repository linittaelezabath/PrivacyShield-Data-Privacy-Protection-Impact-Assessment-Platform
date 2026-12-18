from __future__ import annotations

from datetime import datetime, timedelta, timezone

from sqlalchemy import select

from database.db import session_scope
from database.models import (
    DataAsset, ProcessingActivity, DataFlow, PrivacyAssessment,
    ConsentRecord, PrivacyRisk, Vendor, VendorAssessment, DataBreach,
)
from services.auth import ensure_demo_users
from services.compliance_engine import seed_requirements
from services.risk_engine import calculate_inherent, calculate_residual


def seed_all() -> None:
    now = datetime.now(timezone.utc)
    ensure_demo_users()
    with session_scope() as session:
        seed_requirements(session)

        if session.scalar(select(DataAsset).limit(1)):
            return

        assets = [
            DataAsset(asset_name="Customer KYC records", data_category="Identity documents",
                      data_subject_type="Customers", data_owner="KYC Operations",
                      processing_purpose="Identity verification and AML compliance",
                      collection_source="Onboarding portal", storage_location="KYC vault (Mumbai)",
                      recipients="Regulators; Auditors", retention_period_months=60,
                      sensitivity="Sensitive Personal Data", volume_records=250_000,
                      lawful_basis="Legal obligation"),
            DataAsset(asset_name="Payment transaction data", data_category="Financial data",
                      data_subject_type="Customers", data_owner="Payments Team",
                      processing_purpose="Payment authorisation, settlement and fraud monitoring",
                      collection_source="Payment gateway", storage_location="PCI-DSS zone",
                      recipients="Acquiring bank; Payment processor", retention_period_months=84,
                      sensitivity="Sensitive Personal Data", volume_records=1_200_000,
                      lawful_basis="Contract"),
            DataAsset(asset_name="Marketing contact list", data_category="Contact data",
                      data_subject_type="Prospects", data_owner="Growth Team",
                      processing_purpose="Email marketing and campaign analytics",
                      collection_source="Website forms", storage_location="CRM SaaS (EU region)",
                      recipients="Email service provider", retention_period_months=24,
                      sensitivity="Confidential", volume_records=80_000,
                      lawful_basis="Consent"),
            DataAsset(asset_name="Customer support tickets", data_category="Support data",
                      data_subject_type="Customers", data_owner="Customer Success",
                      processing_purpose="Issue resolution and service quality",
                      collection_source="Helpdesk", storage_location="Cloud helpdesk",
                      recipients="Internal teams", retention_period_months=36,
                      sensitivity="Confidential", volume_records=45_000,
                      lawful_basis="Contract"),
        ]
        session.add_all(assets)

        activity = ProcessingActivity(
            activity_name="KYC onboarding and verification",
            description="Collection and verification of identity documents during customer onboarding.",
            purpose="Regulatory KYC and AML obligations",
            data_categories="Identity documents; Address; Date of birth",
            data_subject_categories="Customers",
            data_volume=250_000,
            sharing_recipients="KYC verification vendor; Regulator",
            cross_border_transfer=False,
            necessity_assessment="Necessary for legal obligation under AML rules.",
            proportionality_assessment="Limited to identity and address; retention aligned to AML record-keeping.",
            security_controls="Encryption at rest; role-based access; audit logging",
        )
        session.add(activity)
        session.flush()

        flows = [
            DataFlow(flow_name="Onboarding collection", source_node="Customer",
                     target_node="Onboarding portal", stage="Collection",
                     data_categories="Identity; Contact", volume=250_000),
            DataFlow(flow_name="KYC verification", source_node="Onboarding portal",
                     target_node="KYC vendor", stage="Third-party sharing",
                     data_categories="Identity documents", volume=250_000),
            DataFlow(flow_name="KYC storage", source_node="KYC vendor",
                     target_node="KYC vault", stage="Storage",
                     data_categories="Identity documents", volume=250_000),
            DataFlow(flow_name="KYC deletion", source_node="KYC vault",
                     target_node="Retention expiry", stage="Deletion",
                     data_categories="Identity documents", volume=250_000),
        ]
        session.add_all(flows)

        assessment = PrivacyAssessment(
            title="KYC onboarding DPIA",
            assessment_type="DPIA",
            processing_activity_id=activity.id,
            description="Formal DPIA for KYC onboarding and verification.",
            purpose="Regulatory KYC and AML obligations",
            data_categories="Identity documents; Address; Date of birth",
            data_subject_categories="Customers",
            data_volume=250_000,
            sharing="KYC verification vendor; Regulator",
            necessity="Necessary for legal obligation.",
            proportionality="Limited to identity and address.",
            privacy_risks="Unauthorised access; vendor data retention; identity theft",
            security_controls="Encryption at rest; RBAC; audit logging; vendor DPA",
            mitigation="Annual vendor audit; retention automation; access recertification",
            status="Completed",
            assessed_by="Privacy Analyst",
        )
        assessment.dpia_criteria_met = True
        assessment.inherent_risk_score, assessment.risk_rating = calculate_inherent(4, 4)
        assessment.residual_risk_score, _ = calculate_residual(2, 3)
        session.add(assessment)

        consents = [
            ConsentRecord(data_principal_ref="CUST-0001", purpose="Marketing communications",
                          status="Granted", source="Web form",
                          consent_timestamp=now - timedelta(days=120)),
            ConsentRecord(data_principal_ref="CUST-0002", purpose="Marketing communications",
                          status="Withdrawn", source="Web form",
                          consent_timestamp=now - timedelta(days=200),
                          withdrawal_timestamp=now - timedelta(days=10)),
            ConsentRecord(data_principal_ref="CUST-0003", purpose="Analytics cookies",
                          status="Granted", source="Cookie banner",
                          consent_timestamp=now - timedelta(days=30)),
        ]
        session.add_all(consents)

        risks = [
            PrivacyRisk(risk_title="KYC vendor over-retention", description="Vendor may retain identity documents beyond contracted period.",
                        asset_or_activity="KYC onboarding", inherent_likelihood=4, inherent_impact=4,
                        residual_likelihood=2, residual_impact=3,
                        existing_controls="Contractual retention clause; annual audit",
                        treatment_strategy="Mitigate", mitigation_plan="Automated deletion attestation; quarterly reconciliation",
                        risk_owner="Head of KYC", status="Open"),
            PrivacyRisk(risk_title="Marketing consent withdrawal latency", description="Withdrawal may not propagate to all campaign tools within 24 hours.",
                        asset_or_activity="Marketing contact list", inherent_likelihood=3, inherent_impact=3,
                        residual_likelihood=2, residual_impact=2,
                        existing_controls="Manual suppression list",
                        treatment_strategy="Mitigate", mitigation_plan="Real-time preference centre integration",
                        risk_owner="Growth Lead", status="In Progress"),
        ]
        for r in risks:
            r.inherent_score, r.inherent_rating = calculate_inherent(r.inherent_likelihood, r.inherent_impact)
            r.residual_score, r.residual_rating = calculate_residual(r.residual_likelihood, r.residual_impact)
        session.add_all(risks)

        vendor = Vendor(vendor_name="SecureKYC Services Pvt Ltd",
                        service_description="Identity document verification",
                        data_access="Identity documents; address; DOB",
                        country="India", dpa_in_place=True)
        session.add(vendor)
        session.flush()
        va = VendorAssessment(vendor_id=vendor.id,
                              data_access_score=4, dpa_score=4, safeguards_score=4,
                              encryption_score=4, access_management_score=3,
                              retention_score=3, incident_response_score=3,
                              subprocessor_score=3, transfer_score=4,
                              total_score=32, risk_rating="Medium",
                              assessor="Privacy Analyst", notes="DPA executed; annual audit scheduled.")
        session.add(va)

        breach = DataBreach(
            incident_ref="INC-2026-001",
            title="Exposed support ticket attachment",
            description="A misconfigured cloud storage bucket exposed support ticket attachments for 36 hours.",
            incident_type="Confidentiality breach",
            discovery_date=now - timedelta(days=5),
            classification="High",
            personal_data_involved="Names; email addresses; KYC document images",
            affected_individuals=1250,
            potential_impact="Identity theft risk; reputational harm",
            containment_measures="Bucket permissions revoked; access logs reviewed; encryption enabled",
            investigation_status="Contained",
            remediation_actions="Cloud configuration review; automated CSPM alerting",
            gdpr_notification_required=True,
            gdpr_notification_status="Notified",
            gdpr_notification_reason="Risk to rights and freedoms of data subjects; 72-hour assessment completed.",
            dpdp_notification_required=True,
            dpdp_notification_status="Notified",
            dpdp_notification_reason="Personal data breach affecting Data Principals; notified Board and individuals.",
        )
        session.add(breach)


if __name__ == "__main__":
    from database.db import init_db
    init_db()
    seed_all()
    print("Seed complete.")

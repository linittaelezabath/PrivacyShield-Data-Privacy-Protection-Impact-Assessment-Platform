from __future__ import annotations

from typing import List

from sqlalchemy import select
from sqlalchemy.orm import Session

from database.models import ComplianceRequirement, ComplianceFinding, utcnow


DPDP_REQUIREMENTS = [
    {"requirement_id": "DPDP-01", "article_or_section": "Section 5; Rule 3",
     "title": "Notice and consent",
     "description": "Provide a clear, itemised, standalone notice in English or an Eighth Schedule language before or at collection, explaining the purpose and how to withdraw consent.",
     "applicability": "Applicable to all Data Fiduciaries processing digital personal data."},
    {"requirement_id": "DPDP-02", "article_or_section": "Section 6; Rule 4",
     "title": "Valid consent and consent withdrawal",
     "description": "Obtain free, specific, informed, unconditional and unambiguous consent; enable withdrawal through a process as simple as giving consent.",
     "applicability": "Applicable where consent is the lawful basis."},
    {"requirement_id": "DPDP-03", "article_or_section": "Sections 11-14; Rule 8",
     "title": "Data Principal rights",
     "description": "Enable access, correction, erasure, grievance redressal and nomination rights; respond within the prescribed period (up to 90 days under the Rules).",
     "applicability": "Applicable to all Data Fiduciaries."},
    {"requirement_id": "DPDP-04", "article_or_section": "Section 8; Rules 5-6",
     "title": "Data Fiduciary obligations",
     "description": "Ensure accuracy, completeness and consistency of personal data used for decisions; implement reasonable security safeguards; notify breaches; erase data when the purpose is served.",
     "applicability": "Applicable to all Data Fiduciaries."},
    {"requirement_id": "DPDP-05", "article_or_section": "Section 8(5); Rule 6",
     "title": "Reasonable security safeguards",
     "description": "Implement appropriate technical and organisational measures, including access controls, encryption, monitoring and incident response.",
     "applicability": "Applicable to all Data Fiduciaries."},
    {"requirement_id": "DPDP-06", "article_or_section": "Section 8(6); Rule 7",
     "title": "Personal data breach management",
     "description": "Notify the Data Protection Board and affected Data Principals of a personal data breach in the prescribed manner without delay; maintain breach records.",
     "applicability": "Applicable to all Data Fiduciaries."},
    {"requirement_id": "DPDP-07", "article_or_section": "Section 8(7); Rule 8",
     "title": "Data retention and erasure",
     "description": "Erase personal data once the purpose is served unless retention is required by law; publish retention policy.",
     "applicability": "Applicable to all Data Fiduciaries."},
    {"requirement_id": "DPDP-08", "article_or_section": "Section 13; Rule 8",
     "title": "Grievance redressal",
     "description": "Provide an accessible grievance redressal mechanism and publish contact details of the Data Protection Officer or designated officer.",
     "applicability": "Applicable to all Data Fiduciaries."},
    {"requirement_id": "DPDP-09", "article_or_section": "Section 10; Rule 13",
     "title": "Significant Data Fiduciary obligations",
     "description": "Designated SDFs must appoint a DPO in India, conduct DPIAs and annual audits, and comply with additional algorithmic and cross-border requirements.",
     "applicability": "Applicable only if notified as a Significant Data Fiduciary by the Central Government."},
]

GDPR_REQUIREMENTS = [
    {"requirement_id": "GDPR-01", "article_or_section": "Article 5",
     "title": "Principles of processing",
     "description": "Process personal data lawfully, fairly and transparently; observe purpose limitation, data minimisation, accuracy, storage limitation, integrity and confidentiality, and accountability.",
     "applicability": "Applicable to all controllers and processors."},
    {"requirement_id": "GDPR-02", "article_or_section": "Article 6",
     "title": "Lawfulness of processing",
     "description": "Identify and document a lawful basis for each processing activity: consent, contract, legal obligation, vital interests, public task or legitimate interests.",
     "applicability": "Applicable to all processing activities."},
    {"requirement_id": "GDPR-03", "article_or_section": "Article 7",
     "title": "Conditions for consent",
     "description": "Demonstrate that the data subject consented; consent must be freely given, specific, informed and unambiguous; withdrawal must be as easy as giving consent.",
     "applicability": "Applicable where consent is the lawful basis."},
    {"requirement_id": "GDPR-04", "article_or_section": "Articles 12-22",
     "title": "Data subject rights",
     "description": "Facilitate access, rectification, erasure, restriction, portability, objection and rights related to automated decision-making; respond within one month (extendable).",
     "applicability": "Applicable to all controllers."},
    {"requirement_id": "GDPR-05", "article_or_section": "Article 25",
     "title": "Data protection by design and by default",
     "description": "Implement appropriate technical and organisational measures at the design stage and ensure that, by default, only necessary personal data are processed.",
     "applicability": "Applicable to all controllers."},
    {"requirement_id": "GDPR-06", "article_or_section": "Article 30",
     "title": "Records of processing activities",
     "description": "Maintain a record of processing activities containing the required information and make it available to the supervisory authority on request.",
     "applicability": "Applicable to controllers and processors, subject to limited exemptions."},
    {"requirement_id": "GDPR-07", "article_or_section": "Article 32",
     "title": "Security of processing",
     "description": "Implement appropriate technical and organisational measures, including encryption, pseudonymisation, resilience, access control and regular testing.",
     "applicability": "Applicable to controllers and processors."},
    {"requirement_id": "GDPR-08", "article_or_section": "Articles 33-34",
     "title": "Personal data breach notification",
     "description": "Notify the supervisory authority without undue delay and where feasible within 72 hours unless unlikely to result in risk; communicate to data subjects where high risk.",
     "applicability": "Applicable to controllers; processors must notify controllers without undue delay."},
    {"requirement_id": "GDPR-09", "article_or_section": "Article 35",
     "title": "Data Protection Impact Assessment",
     "description": "Carry out a DPIA before processing likely to result in a high risk to the rights and freedoms of natural persons; consult the supervisory authority where residual high risk remains.",
     "applicability": "Mandatory for high-risk processing; not every processing activity requires a formal DPIA."},
    {"requirement_id": "GDPR-10", "article_or_section": "Article 37",
     "title": "Data Protection Officer",
     "description": "Designate a DPO where required (public authority, large-scale systematic monitoring, large-scale special category processing); publish contact details and ensure independence.",
     "applicability": "Applicable only where Article 37(1) criteria are met."},
]


def seed_requirements(session: Session) -> None:
    existing = {r.requirement_id for r in session.scalars(select(ComplianceRequirement)).all()}
    for framework, catalogue in (("DPDP", DPDP_REQUIREMENTS), ("GDPR", GDPR_REQUIREMENTS)):
        for item in catalogue:
            if item["requirement_id"] in existing:
                continue
            session.add(ComplianceRequirement(
                framework=framework,
                requirement_id=item["requirement_id"],
                article_or_section=item["article_or_section"],
                title=item["title"],
                description=item["description"],
                applicability=item["applicability"],
                status="Not Assessed",
            ))


def list_requirements(session: Session, framework: str) -> List[ComplianceRequirement]:
    return list(session.scalars(
        select(ComplianceRequirement)
        .where(ComplianceRequirement.framework == framework)
        .order_by(ComplianceRequirement.requirement_id)
    ).all())


def compliance_score(session: Session, framework: str) -> float:
    reqs = list_requirements(session, framework)
    if not reqs:
        return 0.0
    weights = {"Compliant": 1.0, "Partially Compliant": 0.5, "Not Compliant": 0.0,
               "Not Assessed": 0.0, "Not Applicable": None}
    total = 0.0
    applicable = 0.0
    for req in reqs:
        weight = weights.get(req.status, 0.0)
        if weight is None:
            continue
        applicable += 1.0
        total += weight
    if applicable == 0:
        return 0.0
    return round((total / applicable) * 100, 1)


def update_requirement(session: Session, requirement_id: str, *, status: str,
                       evidence: str, gap: str, remediation: str) -> None:
    req = session.scalar(select(ComplianceRequirement).where(
        ComplianceRequirement.requirement_id == requirement_id))
    if not req:
        raise ValueError(f"Requirement {requirement_id} not found")
    req.status = status
    req.evidence = evidence
    req.gap = gap
    req.remediation = remediation
    req.updated_at = utcnow()


def add_finding(session: Session, requirement_id: str, finding_text: str,
                severity: str = "Medium", owner: str = "", due_date=None) -> None:
    req = session.scalar(select(ComplianceRequirement).where(
        ComplianceRequirement.requirement_id == requirement_id))
    if not req:
        raise ValueError(f"Requirement {requirement_id} not found")
    session.add(ComplianceFinding(
        requirement_id_fk=req.id,
        finding_text=finding_text,
        severity=severity,
        owner=owner,
        due_date=due_date,
        status="Open",
    ))

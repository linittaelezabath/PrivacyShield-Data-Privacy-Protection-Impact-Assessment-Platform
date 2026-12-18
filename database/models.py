from __future__ import annotations

from datetime import datetime, timezone
from typing import Optional, List

from sqlalchemy import String, Integer, Text, Float, Boolean, DateTime, ForeignKey
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class Base(DeclarativeBase):
    pass


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    username: Mapped[str] = mapped_column(String(80), unique=True, nullable=False, index=True)
    full_name: Mapped[str] = mapped_column(String(160), nullable=False)
    email: Mapped[str] = mapped_column(String(200), nullable=False)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    role: Mapped[str] = mapped_column(String(50), nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)


class DataAsset(Base):
    __tablename__ = "data_assets"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    asset_name: Mapped[str] = mapped_column(String(200), nullable=False, index=True)
    data_category: Mapped[str] = mapped_column(String(120), nullable=False)
    data_subject_type: Mapped[str] = mapped_column(String(120), nullable=False)
    data_owner: Mapped[str] = mapped_column(String(160), nullable=False)
    processing_purpose: Mapped[str] = mapped_column(Text, nullable=False)
    collection_source: Mapped[str] = mapped_column(String(200), nullable=False)
    storage_location: Mapped[str] = mapped_column(String(200), nullable=False)
    recipients: Mapped[str] = mapped_column(Text, default="")
    retention_period_months: Mapped[int] = mapped_column(Integer, default=12)
    sensitivity: Mapped[str] = mapped_column(String(80), nullable=False)
    volume_records: Mapped[int] = mapped_column(Integer, default=0)
    lawful_basis: Mapped[str] = mapped_column(String(120), default="Consent")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)


class ProcessingActivity(Base):
    __tablename__ = "processing_activities"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    activity_name: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[str] = mapped_column(Text, default="")
    purpose: Mapped[str] = mapped_column(Text, nullable=False)
    data_categories: Mapped[str] = mapped_column(Text, default="")
    data_subject_categories: Mapped[str] = mapped_column(String(200), default="")
    data_volume: Mapped[int] = mapped_column(Integer, default=0)
    sharing_recipients: Mapped[str] = mapped_column(Text, default="")
    cross_border_transfer: Mapped[bool] = mapped_column(Boolean, default=False)
    necessity_assessment: Mapped[str] = mapped_column(Text, default="")
    proportionality_assessment: Mapped[str] = mapped_column(Text, default="")
    security_controls: Mapped[str] = mapped_column(Text, default="")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)


class DataFlow(Base):
    __tablename__ = "data_flows"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    flow_name: Mapped[str] = mapped_column(String(200), nullable=False)
    source_node: Mapped[str] = mapped_column(String(160), nullable=False)
    target_node: Mapped[str] = mapped_column(String(160), nullable=False)
    stage: Mapped[str] = mapped_column(String(80), nullable=False)
    data_categories: Mapped[str] = mapped_column(Text, default="")
    volume: Mapped[int] = mapped_column(Integer, default=1)
    description: Mapped[str] = mapped_column(Text, default="")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)


class PrivacyAssessment(Base):
    __tablename__ = "privacy_assessments"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    assessment_type: Mapped[str] = mapped_column(String(30), default="PIA")  # PIA or DPIA
    processing_activity_id: Mapped[Optional[int]] = mapped_column(ForeignKey("processing_activities.id"))
    description: Mapped[str] = mapped_column(Text, default="")
    purpose: Mapped[str] = mapped_column(Text, default="")
    data_categories: Mapped[str] = mapped_column(Text, default="")
    data_subject_categories: Mapped[str] = mapped_column(String(200), default="")
    data_volume: Mapped[int] = mapped_column(Integer, default=0)
    sharing: Mapped[str] = mapped_column(Text, default="")
    necessity: Mapped[str] = mapped_column(Text, default="")
    proportionality: Mapped[str] = mapped_column(Text, default="")
    privacy_risks: Mapped[str] = mapped_column(Text, default="")
    security_controls: Mapped[str] = mapped_column(Text, default="")
    mitigation: Mapped[str] = mapped_column(Text, default="")
    dpia_criteria_met: Mapped[bool] = mapped_column(Boolean, default=False)
    inherent_risk_score: Mapped[float] = mapped_column(Float, default=0)
    residual_risk_score: Mapped[float] = mapped_column(Float, default=0)
    risk_rating: Mapped[str] = mapped_column(String(30), default="Low")
    status: Mapped[str] = mapped_column(String(30), default="Draft")
    assessed_by: Mapped[str] = mapped_column(String(80), default="")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)

    processing_activity: Mapped[Optional["ProcessingActivity"]] = relationship()


class ComplianceRequirement(Base):
    __tablename__ = "compliance_requirements"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    framework: Mapped[str] = mapped_column(String(30), nullable=False)  # DPDP / GDPR
    requirement_id: Mapped[str] = mapped_column(String(40), nullable=False, index=True)
    article_or_section: Mapped[str] = mapped_column(String(80), nullable=False)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    applicability: Mapped[str] = mapped_column(String(200), default="Applicable to all Data Fiduciaries")
    status: Mapped[str] = mapped_column(String(40), default="Not Assessed")
    evidence: Mapped[str] = mapped_column(Text, default="")
    gap: Mapped[str] = mapped_column(Text, default="")
    remediation: Mapped[str] = mapped_column(Text, default="")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)

    findings: Mapped[List["ComplianceFinding"]] = relationship(back_populates="requirement", cascade="all, delete-orphan")


class ComplianceFinding(Base):
    __tablename__ = "compliance_findings"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    requirement_id_fk: Mapped[int] = mapped_column(ForeignKey("compliance_requirements.id"), nullable=False)
    finding_text: Mapped[str] = mapped_column(Text, nullable=False)
    severity: Mapped[str] = mapped_column(String(30), default="Medium")
    owner: Mapped[str] = mapped_column(String(120), default="")
    due_date: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))
    status: Mapped[str] = mapped_column(String(30), default="Open")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    requirement: Mapped["ComplianceRequirement"] = relationship(back_populates="findings")


class ConsentRecord(Base):
    __tablename__ = "consent_records"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    data_principal_ref: Mapped[str] = mapped_column(String(120), nullable=False, index=True)
    purpose: Mapped[str] = mapped_column(String(200), nullable=False)
    lawful_basis: Mapped[str] = mapped_column(String(80), default="Consent")
    status: Mapped[str] = mapped_column(String(30), default="Granted")  # Granted / Withdrawn / Expired
    consent_timestamp: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    withdrawal_timestamp: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))
    source: Mapped[str] = mapped_column(String(120), default="Web form")
    notes: Mapped[str] = mapped_column(Text, default="")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)


class PrivacyRisk(Base):
    __tablename__ = "privacy_risks"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    risk_title: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    category: Mapped[str] = mapped_column(String(100), default="Privacy")
    asset_or_activity: Mapped[str] = mapped_column(String(200), default="")
    inherent_likelihood: Mapped[int] = mapped_column(Integer, default=3)
    inherent_impact: Mapped[int] = mapped_column(Integer, default=3)
    inherent_score: Mapped[float] = mapped_column(Float, default=9)
    inherent_rating: Mapped[str] = mapped_column(String(30), default="Medium")
    residual_likelihood: Mapped[int] = mapped_column(Integer, default=2)
    residual_impact: Mapped[int] = mapped_column(Integer, default=2)
    residual_score: Mapped[float] = mapped_column(Float, default=4)
    residual_rating: Mapped[str] = mapped_column(String(30), default="Low")
    existing_controls: Mapped[str] = mapped_column(Text, default="")
    treatment_strategy: Mapped[str] = mapped_column(String(40), default="Mitigate")
    mitigation_plan: Mapped[str] = mapped_column(Text, default="")
    risk_owner: Mapped[str] = mapped_column(String(120), default="")
    target_completion_date: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))
    status: Mapped[str] = mapped_column(String(30), default="Open")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)


class Vendor(Base):
    __tablename__ = "vendors"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    vendor_name: Mapped[str] = mapped_column(String(200), nullable=False)
    service_description: Mapped[str] = mapped_column(Text, default="")
    data_access: Mapped[str] = mapped_column(String(200), default="")
    country: Mapped[str] = mapped_column(String(100), default="India")
    dpa_in_place: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    assessments: Mapped[List["VendorAssessment"]] = relationship(back_populates="vendor", cascade="all, delete-orphan")


class VendorAssessment(Base):
    __tablename__ = "vendor_assessments"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    vendor_id: Mapped[int] = mapped_column(ForeignKey("vendors.id"), nullable=False)
    questionnaire_version: Mapped[str] = mapped_column(String(20), default="v1.0")
    data_access_score: Mapped[int] = mapped_column(Integer, default=3)
    dpa_score: Mapped[int] = mapped_column(Integer, default=3)
    safeguards_score: Mapped[int] = mapped_column(Integer, default=3)
    encryption_score: Mapped[int] = mapped_column(Integer, default=3)
    access_management_score: Mapped[int] = mapped_column(Integer, default=3)
    retention_score: Mapped[int] = mapped_column(Integer, default=3)
    incident_response_score: Mapped[int] = mapped_column(Integer, default=3)
    subprocessor_score: Mapped[int] = mapped_column(Integer, default=3)
    transfer_score: Mapped[int] = mapped_column(Integer, default=3)
    total_score: Mapped[float] = mapped_column(Float, default=27)
    risk_rating: Mapped[str] = mapped_column(String(30), default="Medium")
    assessor: Mapped[str] = mapped_column(String(120), default="")
    assessment_date: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    notes: Mapped[str] = mapped_column(Text, default="")

    vendor: Mapped["Vendor"] = relationship(back_populates="assessments")


class DataBreach(Base):
    __tablename__ = "data_breaches"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    incident_ref: Mapped[str] = mapped_column(String(60), unique=True, nullable=False, index=True)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    incident_type: Mapped[str] = mapped_column(String(100), default="Confidentiality breach")
    discovery_date: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    classification: Mapped[str] = mapped_column(String(80), default="Medium")
    personal_data_involved: Mapped[str] = mapped_column(Text, default="")
    affected_individuals: Mapped[int] = mapped_column(Integer, default=0)
    potential_impact: Mapped[str] = mapped_column(Text, default="")
    containment_measures: Mapped[str] = mapped_column(Text, default="")
    investigation_status: Mapped[str] = mapped_column(String(80), default="Open")
    remediation_actions: Mapped[str] = mapped_column(Text, default="")
    gdpr_notification_required: Mapped[bool] = mapped_column(Boolean, default=False)
    gdpr_notification_status: Mapped[str] = mapped_column(String(80), default="Not Assessed")
    gdpr_notification_reason: Mapped[str] = mapped_column(Text, default="")
    dpdp_notification_required: Mapped[bool] = mapped_column(Boolean, default=False)
    dpdp_notification_status: Mapped[str] = mapped_column(String(80), default="Not Assessed")
    dpdp_notification_reason: Mapped[str] = mapped_column(Text, default="")
    closed_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)


class AuditLog(Base):
    __tablename__ = "audit_logs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    username: Mapped[str] = mapped_column(String(80), nullable=False)
    timestamp: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, index=True)
    action: Mapped[str] = mapped_column(String(80), nullable=False)
    entity_type: Mapped[str] = mapped_column(String(80), nullable=False)
    entity_id: Mapped[Optional[str]] = mapped_column(String(80))
    previous_value: Mapped[Optional[str]] = mapped_column(Text)
    new_value: Mapped[Optional[str]] = mapped_column(Text)

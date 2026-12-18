import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = os.getenv("PRIVACYSHIELD_DB", str(BASE_DIR / "privacyshield.db"))
DATABASE_URL = f"sqlite:///{DB_PATH}"

APP_NAME = "PrivacyShield"
APP_TAGLINE = "Data Privacy & Protection Impact Assessment Platform"
ASSESSMENT_DATE = "2026-12-18"

# Demo credentials — override with environment variables in real deployments.
DEMO_USERS = {
    "admin": {
        "password": os.getenv("PS_ADMIN_PASSWORD", "Admin@123"),
        "role": "Admin",
        "full_name": "Priya Sharma",
        "email": "priya.sharma@acmefintech.example",
    },
    "analyst": {
        "password": os.getenv("PS_ANALYST_PASSWORD", "Analyst@123"),
        "role": "Privacy Analyst",
        "full_name": "Arjun Mehta",
        "email": "arjun.mehta@acmefintech.example",
    },
    "auditor": {
        "password": os.getenv("PS_AUDITOR_PASSWORD", "Auditor@123"),
        "role": "Auditor",
        "full_name": "Neha Kapoor",
        "email": "neha.kapoor@acmefintech.example",
    },
}

ROLE_PERMISSIONS = {
    "Admin": {"read", "write", "delete", "manage_users", "manage_assessments", "view_reports"},
    "Privacy Analyst": {"read", "write", "manage_assessments", "view_reports"},
    "Auditor": {"read", "view_reports"},
}

# Configurable 5×5 risk matrix
RISK_MATRIX = {
    1: {1: "Low", 2: "Low", 3: "Medium", 4: "Medium", 5: "Medium"},
    2: {1: "Low", 2: "Medium", 3: "Medium", 4: "High", 5: "High"},
    3: {1: "Medium", 2: "Medium", 3: "High", 4: "High", 5: "Critical"},
    4: {1: "Medium", 2: "High", 3: "High", 4: "Critical", 5: "Critical"},
    5: {1: "Medium", 2: "High", 3: "Critical", 4: "Critical", 5: "Critical"},
}

RISK_COLORS = {
    "Low": "#2e7d32",
    "Medium": "#f9a825",
    "High": "#ef6c00",
    "Critical": "#c62828",
}

DATA_SENSITIVITY_WEIGHTS = {
    "Public": 1,
    "Internal": 2,
    "Confidential": 3,
    "Sensitive Personal Data": 4,
    "Special Category / Highly Sensitive": 5,
}

DPDP_SECTIONS = {
    "notice": "Section 5; Rule 3",
    "consent": "Section 6; Rule 4",
    "withdrawal": "Section 6(4)-(6); Rule 4",
    "rights": "Sections 11-14; Rule 8",
    "fiduciary": "Section 8; Rules 5-6",
    "security": "Section 8(5); Rule 6",
    "breach": "Section 8(6); Rule 7",
    "retention": "Section 8(7); Rule 8",
    "grievance": "Section 13; Rule 8",
    "sdf": "Section 10; Rule 13",
}

GDPR_ARTICLES = {
    "principles": "Art. 5",
    "lawfulness": "Art. 6",
    "consent": "Art. 7",
    "rights": "Arts. 12-22",
    "design": "Art. 25",
    "records": "Art. 30",
    "security": "Art. 32",
    "breach": "Arts. 33-34",
    "dpia": "Art. 35",
    "dpo": "Art. 37",
}

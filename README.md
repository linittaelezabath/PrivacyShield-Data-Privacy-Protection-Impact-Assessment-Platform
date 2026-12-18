# PrivacyShield — Data Privacy & Protection Impact Assessment Platform

A portfolio-grade GRC/privacy management application demonstrating practical GDPR, India DPDP Act 2023 and privacy risk assessment capabilities. Regulatory mappings are dated 18 December 2026 and are management aids, not legal advice or certification.

## Features
- Executive dashboard (live DB metrics, Plotly charts)
- Personal data inventory with search, sensitivity classification, audited create/delete
- Sankey data-flow mapping
- PIA/DPIA scoring with DPIA criteria flagged (legal determination left to the controller)
- DPDP and GDPR requirement mapping with evidence, gaps, remediation, PDF export
- Consent lifecycle with withdrawal history
- Configurable 5×5 privacy risk register
- Vendor privacy questionnaire and rating
- Breach workflow with separate GDPR and DPDP notification assessments
- RBAC (Admin, Privacy Analyst, Auditor) and application-level append-only audit log

## Architecture
Streamlit UI → services → SQLAlchemy 2.0 ORM → SQLite. See `docs/architecture.md`.

## Install & run
```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```
Open http://localhost:8501. The database and demo data are created automatically on first launch.

## Demo credentials
| Role | Username | Password |
|---|---|---|
| Admin | `admin` | `Admin@123` |
| Privacy Analyst | `analyst` | `Analyst@123` |
| Auditor | `auditor` | `Auditor@123` |

Override with `PS_ADMIN_PASSWORD`, `PS_ANALYST_PASSWORD`, `PS_AUDITOR_PASSWORD` (set before first launch).

## Tests
```bash
pytest -q
```

## Sample workflows
1. Sign in as **analyst** → Personal Data Inventory → register an asset.
2. Risk Register → add a risk; inherent and residual ratings auto-calculate.
3. DPDP Compliance → update a requirement → download the PDF.
4. Data Breach Management → create an incident → assess GDPR and DPDP notification separately.
5. Sign in as **auditor** → verify read-only access and report downloads.

## Limitations
- SQLite for local demo; use PostgreSQL with migrations in production.
- Audit log is append-only at the application layer only; not tamper-proof.
- Demo data is fictional.
- Session-based auth only; production needs SSO/MFA, CSRF protection and secret management.

## Future enhancements
Alembic + PostgreSQL, retention automation, consent preference centre integration, SSO/SAML, remediation reminders, WORM audit storage.

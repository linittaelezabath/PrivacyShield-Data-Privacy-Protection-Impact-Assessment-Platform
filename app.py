from __future__ import annotations

import streamlit as st

from config import APP_NAME, APP_TAGLINE, ASSESSMENT_DATE
from database.db import init_db
from database.seed import seed_all
from services.auth import authenticate, has_permission
from modules import (
    dashboard, data_inventory, data_mapping, privacy_assessment,
    dpdp_compliance, gdpr_compliance, consent_management, risk_register,
    vendor_assessment, breach_management,
)

st.set_page_config(page_title=APP_NAME, page_icon="🛡️", layout="wide")


@st.cache_resource
def bootstrap() -> bool:
    init_db()
    seed_all()
    return True


bootstrap()

MODULE_REGISTRY = {
    "Dashboard": ("read", dashboard.render),
    "Personal Data Inventory": ("read", data_inventory.render),
    "Data Flow Mapping": ("read", data_mapping.render),
    "Privacy Impact Assessment": ("read", privacy_assessment.render),
    "DPDP Act Compliance": ("read", dpdp_compliance.render),
    "GDPR Compliance": ("read", gdpr_compliance.render),
    "Consent Management": ("read", consent_management.render),
    "Privacy Risk Register": ("read", risk_register.render),
    "Third-Party Assessment": ("read", vendor_assessment.render),
    "Data Breach Management": ("read", breach_management.render),
}


def login_screen() -> None:
    st.title("🛡️ PrivacyShield")
    st.caption(APP_TAGLINE)
    st.markdown("#### Sign in")
    with st.form("login"):
        username = st.text_input("Username")
        password = st.text_input("Password", type="password")
        submitted = st.form_submit_button("Sign in")
        if submitted:
            user = authenticate(username.strip(), password)
            if user:
                st.session_state["user"] = user
                st.rerun()
            else:
                st.error("Invalid credentials.")
    st.info("Demo credentials: admin / Admin@123 · analyst / Analyst@123 · auditor / Auditor@123")


def main() -> None:
    if "user" not in st.session_state:
        login_screen()
        return

    user = st.session_state["user"]
    st.sidebar.title("🛡️ PrivacyShield")
    st.sidebar.caption(f"Signed in as **{user['full_name']}**  \nRole: `{user['role']}`")

    if st.sidebar.button("Sign out"):
        st.session_state.pop("user", None)
        st.rerun()

    allowed = [name for name, (perm, _) in MODULE_REGISTRY.items() if has_permission(user["role"], perm)]
    page = st.sidebar.radio("Navigation", allowed)

    st.sidebar.divider()
    st.sidebar.caption(f"Assessment date: {ASSESSMENT_DATE}")
    st.sidebar.caption("Management tool — not legal certification.")

    permission, renderer = MODULE_REGISTRY[page]
    if not has_permission(user["role"], permission):
        st.error("You do not have permission to access this module.")
        return
    renderer(user)


if __name__ == "__main__":
    main()

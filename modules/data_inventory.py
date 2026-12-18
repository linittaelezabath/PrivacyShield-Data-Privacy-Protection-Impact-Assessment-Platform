from __future__ import annotations

import streamlit as st
import pandas as pd
from sqlalchemy import select

from config import ROLE_PERMISSIONS
from database.db import session_scope
from database.models import DataAsset
from services.auth import write_audit


def _can_write(role: str) -> bool:
    return "write" in ROLE_PERMISSIONS.get(role, set())


def _can_delete(role: str) -> bool:
    return "delete" in ROLE_PERMISSIONS.get(role, set())


def render(user: dict) -> None:
    st.header("Personal Data Inventory")
    can_write = _can_write(user["role"])

    with session_scope() as session:
        search = st.text_input("Search assets", placeholder="Asset, owner, purpose…")
        assets = list(session.scalars(select(DataAsset).order_by(DataAsset.id.desc())).all())
        if search:
            q = search.lower()
            assets = [a for a in assets if q in " ".join([
                a.asset_name, a.data_category, a.data_owner, a.processing_purpose,
                a.storage_location, a.sensitivity,
            ]).lower()]

        if assets:
            df = pd.DataFrame([{
                "ID": a.id, "Asset": a.asset_name, "Category": a.data_category,
                "Subjects": a.data_subject_type, "Owner": a.data_owner,
                "Purpose": a.processing_purpose, "Source": a.collection_source,
                "Storage": a.storage_location, "Recipients": a.recipients,
                "Retention (months)": a.retention_period_months,
                "Sensitivity": a.sensitivity, "Volume": a.volume_records,
                "Lawful basis": a.lawful_basis,
            } for a in assets])
            st.dataframe(df, width="stretch", hide_index=True)
        else:
            st.info("No data assets found.")

        if not can_write:
            st.caption("Read-only role: create, edit and delete are disabled.")
            return

        st.subheader("Register a personal data asset")
        with st.form("asset_form"):
            cols = st.columns(3)
            name = cols[0].text_input("Asset name *")
            category = cols[1].text_input("Data category *")
            subject = cols[2].text_input("Data subject type *", value="Customers")
            owner = cols[0].text_input("Data owner *")
            purpose = cols[1].text_area("Processing purpose *")
            source = cols[2].text_input("Collection source *")
            storage = cols[0].text_input("Storage location *")
            recipients = cols[1].text_input("Recipients")
            retention = cols[2].number_input("Retention period (months)", min_value=1, max_value=600, value=12)
            sensitivity = cols[0].selectbox("Sensitivity", [
                "Public", "Internal", "Confidential", "Sensitive Personal Data",
                "Special Category / Highly Sensitive"])
            volume = cols[1].number_input("Volume (records)", min_value=0, value=0, step=1000)
            basis = cols[2].selectbox("Lawful basis", ["Consent", "Contract", "Legal obligation",
                                                      "Vital interests", "Legitimate interests"])
            submitted = st.form_submit_button("Save asset")

            if submitted:
                if not all([name, category, owner, purpose, source, storage]):
                    st.error("Complete all mandatory fields marked *.")
                else:
                    with session_scope() as ws:
                        asset = DataAsset(
                            asset_name=name, data_category=category,
                            data_subject_type=subject, data_owner=owner,
                            processing_purpose=purpose, collection_source=source,
                            storage_location=storage, recipients=recipients,
                            retention_period_months=int(retention),
                            sensitivity=sensitivity, volume_records=int(volume),
                            lawful_basis=basis,
                        )
                        ws.add(asset)
                        ws.flush()
                        write_audit(user["username"], "CREATE", "DataAsset", asset.id,
                                    new_value={"asset_name": name, "sensitivity": sensitivity})
                    st.success("Data asset saved.")
                    st.rerun()

        if not _can_delete(user["role"]):
            st.caption("Deleting assets requires the Admin role.")
            return

        st.subheader("Delete an asset")
        ids = [a.id for a in assets]
        if ids:
            target = st.selectbox("Select asset ID to delete", ids, key="asset_delete")
            confirm = st.checkbox("Confirm deletion")
            if st.button("Delete asset") and confirm:
                with session_scope() as ds:
                    asset = ds.get(DataAsset, target)
                    if asset:
                        write_audit(user["username"], "DELETE", "DataAsset", target,
                                    previous_value={"asset_name": asset.asset_name})
                        ds.delete(asset)
                st.success("Deleted.")
                st.rerun()

from __future__ import annotations

import streamlit as st
import plotly.graph_objects as go
from sqlalchemy import select

from config import ROLE_PERMISSIONS
from database.db import session_scope
from database.models import DataFlow
from services.auth import write_audit


def render(user: dict) -> None:
    st.header("Data Flow Mapping")
    st.caption("Visualises collection, processing, storage, third-party sharing, transfer and deletion flows.")

    with session_scope() as session:
        flows = list(session.scalars(select(DataFlow)).all())
        if not flows:
            st.info("No data flows recorded.")
        else:
            nodes = sorted({f.source_node for f in flows} | {f.target_node for f in flows})
            index = {node: i for i, node in enumerate(nodes)}
            sources = [index[f.source_node] for f in flows]
            targets = [index[f.target_node] for f in flows]
            values = [f.volume for f in flows]
            labels = [f"{f.flow_name} ({f.stage})" for f in flows]

            fig = go.Figure(go.Sankey(
                node=dict(label=nodes, pad=18, thickness=18,
                          line=dict(color="black", width=0.5)),
                link=dict(source=sources, target=targets, value=values,
                          label=labels,
                          color="rgba(31,58,95,0.35)"),
            ))
            fig.update_layout(title="Data flow Sankey diagram", height=520)
            st.plotly_chart(fig, width="stretch")

            stage_counts = {}
            for f in flows:
                stage_counts[f.stage] = stage_counts.get(f.stage, 0) + 1
            st.bar_chart(stage_counts)

        if "write" not in ROLE_PERMISSIONS.get(user["role"], set()):
            return

        st.subheader("Add a data flow")
        with st.form("flow_form"):
            cols = st.columns(2)
            name = cols[0].text_input("Flow name *")
            source = cols[0].text_input("Source node *")
            target = cols[1].text_input("Target node *")
            stage = cols[1].selectbox("Stage", ["Collection", "Processing", "Storage",
                                                "Third-party sharing", "Transfer", "Deletion"])
            categories = cols[0].text_input("Data categories")
            volume = cols[1].number_input("Volume", min_value=1, value=1000, step=1000)
            description = st.text_area("Description")
            submitted = st.form_submit_button("Save flow")
            if submitted:
                if not all([name, source, target]):
                    st.error("Flow name, source and target are required.")
                else:
                    with session_scope() as ws:
                        flow = DataFlow(flow_name=name, source_node=source, target_node=target,
                                        stage=stage, data_categories=categories,
                                        volume=int(volume), description=description)
                        ws.add(flow)
                        ws.flush()
                        write_audit(user["username"], "CREATE", "DataFlow", flow.id,
                                    new_value={"flow_name": name, "stage": stage})
                    st.success("Data flow saved.")
                    st.rerun()

import json
from pathlib import Path
import pandas as pd
import streamlit as st
from src.sample_data import generate_benefits_csv
from src.profiler import profile_dataframe
from src.agent import generate_discovery_brief

st.set_page_config(page_title="AI Data Discovery & Engineering Brief", layout="wide")
st.title("AI Data Discovery & Engineering Handoff Agent")

BRIEF_PATH = Path("outputs/briefs/engineering_handoff_brief.json")

# ---------------------------------------------------------
# Sidebar: Upload any CSV or use the sample dataset
# ---------------------------------------------------------
with st.sidebar:
    st.header("1. Load Client Data")
    uploaded_file = st.file_uploader("Upload a CSV file", type=["csv"])

    use_sample = st.button("Load Sample Benefits CSV")
    if use_sample:
        sample_path = generate_benefits_csv()
        st.session_state["active_df"] = pd.read_csv(sample_path)
        st.session_state["dataset_name"] = sample_path.name
        st.session_state.pop("discovery_output", None)
        st.success(f"Loaded `{sample_path.name}`")

    if uploaded_file is not None:
        st.session_state["active_df"] = pd.read_csv(uploaded_file)
        st.session_state["dataset_name"] = uploaded_file.name
        st.session_state.pop("discovery_output", None)

    st.divider()
    st.header("2. Generate Brief")
    run_agent = st.button("Run AI Discovery Agent", type="primary")

# Load pre-generated brief from disk if no CSV is actively loaded
if "active_df" not in st.session_state and BRIEF_PATH.exists() and "discovery_output" not in st.session_state:
    st.session_state["discovery_output"] = json.loads(BRIEF_PATH.read_text(encoding="utf-8"))
    st.session_state["dataset_name"] = "benefits_enrollment.csv (latest saved brief)"

df = st.session_state.get("active_df")

# Run deterministic profiling + AI agent when button is clicked
if run_agent:
    if df is None:
        st.warning("Upload a CSV file or click 'Load Sample Benefits CSV' first.")
        st.stop()

    with st.spinner("Profiling dataset deterministically & generating Engineering Brief..."):
        profile = profile_dataframe(df)
        brief = generate_discovery_brief(profile)
        result = {"profile": profile, "brief": brief.model_dump()}

        BRIEF_PATH.parent.mkdir(parents=True, exist_ok=True)
        BRIEF_PATH.write_text(json.dumps(result, indent=2), encoding="utf-8")
        st.session_state["discovery_output"] = result
    st.success("Engineering Handoff Brief generated!")

output = st.session_state.get("discovery_output")

if df is not None and output is None:
    # Show instant deterministic preview before spending an LLM call
    st.info(f"Loaded **{st.session_state['dataset_name']}** ({len(df):,} rows, {len(df.columns)} columns). Click **Run AI Discovery Agent** in the sidebar to generate the Engineering Handoff Brief.")
    preview_profile = profile_dataframe(df)
    st.subheader("Data Preview (First 10 Rows)")
    st.dataframe(df.head(10), use_container_width=True, hide_index=True)
    st.subheader("Deterministic Column Profile")
    st.dataframe(pd.DataFrame(preview_profile["columns"]), use_container_width=True, hide_index=True)
    st.stop()

if output is None:
    st.info("Upload a CSV in the sidebar or click **Load Sample Benefits CSV** to get started.")
    st.stop()

profile = output["profile"]
brief = output["brief"]

# ---------------------------------------------------------
# Dashboard View
# ---------------------------------------------------------
st.caption(f"Active Dataset: **{st.session_state.get('dataset_name', 'Unknown')}**")

# Top KPI Row
c1, c2, c3, c4 = st.columns(4)
c1.metric("Rows", f"{profile['row_count']:,}")
c2.metric("Columns", profile["column_count"])
c3.metric("Duplicate Rows", profile["duplicate_rows"])
total_flags = sum(v for v in profile.get("domain_flags", {}).values())
c4.metric("Domain Flags Detected", total_flags)

st.divider()

# Executive Summary & Grain
left, right = st.columns([1.2, 1])
with left:
    st.subheader("Executive Summary")
    st.write(brief["executive_summary"])
with right:
    st.subheader("Recommended Grain & Primary Keys")
    st.info(brief["recommended_grain_and_keys"])

# Tabbed Views for Clean Exploration
tab1, tab2, tab3, tab4 = st.tabs([
    "Quality Flags & Governance",
    "Column Profiling Table",
    "Client Questions & Casting",
    "Raw JSON & Export",
])

with tab1:
    st.subheader("Prioritized Data Quality Flags")
    for flag in brief["data_quality_flags"]:
        sev = flag["severity"].upper()
        label = f"**[{sev}]** {flag['issue']}"
        if sev == "HIGH":
            st.error(f"{label}\n\n*Impact:* {flag['impact']}\n\n*Recommended Fix:* {flag['recommended_fix']}")
        elif sev == "MEDIUM":
            st.warning(f"{label}\n\n*Impact:* {flag['impact']}\n\n*Recommended Fix:* {flag['recommended_fix']}")
        else:
            st.info(f"{label}\n\n*Impact:* {flag['impact']}\n\n*Recommended Fix:* {flag['recommended_fix']}")

    st.subheader("PII & Governance Alerts")
    for alert in brief["pii_and_governance_alerts"]:
        st.warning(alert)

with tab2:
    st.subheader("Deterministic Column Statistics")
    col_df = pd.DataFrame(profile["columns"])
    st.dataframe(col_df, use_container_width=True, hide_index=True)

    st.subheader("Key Checks & Domain Anomalies")
    kc1, kc2 = st.columns(2)
    with kc1:
        st.json(profile["key_checks"])
    with kc2:
        st.json(profile["domain_flags"])

    if df is not None:
        st.subheader("Sample Rows")
        st.dataframe(df.head(10), use_container_width=True, hide_index=True)

with tab3:
    q_col, s_col = st.columns(2)
    with q_col:
        st.subheader("Client Clarification Questions")
        for idx, q in enumerate(brief["client_clarification_questions"], start=1):
            st.markdown(f"{idx}. {q}")
    with s_col:
        st.subheader("Schema & Casting Notes")
        for note in brief["schema_and_casting_notes"]:
            st.markdown(f"- {note}")

with tab4:
    st.download_button(
        label="Download Engineering Handoff Brief (JSON)",
        data=json.dumps(output, indent=2),
        file_name="engineering_handoff_brief.json",
        mime="application/json",
    )
    st.json(output)
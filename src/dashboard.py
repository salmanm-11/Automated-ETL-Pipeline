"""
Streamlit Monitoring & Analytics Dashboard for Retail Sales ETL Pipeline.

Features:
- Live Pipeline Trigger with run-time execution monitoring.
- Interactive KPI Metrics (Processed, Cleaned, Rejected, Pass Rate).
- Data Quality Audit Visualizer (Schema compliance, duplicate rates).
- Interactive Sales & Profit Exploration (Categories, Regions, Trends).
- Recent Pipeline Execution Audit Logs.
"""

import json
from pathlib import Path
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

# Configure Dashboard Layout
st.set_page_config(
    page_title="Retail Sales ETL Monitoring Hub",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom Styling (Dark & Modern Slate Theme)
st.markdown("""
<style>
    .main-header {
        font-size: 2.2rem;
        font-weight: 700;
        color: #1E293B;
        margin-bottom: 0.2rem;
    }
    .sub-header {
        font-size: 1.05rem;
        color: #64748B;
        margin-bottom: 1.5rem;
    }
    .metric-card {
        background-color: #F8FAFC;
        border-radius: 10px;
        padding: 1.2rem;
        border-left: 5px solid #3B82F6;
        box-shadow: 0 1px 3px rgba(0,0,0,0.05);
    }
    .badge-success {
        color: #10B981;
        font-weight: 600;
    }
    .badge-warn {
        color: #F59E0B;
        font-weight: 600;
    }
</style>
""", unsafe_allow_html=True)

# File Paths
DATA_PROCESSED_FILE = Path("data/processed/cleaned_retail_sales.csv")
DATA_REJECTED_FILE = Path("data/rejected/rejected_records.csv")
LATEST_RUN_FILE = Path("reports/latest_pipeline_run.json")
LATEST_AUDIT_FILE = Path("reports/latest_quality_summary.csv")


def load_run_manifest():
    if LATEST_RUN_FILE.exists():
        with open(LATEST_RUN_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return None


# Sidebar Controls
with st.sidebar:
    st.image("https://img.icons8.com/isometric/512/database.png", width=70)
    st.markdown("## **Pipeline Operations**")
    st.info("Automated Retail Sales ETL System v1.0\nRunning on Python 3.12 & MySQL/Pandas.")

    if st.button("🚀 Trigger Full ETL Run", use_container_width=True, type="primary"):
        with st.spinner("Executing ETL Pipeline stages..."):
            from src.pipeline import RetailETLPipeline
            p = RetailETLPipeline()
            p.run(load_to_db=True)
            st.success("ETL Pipeline executed successfully!")
            st.rerun()

    st.markdown("---")
    st.markdown("### ⚙️ Engine Health")
    manifest = load_run_manifest()
    if manifest:
        st.write(f"**Execution ID:** `{manifest.get('execution_id')}`")
        st.write(f"**Last Run:** `{manifest.get('end_time', 'N/A')[:19].replace('T', ' ')}`")
        st.write(f"**Total Run Time:** `{manifest.get('total_duration_seconds')}s`")
    else:
        st.write("No execution history recorded yet.")


# Header
st.markdown('<div class="main-header">⚡ Automated Retail Sales ETL & Quality Monitor</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-header">Real-time Data Pipeline Health, Data Quality Gate Audits & Analytical Preview</div>', unsafe_allow_html=True)

# Top KPI Metric Cards
col1, col2, col3, col4 = st.columns(4)

total_processed = 0
clean_count = 0
rejected_count = 0
pass_rate = 0.0

if DATA_PROCESSED_FILE.exists():
    clean_df = pd.read_csv(DATA_PROCESSED_FILE)
    clean_count = len(clean_df)
else:
    clean_df = pd.DataFrame()

if DATA_REJECTED_FILE.exists():
    rejected_df = pd.read_csv(DATA_REJECTED_FILE)
    rejected_count = len(rejected_df)
else:
    rejected_df = pd.DataFrame()

total_processed = clean_count + rejected_count
if total_processed > 0:
    pass_rate = round((clean_count / total_processed) * 100, 1)

with col1:
    st.metric("Total Records Ingested", f"{total_processed:,}")
with col2:
    st.metric("Clean Records (Valid)", f"{clean_count:,}", delta="Ready for Warehouse")
with col3:
    st.metric("Quarantined (Rejected)", f"{rejected_count:,}", delta=f"-{round(100 - pass_rate, 1)}%", delta_color="inverse")
with col4:
    st.metric("Data Quality Pass Rate", f"{pass_rate}%", delta="Target: >65%")

st.markdown("---")

# Main Navigation Tabs
tab_overview, tab_quality, tab_analytics, tab_logs = st.tabs([
    "📊 Pipeline Performance",
    "🛡️ Data Quality & Rejection Analysis",
    "📈 Business Analytics Preview",
    "📋 Execution Audit Logs"
])

with tab_overview:
    st.subheader("ETL Workflow Stage Latency & Throughput")
    if manifest and "stages" in manifest:
        stages = manifest["stages"]
        stage_names = list(stages.keys())
        durations = [stages[s].get("duration_seconds", 0) for s in stage_names]
        statuses = [stages[s].get("status", "N/A") for s in stage_names]

        df_stages = pd.DataFrame({
            "Stage": [s.capitalize() for s in stage_names],
            "Duration (Seconds)": durations,
            "Status": statuses
        })

        fig_stages = px.bar(
            df_stages,
            x="Stage",
            y="Duration (Seconds)",
            color="Status",
            text="Duration (Seconds)",
            title="Stage-by-Stage Latency Breakdown",
            color_discrete_map={"SUCCESS": "#10B981", "PASSED": "#10B981", "SKIPPED_DB_OFFLINE": "#F59E0B"}
        )
        fig_stages.update_traces(texttemplate='%{text:.3f}s', textposition='outside')
        st.plotly_chart(fig_stages, use_container_width=True)
    else:
        st.info("Run the pipeline using the sidebar button to populate live execution stages.")

with tab_quality:
    st.subheader("Data Quarantine & Defect Distribution")
    col_q1, col_q2 = st.columns([1, 1])

    with col_q1:
        if not rejected_df.empty and "rejection_reason" in rejected_df.columns:
            reason_counts = rejected_df["rejection_reason"].value_counts().reset_index()
            reason_counts.columns = ["Reason", "Count"]

            fig_reasons = px.pie(
                reason_counts,
                names="Reason",
                values="Count",
                title="Quarantined Records by Rejection Root Cause",
                hole=0.45,
                color_discrete_sequence=px.colors.sequential.RdBu
            )
            st.plotly_chart(fig_reasons, use_container_width=True)
        else:
            st.success("No rejected records found in current batch!")

    with col_q2:
        st.markdown("#### Sample Quarantined Records")
        if not rejected_df.empty:
            display_cols = [c for c in ["order_id", "order_date", "quantity", "unit_price", "rejection_reason"] if c in rejected_df.columns]
            st.dataframe(rejected_df[display_cols].head(10), use_container_width=True)
        else:
            st.write("Zero records rejected.")

with tab_analytics:
    st.subheader("Business Metrics Extracted from Transformed Dataset")
    if not clean_df.empty:
        c1, c2, c3 = st.columns(3)
        total_rev = clean_df["net_revenue"].sum() if "net_revenue" in clean_df.columns else 0
        total_prof = clean_df["profit"].sum() if "profit" in clean_df.columns else 0
        margin = round((total_prof / total_rev) * 100, 2) if total_rev > 0 else 0

        c1.metric("Total Net Revenue", f"${total_rev:,.2f}")
        c2.metric("Total Net Profit", f"${total_prof:,.2f}")
        c3.metric("Aggregate Profit Margin", f"{margin}%")

        col_a1, col_a2 = st.columns(2)
        with col_a1:
            if "category" in clean_df.columns and "net_revenue" in clean_df.columns:
                cat_sales = clean_df.groupby("category")[["net_revenue", "profit"]].sum().reset_index()
                fig_cat = px.bar(
                    cat_sales,
                    x="category",
                    y=["net_revenue", "profit"],
                    barmode="group",
                    title="Revenue and Profit by Product Category",
                    labels={"value": "USD ($)", "category": "Category"}
                )
                st.plotly_chart(fig_cat, use_container_width=True)

        with col_a2:
            if "region" in clean_df.columns and "net_revenue" in clean_df.columns:
                reg_sales = clean_df.groupby("region")["net_revenue"].sum().reset_index()
                fig_reg = px.pie(
                    reg_sales,
                    names="region",
                    values="net_revenue",
                    title="Revenue Contribution by Geographical Region",
                    hole=0.4
                )
                st.plotly_chart(fig_reg, use_container_width=True)
    else:
        st.warning("Cleaned dataset not available. Run the ETL pipeline to generate.")

with tab_logs:
    st.subheader("Latest Pipeline Audit Log")
    log_files = sorted(list(Path("logs").glob("*.log")), reverse=True)
    if log_files:
        latest_log = log_files[0]
        st.write(f"Viewing: `{latest_log.name}`")
        with open(latest_log, "r", encoding="utf-8") as f:
            lines = f.readlines()
            st.code("".join(lines[-40:]), language="log")
    else:
        st.info("No log files recorded yet.")

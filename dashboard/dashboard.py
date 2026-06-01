import os
import json
import streamlit as st
import pandas as pd
from azure.identity import DefaultAzureCredential
from azure.storage.blob import BlobServiceClient

# =========================
# Streamlit Page Config
# =========================
st.set_page_config(
    page_title="Azure AI Cloud Cost Analyst",
    layout="wide"
)

st.title("🚀 Azure AI Cloud Cost Analyst")

# =========================
# Azure Blob Helper
# =========================
def download_blob(blob_service_client, container_name, blob_name):
    blob_client = blob_service_client.get_blob_client(
        container=container_name,
        blob=blob_name
    )
    return json.loads(blob_client.download_blob().readall())

# =========================
# Environment Variables
# =========================
storage_account_url = os.environ.get("AZURE_STORAGE_ACCOUNT_URL")
container_name = os.environ.get("AZURE_STORAGE_CONTAINER", "cost-data")

if not storage_account_url:
    st.error("❌ AZURE_STORAGE_ACCOUNT_URL not set.")
    st.stop()

# =========================
# Azure Authentication
# =========================
credential = DefaultAzureCredential()

blob_service = BlobServiceClient(
    account_url=storage_account_url,
    credential=credential
)

# =========================
# Load Blob Data
# =========================
try:
    analysis = download_blob(
        blob_service,
        container_name,
        "analysis.json"
    )

    recommendations = download_blob(
        blob_service,
        container_name,
        "recommendations.json"
    )

    cost_data = download_blob(
        blob_service,
        container_name,
        "cost_data.json"
    )

except Exception as e:
    st.error(f"❌ Failed to load blob data: {str(e)}")
    st.stop()

# =========================
# Convert Cost DataFrame
# =========================
cost_df = pd.DataFrame(cost_data)

if not cost_df.empty:

    # Convert date column
    cost_df["date"] = pd.to_datetime(
        cost_df["date"].astype(str),
        format="%Y%m%d",
        errors="coerce"
    )

# =========================
# KPI SECTION
# =========================
st.subheader("📊 Cost Overview")

col1, col2, col3 = st.columns(3)

with col1:
    st.metric(
        "💰 Total Cost",
        f"${analysis.get('total_cost', 0):,.2f}"
    )

with col2:
    st.metric(
        "🧩 Services Analyzed",
        analysis.get("services_analyzed", 0)
    )

with col3:
    st.metric(
        "⚠️ Anomalies Detected",
        len(analysis.get("anomalies", {}))
    )

# =========================
# DAILY COST TREND
# =========================
st.subheader("📈 Daily Cost Trend")

if not cost_df.empty:

    daily_cost = (
        cost_df
        .groupby("date")["cost"]
        .sum()
        .reset_index()
        .sort_values("date")
    )

    st.line_chart(
        daily_cost.set_index("date")
    )

else:
    st.warning("No cost data available.")

# =========================
# COST BY SERVICE
# =========================
st.subheader("💸 Cost By Service")

if not cost_df.empty:

    service_cost = (
        cost_df
        .groupby("service")["cost"]
        .sum()
        .sort_values(ascending=False)
    )

    st.bar_chart(service_cost)

else:
    st.warning("No service cost data available.")

# =========================
# TOP COST DRIVERS
# =========================
st.subheader("🏆 Top Cost Drivers")

if not cost_df.empty:

    top_services = (
        cost_df
        .groupby("service")["cost"]
        .sum()
        .reset_index()
        .sort_values(by="cost", ascending=False)
    )

    st.dataframe(
        top_services,
        use_container_width=True
    )

# =========================
# SERVICE TIME SERIES
# =========================
st.subheader("📡 Service Cost Trends")

if not cost_df.empty:

    pivot_df = (
        cost_df
        .pivot_table(
            index="date",
            columns="service",
            values="cost",
            aggfunc="sum"
        )
        .fillna(0)
    )

    st.line_chart(pivot_df)

# =========================
# ANOMALIES SECTION
# =========================
st.subheader("⚠️ Anomalies Detected")

anomalies = analysis.get("anomalies", {})

if anomalies:

    rows = []

    for service, events in anomalies.items():

        for e in events:

            rows.append({
                "Service": service,
                "Date": e["date"],
                "Cost": e["cost"],
                "Threshold": e["threshold"],
                "Issue": e["issue"]
            })

    anomaly_df = pd.DataFrame(rows)

    st.dataframe(
        anomaly_df,
        use_container_width=True
    )

else:
    st.success("✅ No anomalies detected")

# =========================
# RECOMMENDATIONS SECTION
# =========================
st.subheader("🧠 Recommendations")

if recommendations:

    rec_df = pd.DataFrame(recommendations)

    st.dataframe(
        rec_df,
        use_container_width=True
    )

else:
    st.info("No recommendations available.")

# =========================
# RAW DATA EXPANDERS
# =========================
with st.expander("📦 View Raw Cost Data"):
    st.dataframe(cost_df, use_container_width=True)

with st.expander("📄 View Raw Analysis JSON"):
    st.json(analysis)

with st.expander("🧠 View Raw Recommendations JSON"):
    st.json(recommendations)
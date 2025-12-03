import streamlit as st
import pandas as pd
from utils.loader import load_documents

st.set_page_config(page_title="QC Workspace Prototype", layout="wide")

st.title("QC Workspace Prototype")

# Load data
data = load_documents()
docs = data.get("documents", [])

# Convert to dataframe for easy filtering
df = pd.json_normalize(docs)

# ---- Tabs ----
tab1, tab2, tab3 = st.tabs(["Dashboard", "Documents", "Detail View"])

# =====================
# TAB 1: DASHBOARD
# =====================
with tab1:
    st.header("Dashboard Overview")

    total_docs = len(df)
    failed_docs = df[df["status"].isin(["failed", "flagged"])].shape[0]
    resolved_docs = df[df["status"] == "resolved"].shape[0]

    col1, col2, col3 = st.columns(3)
    col1.metric("Total Documents", total_docs)
    col2.metric("Failed / Flagged", failed_docs)
    col3.metric("Resolved", resolved_docs)

    st.write("This dashboard will later show charts and trends.")

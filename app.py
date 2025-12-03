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

# =====================
# TAB 2: DOCUMENT LIST VIEW
# =====================
with tab2:
    st.header("Document List")

    # Filters
    status_filter = st.multiselect(
        "Filter by Status",
        options=df["status"].unique(),
        default=df["status"].unique(),
    )

    pipeline_filter = st.multiselect(
        "Filter by Pipeline",
        options=df["pipeline"].unique(),
        default=df["pipeline"].unique(),
    )

    # Apply Filter Logic
    filtered_df = df[
        (df["status"].isin(status_filter)) &
        (df["pipeline"].isin(pipeline_filter))
    ]

    st.dataframe(filtered_df, use_container_width=True)

    # Select a document to open in detail view
    selected_id = st.selectbox(
        "Select a Document ID",
        [""] + list(filtered_df["id"].unique())
    )

    if selected_id:
        st.session_state["selected_doc"] = selected_id
        st.success(f"Selected document: {selected_id}")

# =====================
# TAB 3: DETAIL VIEW
# =====================
with tab3:
    st.header("Document Detail")

    selected = st.session_state.get("selected_doc", None)

    if not selected:
        st.info("Select a document from the Document List tab.")
    else:
        st.subheader(f"Document ID: {selected}")

        # Get document data
        doc = next((d for d in docs if d["id"] == selected), None)

        if not doc:
            st.error("Document not found.")
        else:
            # --- Extracted Fields (Editable) ---
            st.subheader("Extracted Fields")

            extracted = doc.get("extracted_fields", {})
            updated = {}

            for key, value in extracted.items():
                new_val = st.text_input(f"{key}", str(value))
                if new_val != str(value):
                    updated[key] = new_val

            if updated:
                if st.button("Save Changes"):
                    for k, v in updated.items():
                        doc["extracted_fields"][k] = v

                    st.success("Changes saved!")
                    st.rerun()

            # --- Retry Action ---
            st.subheader("Actions")

            if st.button("Retry Processing"):
                extracted = doc.get("extracted_fields", {})
                has_empty = any(str(v).strip() == "" for v in extracted.values())

                if has_empty:
                    doc["status"] = "failed"
                    st.error("Retry failed — some fields are still empty.")
                else:
                    doc["status"] = "resolved"
                    st.success("Retry successful! Status updated to resolved.")

                st.rerun()

            st.markdown("---")

            # --- Raw JSON Debug View ---
            st.subheader("Full Document JSON")
            st.json(doc)

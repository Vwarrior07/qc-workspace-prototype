import streamlit as st
import pandas as pd
from utils.loader import load_documents
import datetime

st.set_page_config(page_title="QC Workspace Prototype", layout="wide")
st.title("QC Workspace Prototype")
st.caption("A functional mock of the Document Quality Control Workspace for the PM assignment.")

# -----------------------------
# Sidebar RBAC Role Selector
# -----------------------------
roles = ["Customer Viewer", "Customer Editor", "Internal Ops"]
st.sidebar.title("User Role")
selected_role = st.sidebar.selectbox("Select Role", roles)
st.session_state["role"] = selected_role

# Sidebar About Section
st.sidebar.markdown("---")
st.sidebar.subheader("About This Prototype")
st.sidebar.write("""
This is a functional V1 Quality Control Workspace prototype built for the PM Assignment.

Features:
- Dashboard with metrics & charts
- Document list with filters
- Detail view with editable fields
- Retry action logic
- Comments with visibility control
- RBAC (Viewer, Editor, Internal Ops)
""")
st.sidebar.markdown("---")

# -----------------------------
# Permission Functions
# -----------------------------
def can_edit():
    return st.session_state["role"] in ["Customer Editor", "Internal Ops"]

def can_retry():
    return st.session_state["role"] in ["Customer Editor", "Internal Ops"]

def can_comment():
    return st.session_state["role"] in ["Customer Editor", "Internal Ops"]

def show_internal_comments():
    return st.session_state["role"] == "Internal Ops"

# -----------------------------
# Load data into session state
# -----------------------------
if "docs" not in st.session_state:
    data = load_documents()
    st.session_state.docs = data.get("documents", [])

docs = st.session_state.docs  # In-memory version

# Convert documents to DataFrame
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

    st.subheader("Documents by Status")
    status_count = df["status"].value_counts()
    st.bar_chart(status_count)

    st.subheader("Documents by Error Type")
    error_count = df["error_type"].value_counts()
    st.bar_chart(error_count)

# =====================
# TAB 2: DOCUMENT LIST VIEW
# =====================
with tab2:
    st.header("Document List")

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

    filtered_df = df[
        (df["status"].isin(status_filter)) &
        (df["pipeline"].isin(pipeline_filter))
    ]

    st.dataframe(filtered_df, use_container_width=True)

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

        doc = next((d for d in docs if d["id"] == selected), None)

        if not doc:
            st.error("Document not found.")
        else:
            # --- Extracted Fields ---
            st.subheader("Extracted Fields")
            extracted = doc.get("extracted_fields", {})
            updated = {}

            for key, value in extracted.items():
                widget_key = f"{selected}_{key}"
                new_val = st.text_input(
                    f"{key}",
                    str(value),
                    key=widget_key,
                    disabled=not can_edit()
                )
                if new_val != str(value):
                    updated[key] = new_val

            if can_edit() and updated:
                if st.button("Save Changes"):
                    for k, v in updated.items():
                        doc["extracted_fields"][k] = v
                    st.success("Changes saved!")
                    st.rerun()

            # --- Retry Action ---
            st.subheader("Actions")
            if can_retry():
                if st.button("Retry Processing"):
                    extracted = doc.get("extracted_fields", {})
                    has_empty = any(str(v).strip() == "" for v in extracted.values())

                    doc["status"] = "resolved" if not has_empty else "failed"

                    if has_empty:
                        st.error("Retry failed — some fields are empty.")
                    else:
                        st.success("Retry successful! Status updated to resolved.")

                    st.rerun()
            else:
                st.info("You do not have permission to retry processing.")

            st.markdown("---")

            # --- Comments ---
            st.subheader("Comments")

            comments = doc.get("comments", [])

            if comments:
                for c in reversed(comments):
                    if c["visibility"] == "internal" and not show_internal_comments():
                        continue

                    st.write(f"**{c['author']}** ({c['visibility']}) — *{c['created_at']}*")
                    st.write(c["message"])
                    st.markdown("---")
            else:
                st.info("No comments yet.")

            if can_comment():
                new_comment = st.text_area("Add a comment:", key=f"comment_{selected}")
                visibility = st.selectbox(
                    "Visibility",
                    ["customer_visible", "internal"],
                    key=f"vis_{selected}"
                )

                if st.button("Post Comment"):
                    comment_obj = {
                        "author": "test_user",
                        "message": new_comment,
                        "visibility": visibility,
                        "created_at": datetime.datetime.utcnow().isoformat()
                    }
                    doc["comments"].append(comment_obj)
                    st.success("Comment added!")
                    st.rerun()
            else:
                st.info("You do not have permission to add comments.")

            st.markdown("---")

            # --- Raw JSON ---
            st.subheader("Full Document JSON")
            st.json(doc)

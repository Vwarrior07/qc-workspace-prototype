import streamlit as st
from utils.loader import load_documents

st.set_page_config(page_title="QC Workspace Prototype", layout="wide")

st.title("QC Workspace Prototype")

# Load data
data = load_documents()

st.subheader("Sample Data Loaded")
st.write("Number of documents:", len(data.get("documents", [])))

# show first item for debug
if data.get("documents"):
    st.json(data["documents"][0])
else:
    st.warning("No documents found in sample data.")

# QC Workspace Prototype (PM Assignment)

This repository contains a functional prototype of the **Document Quality Control (QC) Workspace**, built for the Product Manager take-home assignment.

The goal of this prototype is to demonstrate:
- How problematic documents can be surfaced
- How users can triage, correct, and retry processing
- How roles and permissions affect the workspace
- How comments, visibility rules, and status updates work
- A minimal but functional UX flow that engineers can build from

This prototype is built using **Streamlit + Python**, with mocked data loaded from JSON.

---

## 🚀 Features

### 🟦 Dashboard
- Key KPIs: total documents, failed, resolved
- Charts for:
  - Documents by status
  - Documents by error type

### 🟨 Document List View
- Filtering by status and pipeline
- View per-document metadata
- Navigate into detail view

### 🟩 Detail View
- View extracted fields
- Edit extracted fields (if permissions allow)
- Retry processing with mock logic
- Comment system with visibility (internal vs customer)
- JSON debug panel

### 🔒 RBAC Simulation
- **Customer Viewer** → read-only
- **Customer Editor** → edit, retry, comment
- **Internal Ops** → full access + sees internal comments

---

## 📦 Tech Stack

- **Streamlit** for UI
- **Python** for logic
- **JSON** for sample data
- **Session State** for simulated persistence

---

## ▶️ Running the Prototype

1. Clone the repo  
2. Create & activate a virtual env  
3. Install dependencies:


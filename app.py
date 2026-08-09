"""
AI Smart Civic Services
=======================
Complete Streamlit Application for the Hackathon Project.

Features:
- Citizen complaint submission
- Mandatory AI: Classification + Priority + Summarization
- Admin dashboard with filters, status updates, statistics
- OOP architecture throughout
- SQLite persistence
- Error handling
"""

import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path
import sys

# Ensure project root is in path
sys.path.insert(0, str(Path(__file__).parent))

from models.complaint_manager import ComplaintManager
from models.complaint import Complaint

# -------------------------------------------------
# Page Config
# -------------------------------------------------
st.set_page_config(
    page_title="AI Smart Civic Services",
    page_icon="🏙️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for cleaner look
st.markdown("""
<style>
    .main-header {
        font-size: 2.2rem;
        font-weight: 700;
        color: #1a365d;
        margin-bottom: 0.2rem;
    }
    .sub-header {
        font-size: 1.1rem;
        color: #4a5568;
        margin-bottom: 1.5rem;
    }
    .metric-card {
        background: #f7fafc;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #3182ce;
    }
    .success-box {
        background: #c6f6d5;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #38a169;
    }
    .ai-box {
        background: #ebf8ff;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #3182ce;
    }
</style>
""", unsafe_allow_html=True)


# -------------------------------------------------
# Initialize Manager (cached)
# -------------------------------------------------
@st.cache_resource
def get_manager():
    return ComplaintManager(db_path="data/civic_complaints.db")


manager = get_manager()


# -------------------------------------------------
# Sidebar Navigation
# -------------------------------------------------
st.sidebar.title("🏙️ AI Civic Services")
st.sidebar.markdown("---")
page = st.sidebar.radio(
    "Navigate",
    [
        "🏠 Home / Submit Complaint",
        "📋 All Complaints (Admin)",
        "📊 Analytics Dashboard",
        "🤖 AI Model Info",
        "ℹ️ About Project"
    ]
)

st.sidebar.markdown("---")
st.sidebar.info(
    "**Mandatory AI Features**\n"
    "- Complaint Classification\n"
    "- Priority Prediction\n"
    "- Actionable Summarization"
)


# -------------------------------------------------
# PAGE 1: Home / Submit Complaint
# -------------------------------------------------
if page == "🏠 Home / Submit Complaint":
    st.markdown('<p class="main-header">🏙️ AI Smart Civic Services</p>', unsafe_allow_html=True)
    st.markdown(
        '<p class="sub-header">Report local problems • AI understands, classifies & prioritizes them</p>',
        unsafe_allow_html=True
    )

    st.markdown("### 📝 Submit a New Complaint")
    st.write("Describe the problem in your own words. Our AI will automatically classify the category, estimate priority and generate a short summary for the service team.")

    with st.form("complaint_form", clear_on_submit=True):
        col1, col2 = st.columns(2)
        with col1:
            citizen_name = st.text_input("Your Name (optional)", value="Anonymous")
        with col2:
            location = st.text_input("Location *", placeholder="e.g. Main Road near City Park, Block 5")

        description = st.text_area(
            "Complaint Description *",
            height=140,
            placeholder="Example: There is a large water leak near the main road and traffic is becoming difficult."
        )

        submitted = st.form_submit_button("🚀 Submit & Analyze with AI", use_container_width=True)

    if submitted:
        with st.spinner("🤖 AI is analyzing your complaint..."):
            result = manager.submit_complaint(
                description=description,
                location=location,
                citizen_name=citizen_name or "Anonymous"
            )

        if result["success"]:
            st.markdown('<div class="success-box">', unsafe_allow_html=True)
            st.success("✅ " + result["message"])
            st.markdown('</div>', unsafe_allow_html=True)

            complaint = result["complaint"]
            ai = result["ai_result"]

            st.markdown("### 🤖 AI Analysis Result")
            c1, c2, c3 = st.columns(3)
            c1.metric("Category", ai["category"], f"{ai['category_confidence']:.0%} conf.")
            c2.metric("Priority", ai["priority"], f"{ai['priority_confidence']:.0%} conf.")
            c3.metric("Complaint ID", complaint["complaint_id"])

            st.markdown("**AI Generated Summary (for service team):**")
            st.info(ai["summary"])

            with st.expander("🔍 How AI reached this decision"):
                st.write(ai["explanation"])
                st.write(f"**Assigned Department:** {complaint['assigned_department']}")
                st.write(f"**Status:** {complaint['status']}")
        else:
            st.error("❌ " + result["error"])

    # Quick examples
    st.markdown("---")
    st.markdown("#### 💡 Example Complaints (try these)")
    examples = [
        "There is a large water leak near the main road and traffic is becoming difficult.",
        "Garbage bin is overflowing for 5 days and the smell is unbearable near the school.",
        "Streetlight has been broken for two weeks, the area becomes completely dark at night and feels unsafe.",
        "Big pothole on the highway after rain, many vehicles are getting damaged.",
        "Open manhole without cover near the park, children can fall in."
    ]
    for ex in examples:
        if st.button(f"📌 {ex[:70]}...", key=ex[:30]):
            st.session_state["example"] = ex
            st.rerun()


# -------------------------------------------------
# PAGE 2: Admin - All Complaints
# -------------------------------------------------
elif page == "📋 All Complaints (Admin)":
    st.markdown('<p class="main-header">📋 Complaint Management</p>', unsafe_allow_html=True)
    st.markdown("View, filter, update status and assign departments.")

    # Filters
    st.markdown("### 🔎 Filters")
    f1, f2, f3, f4 = st.columns(4)
    with f1:
        cat_filter = st.selectbox("Category", ["All"] + Complaint.VALID_CATEGORIES)
    with f2:
        pri_filter = st.selectbox("Priority", ["All"] + Complaint.VALID_PRIORITIES)
    with f3:
        status_filter = st.selectbox("Status", ["All"] + Complaint.VALID_STATUSES)
    with f4:
        search = st.text_input("Search text / ID / location")

    complaints = manager.filter(
        category=cat_filter,
        priority=pri_filter,
        status=status_filter,
        search=search if search else None
    )

    st.markdown(f"**Found {len(complaints)} complaint(s)**")

    if not complaints:
        st.warning("No complaints match the current filters. Submit one from the Home page!")
    else:
        for c in complaints:
            with st.expander(
                f"🆔 {c.complaint_id} | {c.category} | {c.priority} | {c.status} | {c.location[:40]}..."
            ):
                col_a, col_b = st.columns([2, 1])
                with col_a:
                    st.write(f"**Description:** {c.description}")
                    st.write(f"**Location:** {c.location}")
                    st.write(f"**Citizen:** {c.citizen_name}")
                    st.write(f"**Date:** {c.date}")
                    st.write(f"**Department:** {c.assigned_department}")
                    if c.ai_output and "summary" in c.ai_output:
                        st.info(f"**AI Summary:** {c.ai_output['summary']}")
                with col_b:
                    st.markdown("**Update Status**")
                    new_status = st.selectbox(
                        "Status",
                        Complaint.VALID_STATUSES,
                        index=Complaint.VALID_STATUSES.index(c.status) if c.status in Complaint.VALID_STATUSES else 0,
                        key=f"status_{c.complaint_id}"
                    )
                    if st.button("Update Status", key=f"btn_status_{c.complaint_id}"):
                        if manager.update_status(c.complaint_id, new_status):
                            st.success(f"Status updated to {new_status}")
                            st.rerun()
                        else:
                            st.error("Update failed")

                    st.markdown("**Re-assign Department**")
                    depts = list(set(Complaint.DEPARTMENTS.values()))
                    new_dept = st.selectbox(
                        "Department",
                        depts,
                        index=depts.index(c.assigned_department) if c.assigned_department in depts else 0,
                        key=f"dept_{c.complaint_id}"
                    )
                    if st.button("Assign", key=f"btn_dept_{c.complaint_id}"):
                        if manager.assign_department(c.complaint_id, new_dept):
                            st.success("Department assigned")
                            st.rerun()


# -------------------------------------------------
# PAGE 3: Analytics Dashboard
# -------------------------------------------------
elif page == "📊 Analytics Dashboard":
    st.markdown('<p class="main-header">📊 Civic Analytics Dashboard</p>', unsafe_allow_html=True)
    st.markdown("Statistics and insights generated from AI-classified complaints.")

    stats = manager.get_statistics()

    # KPI Row
    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Total Complaints", stats["total"])
    k2.metric("Open / Active", stats.get("open_count", 0))
    k3.metric("Resolved", stats.get("resolved_count", 0))
    k4.metric("Resolution Rate", f"{stats.get('resolution_rate', 0)}%")

    if stats["total"] == 0:
        st.info("No data yet. Submit some complaints to see analytics!")
    else:
        st.markdown("---")
        col1, col2 = st.columns(2)

        with col1:
            st.subheader("Complaints by Category")
            if stats["by_category"]:
                fig_cat = px.pie(
                    names=list(stats["by_category"].keys()),
                    values=list(stats["by_category"].values()),
                    hole=0.4,
                    color_discrete_sequence=px.colors.qualitative.Set2
                )
                fig_cat.update_layout(margin=dict(t=20, b=20, l=20, r=20))
                st.plotly_chart(fig_cat, use_container_width=True)
                st.caption(f"Most common: **{stats['most_common_category']}**")

        with col2:
            st.subheader("Complaints by Priority")
            if stats["by_priority"]:
                # Order priorities
                order = ["Critical", "High", "Medium", "Low"]
                pri_data = {k: stats["by_priority"].get(k, 0) for k in order if k in stats["by_priority"]}
                fig_pri = px.bar(
                    x=list(pri_data.keys()),
                    y=list(pri_data.values()),
                    color=list(pri_data.keys()),
                    color_discrete_map={
                        "Critical": "#e53e3e",
                        "High": "#dd6b20",
                        "Medium": "#d69e2e",
                        "Low": "#38a169"
                    }
                )
                fig_pri.update_layout(
                    showlegend=False,
                    xaxis_title="Priority",
                    yaxis_title="Count",
                    margin=dict(t=20, b=20, l=20, r=20)
                )
                st.plotly_chart(fig_pri, use_container_width=True)
                st.caption(f"Most common: **{stats['most_common_priority']}**")

        # Status distribution
        st.subheader("Status Distribution")
        if stats["by_status"]:
            fig_status = px.bar(
                x=list(stats["by_status"].keys()),
                y=list(stats["by_status"].values()),
                color=list(stats["by_status"].values()),
                color_continuous_scale="Blues"
            )
            fig_status.update_layout(
                showlegend=False,
                xaxis_title="Status",
                yaxis_title="Count",
                margin=dict(t=20, b=20, l=20, r=20)
            )
            st.plotly_chart(fig_status, use_container_width=True)

        # Simple frequency table
        st.markdown("### 📈 Frequency Table (Category)")
        import pandas as pd
        cat_df = pd.DataFrame([
            {"Category": k, "Count": v, "Percentage": f"{stats['category_pct'].get(k, 0)}%"}
            for k, v in stats["by_category"].items()
        ])
        st.dataframe(cat_df, use_container_width=True, hide_index=True)

        st.markdown("### 📈 Frequency Table (Priority)")
        pri_df = pd.DataFrame([
            {"Priority": k, "Count": v, "Percentage": f"{stats['priority_pct'].get(k, 0)}%"}
            for k, v in stats["by_priority"].items()
        ])
        st.dataframe(pri_df, use_container_width=True, hide_index=True)


# -------------------------------------------------
# PAGE 4: AI Model Info
# -------------------------------------------------
elif page == "🤖 AI Model Info":
    st.markdown('<p class="main-header">🤖 AI Model Information</p>', unsafe_allow_html=True)
    st.markdown("Explainability is required by the project specification.")

    info = manager.get_ai_info()

    st.markdown("### Model Details")
    for key, value in info.items():
        st.markdown(f"**{key.replace('_', ' ').title()}:**")
        st.write(value)
        st.markdown("---")

    st.markdown("### What the AI receives")
    st.code("complaint text (description) + optional location", language="text")

    st.markdown("### What the AI returns")
    st.code("""{
  "category": "Water | Road | Waste | Electricity | Drainage | Safety | Other",
  "priority": "Low | Medium | High | Critical",
  "summary": "short actionable summary for service team",
  "category_confidence": 0.0 - 1.0,
  "priority_confidence": 0.0 - 1.0,
  "explanation": "how the decision was made"
}""", language="json")

    st.markdown("### Limitations (important)")
    st.warning(info["limitations"])


# -------------------------------------------------
# PAGE 5: About
# -------------------------------------------------
elif page == "ℹ️ About Project":
    st.markdown('<p class="main-header">ℹ️ About AI Smart Civic Services</p>', unsafe_allow_html=True)

    st.markdown("""
    ### Project Principle
    Build one intelligent platform that allows citizens to report local problems and enables 
    service teams to understand, classify, prioritize and track those problems.

    ### Core Objective
    A working platform where a citizen can submit a civic complaint and the system can 
    intelligently analyze it, store the result, and make the information useful to 
    administrators or service teams.

    ### Technology Stack Used
    | Layer | Technology |
    |-------|------------|
    | Frontend / UI | Streamlit |
    | Backend Logic | Python + OOP Classes |
    | AI / ML | scikit-learn (TF-IDF + MultinomialNB) + Keyword Rules |
    | Database | SQLite |
    | Charts | Plotly |
    | Architecture | Complaint, AIAnalyzer, DatabaseManager, ComplaintManager |

    ### OOP Classes Implemented
    - `Complaint` – Entity with validation and department mapping
    - `AIAnalyzer` – Mandatory AI service (classify + prioritize + summarize)
    - `DatabaseManager` – Persistence layer
    - `ComplaintManager` – Business logic / orchestration

    ### Mandatory AI Features Delivered
    1. **Complaint Classification** → Road / Water / Waste / Electricity / Drainage / Safety / Other
    2. **Priority Prediction** → Low / Medium / High / Critical
    3. **AI Summarization** → Short actionable summary for service teams

    ### How to Run
    ```bash
    cd ai_civic_services
    pip install -r requirements.txt
    streamlit run app.py
    ```
    """)

    st.success("This project fulfills the mandatory AI requirement and demonstrates a complete civic-service workflow.")

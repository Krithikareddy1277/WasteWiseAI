"""
pages/report_waste.py - Community Waste Reporting Interface
Enables students and faculty to report waste-related issues, triggers autonomous agent
triage, generates real-time collection tasks, and logs all actions.
"""

import streamlit as st
import uuid
from utils.database import insert_waste_report
from agent.langchain_tools import triage_waste_report
from utils.styles import render_category_badge, render_priority_badge


def render_report_waste():
    """Renders the waste issue reporting form."""
    st.markdown("""
        <div style="margin-bottom:1.5rem;">
            <h2 style="margin-bottom:0.3rem;">📢 Report Waste Issue</h2>
            <p style="color:#64748B; font-size:1rem; margin:0;">
                Report overflowing dustbins, unsegregated waste, or littering. WasteWise AI immediately analyses the report and triggers automated response actions.
            </p>
        </div>
    """, unsafe_allow_html=True)

    col_form, col_info = st.columns([1.3, 1.0], gap="large")

    with col_form:
        st.markdown("""
            <div class="ww-card">
                <h4 style="font-size:1.05rem; margin-bottom:1rem;">📝 New Incident Report</h4>
        """, unsafe_allow_html=True)

        with st.form("waste_report_form", clear_on_submit=False):
            # Category & Issue Type
            c1, c2 = st.columns(2)
            with c1:
                category = st.selectbox(
                    "Waste Category *",
                    ["Dry Waste", "Wet Waste", "Sanitary Waste", "Special Care Waste"],
                    help="Select the predominant waste category involved."
                )
            with c2:
                issue_type = st.selectbox(
                    "Issue Type *",
                    [
                        "Overflowing dustbin",
                        "Improper waste segregation",
                        "Food wastage",
                        "Plastic waste accumulation",
                        "Littering",
                        "Other"
                    ]
                )

            # Location & Quantity
            c3, c4 = st.columns(2)
            with c3:
                location = st.selectbox(
                    "Campus Location *",
                    [
                        "College Canteen",
                        "Library Lawn",
                        "Engineering Block B",
                        "Hostel 3 Mess",
                        "Chemistry Block Ground Floor",
                        "Sports Complex",
                        "Admin Block Gate 2",
                        "Girls Hostel 1",
                        "Other / Custom Location"
                    ]
                )
                if location == "Other / Custom Location":
                    location = st.text_input("Enter exact location:", placeholder="e.g. Mechanical Workshop Rear Yard")
            with c4:
                quantity = st.selectbox(
                    "Estimated Volume *",
                    ["Small (1-2 items)", "Medium (1 full trash bag)", "Large (Overflowing bin / ~10kg)", "Extensive (>25kg pile)"]
                )

            # Priority
            user_priority = st.select_slider(
                "Initial Priority Level *",
                options=["Low", "Medium", "High", "Critical"],
                value="Medium",
                help="The autonomous agent will evaluate and may escalate priority based on hazards or frequency."
            )

            # Description
            description = st.text_area(
                "Detailed Description *",
                placeholder="Describe the issue, e.g.: Bin overflowing outside main entrance, food containers attracting pests.",
                max_chars=400,
                help="Provide helpful details for the sanitation and response team."
            )

            # Optional photo upload
            report_img = st.file_uploader(
                "Attach Evidence Photo (Optional)",
                type=["jpg", "jpeg", "png", "webp"],
                help="Image will be stored for verification by crew leads."
            )

            submit_clicked = st.form_submit_button("🚀 Submit Report & Trigger Agent Triage", width="stretch")

        st.markdown("</div>", unsafe_allow_html=True)

        if submit_clicked:
            # Validate form inputs
            if not description or len(description.strip()) < 5:
                st.error("Please provide a meaningful description (at least 5 characters).")
            elif not location or location == "Other / Custom Location":
                st.error("Please specify a valid campus location.")
            else:
                # 1. Generate unique report ID
                report_id = f"RPT-{uuid.uuid4().hex[:4].upper()}"

                # 2. Insert into SQLite
                insert_waste_report(
                    report_id=report_id,
                    category=category,
                    description=description.strip(),
                    location=location.strip(),
                    issue_type=issue_type,
                    priority=user_priority,
                    status="Submitted",
                    image_path=report_img.name if report_img else None,
                    is_demo=0
                )

                # 3. Trigger Agentic AI triage
                agent_outcome = triage_waste_report.invoke({
                    "report_id": report_id,
                    "category": category,
                    "description": description.strip(),
                    "location": location.strip(),
                    "issue_type": issue_type,
                    "user_priority": user_priority,
                })

                st.session_state["recent_submission"] = {
                    "report_id": report_id,
                    "agent_outcome": agent_outcome,
                    "category": category,
                    "location": location,
                    "issue_type": issue_type,
                    "user_priority": user_priority
                }
                st.rerun()

    with col_info:
        # Display Agent Response if recently submitted
        if "recent_submission" in st.session_state:
            sub = st.session_state["recent_submission"]
            outcome = sub["agent_outcome"]

            st.markdown(f"""
                <div class="ww-card" style="border:2px solid #166534; background:#F0FDF4;">
                    <div style="display:flex; align-items:center; gap:8px; margin-bottom:8px;">
                        <span style="font-size:1.4rem;">🤖</span>
                        <h4 style="margin:0; color:#166534;">Autonomous Agent Triage Executed</h4>
                    </div>
                    <div style="font-size:0.88rem; color:#14532D; margin-bottom:12px;">
                        Report <strong>{sub['report_id']}</strong> was registered and immediately triaged by the Waste Intelligence Agent.
                    </div>
                    
                    <div style="background:#FFFFFF; border:1px solid #BBF7D0; border-radius:8px; padding:12px; margin-bottom:10px;">
                        <div style="font-size:0.75rem; color:#64748B; font-weight:700; text-transform:uppercase;">Agent Operational Priority</div>
                        <div style="display:flex; align-items:center; gap:8px; margin-top:4px;">
                            {render_priority_badge(outcome['computed_priority'])}
                            {f"<span style='font-size:0.8rem; color:#B91C1C; font-weight:600;'>[Escalated from user {sub.get('user_priority', '')}]</span>" if outcome['was_escalated'] else ""}
                        </div>
                    </div>

                    <div style="background:#FFFFFF; border:1px solid #BBF7D0; border-radius:8px; padding:12px; margin-bottom:10px;">
                        <div style="font-size:0.75rem; color:#64748B; font-weight:700; text-transform:uppercase;">Autonomous Dispatch Task</div>
                        <div style="font-weight:700; font-size:0.95rem; color:#0F291E; margin-top:2px;">
                            {outcome['task_id']}
                        </div>
                        <div style="font-size:0.82rem; color:#475569; margin-top:2px;">
                            Assigned to: <strong>{outcome['assigned_team']}</strong>
                        </div>
                    </div>

                    <div style="background:#FFFFFF; border:1px solid #BBF7D0; border-radius:8px; padding:12px;">
                        <div style="font-size:0.75rem; color:#64748B; font-weight:700; text-transform:uppercase;">Reasoning Chain</div>
                        <div style="font-size:0.82rem; color:#334155; margin-top:4px; line-height:1.4;">
                            {outcome['action_summary']}
                        </div>
                    </div>
                </div>
            """, unsafe_allow_html=True)

        # Guidance card
        st.markdown("""
            <div class="ww-card">
                <h4 style="font-size:1rem; margin-bottom:0.8rem;">💡 How Agentic Triage Works</h4>
                <div style="font-size:0.85rem; color:#475569; line-height:1.5;">
                    <p style="margin-bottom:8px;">
                        Unlike standard forms that simply save rows in a table, WasteWise AI acts as an <strong>autonomous coordinator</strong>:
                    </p>
                    <ul style="padding-left:18px; margin-bottom:8px;">
                        <li><strong>Cross-references History:</strong> Checks if this location has had multiple complaints in the last 48 hours.</li>
                        <li><strong>Detects Environmental Risk:</strong> Evaluates special care waste (batteries, chemical discards) and auto-escalates to Critical.</li>
                        <li><strong>Dispatches Tasks:</strong> Automatically generates and assigns a collection task to the appropriate crew with zero human delay.</li>
                    </ul>
                </div>
            </div>
        """, unsafe_allow_html=True)


if __name__ == "__main__":
    render_report_waste()

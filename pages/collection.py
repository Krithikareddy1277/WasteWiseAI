"""
pages/collection.py - Collection Management Interface
Allows facilities teams, supervisors, and hackathon judges to manage collection tasks,
approve agent dispatches, transition work statuses, and view audit history.
"""

import streamlit as st
import pandas as pd
import uuid
from utils.database import (
    get_collection_tasks,
    update_collection_task_status,
    insert_collection_task
)
from utils.styles import render_priority_badge, render_status_badge, render_category_badge


def render_collection():
    """Renders the Collection Management page."""
    st.markdown("""
        <div style="margin-bottom:1.5rem;">
            <h2 style="margin-bottom:0.3rem;">🚛 Collection Management</h2>
            <p style="color:#64748B; font-size:1rem; margin:0;">
                Coordinate campus sanitation crews, approve agent-generated dispatch orders, and monitor real-time collection resolution.
            </p>
        </div>
    """, unsafe_allow_html=True)

    # Filter Bar
    fcol1, fcol2, fcol3 = st.columns([1, 1, 1.2])
    with fcol1:
        priority_filter = st.selectbox("Filter Priority:", ["All", "Urgent", "High", "Medium", "Low"], index=0)
    with fcol2:
        status_filter = st.selectbox("Filter Status:", ["All", "Pending", "Approved", "In Progress", "Completed"], index=0)
    with fcol3:
        st.markdown("<div style='height:28px;'></div>", unsafe_allow_html=True)
        show_dispatch_modal = st.button("➕ Create Manual Dispatch Task", width="stretch")

    # Optional Manual Task Dispatch Expander
    if show_dispatch_modal or st.session_state.get("show_manual_dispatch", False):
        st.session_state["show_manual_dispatch"] = True
        with st.expander("🛠️ Manual Campus Collection Dispatch Form", expanded=True):
            with st.form("manual_task_form"):
                m_c1, m_c2 = st.columns(2)
                with m_c1:
                    m_loc = st.selectbox(
                        "Target Location:",
                        ["College Canteen", "Library Lawn", "Engineering Block B", "Hostel 3 Mess", "Chemistry Block Ground Floor", "Sports Complex", "Admin Block Gate 2"]
                    )
                    m_cat = st.selectbox("Waste Category:", ["Dry Waste", "Wet Waste", "Sanitary Waste", "Special Care Waste"])
                with m_c2:
                    m_prio = st.selectbox("Priority Level:", ["Low", "Medium", "High", "Urgent"])
                    m_team = st.selectbox("Assign Crew:", ["Campus Sanitation Crew A", "Campus Sanitation Crew B", "Zone 1 Rapid Response", "Hazardous Materials Unit"])
                
                m_notes = st.text_input("Operational Notes:", value="Manual supervisor dispatch order.")
                submit_m = st.form_submit_button("Dispatch Task")

                if submit_m:
                    task_uid = f"TASK-{uuid.uuid4().hex[:6].upper()}"
                    insert_collection_task(
                        task_id=task_uid,
                        report_id=None,
                        waste_category=m_cat,
                        location=m_loc,
                        priority=m_prio,
                        notes=m_notes,
                        status="Pending",
                        assigned_team=m_team
                    )
                    st.success(f"Task {task_uid} successfully registered!")
                    st.session_state["show_manual_dispatch"] = False
                    st.rerun()

    # Load Tasks
    tasks = get_collection_tasks(
        priority=priority_filter,
        status=status_filter
    )

    # Summary KPI pills
    tot = len(tasks)
    pending_cnt = sum(1 for t in tasks if t["status"] == "Pending")
    in_prog_cnt = sum(1 for t in tasks if t["status"] == "In Progress")
    comp_cnt = sum(1 for t in tasks if t["status"] == "Completed")

    st.markdown(f"""
        <div style="display:flex; gap:12px; margin-bottom:1.2rem; flex-wrap:wrap;">
            <div style="background:#FFFFFF; border:1px solid #E2E8F0; padding:6px 14px; border-radius:8px; font-size:0.85rem;">
                Showing <strong>{tot}</strong> Tasks
            </div>
            <div style="background:#FFFBEB; border:1px solid #FCD34D; color:#92400E; padding:6px 14px; border-radius:8px; font-size:0.85rem;">
                Pending: <strong>{pending_cnt}</strong>
            </div>
            <div style="background:#EFF6FF; border:1px solid #93C5FD; color:#1E40AF; padding:6px 14px; border-radius:8px; font-size:0.85rem;">
                In Progress: <strong>{in_prog_cnt}</strong>
            </div>
            <div style="background:#F0FDF4; border:1px solid #86EFAC; color:#166534; padding:6px 14px; border-radius:8px; font-size:0.85rem;">
                Completed: <strong>{comp_cnt}</strong>
            </div>
        </div>
    """, unsafe_allow_html=True)

    if not tasks:
        st.info("No collection tasks match the selected filters.")
        return

    # Task Table & Management Controls
    st.markdown("""
        <div class="ww-card">
            <h4 style="font-size:1.05rem; margin-bottom:1rem;">📋 Active Dispatch & Collection Queue</h4>
    """, unsafe_allow_html=True)

    for task in tasks:
        col_t1, col_t2 = st.columns([2.5, 1.2])
        with col_t1:
            st.markdown(f"""
                <div style="padding:10px 0; border-bottom:1px solid #F1F5F9;">
                    <div style="display:flex; align-items:center; gap:10px; margin-bottom:4px;">
                        <span style="font-weight:800; font-size:0.95rem; color:#0F291E;">{task['id']}</span>
                        {render_category_badge(task['waste_category'])}
                        {render_priority_badge(task['priority'])}
                        {render_status_badge(task['status'])}
                    </div>
                    <div style="font-size:0.86rem; color:#334155; margin-top:2px;">
                        📍 <strong>Location:</strong> {task['location']} &bull; 👥 <strong>Team:</strong> {task['assigned_team']}
                    </div>
                    <div style="font-size:0.8rem; color:#64748B; margin-top:2px;">
                        📝 <strong>Notes:</strong> {task['notes'] or 'None'}
                    </div>
                    <div style="font-size:0.75rem; color:#94A3B8; margin-top:2px;">
                        Created: {task['created_at']} &bull; Updated: {task['updated_at']}
                    </div>
                </div>
            """, unsafe_allow_html=True)

        with col_t2:
            st.markdown("<div style='height:8px;'></div>", unsafe_allow_html=True)
            # Fast Status Transition Action Buttons
            current_status = task["status"]
            if current_status == "Pending":
                if st.button(f"✅ Approve Task", key=f"app_{task['id']}"):
                    update_collection_task_status(task["id"], "Approved")
                    st.success(f"Task {task['id']} approved for dispatch!")
                    st.rerun()
            elif current_status == "Approved":
                if st.button(f"🚀 Start Work", key=f"start_{task['id']}"):
                    update_collection_task_status(task["id"], "In Progress")
                    st.info(f"Task {task['id']} moved to In Progress.")
                    st.rerun()
            elif current_status == "In Progress":
                if st.button(f"🎉 Mark Done", key=f"done_{task['id']}"):
                    update_collection_task_status(task["id"], "Completed")
                    st.success(f"Task {task['id']} marked Completed!")
                    st.rerun()
            else:
                st.markdown("<span style='font-size:0.8rem; color:#166534; font-weight:600;'>✔️ Cleared & Closed</span>", unsafe_allow_html=True)

    st.markdown("</div>", unsafe_allow_html=True)

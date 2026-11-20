"""
pages/dashboard.py - Overview Dashboard for WasteWise AI
Displays top-level KPIs, category distribution, weekly trends, recycling progress,
recent activity feeds, and priority alerts.
"""

import streamlit as st
import pandas as pd
from utils.database import (
    get_dashboard_summary_metrics,
    get_waste_reports,
    get_waste_records,
    get_agent_actions,
    get_collection_tasks
)
from utils.styles import (
    render_hero,
    render_metric_card,
    render_category_badge,
    render_priority_badge,
    render_status_badge
)
from utils.analytics_utils import (
    get_waste_category_donut,
    get_timeline_reports_chart,
    get_recycling_gauge
)


def render_dashboard():
    """Renders the main Overview Dashboard page."""
    # Top Hero
    st.markdown(render_hero(
        title="Welcome to WasteWise AI",
        subtitle="Your intelligent partner for a cleaner, smarter, and more sustainable campus environment."
    ), unsafe_allow_html=True)

    # Demo data notice banner
    st.markdown("""
        <div style="background:#F0FDF4; border:1px solid #BBF7D0; border-radius:10px; padding:10px 16px; margin-bottom:20px; display:flex; align-items:center; justify-content:space-between;">
            <span style="font-size:0.88rem; color:#166534; font-weight:500;">
                ℹ️ <strong>Demonstration Mode Active:</strong> Dashboard metrics update in real time from the local SQLite database. Sample baseline records are seeded for hackathon presentation.
            </span>
            <span class="ww-badge" style="background:#DCFCE7; color:#166534; border:1px solid #86EFAC;">SQLite WAL Mode</span>
        </div>
    """, unsafe_allow_html=True)

    # Priority Alerts Banner for Urgent Issues
    urgent_tasks = get_collection_tasks(priority="Urgent", status="Pending")
    if urgent_tasks:
        for ut in urgent_tasks:
            st.markdown(f"""
                <div class="ww-alert-box ww-alert-danger" style="margin-bottom:16px;">
                    <strong style="color:#B91C1C; font-size:0.95rem;">🚨 Priority Alert: Critical Collection Pending</strong><br/>
                    <span style="font-size:0.88rem; color:#7F1D1D;">
                        Task <strong>{ut['id']}</strong> at <strong>{ut['location']}</strong> ({ut['waste_category']}): {ut['notes']}
                    </span>
                </div>
            """, unsafe_allow_html=True)

    # 4 Metric Cards
    metrics = get_dashboard_summary_metrics()
    c1, c2, c3, c4 = st.columns(4)

    with c1:
        st.markdown(render_metric_card(
            label="Total Waste Reports",
            value=str(metrics["total_reports"]),
            subtext="Community & bin alerts",
            accent="green"
        ), unsafe_allow_html=True)

    with c2:
        st.markdown(render_metric_card(
            label="Waste Identified",
            value=str(metrics["waste_identified"]),
            subtext="Vision AI classifications",
            accent="teal"
        ), unsafe_allow_html=True)

    with c3:
        st.markdown(render_metric_card(
            label="Pending Collections",
            value=str(metrics["pending_collections"]),
            subtext="Active crew dispatches",
            accent="amber"
        ), unsafe_allow_html=True)

    with c4:
        st.markdown(render_metric_card(
            label="Recycling Records",
            value=str(metrics["recycling_records"]),
            subtext="Diverted dry/organic items",
            accent="blue"
        ), unsafe_allow_html=True)

    st.markdown("<div style='height:20px'></div>", unsafe_allow_html=True)

    # Filter Bar
    st.markdown("<h4 style='font-size:1.1rem; margin-bottom:10px;'>📊 Interactive Data Explorer</h4>", unsafe_allow_html=True)
    fcol1, fcol2, fcol3 = st.columns(3)
    with fcol1:
        filter_cat = st.selectbox("Filter Category", ["All", "Wet Waste", "Dry Waste", "Sanitary Waste", "Special Care Waste"], index=0)
    with fcol2:
        filter_loc = st.selectbox("Filter Location", ["All", "College Canteen", "Library Lawn", "Engineering Block B", "Hostel 3 Mess", "Chemistry Block Ground Floor", "Sports Complex"], index=0)
    with fcol3:
        filter_status = st.selectbox("Filter Report Status", ["All", "Submitted", "Action Planned", "Under Agent Review", "Resolved"], index=0)

    # Visualizations Row
    col_chart1, col_chart2, col_chart3 = st.columns([1.2, 1.4, 1.1])

    with col_chart1:
        st.markdown("""
            <div class="ww-card" style="height:100%;">
                <h4 style="font-size:0.95rem; margin-bottom:0.2rem;">Waste Category Distribution</h4>
                <p style="font-size:0.8rem; color:#64748B; margin-bottom:0.8rem;">Relative proportion across logged records</p>
        """, unsafe_allow_html=True)
        donut_fig = get_waste_category_donut()
        st.plotly_chart(donut_fig, width="stretch")
        st.markdown("</div>", unsafe_allow_html=True)

    with col_chart2:
        st.markdown("""
            <div class="ww-card" style="height:100%;">
                <h4 style="font-size:0.95rem; margin-bottom:0.2rem;">Weekly Waste Reports</h4>
                <p style="font-size:0.8rem; color:#64748B; margin-bottom:0.8rem;">Daily frequency by waste category</p>
        """, unsafe_allow_html=True)
        timeline_fig = get_timeline_reports_chart()
        st.plotly_chart(timeline_fig, width="stretch")
        st.markdown("</div>", unsafe_allow_html=True)

    with col_chart3:
        st.markdown("""
            <div class="ww-card" style="height:100%;">
                <h4 style="font-size:0.95rem; margin-bottom:0.2rem;">Recycling & Recovery Rate</h4>
                <p style="font-size:0.8rem; color:#64748B; margin-bottom:0.8rem;">Proportion of recyclable materials</p>
        """, unsafe_allow_html=True)
        gauge_fig, rec_count, tot_count = get_recycling_gauge()
        st.plotly_chart(gauge_fig, width="stretch")
        st.markdown(f"<p style='text-align:center; font-size:0.82rem; color:#166534; font-weight:600;'>{rec_count} of {tot_count} items recyclable</p>", unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)

    st.markdown("<div style='height:15px'></div>", unsafe_allow_html=True)

    # Activity Feeds Section
    feed_col1, feed_col2 = st.columns([1.2, 1.2])

    with feed_col1:
        st.markdown("""
            <div class="ww-card">
                <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:12px;">
                    <h4 style="font-size:1.05rem; margin:0;">📋 Latest Waste Reports</h4>
                    <span style="font-size:0.8rem; color:#64748B;">Live Feed</span>
                </div>
        """, unsafe_allow_html=True)
        
        filtered_reports = get_waste_reports(
            category=filter_cat,
            location=filter_loc,
            status=filter_status,
            limit=5
        )

        if filtered_reports:
            for rep in filtered_reports:
                st.markdown(f"""
                    <div style="padding:10px 12px; border-bottom:1px solid #F1F5F9; display:flex; justify-content:space-between; align-items:flex-start;">
                        <div>
                            <div style="font-weight:600; font-size:0.88rem; color:#0F172A;">
                                {rep['id']} &bull; {rep['location']}
                            </div>
                            <div style="font-size:0.8rem; color:#475569; margin-top:2px;">
                                {rep['description']}
                            </div>
                            <div style="font-size:0.75rem; color:#94A3B8; margin-top:4px;">
                                {rep['created_at']} &bull; Type: {rep['issue_type']}
                            </div>
                        </div>
                        <div style="text-align:right;">
                            {render_category_badge(rep['category'])}<br/>
                            <div style="margin-top:4px;">{render_status_badge(rep['status'])}</div>
                        </div>
                    </div>
                """, unsafe_allow_html=True)
        else:
            st.info("No reports match the selected filters.")
        st.markdown("</div>", unsafe_allow_html=True)

    with feed_col2:
        st.markdown("""
            <div class="ww-card">
                <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:12px;">
                    <h4 style="font-size:1.05rem; margin:0;">🤖 Autonomous Agent Activity Log</h4>
                    <span style="font-size:0.8rem; color:#166534; font-weight:600;">Agentic Audit Trail</span>
                </div>
        """, unsafe_allow_html=True)

        actions = get_agent_actions(limit=4)
        if actions:
            for act in actions:
                st.markdown(f"""
                    <div style="padding:10px 12px; border-bottom:1px solid #F1F5F9;">
                        <div style="display:flex; justify-content:space-between; align-items:center;">
                            <span style="font-weight:700; font-size:0.88rem; color:#166534;">
                                ⚡ {act['detected_problem']}
                            </span>
                            <span style="font-size:0.75rem; color:#64748B;">{act['created_at']}</span>
                        </div>
                        <div style="font-size:0.8rem; color:#334155; margin-top:4px;">
                            <strong>Decision:</strong> {act['decision']}
                        </div>
                        <div style="font-size:0.78rem; color:#64748B; margin-top:2px;">
                            <strong>Action:</strong> {act['action_taken']}
                        </div>
                    </div>
                """, unsafe_allow_html=True)
        else:
            st.info("No autonomous agent actions logged yet. Run an agent cycle on the Waste Intelligence Agent page.")
        st.markdown("</div>", unsafe_allow_html=True)


if __name__ == "__main__":
    render_dashboard()

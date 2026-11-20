"""
pages/analytics.py - Sustainability Analytics & Strategic AI Insights
Provides comprehensive visualizations, hotspot analysis, collection completion rates,
and automated data-driven environmental intelligence bulletins.
"""

import streamlit as st
import pandas as pd
from utils.analytics_utils import (
    get_waste_category_donut,
    get_timeline_reports_chart,
    get_recycling_gauge,
    get_location_hotspots_chart,
    get_task_status_donut,
    generate_data_driven_insights
)
from agent.recommendations import generate_sustainability_recommendations
from utils.database import get_dashboard_summary_metrics
from utils.styles import render_metric_card


def render_analytics():
    """Renders the Sustainability Analytics page."""
    st.markdown("""
        <div style="margin-bottom:1.5rem;">
            <h2 style="margin-bottom:0.3rem;">📈 Sustainability Analytics</h2>
            <p style="color:#64748B; font-size:1rem; margin:0;">
                Comprehensive analytics, spatial hotspots, diversion indicators, and strategic AI prevention plans.
            </p>
        </div>
    """, unsafe_allow_html=True)

    # Top Level Impact Metrics
    metrics = get_dashboard_summary_metrics()
    c1, c2, c3, c4 = st.columns(4)

    with c1:
        st.markdown(render_metric_card(
            label="Total Incidents",
            value=str(metrics["total_reports"]),
            subtext="Reported across campus",
            accent="green"
        ), unsafe_allow_html=True)

    with c2:
        st.markdown(render_metric_card(
            label="Cataloged Items",
            value=str(metrics["waste_identified"]),
            subtext="AI verified items",
            accent="teal"
        ), unsafe_allow_html=True)

    with c3:
        st.markdown(render_metric_card(
            label="Completed Collections",
            value=str(metrics["completed_tasks"]),
            subtext="Resolved dispatches",
            accent="blue"
        ), unsafe_allow_html=True)

    with c4:
        st.markdown(render_metric_card(
            label="Recovery Potential",
            value=str(metrics["recycling_records"]),
            subtext="Dry & organic items",
            accent="amber"
        ), unsafe_allow_html=True)

    st.markdown("<div style='height:20px;'></div>", unsafe_allow_html=True)

    # Section 1: AI Sustainability Insights
    st.markdown("<h3 style='font-size:1.15rem; color:#0F291E; margin-bottom:10px;'>🧠 AI Sustainability Insights</h3>", unsafe_allow_html=True)
    insights = generate_data_driven_insights()

    cols = st.columns(len(insights) if len(insights) <= 4 else 4)
    for idx, ins in enumerate(insights[:4]):
        with cols[idx % len(cols)]:
            st.markdown(f"""
                <div class="ww-card" style="height:100%; border-top:3px solid #166534;">
                    <div style="font-size:1.2rem; margin-bottom:4px;">{ins['icon']}</div>
                    <div style="font-weight:700; font-size:0.88rem; color:#0F291E; margin-bottom:6px;">{ins['type']}</div>
                    <div style="font-size:0.8rem; color:#475569; line-height:1.4;">
                        {ins['text']}
                    </div>
                </div>
            """, unsafe_allow_html=True)

    st.markdown("<div style='height:25px;'></div>", unsafe_allow_html=True)

    # Visual Analytics Grid
    col_chart_left, col_chart_right = st.columns(2)

    with col_chart_left:
        st.markdown("""
            <div class="ww-card">
                <h4 style="font-size:1rem; margin-bottom:0.2rem;">📍 Most Frequently Reported Hotspots</h4>
                <p style="font-size:0.8rem; color:#64748B; margin-bottom:0.8rem;">Incident volume by campus location</p>
        """, unsafe_allow_html=True)
        hotspot_fig = get_location_hotspots_chart()
        st.plotly_chart(hotspot_fig, width="stretch")
        st.markdown("</div>", unsafe_allow_html=True)

    with col_chart_right:
        st.markdown("""
            <div class="ww-card">
                <h4 style="font-size:1rem; margin-bottom:0.2rem;">⚙️ Collection Task Status Breakdown</h4>
                <p style="font-size:0.8rem; color:#64748B; margin-bottom:0.8rem;">Completion vs pending crew backlog</p>
        """, unsafe_allow_html=True)
        status_donut_fig = get_task_status_donut()
        st.plotly_chart(status_donut_fig, width="stretch")
        st.markdown("</div>", unsafe_allow_html=True)

    # Section 2: Strategic Waste Reduction Opportunities
    st.markdown("<h3 style='font-size:1.15rem; color:#0F291E; margin-top:20px; margin-bottom:10px;'>🌱 Waste Reduction & Circularity Opportunities</h3>", unsafe_allow_html=True)
    st.markdown("<p style='font-size:0.85rem; color:#64748B; margin-bottom:15px;'>Autonomous recommendations synthesized by analyzing recurring waste patterns across dining, lab, and residential zones.</p>", unsafe_allow_html=True)

    recommendations = generate_sustainability_recommendations()
    for rec in recommendations:
        with st.expander(f"✨ [{rec['category']}] {rec['title']} ({rec['priority']} Priority)", expanded=True):
            rcol1, rcol2 = st.columns([1.5, 1.0])
            with rcol1:
                st.markdown(f"**Target Zone:** {rec['target_location']}")
                st.markdown(f"**Data Evidence:** {rec['evidence']}")
                st.markdown(f"**Proposed Intervention:**\n{rec['proposed_intervention']}")
            with rcol2:
                st.markdown("""
                    <div style="background:#F0FDF4; border:1px solid #BBF7D0; border-radius:8px; padding:12px;">
                        <div style="font-size:0.75rem; text-transform:uppercase; color:#166534; font-weight:700;">Expected Impact</div>
                        <div style="font-size:0.85rem; color:#14532D; font-weight:600; margin-top:4px;">
                """, unsafe_allow_html=True)
                st.write(rec['estimated_impact'])
                st.markdown("</div></div>", unsafe_allow_html=True)

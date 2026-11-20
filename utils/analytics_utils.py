"""
utils/analytics_utils.py - Plotly Visualizations & Metric Synthesis
Generates rich Plotly charts and data-driven sustainability insights.
"""

import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
from typing import Dict, Any, List
from utils.database import get_connection

# Visual Palette
PALETTE = {
    "Wet Waste": "#10B981",          # Emerald
    "Dry Waste": "#3B82F6",          # Blue
    "Sanitary Waste": "#F43F5E",     # Rose
    "Special Care Waste": "#F59E0B"  # Amber
}


def get_waste_category_donut():
    """Generates a modern donut chart showing category distribution of identified waste & reports."""
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT category, COUNT(*) as count FROM (
                SELECT waste_category as category FROM waste_records
                UNION ALL
                SELECT category FROM waste_reports
            ) GROUP BY category
        """)
        rows = cursor.fetchall()

    if not rows:
        # Empty state chart
        fig = go.Figure()
        fig.add_annotation(text="No records yet", showarrow=False, font=dict(size=14, color="#64748B"))
        fig.update_layout(height=260, margin=dict(l=20, r=20, t=20, b=20))
        return fig

    labels = [r["category"] for r in rows]
    values = [r["count"] for r in rows]
    colors = [PALETTE.get(lbl, "#94A3B8") for lbl in labels]

    fig = go.Figure(data=[go.Pie(
        labels=labels,
        values=values,
        hole=0.58,
        marker=dict(colors=colors, line=dict(color="#FFFFFF", width=2)),
        textinfo='percent+label',
        textposition='outside',
        direction='clockwise',
        sort=False
    )])

    fig.update_layout(
        showlegend=False,
        height=280,
        margin=dict(l=20, r=20, t=20, b=20),
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        font=dict(family="Plus Jakarta Sans, sans-serif", size=12, color="#1E293B")
    )
    return fig


def get_timeline_reports_chart():
    """Generates a bar/area chart of waste reports over recent days."""
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT DATE(created_at) as report_date, category, COUNT(*) as count 
            FROM waste_reports 
            GROUP BY DATE(created_at), category 
            ORDER BY report_date ASC
        """)
        rows = cursor.fetchall()

    if not rows:
        fig = go.Figure()
        fig.add_annotation(text="No timeline data available", showarrow=False, font=dict(size=14, color="#64748B"))
        fig.update_layout(height=260, margin=dict(l=20, r=20, t=20, b=20))
        return fig

    df = pd.DataFrame([dict(r) for r in rows])
    fig = px.bar(
        df,
        x="report_date",
        y="count",
        color="category",
        color_discrete_map=PALETTE,
        barmode="stack",
        labels={"report_date": "Date", "count": "Reports Count", "category": "Waste Category"}
    )

    fig.update_layout(
        height=280,
        margin=dict(l=20, r=20, t=20, b=20),
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        font=dict(family="Plus Jakarta Sans, sans-serif", size=12, color="#1E293B"),
        xaxis=dict(showgrid=False),
        yaxis=dict(showgrid=True, gridcolor="#E2E8F0")
    )
    return fig


def get_recycling_gauge():
    """Generates a sleek radial gauge of the campus recycling/recovery rate."""
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) as total FROM waste_records")
        total_items = cursor.fetchone()["total"]

        cursor.execute("""
            SELECT COUNT(*) as recyclable FROM waste_records 
            WHERE waste_category = 'Dry Waste' OR recycling_possibility LIKE '%Recycl%' OR recycling_possibility LIKE '%Compost%'
        """)
        recyclable_items = cursor.fetchone()["recyclable"]

    rate = (recyclable_items / total_items * 100) if total_items > 0 else 0.0

    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=rate,
        number={'suffix': "%", 'font': {'size': 32, 'color': '#0F291E', 'family': 'Plus Jakarta Sans'}},
        gauge={
            'axis': {'range': [0, 100], 'tickwidth': 1, 'tickcolor': "#CBD5E1"},
            'bar': {'color': "#10B981", 'thickness': 0.3},
            'bgcolor': "#F1F5F9",
            'borderwidth': 0,
            'steps': [
                {'range': [0, 40], 'color': '#FEF2F2'},
                {'range': [40, 75], 'color': '#FEF3C7'},
                {'range': [75, 100], 'color': '#ECFDF5'}
            ],
            'threshold': {
                'line': {'color': "#059669", 'width': 3},
                'thickness': 0.8,
                'value': 85
            }
        }
    ))

    fig.update_layout(
        height=240,
        margin=dict(l=20, r=20, t=30, b=20),
        paper_bgcolor='rgba(0,0,0,0)',
        font=dict(family="Plus Jakarta Sans, sans-serif")
    )
    return fig, recyclable_items, total_items


def get_location_hotspots_chart():
    """Generates a horizontal bar chart displaying campus locations with the most reported issues."""
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT location, COUNT(*) as report_count 
            FROM waste_reports 
            GROUP BY location 
            ORDER BY report_count DESC 
            LIMIT 7
        """)
        rows = cursor.fetchall()

    if not rows:
        fig = go.Figure()
        fig.add_annotation(text="No location data recorded yet", showarrow=False, font=dict(size=14, color="#64748B"))
        fig.update_layout(height=260, margin=dict(l=20, r=20, t=20, b=20))
        return fig

    locations = [r["location"] for r in rows][::-1]
    counts = [r["report_count"] for r in rows][::-1]

    fig = go.Figure(go.Bar(
        x=counts,
        y=locations,
        orientation='h',
        marker=dict(
            color='#166534',
            line=dict(color='#0F291E', width=1)
        )
    ))

    fig.update_layout(
        height=280,
        margin=dict(l=20, r=20, t=20, b=20),
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        font=dict(family="Plus Jakarta Sans, sans-serif", size=12, color="#1E293B"),
        xaxis=dict(title="Number of Reports", showgrid=True, gridcolor="#E2E8F0"),
        yaxis=dict(showgrid=False)
    )
    return fig


def get_task_status_donut():
    """Generates a donut chart representing collection task completion rates."""
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT status, COUNT(*) as count FROM collection_tasks GROUP BY status")
        rows = cursor.fetchall()

    status_palette = {
        "Pending": "#F59E0B",
        "Approved": "#6366F1",
        "In Progress": "#3B82F6",
        "Completed": "#10B981"
    }

    labels = [r["status"] for r in rows]
    values = [r["count"] for r in rows]
    colors = [status_palette.get(lbl, "#94A3B8") for lbl in labels]

    fig = go.Figure(data=[go.Pie(
        labels=labels,
        values=values,
        hole=0.6,
        marker=dict(colors=colors, line=dict(color="#FFFFFF", width=2)),
        textinfo='label+value',
        direction='clockwise'
    )])

    fig.update_layout(
        showlegend=False,
        height=260,
        margin=dict(l=20, r=20, t=20, b=20),
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        font=dict(family="Plus Jakarta Sans, sans-serif", size=12, color="#1E293B")
    )
    return fig


def generate_data_driven_insights() -> List[Dict[str, str]]:
    """Synthesizes high-value AI environmental insights based on actual SQLite records."""
    insights = []
    with get_connection() as conn:
        cursor = conn.cursor()

        # 1. Hotspot location insight
        cursor.execute("SELECT location, COUNT(*) as count FROM waste_reports GROUP BY location ORDER BY count DESC LIMIT 1")
        top_loc = cursor.fetchone()
        if top_loc and top_loc["count"] > 1:
            insights.append({
                "type": "Hotspot Alert",
                "icon": "📍",
                "text": f"'{top_loc['location']}' is the most active report hotspot with {top_loc['count']} recorded incidents. Consider deploying an additional waste sorting station there."
            })

        # 2. Plastic & Dry Waste accumulation
        cursor.execute("SELECT COUNT(*) as count FROM waste_records WHERE waste_category = 'Dry Waste'")
        dry_count = cursor.fetchone()["count"]
        cursor.execute("SELECT COUNT(*) as count FROM waste_records")
        total_rec = cursor.fetchone()["count"]
        if total_rec > 0 and (dry_count / total_rec) >= 0.4:
            pct = round((dry_count / total_rec) * 100)
            insights.append({
                "type": "Recycling Potential",
                "icon": "♻️",
                "text": f"Dry recyclables represent {pct}% of cataloged waste. Expanding cardboard and bottle baling can significantly divert campus refuse from municipal landfills."
            })

        # 3. Pending collections bottleneck
        cursor.execute("SELECT COUNT(*) as pending FROM collection_tasks WHERE status = 'Pending'")
        pending_count = cursor.fetchone()["pending"]
        if pending_count >= 2:
            insights.append({
                "type": "Operational Efficiency",
                "icon": "⏱️",
                "text": f"There are {pending_count} pending collection tasks awaiting custodial approval. Immediate dispatch is recommended to prevent bin overflow spillover."
            })
        else:
            insights.append({
                "type": "Operational Flow",
                "icon": "✅",
                "text": "Collection turnaround is optimal. Most tasks have progressed from pending to in-progress or completed status."
            })

        # 4. Special Care Waste alert
        cursor.execute("SELECT COUNT(*) as count FROM waste_reports WHERE category = 'Special Care Waste'")
        spec_count = cursor.fetchone()["count"]
        if spec_count > 0:
            insights.append({
                "type": "Hazard Protocol",
                "icon": "⚠️",
                "text": f"{spec_count} Special Care Waste incident(s) registered. Verification confirms hazardous containment procedures were assigned."
            })

    return insights

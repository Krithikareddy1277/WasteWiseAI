"""
app.py - Main Entrypoint for WasteWise AI
WasteWise AI: An Autonomous Waste Management Agent
College Hackathon Project Edition
"""

import streamlit as st
import os

# 1. Page Configuration (Must be first Streamlit call)
st.set_page_config(
    page_title="WasteWise AI - Autonomous Waste Management Agent",
    page_icon="🍃",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 2. Database Initialization
from utils.database import init_db, seed_demo_data
init_db()
seed_demo_data(force=False)

# 3. Custom CSS & Styles
from utils.styles import get_custom_css
st.markdown(get_custom_css(), unsafe_allow_html=True)

# 4. Import Page Render Functions
from pages.dashboard import render_dashboard
from pages.identify_waste import render_identify_waste
from pages.report_waste import render_report_waste
from pages.ai_agent import render_ai_agent
from pages.collection import render_collection
from pages.analytics import render_analytics
from pages.settings import render_settings
from utils.image_classifier import get_api_key

# 5. Sidebar Branding & Navigation
with st.sidebar:
    # Brand Header
    logo_path = os.path.join(os.path.dirname(__file__), "assets", "logo.png")
    if os.path.exists(logo_path):
        st.image(logo_path, width=72)

    st.markdown("""
        <div style="margin-top:-8px; margin-bottom:18px;">
            <div style="font-size:1.35rem; font-weight:800; color:#FFFFFF; letter-spacing:-0.02em;">WasteWise AI</div>
            <div style="font-size:0.75rem; color:#A7F3D0; font-weight:600; text-transform:uppercase; letter-spacing:0.05em;">
                Autonomous Agent
            </div>
        </div>
    """, unsafe_allow_html=True)

    # Navigation Menu
    nav_options = [
        "1. Overview Dashboard",
        "2. AI Waste Identifier",
        "3. Report Waste",
        "4. Waste Intelligence Agent",
        "5. Collection Management",
        "6. Sustainability Analytics",
        "7. Settings and About"
    ]

    # Persistent page index in session state
    if "current_page" not in st.session_state:
        st.session_state["current_page"] = nav_options[0]

    selected_nav = st.radio(
        "Navigation",
        options=nav_options,
        index=nav_options.index(st.session_state["current_page"]) if st.session_state["current_page"] in nav_options else 0,
        label_visibility="collapsed"
    )
    st.session_state["current_page"] = selected_nav

    st.markdown("<div style='height:25px;'></div>", unsafe_allow_html=True)

    # System Status Indicators in Sidebar
    api_active = bool(get_api_key() or st.session_state.get("custom_gemini_api_key"))
    
    st.markdown("""
        <div style="background:rgba(255,255,255,0.06); border-radius:10px; padding:12px; margin-top:auto;">
            <div style="font-size:0.75rem; font-weight:700; color:#94A3B8; text-transform:uppercase; letter-spacing:0.05em; margin-bottom:6px;">
                System Telemetry
            </div>
            <div style="display:flex; align-items:center; justify-content:space-between; margin-bottom:4px; font-size:0.8rem;">
                <span style="color:#CBD5E1;">Database:</span>
                <span style="color:#4ADE80; font-weight:600;">● SQLite WAL</span>
            </div>
            <div style="display:flex; align-items:center; justify-content:space-between; margin-bottom:4px; font-size:0.8rem;">
                <span style="color:#CBD5E1;">Vision Engine:</span>
                <span style="color:""" + ("#4ADE80" if api_active else "#FBBF24") + """; font-weight:600;">
                    """ + ("● Gemini Active" if api_active else "○ Demo Mode") + """
                </span>
            </div>
            <div style="display:flex; align-items:center; justify-content:space-between; font-size:0.8rem;">
                <span style="color:#CBD5E1;">Agent State:</span>
                <span style="color:#4ADE80; font-weight:600;">● Autonomous</span>
            </div>
        </div>
    """, unsafe_allow_html=True)

    st.markdown("""
        <div style="text-align:center; margin-top:20px; font-size:0.75rem; color:#6EE7B7;">
            <em>"Turning Waste Into Intelligent Action."</em>
        </div>
    """, unsafe_allow_html=True)

# 6. Page Routing
if selected_nav == "1. Overview Dashboard":
    render_dashboard()
elif selected_nav == "2. AI Waste Identifier":
    render_identify_waste()
elif selected_nav == "3. Report Waste":
    render_report_waste()
elif selected_nav == "4. Waste Intelligence Agent":
    render_ai_agent()
elif selected_nav == "5. Collection Management":
    render_collection()
elif selected_nav == "6. Sustainability Analytics":
    render_analytics()
elif selected_nav == "7. Settings and About":
    render_settings()

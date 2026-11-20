"""
pages/settings.py - System Configuration & Project Documentation
Handles API key management, database health, demo mode switches, and project architecture docs.
Ensures zero hardcoded credentials and strictly protects API secrets.
"""

import streamlit as st
import os
import sqlite3
from utils.database import DB_PATH, seed_demo_data, get_connection
from utils.image_classifier import get_api_key


def render_settings():
    """Renders the Settings and About page."""
    st.markdown("""
        <div style="margin-bottom:1.5rem;">
            <h2 style="margin-bottom:0.3rem;">⚙️ Settings & Project Overview</h2>
            <p style="color:#64748B; font-size:1rem; margin:0;">
                Configure AI models, manage local database states, and review architectural specifications.
            </p>
        </div>
    """, unsafe_allow_html=True)

    tab_config, tab_db, tab_about = st.tabs(["🔑 API & AI Configuration", "🗄️ Database Management", "📖 Architecture & About"])

    with tab_config:
        st.markdown("""
            <div class="ww-card">
                <h4 style="font-size:1.05rem; margin-bottom:0.8rem;">🤖 Google Gemini Vision API Status</h4>
        """, unsafe_allow_html=True)

        existing_key = get_api_key() or st.session_state.get("custom_gemini_api_key", None)

        if existing_key:
            masked_key = existing_key[:4] + "..." + existing_key[-4:] if len(existing_key) > 8 else "****"
            st.success(f"✅ Gemini API Key is configured ({masked_key}). Vision models active.")
        else:
            st.warning("⚠️ No Gemini API Key detected. The application is running in **Interactive Demo Mode**.")

        st.markdown("<h5 style='font-size:0.95rem; margin-top:15px; margin-bottom:8px;'>Configure Session API Key:</h5>", unsafe_allow_html=True)
        new_key = st.text_input(
            "Enter Gemini API Key (Optional for live photo testing):",
            type="password",
            placeholder="AIzaSy...",
            help="Your key is kept strictly in memory for this session and never written to disk or transmitted elsewhere."
        )

        col_k1, col_k2 = st.columns([1, 2])
        with col_k1:
            if st.button("Save Session Key"):
                if new_key and len(new_key.strip()) > 10:
                    st.session_state["custom_gemini_api_key"] = new_key.strip()
                    os.environ["GEMINI_API_KEY"] = new_key.strip()
                    st.success("API Key successfully set for this session!")
                    st.rerun()
                else:
                    st.error("Please enter a valid Gemini API key.")
        with col_k2:
            if st.button("Clear Session Key"):
                st.session_state.pop("custom_gemini_api_key", None)
                if "GEMINI_API_KEY" in os.environ:
                    del os.environ["GEMINI_API_KEY"]
                st.info("Key cleared. Returned to Demo Mode.")
                st.rerun()

        st.markdown("""
            <div style="background:#F8FAFC; border:1px solid #E2E8F0; border-radius:8px; padding:12px; margin-top:16px;">
                <h5 style="margin-top:0; color:#0F291E; font-size:0.9rem;">📚 How to get a free Gemini API Key:</h5>
                <ol style="font-size:0.83rem; color:#475569; padding-left:18px; margin:0; line-height:1.6;">
                    <li>Visit <strong>Google AI Studio</strong> at <a href="https://aistudio.google.com/" target="_blank">aistudio.google.com</a>.</li>
                    <li>Sign in with your Google account and click <strong>'Create API Key'</strong>.</li>
                    <li>Copy your key and paste it above, or add it to a <code>.env</code> file: <code>GEMINI_API_KEY=your_key_here</code>.</li>
                </ol>
            </div>
        """, unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)

    with tab_db:
        st.markdown("""
            <div class="ww-card">
                <h4 style="font-size:1.05rem; margin-bottom:0.8rem;">🗄️ SQLite Database Maintenance</h4>
                <p style="font-size:0.85rem; color:#64748B;">
                    Database Location: <code>waste_data.db</code> &bull; Driver: Standard Python SQLite3 with WAL mode
                </p>
        """, unsafe_allow_html=True)

        col_d1, col_d2 = st.columns(2)
        with col_d1:
            st.markdown("""
                <div style="border:1px solid #E2E8F0; border-radius:8px; padding:14px;">
                    <div style="font-weight:700; font-size:0.9rem; color:#0F291E; margin-bottom:6px;">Seed Demonstration Records</div>
                    <p style="font-size:0.8rem; color:#64748B; margin-bottom:12px;">
                        Populate realistic campus records across dining, labs, and lawns to demonstrate the dashboard and agentic correlations.
                    </p>
            """, unsafe_allow_html=True)
            if st.button("🌱 Seed Demo Data (Reset & Seed)", width="stretch"):
                seed_demo_data(force=True)
                st.success("Sample campus demonstration records seeded successfully!")
                st.rerun()
            st.markdown("</div>", unsafe_allow_html=True)

        with col_d2:
            st.markdown("""
                <div style="border:1px solid #FEE2E2; border-radius:8px; padding:14px; background:#FEF2F2;">
                    <div style="font-weight:700; font-size:0.9rem; color:#991B1B; margin-bottom:6px;">Wipe Database (Clean State)</div>
                    <p style="font-size:0.8rem; color:#7F1D1D; margin-bottom:12px;">
                        Delete all waste reports, tasks, and vision records. Allows testing the system from scratch.
                    </p>
            """, unsafe_allow_html=True)
            if st.button("🗑️ Reset All Records", width="stretch"):
                with get_connection() as conn:
                    cursor = conn.cursor()
                    cursor.execute("DELETE FROM agent_actions")
                    cursor.execute("DELETE FROM collection_tasks")
                    cursor.execute("DELETE FROM waste_reports")
                    cursor.execute("DELETE FROM waste_records")
                    conn.commit()
                st.warning("All records wiped. Database is now in clean empty state.")
                st.rerun()
            st.markdown("</div>", unsafe_allow_html=True)

        st.markdown("</div>", unsafe_allow_html=True)

    with tab_about:
        st.markdown("""
            <div class="ww-card">
                <h4 style="font-size:1.15rem; color:#0F291E; margin-bottom:0.5rem;">WasteWise AI – An Autonomous Waste Management Agent</h4>
                <div style="display:inline-block; background:#DCFCE7; color:#166534; font-weight:700; font-size:0.8rem; padding:4px 10px; border-radius:12px; margin-bottom:12px;">
                    College Hackathon Project Edition
                </div>
                <p style="font-size:0.88rem; color:#334155; line-height:1.6;">
                    <strong>Problem Statement:</strong> Improper waste disposal, contaminated recycling streams, overflowing campus bins, and delayed custodial response lead to severe environmental hazards and resource loss.
                </p>
                <p style="font-size:0.88rem; color:#334155; line-height:1.6;">
                    <strong>Proposed Solution:</strong> WasteWise AI transforms passive classification into <em>autonomous closed-loop action</em>. Using computer vision to recognize waste streams and an intelligent Agentic Decision Engine to coordinate real-time campus collections, WasteWise AI reduces response times from hours to seconds.
                </p>

                <h5 style="margin-top:16px; font-size:0.95rem; color:#0F291E;">Technology Stack:</h5>
                <ul style="font-size:0.85rem; color:#475569; padding-left:18px; line-height:1.6;">
                    <li><strong>Frontend & UI:</strong> Streamlit with custom responsive CSS styling and component cards.</li>
                    <li><strong>Agentic Decision Engine:</strong> Python autonomous triage engine (Observe -> Analyse -> Decide -> Act).</li>
                    <li><strong>Vision AI:</strong> Google Gemini Vision API via Google Gen AI Python SDK.</li>
                    <li><strong>Database:</strong> SQLite with Write-Ahead Logging (WAL) and parameterised SQL queries.</li>
                    <li><strong>Data Processing & Charts:</strong> Pandas and Plotly interactive data visualizations.</li>
                </ul>

                <h5 style="margin-top:16px; font-size:0.95rem; color:#0F291E;">Hackathon Presentation Checklist:</h5>
                <ol style="font-size:0.85rem; color:#475569; padding-left:18px; line-height:1.6;">
                    <li><strong>Step 1:</strong> Show the <em>Overview Dashboard</em> to demonstrate live analytics, metrics, and alerts.</li>
                    <li><strong>Step 2:</strong> Open <em>AI Waste Identifier</em>, select a benchmark sample (e.g. Battery or Plastic Bottle), and show structured JSON analysis.</li>
                    <li><strong>Step 3:</strong> Go to <em>Report Waste</em>, submit an incident at the College Canteen, and show immediate Agentic Triage.</li>
                    <li><strong>Step 4:</strong> Jump to <em>Waste Intelligence Agent</em>, hit <em>'Run Autonomous Agent Scan'</em>, and explain the Observe -> Analyse -> Decide -> Act pipeline.</li>
                    <li><strong>Step 5:</strong> Transition to <em>Collection Management</em> to approve and resolve the autonomous tasks!</li>
                </ol>
            </div>
        """, unsafe_allow_html=True)

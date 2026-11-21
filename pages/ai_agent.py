"""
pages/ai_agent.py - Waste Intelligence Agent (Agentic AI Core)
Demonstrates the full autonomous cycle: Observe -> Analyse -> Decide -> Act.
Provides interactive agent scan execution, live pipeline visualization, and action audit logs.
"""

import streamlit as st
import time
from agent.langchain_tools import run_waste_agent_scan, run_langchain_waste_agent
from agent.langgraph_workflow import run_waste_langgraph_workflow
from utils.database import get_agent_actions, get_collection_tasks
from utils.styles import render_hero, render_status_badge, render_priority_badge
from utils.image_classifier import get_api_key


def render_ai_agent():
    """Renders the Waste Intelligence Agent page."""
    # Hero
    st.markdown(render_hero(
        title="Waste Intelligence Agent",
        subtitle="Observe. Analyse. Decide. Act. — Closing the loop between environmental telemetry and real-world operational response.",
        tagline="Autonomous Agentic Workflow"
    ), unsafe_allow_html=True)

    # 4-Step Interactive Pipeline Diagram
    st.markdown("""
        <div style="margin-bottom:1.5rem;">
            <div style="display:grid; grid-template-columns:repeat(4, 1fr); gap:12px;">
                <div class="ww-step-box">
                    <div class="ww-step-number">1</div>
                    <div class="ww-step-title">OBSERVE</div>
                    <div class="ww-step-desc">Gathers waste telemetry: reports, categories, overflowing status, location recurrence.</div>
                </div>
                <div class="ww-step-box">
                    <div class="ww-step-number">2</div>
                    <div class="ww-step-title">ANALYSE</div>
                    <div class="ww-step-desc">Correlates patterns: recurrent complaints, hazardous items, capacity breaches, food waste.</div>
                </div>
                <div class="ww-step-box">
                    <div class="ww-step-number">3</div>
                    <div class="ww-step-title">DECIDE</div>
                    <div class="ww-step-desc">Formulates interventions: urgent collections, PPE hazmat dispatch, priority escalations.</div>
                </div>
                <div class="ww-step-box">
                    <div class="ww-step-number">4</div>
                    <div class="ww-step-title">ACT</div>
                    <div class="ww-step-desc">Executes DB dispatches, updates task queues, triggers alerts, and logs verifiable reasoning.</div>
                </div>
            </div>
        </div>
    """, unsafe_allow_html=True)

    st.markdown("<h4 style='font-size:1.1rem; margin-top:1.5rem; margin-bottom:0.8rem;'>🤖 Gemini LangChain Operations Agent</h4>", unsafe_allow_html=True)
    api_key = get_api_key() or st.session_state.get("custom_gemini_api_key")

    if not api_key:
        st.warning("Configure a Gemini API key in **Page 7 - Settings and About** to chat with the LangChain agent.")

    if "langchain_chat" not in st.session_state:
        st.session_state["langchain_chat"] = []

    for chat in st.session_state["langchain_chat"]:
        with st.chat_message(chat["role"]):
            st.markdown(chat["content"])

    chat_prompt = st.chat_input("Ask WasteWise to scan reports or generate recommendations...")
    if chat_prompt:
        st.session_state["langchain_chat"].append({"role": "user", "content": chat_prompt})
        with st.chat_message("user"):
            st.markdown(chat_prompt)

        with st.chat_message("assistant"):
            if not api_key:
                response = "Gemini is not configured. Add an API key in Settings before using the operations agent."
            else:
                try:
                    with st.spinner("LangChain agent is reasoning..."):
                        response = run_langchain_waste_agent(api_key, chat_prompt)
                except Exception as exc:
                    response = f"LangChain agent error: {str(exc)}"
            st.markdown(response)

        st.session_state["langchain_chat"].append({"role": "assistant", "content": response})

    # Agent Scan Control Panel
    st.markdown("""
        <div class="ww-card">
            <div style="display:flex; justify-content:space-between; align-items:center;">
                <div>
                    <h3 style="margin:0; font-size:1.15rem; color:#0F291E;">Autonomous Surveillance & Dispatch Engine</h3>
                    <p style="margin:0; font-size:0.85rem; color:#64748B;">
                        Trigger the agent to evaluate all live campus reports and automatically dispatch tasks.
                    </p>
                </div>
            </div>
    """, unsafe_allow_html=True)

    btn_col1, btn_col2 = st.columns([1.2, 2.5])
    with btn_col1:
        run_scan = st.button("⚡ Run Autonomous Agent Scan", width="stretch")
    with btn_col2:
        auto_approve = st.checkbox("Automatically approve software task dispatches", value=False,
                                   help="When unchecked, tasks are created in 'Pending' state awaiting human confirmation.")

    # Execution Progress & Output
    if run_scan:
        progress_bar = st.progress(0)
        status_text = st.empty()

        # Step 1: Observe
        status_text.markdown("📡 **Step 1/4: Observing campus waste telemetry...** Querying reports and bins.")
        progress_bar.progress(25)
        time.sleep(0.4)
        # Step 2: Analyse
        status_text.markdown("🧠 **Step 2/4: Analysing patterns...** Detecting recurring hotspots, chemical hazards, and overflows.")
        progress_bar.progress(50)
        time.sleep(0.4)

        # Step 3: Decide
        status_text.markdown("⚖️ **Step 3/4: Formulating decisions...** Calculating response teams, routes, and urgency levels.")
        progress_bar.progress(75)
        time.sleep(0.4)

        # Step 4: Act
        status_text.markdown("🚀 **Step 4/4: Executing actions...** Writing collection tasks to SQLite and updating audit log.")
        progress_bar.progress(100)
        time.sleep(0.3)
        scan_result = run_waste_langgraph_workflow(
            auto_execute_physical=auto_approve,
        )
        obs = scan_result["observations"]
        issues = scan_result["diagnosed_issues"]
        decisions = scan_result["decisions"]
        actions = scan_result["executed_actions"]

        status_text.success(f"✅ Autonomous Cycle Complete! Diagnosed {len(issues)} issues & executed {len(actions)} database actions.")

        st.session_state["last_agent_run"] = {
            "observations": obs,
            "issues": issues,
            "decisions": decisions,
            "actions": actions
        }

    st.markdown("</div>", unsafe_allow_html=True)

    # Detailed Results of Recent Cycle
    if "last_agent_run" in st.session_state:
        run = st.session_state["last_agent_run"]

        st.markdown("<h4 style='font-size:1.1rem; margin-top:1.5rem; margin-bottom:0.8rem;'>🔍 Live Cycle Telemetry & Diagnostics</h4>", unsafe_allow_html=True)
        col_diag1, col_diag2 = st.columns(2)

        with col_diag1:
            st.markdown("""
                <div class="ww-card">
                    <h5 style="margin-top:0; font-size:0.95rem; color:#166534;">📡 Observed Campus Signals</h5>
            """, unsafe_allow_html=True)
            obs = run["observations"]
            st.write(f"• **Active Reports In Scope:** {len(obs['active_reports'])}")
            st.write(f"• **Overflowing Bins Flagged:** {obs['overflowing_bins_count']}")
            st.write(f"• **Active Dispatched Tasks:** {len(obs['active_tasks'])}")
            st.write(f"• **Identified Item Streams:** {obs['category_counts']}")
            st.markdown("</div>", unsafe_allow_html=True)

        with col_diag2:
            st.markdown("""
                <div class="ww-card">
                    <h5 style="margin-top:0; font-size:0.95rem; color:#0F291E;">🚨 Diagnosed Anomalies</h5>
            """, unsafe_allow_html=True)
            issues = run["issues"]
            if issues:
                for idx, iss in enumerate(issues, 1):
                    st.markdown(f"**{idx}. [{iss.get('severity', 'Standard')}] {iss['type']}**")
                    st.caption(iss['description'])
            else:
                st.info("No active anomalies detected in current reports.")
            st.markdown("</div>", unsafe_allow_html=True)

    # The Core Hackathon Showcase: Ordinary AI vs Agentic AI
    st.markdown("""
        <div class="ww-card" style="background:#F8FAFC; border:1px solid #CBD5E1; margin-top:1.5rem;">
            <h4 style="font-size:1.1rem; color:#0F291E; margin-bottom:0.4rem;">💡 Hackathon Showcase: Ordinary AI vs. Agentic AI</h4>
            <p style="font-size:0.85rem; color:#64748B; margin-bottom:1rem;">
                Why WasteWise AI represents the future of autonomous environmental systems:
            </p>
            <div style="display:grid; grid-template-columns:1fr 1fr; gap:16px;">
                <div style="background:#FFFFFF; border:1px solid #E2E8F0; border-radius:10px; padding:14px;">
                    <div style="font-weight:700; color:#64748B; font-size:0.9rem; margin-bottom:6px;">❌ Standard / Passive AI</div>
                    <ul style="font-size:0.83rem; color:#475569; padding-left:18px; margin:0; line-height:1.5;">
                        <li>Merely labels an image: <em>"Plastic bottle, 94% confidence"</em>.</li>
                        <li>Stops immediately after generation; takes no downstream action.</li>
                        <li>Cannot correlate 5 complaints from the same cafeteria.</li>
                        <li>Requires humans to manually copy, re-type, triage, and dispatch work.</li>
                    </ul>
                </div>
                <div style="background:#FFFFFF; border:2px solid #166534; border-radius:10px; padding:14px;">
                    <div style="font-weight:800; color:#166534; font-size:0.9rem; margin-bottom:6px;">✨ WasteWise Agentic AI</div>
                    <ul style="font-size:0.83rem; color:#0F291E; padding-left:18px; margin:0; line-height:1.5;">
                        <li><strong>Observes</strong> full campus state across users, bins, and vision logs.</li>
                        <li><strong>Analyses</strong> root causes (e.g. lunch hour bin capacity deficit at Canteen).</li>
                        <li><strong>Decides</strong> priority and assigns specialized crews (e.g. PPE hazmat vs standard).</li>
                        <li><strong>Acts</strong> directly by creating verified database tasks and closing the operational loop.</li>
                    </ul>
                </div>
            </div>
        </div>
    """, unsafe_allow_html=True)

    # Agent Audit History
    st.markdown("<h4 style='font-size:1.1rem; margin-top:1.5rem; margin-bottom:0.8rem;'>📜 Autonomous Action History & Audit Log</h4>", unsafe_allow_html=True)
    actions = get_agent_actions(limit=20)

    if actions:
        for act in actions:
            with st.expander(f"⚡ [{act['created_at']}] {act['detected_problem']}", expanded=False):
                col_a, col_b = st.columns([1, 1])
                with col_a:
                    st.markdown("**Observation / Telemetry:**")
                    st.info(act["analysis"])
                    st.markdown("**Agent Decision:**")
                    st.write(act["decision"])
                with col_b:
                    st.markdown("**Action Executed in Database:**")
                    st.success(act["action_taken"])
                    st.markdown(f"**Execution Status:** {render_status_badge(act['status'])}", unsafe_allow_html=True)
    else:
        st.info("No recorded agent actions in database.")


if __name__ == "__main__":
    render_ai_agent()

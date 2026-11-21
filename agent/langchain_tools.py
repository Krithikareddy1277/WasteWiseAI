"""
LangChain tool adapters for the existing WasteWise agent components.

These tools keep the project behavior unchanged while exposing the autonomous
operations through LangChain's tool interface.
"""

from typing import Dict, List

from langchain_core.tools import tool

from agent.action_planner import evaluate_incoming_report
from agent.decision_engine import WasteIntelligenceAgent
from agent.recommendations import generate_sustainability_recommendations


@tool
def triage_waste_report(
    report_id: str,
    category: str,
    description: str,
    location: str,
    issue_type: str,
    user_priority: str,
) -> Dict:
    """Triage a submitted waste report and create a collection task."""
    return evaluate_incoming_report(
        report_id=report_id,
        category=category,
        description=description,
        location=location,
        issue_type=issue_type,
        user_priority=user_priority,
    )


@tool
def run_waste_agent_scan(auto_execute_physical: bool = False) -> Dict:
    """Run one full Observe, Analyse, Decide, and Act waste-agent cycle."""
    return WasteIntelligenceAgent().run_full_cycle(
        auto_execute_physical=auto_execute_physical
    )


@tool
def get_sustainability_recommendations() -> List[Dict]:
    """Generate sustainability recommendations from recorded waste data."""
    return generate_sustainability_recommendations()


def get_langchain_agent_tools():
    """Return the WasteWise tools for registration with a LangChain agent."""
    return [
        triage_waste_report,
        run_waste_agent_scan,
        get_sustainability_recommendations,
    ]


def create_langchain_waste_agent(api_key: str):
    """Create a Gemini-backed LangChain agent with the WasteWise tools."""
    if not api_key:
        raise ValueError("A Gemini API key is required.")

    from langchain_google_genai import ChatGoogleGenerativeAI
    from langchain.agents import create_agent

    model = ChatGoogleGenerativeAI(
        model="gemini-2.5-flash",
        api_key=api_key,
        temperature=0,
    )

    system_prompt = """
You are the WasteWise AI operations assistant.

Use the available WasteWise tools to inspect real campus data and perform
authorized waste-management actions. Be concise and explain every operational
decision. Never invent reports, locations, priorities, teams, or task IDs.

For requests that ask for:
- real-time triage of a new report: use triage_waste_report
- a complete campus scan or hotspot dispatch: use run_waste_agent_scan
- prevention or sustainability guidance: use get_sustainability_recommendations

Do not claim that a task was executed unless a tool result confirms it.
Keep hazardous-waste guidance safety-focused and recommend certified handling.
"""

    return create_agent(
        model=model,
        tools=get_langchain_agent_tools(),
        system_prompt=system_prompt,
        name="WasteWiseLangChainAgent",
    )


def run_langchain_waste_agent(api_key: str, prompt: str) -> str:
    """Run one prompt through the Gemini-backed WasteWise agent."""
    if not prompt or not prompt.strip():
        raise ValueError("A prompt is required.")

    agent = create_langchain_waste_agent(api_key)
    result = agent.invoke({
        "messages": [{"role": "user", "content": prompt.strip()}],
    })
    messages = result.get("messages", [])
    if not messages:
        return "The agent completed without a response."

    content = messages[-1].content
    if isinstance(content, str):
        return content
    return str(content)

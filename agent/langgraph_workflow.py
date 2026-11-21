"""
LangGraph workflow for the WasteWise autonomous agent.

The graph executes four explicit nodes: observe, analyse, decide, and act.
Each node retains the existing WasteIntelligenceAgent and SQLite behavior.
"""

from functools import lru_cache
from typing import Any, Dict, List, TypedDict

from langgraph.graph import END, START, StateGraph

from agent.decision_engine import WasteIntelligenceAgent


class WasteWorkflowState(TypedDict, total=False):
    auto_execute_physical: bool
    observations: Dict[str, Any]
    diagnosed_issues: List[Dict[str, Any]]
    decisions: List[Dict[str, Any]]
    executed_actions: List[Dict[str, Any]]


def observe_node(state: WasteWorkflowState) -> WasteWorkflowState:
    agent = WasteIntelligenceAgent()
    observations = agent.observe()
    return {"observations": observations}


def analyse_node(state: WasteWorkflowState) -> WasteWorkflowState:
    agent = WasteIntelligenceAgent()
    observations = state["observations"]
    diagnosed_issues = agent.analyse(observations)
    return {"diagnosed_issues": diagnosed_issues}


def decide_node(state: WasteWorkflowState) -> WasteWorkflowState:
    agent = WasteIntelligenceAgent()
    diagnosed_issues = state["diagnosed_issues"]
    decisions = agent.decide(diagnosed_issues)
    return {"decisions": decisions}


def act_node(state: WasteWorkflowState) -> WasteWorkflowState:
    agent = WasteIntelligenceAgent()
    decisions = state["decisions"]
    executed_actions = agent.act(
        decisions,
        auto_execute_physical=state.get("auto_execute_physical", False),
    )
    return {"executed_actions": executed_actions}


@lru_cache(maxsize=1)
def build_waste_workflow():
    workflow = StateGraph(WasteWorkflowState)
    workflow.add_node("observe", observe_node)
    workflow.add_node("analyse", analyse_node)
    workflow.add_node("decide", decide_node)
    workflow.add_node("act", act_node)

    workflow.add_edge(START, "observe")
    workflow.add_edge("observe", "analyse")
    workflow.add_edge("analyse", "decide")
    workflow.add_edge("decide", "act")
    workflow.add_edge("act", END)

    return workflow.compile()


def run_waste_langgraph_workflow(auto_execute_physical: bool = False) -> Dict[str, Any]:
    """Execute the complete WasteWise LangGraph workflow."""
    graph = build_waste_workflow()
    return graph.invoke({
        "auto_execute_physical": auto_execute_physical,
    })

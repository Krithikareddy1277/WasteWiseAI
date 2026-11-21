"""
tests/test_wastewise.py - Comprehensive Unit Tests for WasteWise AI
Validates database initialization, CRUD operations, Agentic AI decision engine,
action planning, and image classifier validation.
"""

import os
import pytest
import sqlite3
from PIL import Image
import io

from utils.database import (
    init_db,
    seed_demo_data,
    get_connection,
    insert_waste_record,
    get_waste_records,
    insert_waste_report,
    get_waste_reports,
    update_report_status,
    insert_collection_task,
    get_collection_tasks,
    update_collection_task_status,
    insert_agent_action,
    get_agent_actions,
    get_dashboard_summary_metrics
)
from agent.decision_engine import WasteIntelligenceAgent
from agent.action_planner import evaluate_incoming_report
from utils.image_classifier import (
    validate_image_file,
    classify_waste_image,
    _validate_and_sanitize_response
)
from agent.recommendations import generate_sustainability_recommendations
from agent.langchain_tools import get_langchain_agent_tools, create_langchain_waste_agent
from agent.langgraph_workflow import build_waste_workflow, run_waste_langgraph_workflow
from utils.rag import retrieve_waste_references, build_retrieval_prompt


def test_langchain_agent_tools_are_registered():
    """Verify the existing agents are exposed through LangChain tool adapters."""
    tools = get_langchain_agent_tools()
    tool_names = {tool.name for tool in tools}

    assert "triage_waste_report" in tool_names
    assert "run_waste_agent_scan" in tool_names
    assert "get_sustainability_recommendations" in tool_names


def test_langchain_gemini_agent_can_be_constructed():
    """Verify the Gemini-backed LangChain agent is assembled with WasteWise tools."""
    agent = create_langchain_waste_agent("test-api-key")

    assert agent is not None


def test_langgraph_workflow_runs_full_cycle():
    """Verify the LangGraph workflow runs and returns each agent stage."""
    graph = build_waste_workflow()
    assert graph is not None

    result = run_waste_langgraph_workflow(auto_execute_physical=False)

    assert "observations" in result
    assert "diagnosed_issues" in result
    assert "decisions" in result
    assert "executed_actions" in result


# Test Database Fixture
@pytest.fixture(scope="function", autouse=True)
def setup_test_db(tmp_path, monkeypatch):
    test_db = str(tmp_path / "test_waste.db")
    # Patch DB_PATH in utils.database and everywhere imported
    monkeypatch.setattr("utils.database.DB_PATH", test_db)
    init_db(test_db)
    seed_demo_data(test_db, force=True)
    yield test_db


def test_database_initialization_and_seed():
    """Verify tables exist and seed records are populated."""
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = [r["name"] for r in cursor.fetchall()]

        assert "waste_records" in tables
        assert "waste_reports" in tables
        assert "collection_tasks" in tables
        assert "agent_actions" in tables

        # Verify seeded data count
        cursor.execute("SELECT COUNT(*) as cnt FROM waste_reports")
        assert cursor.fetchone()["cnt"] > 0


def test_waste_record_insertion():
    """Verify that identified waste items can be logged and queried."""
    row_id = insert_waste_record(
        object_name="Test PET Bottle",
        waste_category="Dry Waste",
        description="Clear plastic beverage bottle",
        confidence=0.98,
        disposal_guidance="Place in Blue bin",
        recycling_possibility="High",
        environmental_recommendation="Use metal flask",
        location="Hostel 1",
        quantity="1 bottle"
    )
    assert row_id is not None
    records = get_waste_records(category="Dry Waste")
    assert any(r["object_name"] == "Test PET Bottle" for r in records)


def test_waste_report_triage_and_escalation():
    """Verify that reporting a hazardous special-care item automatically escalates priority."""
    report_id = "RPT-TEST-001"
    insert_waste_report(
        report_id=report_id,
        category="Special Care Waste",
        description="Broken mercury thermometer on lab floor",
        location="Chemistry Lab 2",
        issue_type="Other",
        priority="Low",
        status="Submitted"
    )

    # Evaluate incoming report
    outcome = evaluate_incoming_report(
        report_id=report_id,
        category="Special Care Waste",
        description="Broken mercury thermometer on lab floor",
        location="Chemistry Lab 2",
        issue_type="Other",
        user_priority="Low"
    )

    # Assert priority was escalated to Urgent for Special Care
    assert outcome["computed_priority"] == "Urgent"
    assert outcome["was_escalated"] is True
    assert "Hazardous Materials Unit" in outcome["assigned_team"]


def test_collection_task_lifecycle():
    """Verify collection task status transitions from Pending to Completed."""
    task_id = "TASK-TEST-01"
    insert_collection_task(
        task_id=task_id,
        report_id="RPT-1001",
        waste_category="Dry Waste",
        location="Library Lawn",
        priority="Medium",
        status="Pending"
    )

    # Transition to Approved
    assert update_collection_task_status(task_id, "Approved") is True
    tasks = get_collection_tasks(status="Approved")
    assert any(t["id"] == task_id for t in tasks)

    # Transition to Completed
    assert update_collection_task_status(task_id, "Completed") is True
    tasks_done = get_collection_tasks(status="Completed")
    assert any(t["id"] == task_id for t in tasks_done)


def test_agent_full_autonomous_cycle():
    """Verify that the WasteIntelligenceAgent completes Observe -> Analyse -> Decide -> Act."""
    agent = WasteIntelligenceAgent()
    cycle_result = agent.run_full_cycle(auto_execute_physical=False)

    assert "observations" in cycle_result
    assert "diagnosed_issues" in cycle_result
    assert "decisions" in cycle_result
    assert "executed_actions" in cycle_result
    assert cycle_result["cycle_summary"]["active_reports_analyzed"] >= 0

    # Ensure actions are persisted into agent_actions table
    logged_actions = get_agent_actions(limit=10)
    assert len(logged_actions) > 0


def test_image_classifier_sanitization_and_safety_rules():
    """Verify safety rules: sanitary waste is NEVER marked recyclable, special care gets authorized handling."""
    raw_sanitary_response = {
        "identified_object": "Hygiene product",
        "waste_category": "Sanitary Waste",
        "confidence": 0.92,
        "explanation": "Personal hygiene napkin",
        "disposal_instructions": "Put in bin",
        "recycling_possibility": "Recyclable",  # Dangerous mistake to be caught
        "environmental_recommendation": "Use organic products"
    }

    sanitized = _validate_and_sanitize_response(raw_sanitary_response)
    assert "Non-Recyclable" in sanitized["recycling_possibility"]

    raw_special_response = {
        "identified_object": "Car battery",
        "waste_category": "Special Care Waste",
        "confidence": 0.99,
        "explanation": "Acid battery",
        "disposal_instructions": "Throw in general bin",  # Dangerous mistake
        "recycling_possibility": "Industrial",
        "environmental_recommendation": "Recycle"
    }
    sanitized_special = _validate_and_sanitize_response(raw_special_response)
    assert "SPECIAL HANDLING" in sanitized_special["disposal_instructions"] or "authorized" in sanitized_special["disposal_instructions"].lower()


def test_rag_retrieves_matching_waste_reference():
    references = retrieve_waste_references(
        "Lithium-ion battery special hazardous waste",
        top_k=3,
    )
    assert references
    assert any(
        "battery" in str(reference["item_or_issue"]).lower()
        or "battery" in str(reference["description"]).lower()
        for reference in references
    )
    assert all(reference["retrieval_score"] > 0 for reference in references)
    prompt = build_retrieval_prompt("Lithium-ion battery disposal", top_k=2)
    assert "Retrieved reference records:" in prompt
    assert "Lithium-ion battery disposal" in prompt


def test_demo_image_classification():
    """Verify fallback demo classification returns structured dictionary."""
    dummy_img = Image.new("RGB", (100, 100), color=(255, 255, 255))
    result = classify_waste_image(dummy_img, force_demo=True, demo_key="battery")

    assert result["is_demo"] is True
    assert result["waste_category"] == "Special Care Waste"
    assert "Battery" in result["identified_object"]
    assert result["confidence"] > 0.90
    assert result["rag_used"] is True
    assert result["rag_references"]


def test_critical_priority_normalizes_to_urgent():
    """Critical user severity should map to a canonical Urgent task priority."""
    outcome = evaluate_incoming_report(
        report_id="RPT-CRITICAL-001",
        category="Dry Waste",
        description="Overflowing bin at canteen entrance with severe contamination risk",
        location="College Canteen",
        issue_type="Overflowing dustbin",
        user_priority="Critical"
    )

    assert outcome["computed_priority"] == "Urgent"
    assert outcome["was_escalated"] is True
    assert "Zone 1 Rapid Response Crew" in outcome["assigned_team"]


def test_sustainability_recommendations():
    """Verify recommendation generation engine synthesizes recommendations from DB data."""
    recs = generate_sustainability_recommendations()
    assert isinstance(recs, list)
    assert len(recs) > 0
    assert "title" in recs[0]
    assert "proposed_intervention" in recs[0]

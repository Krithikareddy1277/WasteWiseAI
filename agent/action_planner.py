"""
agent/action_planner.py - Action Planning and Immediate Triage Engine
Evaluates single reports in real time as they are submitted, calculates priority,
and determines whether autonomous dispatch is warranted.
"""

import uuid
from typing import Dict, Any, Tuple
from utils.database import (
    insert_collection_task,
    insert_agent_action,
    update_report_status,
    get_connection,
    normalize_priority,
    insert_waste_report,
)


def evaluate_incoming_report(report_id: str, category: str, description: str,
                             location: str, issue_type: str, user_priority: str) -> Dict[str, Any]:
    """
    Evaluates a freshly submitted report, calculates intelligent agentic priority,
    formulates an immediate action plan, and registers a collection task if warranted.
    """
    # 1. Check for location frequency (how many existing reports at this location)
    location_history_count = 0
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) as cnt FROM waste_reports WHERE location = ? AND status != 'Resolved'", (location,))
        row = cursor.fetchone()
        if row:
            location_history_count = row["cnt"]

    # 2. Compute Agentic Priority & Reason
    normalized_user_priority = normalize_priority(user_priority)
    computed_priority = normalized_user_priority or "Medium"
    escalation_reason = []

    # Rule A: Special Care Waste is ALWAYS Critical/Urgent
    if category == "Special Care Waste":
        computed_priority = "Urgent"
        escalation_reason.append("Flagged as Special Care / Hazardous Material requiring PPE containment")

    # Rule B: Overflowing Dustbin is at least High
    elif issue_type == "Overflowing dustbin" and normalized_user_priority in ["Low", "Medium"]:
        computed_priority = "High"
        escalation_reason.append("Overflowing dustbin escalated to High to mitigate vector breeding and spillover")

    # Rule C: Recurring hotspot escalation
    if location_history_count >= 2 and computed_priority != "Urgent":
        computed_priority = "High"
        escalation_reason.append(f"Recurring hotspot detected: {location_history_count} existing reports at '{location}'")

    # 3. Determine Assigned Team
    assigned_team = "Campus Sanitation Crew A"
    if category == "Special Care Waste":
        assigned_team = "Hazardous Materials Unit (PPE-certified)"
    elif computed_priority in ["Urgent", "High"]:
        assigned_team = "Zone 1 Rapid Response Crew"
    elif category == "Wet Waste" and "food" in description.lower():
        assigned_team = "Campus Biogas & Composting Unit"

    # 4. Ensure the incoming report exists before creating a tied collection task.
    if report_id:
        with get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT 1 FROM waste_reports WHERE id = ?", (report_id,))
            if cursor.fetchone() is None:
                insert_waste_report(
                    report_id=report_id,
                    category=category,
                    description=description,
                    location=location,
                    issue_type=issue_type,
                    priority=normalize_priority(user_priority) or "Medium",
                    status="Submitted",
                    image_path=None,
                    is_demo=0
                )

    # 5. Generate Task & Agent Action
    task_id = f"TASK-{uuid.uuid4().hex[:6].upper()}"
    reason_str = " | ".join(escalation_reason) if escalation_reason else f"Standard triage for {issue_type}."

    # Create task in database
    insert_collection_task(
        task_id=task_id,
        report_id=report_id,
        waste_category=category,
        location=location,
        priority=computed_priority,
        notes=f"Agent Real-time Triage: {reason_str}",
        status="Pending",
        assigned_team=assigned_team
    )

    # Update report status to 'Action Planned'
    update_report_status(report_id, "Action Planned")

    # Log agent decision
    insert_agent_action(
        detected_problem=f"New report {report_id} at {location} ({issue_type})",
        analysis=f"Evaluated category '{category}', user priority '{user_priority}'. Evaluated local complaint history: {location_history_count} reports.",
        decision=f"Determined operational priority as '{computed_priority}'. Assigned to {assigned_team}.",
        action_taken=f"Created task {task_id}. Reason: {reason_str}",
        status="Executed"
    )

    return {
        "report_id": report_id,
        "task_id": task_id,
        "computed_priority": computed_priority,
        "was_escalated": computed_priority != user_priority,
        "escalation_reasons": escalation_reason,
        "assigned_team": assigned_team,
        "action_summary": f"Autonomous Agent assigned task {task_id} to {assigned_team} with '{computed_priority}' priority."
    }

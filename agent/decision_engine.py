"""
agent/decision_engine.py - Autonomous Decision Engine for WasteWise AI
Implements the 4-Stage Agentic AI Cycle:
OBSERVE -> ANALYSE -> DECIDE -> ACT
Detects recurring waste complaints, overflowing bins, hazardous items, and food wastage patterns,
then safely executes database actions and maintains a complete audit trail.
"""

from typing import Dict, List, Any, Optional
from datetime import datetime
import uuid
from utils.database import (
    get_connection,
    insert_collection_task,
    insert_agent_action,
    update_collection_task_status,
    update_report_status
)


class WasteIntelligenceAgent:
    """
    Autonomous Waste Management Agent.
    Continuously monitors campus waste telemetry and executes coordinated operational actions.
    """

    def __init__(self):
        self.agent_name = "WasteWise Intelligence Agent v2.4"

    # =========================================================================
    # STEP 1: OBSERVE
    # =========================================================================
    def observe(self) -> Dict[str, Any]:
        """
        Collects comprehensive telemetry from database:
        - Recent reports, category distribution, recurring locations, task states.
        """
        with get_connection() as conn:
            cursor = conn.cursor()

            # 1. Unresolved reports
            cursor.execute("SELECT * FROM waste_reports WHERE status != 'Resolved' ORDER BY created_at DESC")
            active_reports = [dict(r) for r in cursor.fetchall()]

            # 2. Location frequency counts among active reports
            cursor.execute("""
                SELECT location, COUNT(*) as report_count, 
                       GROUP_CONCAT(DISTINCT issue_type) as issue_types,
                       GROUP_CONCAT(DISTINCT category) as categories
                FROM waste_reports
                WHERE status != 'Resolved'
                GROUP BY location
                ORDER BY report_count DESC
            """)
            location_stats = [dict(r) for r in cursor.fetchall()]

            # 3. Existing collection tasks
            cursor.execute("SELECT * FROM collection_tasks WHERE status IN ('Pending', 'Approved', 'In Progress')")
            active_tasks = [dict(r) for r in cursor.fetchall()]

            # 4. Identified waste items
            cursor.execute("SELECT waste_category, COUNT(*) as count FROM waste_records GROUP BY waste_category")
            category_counts = {r["waste_category"]: r["count"] for r in cursor.fetchall()}

            # 5. Overflowing dustbins count
            cursor.execute("SELECT COUNT(*) as count FROM waste_reports WHERE issue_type = 'Overflowing dustbin' AND status != 'Resolved'")
            overflowing_bins_count = cursor.fetchone()["count"]

            return {
                "active_reports": active_reports,
                "location_stats": location_stats,
                "active_tasks": active_tasks,
                "category_counts": category_counts,
                "overflowing_bins_count": overflowing_bins_count,
                "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            }

    # =========================================================================
    # STEP 2: ANALYSE
    # =========================================================================
    def analyse(self, observations: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Correlates observations into diagnosed problems & patterns.
        """
        diagnosed_issues = []
        active_reports = observations["active_reports"]
        location_stats = observations["location_stats"]
        active_tasks = observations["active_tasks"]

        # Set of locations that already have active collection tasks
        task_locations = {t["location"].strip().lower() for t in active_tasks}

        # Pattern 1: Recurring Hotspots (locations with >= 2 unresolved complaints)
        for loc in location_stats:
            loc_name = loc["location"]
            count = loc["report_count"]
            if count >= 2:
                has_task = loc_name.strip().lower() in task_locations
                diagnosed_issues.append({
                    "type": "RECURRING_HOTSPOT",
                    "severity": "High" if count >= 3 else "Medium",
                    "location": loc_name,
                    "count": count,
                    "issue_types": loc["issue_types"],
                    "categories": loc["categories"],
                    "has_active_task": has_task,
                    "description": f"Location '{loc_name}' has {count} unresolved complaints ({loc['issue_types']})."
                })

        # Pattern 2: Special Care & Hazardous Waste Items
        for rep in active_reports:
            if rep["category"] == "Special Care Waste" and rep["status"] != "Action Planned":
                diagnosed_issues.append({
                    "type": "HAZARDOUS_SPECIAL_CARE",
                    "severity": "Critical",
                    "report_id": rep["id"],
                    "location": rep["location"],
                    "item_description": rep["description"],
                    "description": f"Special Care Waste detected at {rep['location']}: '{rep['description']}'. Requires certified PPE & containment."
                })

        # Pattern 3: Immediate Overflowing Dustbins
        for rep in active_reports:
            if rep["issue_type"] == "Overflowing dustbin" and rep["status"] == "Submitted":
                diagnosed_issues.append({
                    "type": "OVERFLOWING_DUSTBIN",
                    "severity": "High",
                    "report_id": rep["id"],
                    "location": rep["location"],
                    "category": rep["category"],
                    "description": f"Overflowing bin at {rep['location']}. Aesthetic and hygiene risk requiring immediate clearance."
                })

        # Pattern 4: Severe Food Wastage
        food_waste_reports = [r for r in active_reports if r["issue_type"] == "Food wastage" and r["status"] != "Action Planned"]
        if food_waste_reports:
            for rep in food_waste_reports:
                diagnosed_issues.append({
                    "type": "FOOD_WASTAGE_ALERT",
                    "severity": "Medium",
                    "report_id": rep["id"],
                    "location": rep["location"],
                    "description": f"Food wastage surge reported at {rep['location']} ('{rep['description']}'). Organic diversion needed."
                })

        return diagnosed_issues

    # =========================================================================
    # STEP 3: DECIDE
    # =========================================================================
    def decide(self, diagnosed_issues: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Formulates concrete action decisions for each diagnosed issue.
        """
        decisions = []

        for issue in diagnosed_issues:
            issue_type = issue["type"]

            if issue_type == "HAZARDOUS_SPECIAL_CARE":
                decisions.append({
                    "issue": issue,
                    "action_code": "CREATE_HAZARDOUS_TASK",
                    "priority": "Urgent",
                    "target_location": issue["location"],
                    "target_category": "Special Care Waste",
                    "assigned_team": "Hazardous Materials Unit (PPE-certified)",
                    "report_id": issue["report_id"],
                    "rationale": "Special Care Waste presents chemical/toxic contamination risks. Normal custodial staff must not handle without PPE.",
                    "planned_action": f"Dispatch Hazardous Materials Unit to {issue['location']} with specialized containment."
                })

            elif issue_type == "OVERFLOWING_DUSTBIN":
                decisions.append({
                    "issue": issue,
                    "action_code": "CREATE_RAPID_COLLECTION_TASK",
                    "priority": "High",
                    "target_location": issue["location"],
                    "target_category": issue["category"],
                    "assigned_team": "Zone 1 Rapid Response",
                    "report_id": issue["report_id"],
                    "rationale": "Overflowing bins lead to litter scatter, pest breeding, and community complaints. Requires expedited clearance.",
                    "planned_action": f"Generate High-Priority collection task for {issue['location']} and deploy replacement bin liners."
                })

            elif issue_type == "RECURRING_HOTSPOT":
                if not issue["has_active_task"]:
                    decisions.append({
                        "issue": issue,
                        "action_code": "CREATE_HOTSPOT_COLLECTION_TASK",
                        "priority": "High" if issue["count"] >= 3 else "Medium",
                        "target_location": issue["location"],
                        "target_category": "Dry Waste" if "Dry" in issue["categories"] else "Wet Waste",
                        "assigned_team": "Campus Sanitation Crew A",
                        "report_id": None,
                        "rationale": f"Persistent accumulation at {issue['location']} indicates bin capacity deficit during peak hours.",
                        "planned_action": f"Schedule comprehensive cleanup and recommend installing 2 additional segregation stations at {issue['location']}."
                    })

            elif issue_type == "FOOD_WASTAGE_ALERT":
                decisions.append({
                    "issue": issue,
                    "action_code": "DIVERT_FOOD_WASTE",
                    "priority": "Medium",
                    "target_location": issue["location"],
                    "target_category": "Wet Waste",
                    "assigned_team": "Campus Biogas & Composting Unit",
                    "report_id": issue["report_id"],
                    "rationale": "Organic food waste decomposes quickly producing methane; diversion to biogas digestor saves emissions.",
                    "planned_action": f"Notify mess manager at {issue['location']} and coordinate organic transport to the campus biogas plant."
                })

        return decisions

    # =========================================================================
    # STEP 4: ACT
    # =========================================================================
    def act(self, decisions: List[Dict[str, Any]], auto_execute_physical: bool = False) -> List[Dict[str, Any]]:
        """
        Executes software decisions directly into SQLite:
        - Creates collection tasks.
        - Updates report statuses.
        - Records transparent reasoning in agent_actions audit log.
        """
        results = []

        for dec in decisions:
            action_code = dec["action_code"]
            loc = dec["target_location"]
            cat = dec["target_category"]
            priority = dec["priority"]
            team = dec["assigned_team"]
            rationale = dec["rationale"]
            report_id = dec.get("report_id")

            # Generate unique Task ID
            task_uid = f"TASK-{uuid.uuid4().hex[:6].upper()}"

            # 1. Execute Collection Task creation
            insert_collection_task(
                task_id=task_uid,
                report_id=report_id,
                waste_category=cat,
                location=loc,
                priority=priority,
                notes=f"Autonomous Agent Dispatch: {rationale}",
                status="Pending" if not auto_execute_physical else "Approved",
                assigned_team=team
            )

            # 2. Update report status if tied to a specific report
            if report_id:
                update_report_status(report_id, "Action Planned")

            # 3. Log transparent action into agent_actions table
            action_id = insert_agent_action(
                detected_problem=dec["issue"]["description"],
                analysis=f"Evaluated telemetry. Identified {dec['issue']['type']} with {dec['issue'].get('severity', 'Standard')} severity at {loc}.",
                decision=f"Assign task to {team} with priority '{priority}'. Reason: {rationale}",
                action_taken=f"Generated database task {task_uid} assigned to {team}. Updated report status to 'Action Planned'.",
                status="Executed"
            )

            results.append({
                "action_id": action_id,
                "task_id": task_uid,
                "location": loc,
                "category": cat,
                "priority": priority,
                "assigned_team": team,
                "decision": dec["decision_text"] if "decision_text" in dec else dec["planned_action"],
                "status": "Executed"
            })

        return results

    # =========================================================================
    # COMPLETE AGENT SCAN CYCLE
    # =========================================================================
    def run_full_cycle(self, auto_execute_physical: bool = False) -> Dict[str, Any]:
        """
        Executes one full autonomous cycle (Observe -> Analyse -> Decide -> Act).
        Returns the end-to-end trace for display on the UI.
        """
        observations = self.observe()
        diagnosed_issues = self.analyse(observations)
        decisions = self.decide(diagnosed_issues)
        executed_actions = self.act(decisions, auto_execute_physical=auto_execute_physical)

        return {
            "agent_name": self.agent_name,
            "observations": observations,
            "diagnosed_issues": diagnosed_issues,
            "decisions": decisions,
            "executed_actions": executed_actions,
            "cycle_summary": {
                "active_reports_analyzed": len(observations["active_reports"]),
                "issues_detected": len(diagnosed_issues),
                "decisions_formulated": len(decisions),
                "actions_executed": len(executed_actions)
            }
        }

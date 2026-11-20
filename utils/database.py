"""
utils/database.py - Database Layer for WasteWise AI
Manages SQLite connection, schema definition, and thread-safe data operations.
Includes automated seed data for hackathon demonstrations.
"""

import sqlite3
import os
from datetime import datetime, timedelta
import random

# Default database path
DB_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "database")
DB_PATH = os.path.join(DB_DIR, "waste_data.db")


def normalize_priority(priority: str = None) -> str | None:
    """Normalizes display-level priorities so the app uses a single canonical set."""
    if priority is None:
        return None
    normalized = str(priority).strip()
    if not normalized:
        return None
    if normalized.lower() == "critical":
        return "Urgent"
    return normalized


def get_connection(db_path: str = None) -> sqlite3.Connection:
    """Creates a connection to SQLite with row-factory and WAL mode enabled."""
    if db_path is None:
        db_path = DB_PATH
    os.makedirs(os.path.dirname(db_path), exist_ok=True)
    conn = sqlite3.connect(db_path, timeout=10.0, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL;")
    conn.execute("PRAGMA foreign_keys=ON;")
    return conn


def init_db(db_path: str = None) -> None:
    """Initializes all database tables required by WasteWise AI."""
    if db_path is None:
        db_path = DB_PATH
    with get_connection(db_path) as conn:
        cursor = conn.cursor()

        # Table 1: Identified Waste Records
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS waste_records (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                object_name TEXT NOT NULL,
                waste_category TEXT NOT NULL,
                description TEXT,
                confidence REAL DEFAULT 0.0,
                disposal_guidance TEXT,
                recycling_possibility TEXT,
                environmental_recommendation TEXT,
                location TEXT DEFAULT 'Campus Main Area',
                quantity TEXT DEFAULT '1 item',
                is_demo INTEGER DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
        """)

        # Table 2: User Reported Issues
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS waste_reports (
                id TEXT PRIMARY KEY,
                category TEXT NOT NULL,
                description TEXT NOT NULL,
                location TEXT NOT NULL,
                issue_type TEXT NOT NULL,
                priority TEXT NOT NULL,
                status TEXT DEFAULT 'Submitted',
                image_path TEXT,
                is_demo INTEGER DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
        """)

        # Table 3: Autonomous & Dispatched Collection Tasks
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS collection_tasks (
                id TEXT PRIMARY KEY,
                report_id TEXT,
                waste_category TEXT NOT NULL,
                location TEXT NOT NULL,
                priority TEXT NOT NULL,
                status TEXT DEFAULT 'Pending',
                notes TEXT,
                assigned_team TEXT DEFAULT 'Campus Sanitation Crew A',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (report_id) REFERENCES waste_reports(id) ON DELETE SET NULL
            );
        """)

        # Table 4: Agentic AI Action Log
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS agent_actions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                detected_problem TEXT NOT NULL,
                analysis TEXT NOT NULL,
                decision TEXT NOT NULL,
                action_taken TEXT NOT NULL,
                status TEXT DEFAULT 'Executed',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
        """)

        conn.commit()


def seed_demo_data(db_path: str = None, force: bool = False) -> None:
    """
    Seeds realistic demonstration records for the hackathon presentation.
    All sample records are clearly flagged with is_demo = 1.
    """
    if db_path is None:
        db_path = DB_PATH
    init_db(db_path)
    with get_connection(db_path) as conn:
        cursor = conn.cursor()

        # Check if already seeded
        cursor.execute("SELECT COUNT(*) as count FROM waste_reports")
        row = cursor.fetchone()
        if row and row["count"] > 0 and not force:
            return  # Already populated

        # Clear existing data if force reset
        if force:
            cursor.execute("DELETE FROM agent_actions")
            cursor.execute("DELETE FROM collection_tasks")
            cursor.execute("DELETE FROM waste_reports")
            cursor.execute("DELETE FROM waste_records")

        now = datetime.now()

        # 1. Seed Identified Waste Records
        sample_records = [
            ("PET Water Bottle", "Dry Waste", "Transparent plastic beverage bottle with screw cap", 0.96,
             "Empty liquid, crush bottle, place in blue Dry Waste bin.", "Recyclable (PET 1)",
             "Adopt reusable stainless steel flask to prevent single-use plastic waste.", "College Canteen", "2 items", (now - timedelta(hours=4)).strftime("%Y-%m-%d %H:%M:%S")),
            ("Vegetable & Fruit Peels", "Wet Waste", "Discarded banana peels and salad scraps", 0.94,
             "Place directly in the green Organic/Compost bin.", "Compostable (Organic)",
             "Send to campus vermicomposting pit to generate organic fertilizer.", "Hostel 2 Mess", "1.5 kg", (now - timedelta(hours=8)).strftime("%Y-%m-%d %H:%M:%S")),
            ("Lithium-Ion Laptop Battery", "Special Care Waste", "Swollen internal rechargeable battery pack", 0.98,
             "CAUTION: Do not dispose in general trash. Hand over to authorized E-waste collection kiosk.", "Hazardous E-Waste",
             "Campus E-Waste Drive scheduled bi-weekly. Store in fire-safe box.", "Computer Science Lab", "1 unit", (now - timedelta(days=1, hours=2)).strftime("%Y-%m-%d %H:%M:%S")),
            ("Corrugated Shipping Carton", "Dry Waste", "Flattened cardboard parcel box", 0.92,
             "Remove plastic adhesive tape, flatten, place in cardboard salvage bin.", "High Recycling Value",
             "Cardboard fibers can be re-pulped up to 5 times.", "Admin Department Store", "4 boxes", (now - timedelta(days=1, hours=6)).strftime("%Y-%m-%d %H:%M:%S")),
            ("Sanitary Napkin Discards", "Sanitary Waste", "Sealed hygienic personal waste bundle", 0.95,
             "Wrap tightly in newspaper or disposal bag. Place strictly in red sanitary bin for incineration.", "Non-Recyclable",
             "Prevents microbial contamination and safeguards custodial workers.", "Girls Hostel 1", "1 bag", (now - timedelta(days=2)).strftime("%Y-%m-%d %H:%M:%S")),
            ("Leftover Rice & Curry", "Wet Waste", "Plate leftovers from lunch service", 0.91,
             "Scrape into the wet waste drum for biogas digestor.", "Compostable / Biogas",
             "Implement portion-awareness posters to curb food wastage.", "College Canteen", "3.0 kg", (now - timedelta(days=2, hours=3)).strftime("%Y-%m-%d %H:%M:%S")),
            ("Fluorescent Tube Light", "Special Care Waste", "Spent 36W mercury-vapor fluorescent lamp", 0.97,
             "Wrap in protective paper to prevent glass breakage and mercury vapor release. Store in hazardous waste locker.", "Hazardous Heavy Metal",
             "Replace with energy-efficient LED tubes.", "Physics Lab 3", "2 units", (now - timedelta(days=3)).strftime("%Y-%m-%d %H:%M:%S")),
            ("Aluminum Soft Drink Cans", "Dry Waste", "Crushed beverage cans", 0.95,
             "Rinse quickly and toss into metal recycling bin.", "Infinitely Recyclable (Metal)",
             "Recycling aluminum saves 95% of the energy needed for new metal production.", "Sports Complex", "6 cans", (now - timedelta(days=3, hours=5)).strftime("%Y-%m-%d %H:%M:%S"))
        ]

        for r in sample_records:
            cursor.execute("""
                INSERT INTO waste_records 
                (object_name, waste_category, description, confidence, disposal_guidance, recycling_possibility, environmental_recommendation, location, quantity, is_demo, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 1, ?)
            """, r)

        # 2. Seed Waste Reports
        sample_reports = [
            ("RPT-1001", "Dry Waste", "Overflowing plastic bottle accumulation around outdoor bin", "College Canteen", "Overflowing dustbin", "High", "Action Planned", (now - timedelta(hours=3)).strftime("%Y-%m-%d %H:%M:%S")),
            ("RPT-1002", "Wet Waste", "Food waste bin left uncovered, attracting fruit flies", "College Canteen", "Food wastage", "Medium", "Action Planned", (now - timedelta(hours=5)).strftime("%Y-%m-%d %H:%M:%S")),
            ("RPT-1003", "Special Care Waste", "Discarded chemical reagent glass bottles in corridor", "Chemistry Block Ground Floor", "Other", "Critical", "Under Agent Review", (now - timedelta(hours=7)).strftime("%Y-%m-%d %H:%M:%S")),
            ("RPT-1004", "Dry Waste", "Plastic wrappers and soft drink cups scattered across grass", "Library Lawn", "Littering", "Medium", "Resolved", (now - timedelta(days=1)).strftime("%Y-%m-%d %H:%M:%S")),
            ("RPT-1005", "Dry Waste", "Cardboard packaging boxes piled up outside delivery gate", "Admin Block Gate 2", "Plastic waste accumulation", "Low", "Resolved", (now - timedelta(days=2)).strftime("%Y-%m-%d %H:%M:%S")),
            ("RPT-1006", "Wet Waste", "Significant untouched bread and rice batches thrown away", "Hostel 3 Mess", "Food wastage", "High", "Action Planned", (now - timedelta(days=2, hours=4)).strftime("%Y-%m-%d %H:%M:%S")),
            ("RPT-1007", "Dry Waste", "Blue dry waste bin completely full after annual sports event", "Sports Complex", "Overflowing dustbin", "High", "Resolved", (now - timedelta(days=3)).strftime("%Y-%m-%d %H:%M:%S")),
            ("RPT-1008", "Dry Waste", "Repeated disposal of food wrappers into paper-only bin", "Engineering Block B", "Improper waste segregation", "Medium", "Under Agent Review", (now - timedelta(days=4)).strftime("%Y-%m-%d %H:%M:%S"))
        ]

        for rep in sample_reports:
            cursor.execute("""
                INSERT INTO waste_reports 
                (id, category, description, location, issue_type, priority, status, is_demo, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, 1, ?)
            """, rep)

        # 3. Seed Collection Tasks
        sample_tasks = [
            ("TASK-5001", "RPT-1001", "Dry Waste", "College Canteen", "High", "In Progress", "Urgent clearance requested by Autonomous Agent due to overflowing bin", "Zone 1 Rapid Response", (now - timedelta(hours=2)).strftime("%Y-%m-%d %H:%M:%S")),
            ("TASK-5002", "RPT-1003", "Special Care Waste", "Chemistry Block Ground Floor", "Urgent", "Approved", "Authorized hazardous waste clearance dispatched with PPE gear", "Hazardous Materials Unit", (now - timedelta(hours=6)).strftime("%Y-%m-%d %H:%M:%S")),
            ("TASK-5003", "RPT-1002", "Wet Waste", "College Canteen", "Medium", "Pending", "Kitchen organic waste transfer to campus biogas digester", "Campus Sanitation Crew A", (now - timedelta(hours=4)).strftime("%Y-%m-%d %H:%M:%S")),
            ("TASK-5004", "RPT-1004", "Dry Waste", "Library Lawn", "Medium", "Completed", "Ground cleared and recyclable plastics segregated into bailer", "Lawn Maintenance Team", (now - timedelta(days=1)).strftime("%Y-%m-%d %H:%M:%S")),
            ("TASK-5005", "RPT-1005", "Dry Waste", "Admin Block Gate 2", "Low", "Completed", "Cardboard boxes collected and delivered to paper recycling contractor", "Campus Sanitation Crew B", (now - timedelta(days=2)).strftime("%Y-%m-%d %H:%M:%S")),
            ("TASK-5006", "RPT-1007", "Dry Waste", "Sports Complex", "High", "Completed", "Emptied 4 large event bins and replaced biodegradable liners", "Zone 1 Rapid Response", (now - timedelta(days=3)).strftime("%Y-%m-%d %H:%M:%S"))
        ]

        for t in sample_tasks:
            cursor.execute("""
                INSERT INTO collection_tasks 
                (id, report_id, waste_category, location, priority, status, notes, assigned_team, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (t[0], t[1], t[2], t[3], t[4], t[5], t[6], t[7], t[8], t[8]))

        # 4. Seed Agent Actions
        sample_actions = [
            ("Overflowing bin recurrence at Canteen",
             "Agent correlated 3 separate reports within 12 hours pointing to bin capacity breach at College Canteen during lunch peak.",
             "Escalate priority to High and dispatch an autonomous collection task.",
             "Generated collection task TASK-5001 with High priority and notified Zone 1 Rapid Response crew.",
             "Executed", (now - timedelta(hours=2)).strftime("%Y-%m-%d %H:%M:%S")),
            ("Hazardous chemical glass discard in public corridor",
             "Detected 'Special Care Waste' report at Chemistry Block with potential breakage risk.",
             "Invoke strict Hazardous Material Protocol. Do not assign general cleaners; route to certified PPE team.",
             "Created Urgent task TASK-5002, flagged safety warning on dashboard, and notified lab supervisor.",
             "Executed", (now - timedelta(hours=6)).strftime("%Y-%m-%d %H:%M:%S")),
            ("Repeated segregation contamination in Engineering Block",
             "Analysed recurring issue of wet food containers dropped into blue Dry Waste paper bins.",
             "Recommend dual-bin signage upgrade and send maintenance reminder.",
             "Logged automated recommendation REC-2026-08 for campus facilities coordinator.",
             "Executed", (now - timedelta(days=4)).strftime("%Y-%m-%d %H:%M:%S"))
        ]

        for a in sample_actions:
            cursor.execute("""
                INSERT INTO agent_actions 
                (detected_problem, analysis, decision, action_taken, status, created_at)
                VALUES (?, ?, ?, ?, ?, ?)
            """, a)

        conn.commit()


# --- CRUD Functions for Waste Records ---

def insert_waste_record(object_name: str, waste_category: str, description: str,
                        confidence: float, disposal_guidance: str, recycling_possibility: str,
                        environmental_recommendation: str, location: str = "Campus Main Area",
                        quantity: str = "1 item", is_demo: int = 0) -> int:
    """Inserts an AI-classified waste record into SQLite."""
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO waste_records 
            (object_name, waste_category, description, confidence, disposal_guidance, 
             recycling_possibility, environmental_recommendation, location, quantity, is_demo, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (object_name, waste_category, description, confidence, disposal_guidance,
              recycling_possibility, environmental_recommendation, location, quantity, is_demo,
              datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
        conn.commit()
        return cursor.lastrowid


def get_waste_records(category: str = None, limit: int = 100):
    """Retrieves waste identification records with optional category filter."""
    with get_connection() as conn:
        cursor = conn.cursor()
        if category and category != "All":
            cursor.execute("SELECT * FROM waste_records WHERE waste_category = ? ORDER BY created_at DESC LIMIT ?", (category, limit))
        else:
            cursor.execute("SELECT * FROM waste_records ORDER BY created_at DESC LIMIT ?", (limit,))
        return [dict(row) for row in cursor.fetchall()]


# --- CRUD Functions for Waste Reports ---

def insert_waste_report(report_id: str, category: str, description: str,
                        location: str, issue_type: str, priority: str,
                        status: str = "Submitted", image_path: str = None, is_demo: int = 0) -> str:
    """Inserts a user-submitted waste issue report."""
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO waste_reports 
            (id, category, description, location, issue_type, priority, status, image_path, is_demo, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (report_id, category, description, location, issue_type, priority, status, image_path, is_demo,
              datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
        conn.commit()
        return report_id


def get_waste_reports(category: str = None, location: str = None, status: str = None, limit: int = 100):
    """Retrieves waste reports with flexible filtering."""
    with get_connection() as conn:
        cursor = conn.cursor()
        query = "SELECT * FROM waste_reports WHERE 1=1"
        params = []
        if category and category != "All":
            query += " AND category = ?"
            params.append(category)
        if location and location != "All":
            query += " AND location = ?"
            params.append(location)
        if status and status != "All":
            query += " AND status = ?"
            params.append(status)
        query += " ORDER BY created_at DESC LIMIT ?"
        params.append(limit)
        cursor.execute(query, params)
        return [dict(row) for row in cursor.fetchall()]


def update_report_status(report_id: str, new_status: str) -> bool:
    """Updates the status of a waste report."""
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("UPDATE waste_reports SET status = ? WHERE id = ?", (new_status, report_id))
        conn.commit()
        return cursor.rowcount > 0


# --- CRUD Functions for Collection Tasks ---

def insert_collection_task(task_id: str, report_id: str, waste_category: str,
                           location: str, priority: str, notes: str = "",
                           status: str = "Pending", assigned_team: str = "Campus Sanitation Crew A") -> str:
    """Creates a new collection task."""
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    normalized_priority = normalize_priority(priority)
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO collection_tasks 
            (id, report_id, waste_category, location, priority, status, notes, assigned_team, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (task_id, report_id, waste_category, location, normalized_priority, status, notes, assigned_team, now_str, now_str))
        conn.commit()
        return task_id


def get_collection_tasks(priority: str = None, status: str = None, limit: int = 100):
    """Retrieves collection tasks with optional filters."""
    with get_connection() as conn:
        cursor = conn.cursor()
        query = "SELECT * FROM collection_tasks WHERE 1=1"
        params = []
        if priority and priority != "All":
            normalized_priority = normalize_priority(priority)
            if normalized_priority == "Urgent":
                query += " AND (priority = ? OR priority = ?)"
                params.extend(["Urgent", "Critical"])
            else:
                query += " AND priority = ?"
                params.append(normalized_priority)
        if status and status != "All":
            query += " AND status = ?"
            params.append(status)
        query += " ORDER BY created_at DESC LIMIT ?"
        params.append(limit)
        cursor.execute(query, params)
        return [dict(row) for row in cursor.fetchall()]


def update_collection_task_status(task_id: str, new_status: str, notes: str = None) -> bool:
    """Updates collection task status and records updated timestamp."""
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with get_connection() as conn:
        cursor = conn.cursor()
        if notes:
            cursor.execute("UPDATE collection_tasks SET status = ?, notes = ?, updated_at = ? WHERE id = ?",
                           (new_status, notes, now_str, task_id))
        else:
            cursor.execute("UPDATE collection_tasks SET status = ?, updated_at = ? WHERE id = ?",
                           (new_status, now_str, task_id))
        conn.commit()
        return cursor.rowcount > 0


# --- CRUD Functions for Agent Actions ---

def insert_agent_action(detected_problem: str, analysis: str, decision: str,
                        action_taken: str, status: str = "Executed") -> int:
    """Logs an autonomous action or recommendation decided by the Waste Intelligence Agent."""
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO agent_actions 
            (detected_problem, analysis, decision, action_taken, status, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (detected_problem, analysis, decision, action_taken, status, now_str))
        conn.commit()
        return cursor.lastrowid


def get_agent_actions(limit: int = 50):
    """Retrieves chronological agent action records."""
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM agent_actions ORDER BY created_at DESC LIMIT ?", (limit,))
        return [dict(row) for row in cursor.fetchall()]


# --- Aggregate Metrics for Overview Dashboard ---

def get_dashboard_summary_metrics():
    """Calculates top-level metrics for the Overview Dashboard based on live SQLite data."""
    with get_connection() as conn:
        cursor = conn.cursor()

        # Total Reports
        cursor.execute("SELECT COUNT(*) as total FROM waste_reports")
        total_reports = cursor.fetchone()["total"]

        # Waste Identified
        cursor.execute("SELECT COUNT(*) as total FROM waste_records")
        total_identified = cursor.fetchone()["total"]

        # Pending Collection Requests
        cursor.execute("SELECT COUNT(*) as total FROM collection_tasks WHERE status IN ('Pending', 'Approved')")
        pending_collections = cursor.fetchone()["total"]

        # Recycling / Recovered Records (Dry waste identified or completed collection)
        cursor.execute("""
            SELECT COUNT(*) as total FROM waste_records 
            WHERE waste_category = 'Dry Waste' OR recycling_possibility LIKE '%Recycl%'
        """)
        recycling_records = cursor.fetchone()["total"]

        # Completed tasks count
        cursor.execute("SELECT COUNT(*) as total FROM collection_tasks WHERE status = 'Completed'")
        completed_tasks = cursor.fetchone()["total"]

        return {
            "total_reports": total_reports,
            "waste_identified": total_identified,
            "pending_collections": pending_collections,
            "recycling_records": recycling_records,
            "completed_tasks": completed_tasks
        }

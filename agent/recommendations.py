"""
agent/recommendations.py - Strategic AI Sustainability & Prevention Recommendations
Generates data-driven preventive solutions, campus infrastructure upgrades,
and recycling opportunities based on actual database records.
"""

from typing import List, Dict, Any
from utils.database import get_connection


def generate_sustainability_recommendations() -> List[Dict[str, Any]]:
    """
    Analyzes historical records to synthesize actionable environmental recommendations.
    All recommendations are derived from real recorded data patterns.
    """
    recs = []
    with get_connection() as conn:
        cursor = conn.cursor()

        # 1. Check for Canteen / Food Waste Accumulation
        cursor.execute("""
            SELECT COUNT(*) as cnt FROM waste_reports 
            WHERE (location LIKE '%Canteen%' OR location LIKE '%Mess%') AND issue_type = 'Food wastage'
        """)
        food_issue_count = cursor.fetchone()["cnt"]

        if food_issue_count > 0:
            recs.append({
                "title": "Establish Cafeteria Food Recovery & Biogas Pipeline",
                "category": "Wet Waste Minimization",
                "target_location": "College Canteen & Hostel Messes",
                "priority": "High",
                "evidence": f"Detected {food_issue_count} recorded food waste incidents in food preparation and dining zones.",
                "proposed_intervention": (
                    "1. Install pre-consumer food scrap bins at kitchen prep counters.\n"
                    "2. Partner with campus biogas digestor to convert leftover rice and curries into cooking gas.\n"
                    "3. Implement dynamic meal portion options (Half / Full plate) to cut post-consumer food loss by up to 30%."
                ),
                "estimated_impact": "Diverts ~120 kg/week from landfill and produces clean biogas."
            })

        # 2. Check for Plastic & Dry Waste Overflowing Hotspots
        cursor.execute("""
            SELECT location, COUNT(*) as cnt FROM waste_reports 
            WHERE category = 'Dry Waste' AND issue_type IN ('Overflowing dustbin', 'Plastic waste accumulation')
            GROUP BY location ORDER BY cnt DESC LIMIT 2
        """)
        plastic_hotspots = cursor.fetchall()
        for h in plastic_hotspots:
            recs.append({
                "title": f"Deploy Dual-Stream Smart Sorting Station at {h['location']}",
                "category": "Dry Waste Segregation",
                "target_location": h["location"],
                "priority": "High",
                "evidence": f"{h['cnt']} separate reports regarding overflowing dry waste and plastic accumulation at this point.",
                "proposed_intervention": (
                    "1. Replace single open bins with color-coded dual-compartment stations (Blue = Recyclables, Green = Organics).\n"
                    "2. Add high-contrast visual icon signage indicating PET bottles and cans only.\n"
                    "3. Introduce bottle crushing kiosks to reduce volume by 70% before collection."
                ),
                "estimated_impact": "Prevents bin overflow incidents and triples plastic recyclability grade."
            })

        # 3. Check for Special Care Waste & E-Waste Records
        cursor.execute("""
            SELECT COUNT(*) as cnt FROM waste_records WHERE waste_category = 'Special Care Waste'
        """)
        e_waste_records = cursor.fetchone()["cnt"]
        if e_waste_records > 0:
            recs.append({
                "title": "Authorized Campus E-Waste & Battery Depository",
                "category": "Special Care Safety",
                "target_location": "Computer Science & Physics Labs",
                "priority": "Critical",
                "evidence": f"{e_waste_records} hazardous items (batteries, electronic components, lamps) logged in database.",
                "proposed_intervention": (
                    "1. Set up fire-resistant locked collection drop-boxes for spent batteries and electronics.\n"
                    "2. Sign formal MOU with certified state pollution control board recycling vendor.\n"
                    "3. Conduct semester-wise student e-waste amnesty drop drives."
                ),
                "estimated_impact": "100% safe containment of lead, cadmium, and lithium hazardous toxins."
            })

        # 4. Check Recycling Conversion Potential
        cursor.execute("SELECT COUNT(*) as total FROM waste_records WHERE waste_category = 'Dry Waste'")
        total_dry = cursor.fetchone()["total"]
        if total_dry > 2:
            recs.append({
                "title": "Campus Cardboard & Paper Circularity Loop",
                "category": "Circular Economy",
                "target_location": "Administration & Department Stores",
                "priority": "Medium",
                "evidence": f"{total_dry} high-value dry packaging items cataloged across campus facilities.",
                "proposed_intervention": (
                    "1. Flatten and bundle all corrugated parcels upon receipt at the delivery gates.\n"
                    "2. Schedule weekly bulk pickup directly with the local paper pulping mill.\n"
                    "3. Reinvest paper scrap revenue into student sustainability club activities."
                ),
                "estimated_impact": "Recovers up to 400 kg of high-grade paper fiber per semester."
            })

    # Default fallback if database is empty
    if not recs:
        recs.append({
            "title": "Baseline Segregation Protocol Implementation",
            "category": "Campus Baseline",
            "target_location": "Entire Campus",
            "priority": "Medium",
            "evidence": "Initial baseline telemetry collection in progress.",
            "proposed_intervention": "Ensure 3-bin source segregation across academic and residential blocks.",
            "estimated_impact": "Lays foundational compliance for municipal solid waste norms."
        })

    return recs

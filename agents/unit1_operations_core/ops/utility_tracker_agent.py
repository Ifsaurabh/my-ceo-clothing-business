from agents.tools.postgres_tools import get_connection
from agents.unit1_operations_core.ops.daily_tracking_state import DailyTrackingState

def utility_tracker_node(state: DailyTrackingState) -> dict:
    """
    Utility Tracker Agent — LangGraph node.
    Checks today's daily_utility row. Flags missing entry or missing fields.
    Never estimates — passes findings into shared state for the Supervisor.
    """
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """
        SELECT report_date, electricity_units, water_units, meals_count, misc_units,
        total_cost, recorded_by FROM daily_utility WHERE report_date = %s
        """, (state['report_date'],)
    )
    row = cur.fetchone()
    cur.close()
    conn.close()
    
    if row is None:
        findings = {
            "exists": False,
            "flagged": True,
            "flag_reason": "No utility reading recorded for today"
        }
    else:
        electricity_units, water_units, meals_count, misc_units, total_cost, recorded_by = row[1:]
        missing_fields = []
        if electricity_units is None:
            missing_fields.append("electricity_units")
        if water_units is None:
            missing_fields.append("water_units")
        findings = {
            "exists": True,
            "electricity_units": float(electricity_units) if electricity_units is not None else None,
            "water_units": float(water_units) if water_units is not None else None,
            "meals_count": meals_count,
            "misc_units": float(misc_units) if misc_units is not None else None,
            "total_cost": float(total_cost) if total_cost is not None else None,
            "recorded_by": recorded_by,
            "flagged": len(missing_fields) > 0,
            "flag_reason": f"Missing: {', '.join(missing_fields)}" if missing_fields else None
        }

    return {"utility_findings": findings}
        
    
    
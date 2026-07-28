from agents.unit1_operations_core.ops.daily_tracking_state import DailyTrackingState
from agents.tools.postgres_tools import get_connection


def attendance_production_node(state: DailyTrackingState) -> dict:
    """
    Attendance and Production Tracker Agent — LangGraph node.
    Checks today's daily_attendance for ALL active employees, including 
    which order (if any) each employee's pieces are tied to, and that 
    order's total_quantity target. No calculation done here — raw facts 
    only, passed to the Supervisor for reasoning.
    Never estimates — flags missing entries or missing fields.
    """
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """
        SELECT e.employee_id, e.employee_name, d.log_in_time, d.log_out_time, 
               d.pieces_completed, d.order_id, o.total_quantity
        FROM employees e 
        LEFT JOIN daily_attendance d ON e.employee_id = d.employee_id AND d.report_date = %s
        LEFT JOIN orders o ON d.order_id = o.order_id
        WHERE e.is_active = TRUE ORDER BY e.employee_name
        """, (state["report_date"],)
    )
    rows = cur.fetchall()
    cur.close()
    conn.close()

    employee_reports = []
    total_flagged = 0

    for employee_id, employee_name, log_in_time, log_out_time, pieces_completed, order_id, total_quantity in rows:
        missing_fields = []
        if log_in_time is None:
            missing_fields.append("log_in_time")
        if log_out_time is None:
            missing_fields.append("log_out_time")
        if pieces_completed is None:
            missing_fields.append("pieces_completed")

        is_flagged = len(missing_fields) > 0
        if is_flagged:
            total_flagged += 1

        employee_reports.append({
            "employee_id": employee_id,
            "employee_name": employee_name,
            "log_in_time": str(log_in_time) if log_in_time else None,
            "log_out_time": str(log_out_time) if log_out_time else None,
            "pieces_completed": pieces_completed,
            "order_id": order_id,
            "order_total_quantity": total_quantity,
            "flagged": is_flagged,
            "flag_reason": f"Missing: {', '.join(missing_fields)}" if missing_fields else None
        })

    findings = {
        "total_employees_checked": len(rows),
        "total_flagged": total_flagged,
        "employees": employee_reports
    }

    return {"attendance_findings": findings}
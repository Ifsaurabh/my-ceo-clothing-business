from agents.tools.postgres_tools import get_connection
from agents.unit1_operations_core.ops.qa_state import QAState


def qa_counter_node(state: QAState) -> dict:
    """
    QA Counter Agent — LangGraph node.
    Counts rejections and calculates rejection rate for this order.
    Numbers only — no interpretation. Minimal/no LLM reasoning needed here.
    """
    order_id = state["order_id"]

    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT qc_id, qc_date, qc_inspector, defect_count, rework_required, final_approval
        FROM quality_control
        WHERE order_id = %s
        ORDER BY qc_date
    """, (order_id,))
    rows = cur.fetchall()
    cur.close()
    conn.close()

    if not rows:
        return {
            "qa_counter_findings": {
                "exists": False,
                "flagged": True,
                "flag_reason": "No QA inspection records found for this order yet"
            }
        }

    total_inspections = len(rows)
    total_defects = sum(defect_count or 0 for _, _, _, defect_count, _, _ in rows)
    total_rework_needed = sum(1 for _, _, _, _, rework_required, _ in rows if rework_required)
    final_approved = any(final_approval for _, _, _, _, _, final_approval in rows)

    rejection_rate = round((total_rework_needed / total_inspections) * 100, 2) if total_inspections > 0 else 0.0

    findings = {
        "exists": True,
        "total_inspections": total_inspections,
        "total_defects": total_defects,
        "total_rework_needed": total_rework_needed,
        "rejection_rate_percent": rejection_rate,
        "final_approval_given": final_approved,
        "flagged": rejection_rate > 5.0,  # simple numeric threshold, no judgment involved
        "flag_reason": f"Rejection rate {rejection_rate}% exceeds 5% threshold" if rejection_rate > 5.0 else None
    }

    return {"qa_counter_findings": findings}
from anthropic import Anthropic
import os
import json
from dotenv import load_dotenv
from agents.tools.postgres_tools import get_connection
from agents.unit1_operations_core.ops.qa_state import QAState

load_dotenv()
anthropic_client = Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))


def qa_analyst_node(state: QAState) -> dict:
    """
    QA Analyst Agent — LangGraph node.
    Reasons over QA Counter's numbers to find PATTERNS — e.g., is a specific 
    defect type recurring, is a particular tailor/stage responsible, is the 
    trend worsening. This is where real judgment is needed (unlike QA 
    Counter's pure numeric counting).
    """
    qa_counter_findings = state["qa_counter_findings"]

    if not qa_counter_findings.get("exists"):
        return {"qa_analyst_findings": None}  # nothing to analyze yet

    order_id = state["order_id"]

    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT qc_date, qc_inspector, defect_count, rework_required
        FROM quality_control
        WHERE order_id = %s
        ORDER BY qc_date
    """, (order_id,))
    rows = cur.fetchall()
    cur.close()
    conn.close()

    inspection_history = [
        {"date": str(d), "inspector": i, "defect_count": c, "rework_required": r}
        for d, i, c, r in rows
    ]

    prompt = f"""You are the QA Analyst Agent for a clothing manufacturer.

QA COUNTER SUMMARY:
{json.dumps(qa_counter_findings, indent=2)}

INSPECTION HISTORY FOR THIS ORDER:
{json.dumps(inspection_history, indent=2)}

Task:
1. Look for patterns across these inspections — is the defect rate trending 
   up, down, or stable over time? Any recurring issues?
2. Assess whether this order is genuinely ready to be marked quality-cleared, 
   or if rework needs further attention before proceeding.
3. Provide a brief recommendation.

Respond ONLY in this JSON format:
{{
  "trend": "improving" or "worsening" or "stable",
  "recommendation": "...",
  "ready_for_shipping": true or false
}}
"""

    response = anthropic_client.messages.create(
        model="claude-haiku-4-5-20251001",
        max_tokens=500,
        messages=[{"role": "user", "content": prompt}]
    )

    result = json.loads(response.content[0].text)
    return {"qa_analyst_findings": result}
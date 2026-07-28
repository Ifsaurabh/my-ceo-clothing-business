from anthropic import Anthropic
import os
import json
from dotenv import load_dotenv
from agents.tools.postgres_tools import get_connection
from agents.tools.pinecone_tools import retrieve_context

load_dotenv()
anthropic_client = Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))


def save_department_report(report: dict):
    """Saves OPS Department Head's accumulated report PERMANENTLY."""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO department_reports (department_name, report_json)
        VALUES (%s, %s)
    """, ("OPS", json.dumps(report)))
    conn.commit()
    cur.close()
    conn.close()


def get_recent_supervisor_findings(order_id: int = None, limit: int = 10) -> list:
    conn = get_connection()
    cur = conn.cursor()
    
    if order_id is not None:
        cur.execute("""
            SELECT agent_name, error_type, error_message, logged_at
            FROM error_log
            WHERE agent_name IN ('Daily Tracking Supervisor', 'Supply Chain Supervisor', 'Quality Supervisor')
              AND (order_id = %s OR order_id IS NULL)
            ORDER BY logged_at DESC
            LIMIT %s
        """, (order_id, limit))
    else:
        cur.execute("""
            SELECT agent_name, error_type, error_message, logged_at
            FROM error_log
            WHERE agent_name IN ('Daily Tracking Supervisor', 'Supply Chain Supervisor', 'Quality Supervisor')
            ORDER BY logged_at DESC
            LIMIT %s
        """, (limit,))
    
    rows = cur.fetchall()
    cur.close()
    conn.close()

    return [
        {"supervisor": name, "severity": etype, "summary": msg, "logged_at": str(logged_at)}
        for name, etype, msg, logged_at in rows
    ]


def ops_department_head_review(order_id: int = None) -> dict:
    """
    OPS Department Head — reasons over all 3 Supervisors' recent findings, 
    checks Pinecone for similar historical patterns, decides if any 
    re-calls are needed, and produces one accumulated department report.
    Saved PERMANENTLY to Postgres and embedded into Pinecone for future 
    pattern-matching.
    """
    supervisor_findings = get_recent_supervisor_findings(order_id=order_id)

    historical_context = retrieve_context(
        question="OPS department recurring issues attendance utility quality inventory patterns",
        namespace="production_ops"
    )

    prompt = f"""You are the OPS Department Head for a clothing manufacturer.

RECENT SUPERVISOR FINDINGS (Daily Tracking, Supply Chain, Quality):
{json.dumps(supervisor_findings, indent=2)}

RELEVANT HISTORICAL/INDUSTRY CONTEXT:
{historical_context}

Task:
1. Reason over these findings together — identify any real patterns or 
   concerns across the department.
2. Decide if anything warrants re-calling a Supervisor for fresher data 
   (e.g., quality issues suggesting inventory needs re-checking due to rework).
3. If an order_id is relevant and quality has been cleared with production 
   complete, note that Shipping should be triggered for that order.
4. Produce suggestions for the owner.
5. Write an accumulated summary of the department's current state.

Respond ONLY in this JSON format:
{{
  "summary": "...",
  "concerns": ["..."],
  "suggestions": ["..."],
  "recall_needed": {{"supervisor": "..." or null, "reason": "..."}},
  "ready_to_ship_orders": [order_id, ...]
}}
"""

    response = anthropic_client.messages.create(
        model="claude-haiku-4-5-20251001",
        max_tokens=1000,
        messages=[{"role": "user", "content": prompt}]
    )

    report = json.loads(response.content[0].text)

    save_department_report(report)

    if report.get("recall_needed", {}).get("supervisor"):
        print(f"🔄 Re-call needed: {report['recall_needed']['supervisor']} — {report['recall_needed']['reason']}")

    if report.get("ready_to_ship_orders"):
        print(f"📦 Orders ready to ship: {report['ready_to_ship_orders']}")

    return report
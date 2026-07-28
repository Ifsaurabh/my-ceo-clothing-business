from anthropic import Anthropic
import os
import json
from dotenv import load_dotenv
from agents.tools.postgres_tools import get_connection
from agents.unit1_operations_core.ops.daily_tracking_state import DailyTrackingState

load_dotenv()
anthropic_client = Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))


def log_supervisor_finding(report: dict):
    """Writes the Supervisor's judgment to error_log — temporary reference, 
    read by OPS Department Head."""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO error_log (agent_name, error_type, error_message)
        VALUES (%s, %s, %s)
    """, ("Daily Tracking Supervisor", report.get("severity", "low"), report.get("summary", "")))
    conn.commit()
    cur.close()
    conn.close()


def daily_tracking_supervisor_node(state: DailyTrackingState) -> dict:
    """
    Daily Tracking Supervisor — LangGraph node.
    Cross-reasons over Utility and Attendance findings together — checks 
    if they're internally consistent (e.g., absences correlating with 
    lower utility usage) or genuinely anomalous. Produces suggestions.
    """
    utility_findings = state["utility_findings"]
    attendance_findings = state["attendance_findings"]

    prompt = f"""You are the Daily Tracking Supervisor for a clothing manufacturer.

UTILITY FINDINGS TODAY:
{json.dumps(utility_findings, indent=2)}

ATTENDANCE FINDINGS TODAY:
{json.dumps(attendance_findings, indent=2)}

Task:
1. Cross-check these two datasets against each other for internal consistency.
   For example: if several employees are absent AND utility usage is lower 
   than typical, that's consistent (makes sense together). If everyone is 
   present but utility usage is unusually low or high, that's a real anomaly 
   worth flagging.
2. Determine overall severity: "low" (routine, nothing notable), 
   "medium" (worth watching), or "high" (real anomaly or pattern).
3. Write a brief, plain-language summary explaining your reasoning.
4. If any employee's attendance data suggests they may need support or 
   motivation (e.g., notably low pieces_completed, or repeated flags), 
   include a specific suggestion. Otherwise, leave suggestions empty.
5. Decide if this needs escalation to OPS Department Head (true/false).

Respond ONLY in this JSON format:
{{
  "severity": "...",
  "summary": "...",
  "suggestions": ["..."],
  "escalate": true
}}
"""

    response = anthropic_client.messages.create(
        model="claude-haiku-4-5-20251001",
        max_tokens=800,
        messages=[{"role": "user", "content": prompt}]
    )

    report = json.loads(response.content[0].text)
    log_supervisor_finding(report)

    if report.get("escalate"):
        print(f"🚨 Escalating to OPS Department Head: {report['summary']}")

    return {"supervisor_report": report}
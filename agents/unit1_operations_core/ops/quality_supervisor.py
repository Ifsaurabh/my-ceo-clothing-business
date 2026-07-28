from anthropic import Anthropic
import os
import json
from dotenv import load_dotenv
from agents.tools.postgres_tools import get_connection
from agents.unit1_operations_core.ops.qa_state import QAState

load_dotenv()
anthropic_client = Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))


def log_supervisor_finding(report: dict, order_id: int= None):
    """Writes the Supervisor's judgment to error_log — temporary reference, 
    read by OPS Department Head."""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO error_log (agent_name, error_type, error_message)
        VALUES (%s, %s, %s)
    """, ("Quality Supervisor", report.get("severity", "low"), report.get("summary", ""), order_id))
    conn.commit()
    cur.close()
    conn.close()


def quality_supervisor_node(state: QAState) -> dict:
    """
    Quality Supervisor — LangGraph node.
    Verifies QA Counter's numbers and QA Analyst's pattern analysis, 
    reasons over both together, and decides the final quality verdict 
    that OPS Department Head will use to trigger (or hold) Shipping.
    """
    qa_counter_findings = state["qa_counter_findings"]
    qa_analyst_findings = state.get("qa_analyst_findings")

    prompt = f"""You are the Quality Supervisor for a clothing manufacturer.

QA COUNTER RESULTS:
{json.dumps(qa_counter_findings, indent=2)}

QA ANALYST RESULTS (may be None if no data yet):
{json.dumps(qa_analyst_findings, indent=2)}

Task:
1. Verify these results are consistent with each other (e.g., if Counter 
   shows a high rejection rate, does Analyst's trend/recommendation reflect that).
2. Determine severity: "low" / "medium" / "high".
3. Write a brief summary.
4. Make the FINAL quality verdict: is this order genuinely ready to ship? 
   (true/false) — this decision is what OPS Department Head will act on.
5. Decide if this needs escalation to OPS Department Head (true/false).

Respond ONLY in this JSON format:
{{
  "severity": "...",
  "summary": "...",
  "quality_cleared": true or false,
  "escalate": true
}}
"""

    response = anthropic_client.messages.create(
        model="claude-haiku-4-5-20251001",
        max_tokens=600,
        messages=[{"role": "user", "content": prompt}]
    )

    report = json.loads(response.content[0].text)
    log_supervisor_finding(report)

    if report.get("escalate"):
        print(f"🚨 Escalating to OPS Department Head: {report['summary']}")

    return {"supervisor_report": report}
from anthropic import Anthropic
import os
import json
from dotenv import load_dotenv
from agents.tools.postgres_tools import get_connection
from agents.unit1_operations_core.ops.supply_chain_state import SupplyChainState

load_dotenv()
anthropic_client = Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))


def log_supervisor_finding(report: dict, order_id: int = None):
    """Writes the Supervisor's judgment to error_log — temporary reference, 
    read by OPS Department Head."""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO error_log (agent_name, error_type, error_message, order_id)
        VALUES (%s, %s, %s, %s)
    """, ("Supply Chain Supervisor", report.get("severity", "low"), report.get("summary", ""), order_id))
    conn.commit()
    cur.close()
    conn.close()


def supply_chain_supervisor_node(state: SupplyChainState) -> dict:
    """
    Supply Chain Supervisor — LangGraph node.
    Independently verifies each of its workers' outputs (Inventory, PO if 
    it ran, Shipping if it ran). Unlike Daily Tracking's cross-signal 
    correlation, these three steps are checked separately since they don't 
    naturally relate to each other the way utility/attendance do.
    Adapts its reasoning based on which stage this run represents 
    (intake-only vs. dispatch-stage).
    """
    inventory_findings = state.get("inventory_findings")
    po_findings = state.get("po_findings")
    shipping_findings = state.get("shipping_findings")

    stage = "dispatch" if shipping_findings is not None else "intake"

    prompt = f"""You are the Supply Chain Supervisor for a clothing manufacturer.

CURRENT STAGE: {stage}

INVENTORY TRACKER RESULT:
{json.dumps(inventory_findings, indent=2)}

PURCHASE ORDER RESULT (None if no gap was found):
{json.dumps(po_findings, indent=2)}

SHIPPING RESULT (None if not yet at dispatch stage):
{json.dumps(shipping_findings, indent=2)}

Task:
1. Independently verify each result that is present (not None) — does it 
   look complete, sensible, and correctly executed? Check each separately, 
   don't force a relationship between them.
2. If Inventory found a gap, was a PO correctly created? If Inventory found 
   sufficiency, PO being None is correct — don't flag that as missing.
3. If this is the dispatch stage, is the shipping comparison reasonable 
   (at least 3 couriers, sensible rates)?
4. Determine severity: "low" (all good) / "medium" (worth watching) / 
   "high" (real problem — e.g., PO should have been created but wasn't).
5. Write a brief summary explaining your reasoning.
6. Decide if this needs escalation to OPS Department Head (true/false).

Respond ONLY in this JSON format:
{{
  "stage": "{stage}",
  "severity": "...",
  "summary": "...",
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
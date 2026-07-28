# imports and setup
from anthropic import Anthropic
import os
from dotenv import load_dotenv
from agents.tools.postgres_tools import get_order_requirements, get_available_inventory, update_inventory
from agents.tools.pinecone_tools import retrieve_context
from agents.unit1_operations_core.ops.supply_chain_state import SupplyChainState
import json

load_dotenv()
anthropic_client = Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))


def inventory_tracker_node(state: SupplyChainState) -> dict:
    """
    Inventory Tracker Agent — LangGraph node.
    Checks stock, LLM-matches fabric/accessories, estimates quantity needed 
    using Pinecone industry guidance, and updates inventory records.
    """
    order_id = state["order_id"]

    requirements = get_order_requirements(order_id)
    inventory = get_available_inventory()

    fabric_type = requirements['garment_spec']['fabric_type']
    context = retrieve_context(
        question=f"fabric consumption per garment for {fabric_type}",
        namespace="production_ops"
    )

    prompt = f"""You are an Inventory Tracker Agent for a clothing manufacturer.

ORDER REQUIREMENTS:
{json.dumps(requirements, indent=2)}

AVAILABLE INVENTORY:
{json.dumps(inventory, indent=2)}

INDUSTRY GUIDANCE (fabric consumption norms):
{context}

Task: 
1. Using the industry guidance, estimate how much fabric (in meters) is needed 
   for this order's total_quantity, accounting for standard wastage.
2. Match the order's fabric_type to the closest matching inventory item (by item_name).
3. Match each accessory_type to the closest matching inventory item similarly.
4. Determine if available quantity is sufficient for the estimated fabric needed 
   and each accessory's quantity_required.

Respond ONLY in this exact JSON format, nothing else:
{{
  "estimated_fabric_needed": 0,
  "fabric_match": {{"matched_item_name": "...", "available": 0, "sufficient": true}},
  "accessory_matches": [
    {{"accessory_type": "...", "matched_item_name": "...", "available": 0, "sufficient": true}}
  ],
  "overall_stock_status": "Sufficient" or "Gap"
}}
"""

    response = anthropic_client.messages.create(
        model="claude-haiku-4-5-20251001",
        max_tokens=1000,
        messages=[{"role": "user", "content": prompt}]
    )

    result_text = response.content[0].text
    result = json.loads(result_text)

    # Write the result back to Postgres
    update_result = update_inventory(
        order_id=order_id,
        item_name=result['fabric_match']['matched_item_name'],
        quantity_issued=result['estimated_fabric_needed'],
        fabric_available=result['fabric_match']['available'],
        stock_status=result['overall_stock_status']
    )

    result['update_status'] = update_result

    return {"inventory_findings": result}
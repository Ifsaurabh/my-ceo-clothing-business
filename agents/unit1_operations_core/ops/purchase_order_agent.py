from agents.tools.postgres_tools import generate_purchase_order, trigger_procurement
from agents.unit1_operations_core.ops.supply_chain_state import SupplyChainState


def purchase_order_node(state: SupplyChainState) -> dict:
    """
    PO Agent — LangGraph node.
    Activates only when Inventory Tracker confirms a stock gap.
    Identifies what's needed and hands off to Procurement Department.
    Never generates a PO without a confirmed gap.
    """
    inventory_findings = state["inventory_findings"]

    if inventory_findings.get("overall_stock_status") != "Gap":
        return {"po_findings": None}  # no gap — PO Agent has nothing to do

    order_id = state["order_id"]
    fabric_match = inventory_findings["fabric_match"]
    shortfall = fabric_match["available"] - inventory_findings["estimated_fabric_needed"]

    po_result = generate_purchase_order(
        order_id=order_id,
        material_type="Fabric",
        quantity_needed=abs(shortfall)
    )

    if po_result["success"]:
        trigger_procurement(po_result["po_id"])

    return {
        "po_findings": {
            "po_created": po_result["success"],
            "po_id": po_result.get("po_id"),
            "message": po_result["message"]
        }
    }
from agents.unit1_operations_core.ops.inventory_tracker_agent import check_stock_for_order
from agents.unit1_operations_core.ops.purchase_order_agent import create_po_if_needed


def process_new_order(order_id: int) -> dict:
    """
    Basic Orchestrator (simplified) — wires Inventory Tracker Agent and 
    Purchase Order Agent together for a new order.

    Full version (later) will coordinate all 4 units + Critic Agent per 
    my-ceo-planning.md. This is the Phase 1 slice: order → stock check → PO.
    """
    print(f"🔄 Processing order #{order_id}...")

    # Step 1: Check stock
    stock_result = check_stock_for_order(order_id)
    print(f"📦 Stock check result: {stock_result['overall_stock_status']}")

    # Step 2: Create PO if there's a gap
    po_result = create_po_if_needed(order_id, stock_result)
    print(f"📝 PO Agent result: {po_result['message']}")

    return {
        "order_id": order_id,
        "stock_check": stock_result,
        "purchase_order": po_result
    }
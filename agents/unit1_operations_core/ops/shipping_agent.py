from agents.tools.postgres_tools import get_connection
from agents.tools.shipping_tools import fetch_shipping_rates
from agents.unit1_operations_core.ops.supply_chain_state import SupplyChainState
import os
from dotenv import load_dotenv

load_dotenv()

PICKUP_PINCODE = os.getenv("FACTORY_PINCODE", "141003")


def get_delivery_pincode(order_id: int) -> str:
    """Fetches the shipping pincode for the order's customer."""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT c.shipping_pincode
        FROM orders o
        JOIN customers c ON o.customer_id = c.customer_id
        WHERE o.order_id = %s
    """, (order_id,))
    row = cur.fetchone()
    cur.close()
    conn.close()

    if not row or not row[0]:
        raise ValueError(f"No shipping pincode found for order {order_id}")
    return row[0]


def shipping_node(state: SupplyChainState, weight_kg: float = 1.0, cod: bool = False) -> dict:
    """
    Shipping Agent — LangGraph node.
    Only invoked once OPS Department Head confirms production complete AND 
    QA passed — triggered as a SEPARATE, later invocation of this graph, 
    resuming from checkpoint (not part of the initial Inventory/PO run).
    Fetches live courier rates. Never books — never auto-selects.
    """
    order_id = state["order_id"]
    delivery_pincode = get_delivery_pincode(order_id)

    rates = fetch_shipping_rates(
        pickup_pincode=PICKUP_PINCODE,
        delivery_pincode=delivery_pincode,
        weight_kg=weight_kg,
        cod=cod
    )

    if len(rates) < 3:
        print(f"⚠️  Only {len(rates)} courier(s) found — expected at least 3 for a proper comparison")

    rates_sorted = sorted(rates, key=lambda r: r["rate"] if r["rate"] else float("inf"))

    findings = {
        "order_id": order_id,
        "delivery_pincode": delivery_pincode,
        "courier_options": rates_sorted,
        "requires_owner_approval": True,
        "message": "Present these options to the owner. Do NOT book automatically."
    }

    return {"shipping_findings": findings}
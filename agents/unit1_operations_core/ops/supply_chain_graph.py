from langgraph.graph import StateGraph, END
from langgraph.checkpoint.postgres import PostgresSaver
import os
from dotenv import load_dotenv

from agents.unit1_operations_core.ops.supply_chain_state import SupplyChainState
from agents.unit1_operations_core.ops.inventory_tracker_agent import inventory_tracker_node
from agents.unit1_operations_core.ops.purchase_order_agent import purchase_order_node
from agents.unit1_operations_core.ops.shipping_agent import shipping_node
from agents.unit1_operations_core.ops.supply_chain_supervisor import supply_chain_supervisor_node

load_dotenv()


def route_after_inventory(state: SupplyChainState) -> str:
    """
    Conditional routing — only go to PO Agent if Inventory Tracker found a gap.
    Otherwise, skip straight to the Supervisor.
    """
    if state["inventory_findings"]["overall_stock_status"] == "Gap":
        return "purchase_order"
    else:
        return "supervisor"


def build_supply_chain_app():
    graph = StateGraph(SupplyChainState)
    graph.add_node("inventory_tracker", inventory_tracker_node)
    graph.add_node("purchase_order", purchase_order_node)
    graph.add_node("shipping", shipping_node)
    graph.add_node("supervisor", supply_chain_supervisor_node)

    graph.set_entry_point("inventory_tracker")
    graph.add_conditional_edges(
        "inventory_tracker",
        route_after_inventory,
        {"purchase_order": "purchase_order", "supervisor": "supervisor"}
    )
    graph.add_edge("purchase_order", "supervisor")
    graph.add_edge("supervisor", END)

    checkpointer = PostgresSaver.from_conn_string(os.getenv("NEON_DB_URL")).__enter__()
    checkpointer.setup()
    return graph.compile(checkpointer=checkpointer)


def run_intake_stage(order_id: int):
    app = build_supply_chain_app()
    config = {"configurable": {"thread_id": f"supply-chain-order-{order_id}"}}
    return app.invoke({"order_id": order_id}, config=config)


def run_dispatch_stage(order_id: int, weight_kg: float = 1.0):
    app = build_supply_chain_app()
    config = {"configurable": {"thread_id": f"supply-chain-order-{order_id}"}}
    shipping_result = shipping_node(app.get_state(config).values, weight_kg=weight_kg)
    updated_state = {**app.get_state(config).values, **shipping_result}
    return app.invoke(updated_state, config=config)
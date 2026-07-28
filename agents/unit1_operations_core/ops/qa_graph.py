from langgraph.graph import StateGraph, END
from langgraph.checkpoint.postgres import PostgresSaver
import os
from dotenv import load_dotenv

from agents.unit1_operations_core.ops.qa_state import QAState
from agents.unit1_operations_core.ops.qa_counter_agent import qa_counter_node
from agents.unit1_operations_core.ops.qa_analyst_agent import qa_analyst_node
from agents.unit1_operations_core.ops.quality_supervisor import quality_supervisor_node

load_dotenv()

graph = StateGraph(QAState)

graph.add_node("qa_counter", qa_counter_node)
graph.add_node("qa_analyst", qa_analyst_node)
graph.add_node("supervisor", quality_supervisor_node)

graph.set_entry_point("qa_counter")
graph.add_edge("qa_counter", "qa_analyst")
graph.add_edge("qa_analyst", "supervisor")
graph.add_edge("supervisor", END)

with PostgresSaver.from_conn_string(os.getenv("NEON_DB_URL")) as checkpointer:
    checkpointer.setup()
    qa_app = graph.compile(checkpointer=checkpointer)


def run_qa_check(order_id: int):
    """Called daily (in parallel with production) to inspect completed 
    pieces for this order so far."""
    config = {"configurable": {"thread_id": f"qa-order-{order_id}"}}
    return qa_app.invoke({"order_id": order_id}, config=config)
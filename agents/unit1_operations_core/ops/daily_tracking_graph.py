from langgraph.graph import StateGraph, END
from langgraph.checkpoint.postgres import PostgresSaver
import os
from dotenv import load_dotenv
from agents.unit1_operations_core.ops.daily_tracking_state import DailyTrackingState
from agents.unit1_operations_core.ops.utility_tracker_agent import utility_tracker_node
from agents.unit1_operations_core.ops.attendance_production_agent import attendance_production_node
from agents.unit1_operations_core.ops.daily_tracking_supervisor import daily_tracking_supervisor_node

load_dotenv()

# creating graph
graph = StateGraph(DailyTrackingState)

# adding nodes
graph.add_node("utility_tracker", utility_tracker_node)
graph.add_node("attendance_tracker", attendance_production_node)
graph.add_node("supervisor", daily_tracking_supervisor_node)

# adding entry point
graph.set_entry_point("attendance_tracker")
graph.set_entry_point("utility_tracker")

# adding edges
graph.add_edge("attendance_tracker", "supervisor")
graph.add_edge("utility_tracker", "supervisor")
graph.add_edge("supervisor", END)

with PostgresSaver.from_conn_string(os.getenv("NEON_DB_URL")) as checkpointer:
    checkpointer.setup()
    
    daily_tracking_app = graph.compile(checkpointer=checkpointer)
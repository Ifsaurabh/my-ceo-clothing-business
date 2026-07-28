from langgraph.graph import StateGraph, END
from langgraph.checkpoint.postgres import PostgresSaver
import os
from dotenv import load_dotenv

from agents.unit1_operations_core.ops.daily_tracking_state import DailyTrackingState
from agents.unit1_operations_core.ops.utility_tracker_agent import utility_tracker_node
from agents.unit1_operations_core.ops.attendance_production_agent import attendance_production_node
from agents.unit1_operations_core.ops.daily_tracking_supervisor import daily_tracking_supervisor_node

load_dotenv()


def build_daily_tracking_app():
    """
    Builds and compiles the Daily Tracking graph. Wrapped in a function so 
    that importing this module never opens a database connection.
    """
    graph = StateGraph(DailyTrackingState)

    graph.add_node("utility_tracker", utility_tracker_node)
    graph.add_node("attendance_tracker", attendance_production_node)
    graph.add_node("supervisor", daily_tracking_supervisor_node)

    graph.set_entry_point("attendance_tracker")
    graph.set_entry_point("utility_tracker")

    graph.add_edge("attendance_tracker", "supervisor")
    graph.add_edge("utility_tracker", "supervisor")
    graph.add_edge("supervisor", END)

    checkpointer = PostgresSaver.from_conn_string(os.getenv("NEON_DB_URL")).__enter__()
    checkpointer.setup()

    return graph.compile(checkpointer=checkpointer)


def run_daily_tracking(report_date: str):
    """Call this daily to run Utility + Attendance + Supervisor."""
    app = build_daily_tracking_app()
    config = {"configurable": {"thread_id": f"daily-tracking-{report_date}"}}
    return app.invoke({"report_date": report_date}, config=config)
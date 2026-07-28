from typing import TypedDict, Optional


class QAState(TypedDict):
    order_id: int
    qa_counter_findings: dict
    qa_analyst_findings: Optional[dict]
    supervisor_report: dict
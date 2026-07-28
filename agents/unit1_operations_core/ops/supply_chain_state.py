from typing import TypedDict, Optional

class SupplyChainState(TypedDict):
    order_id: int
    inventory_findings: dict
    po_findings: Optional[dict]
    shipping_findings: Optional[dict]
    supervisor_report: dict
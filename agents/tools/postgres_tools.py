# imports and setup ------------------------------------------------
import psycopg2
import os
from dotenv import load_dotenv

load_dotenv()


# connection to neon db ------------------------------------------------
def get_connection():
    return psycopg2.connect(os.getenv("NEON_DB_URL"))


# tools ------------------------------------------------------------------

def get_order_requirements(order_id: int) -> dict:
    """
    Fetch an order's fabric/garment spec and accessorires requirements.
    Return raw for the LLM to reason over(matching against inventory).
    """
    conn = get_connection()
    cur = conn.cursor()
    
    # sepc
    cur.execute(
        """
        SELECT fabric_type, fabric_composition, gsm, fabric_color_code
        FROM garment_spec WHERE order_id = %s
        """,
        (order_id,)
    )
    spec_row = cur.fetchone()
    
    garment_spec = None
    if spec_row:
        garment_spec = {
            "fabric_type": spec_row[0],
            "fabric_composition": spec_row[1],
            "gsm": spec_row[2],
            "fabric_color_code": spec_row[3]
        }
        
    # accessories
    cur.execute(
        """
        SELECT accessory_type, quantity_required
        FROM order_accessories WHERE order_id = %s
        """,
        (order_id,)
    )
    accessory_rows = cur.fetchall()
    
    accessories = [{
        "accessory_type": row[0],
        "quantity_required": row[1]
    } for row in accessory_rows]
    
    # Total quanity
    cur.execute(
        """
        SELECT total_quantity FROM orders WHERE order_id = %s
        """,
        (order_id,)
    )
    qty_row = cur.fetchone()
    total_quantity = qty_row[0] if qty_row else None
    
    cur.close()
    conn.close()
    
    return{
        "order_id":order_id,
        "total_quantity": total_quantity,
        "garment_spec": garment_spec,
        "accessories": accessories
    }

    # ----------------------------------------------------------------------
    
def get_available_inventory() -> list:
    """
    Fetches all current inventory items with available quantity.
    Returns raw list for the LLM to reason over (fuzzy-matching against an order's fabric/accessory requirments).
    """
    conn = get_connection()
    cur = conn.cursor()
    
    cur.execute(
        """
        SELECT inventory_id, item_type, item_name, unit, quantity_available, reorder_threshold
        FROM inventory ORDER BY item_type, item_name
        """
    )
    rows = cur.fetchall()
    
    cur.close()
    conn.close()
    
    inventory = [{
        "inventory_id": row[0],
            "item_type": row[1],
            "item_name": row[2],
            "unit": row[3],
            "quantity_available": float(row[4]),
            "reorder_threshold": float(row[5])
    } for row in rows]
    return inventory
    
#   --------------------------------------------------------------------------

def update_inventory(order_id: int, item_name: str, fabric_available: float, quantity_issued: float, stock_status: str) -> None:
    """
    Decreases inventory stock for the matched item, and records the 
    result of the stock check for this order.
    Both writes happen in one transaction — if either fails, neither commits.
    """
    conn = get_connection()
    cur = conn.cursor()
    
    try:
        cur.execute("""
                    UPDATE inventory
                    SET quantity_available = quantity_available - %s,
                    last_updated = NOW() WHERE item_name = %s
                    """, (quantity_issued, item_name))
        
        fabric_balance = fabric_available - quantity_issued
        cur.execute("""
                    INSERT INTO order_inventory_check (order_id, fabric_available, fabric_issued, fabric_balance, stock_status)
                    VALUES (%s, %s, %s, %s, %s)
                    """, (order_id, fabric_available, quantity_issued, fabric_balance, stock_status))
        
        conn.commit()
        return {"success": True, "message": f"Inventory updated for {order_id}"}
    except Exception as e:
        conn.rollback()
        return {"success": False, "message": str(e)}
    finally:
        cur.close()
        conn.close()
        

# ---------------------------------------------------------------------------------------------

def generate_purchase_order(order_id: int, material_type: str, quantity_needed: float) -> dict:
    """
    Creates a draft purchase order when Inventory Tracker confirms a gap.
    Supplier and pricing are left NULL — the Procurement Department decides 
    those later. This function only identifies WHAT is needed and hands off.
    """
    conn = get_connection()
    cur = conn.cursor()

    try:
        cur.execute("""
            INSERT INTO purchase_orders (order_id, supplier_id, material_type, 
                                           quantity, unit_price, total_cost, po_status)
            VALUES (%s, NULL, %s, %s, NULL, NULL, 'Draft')
            RETURNING po_id
        """, (order_id, material_type, quantity_needed))

        po_id = cur.fetchone()[0]
        conn.commit()

        return {
            "success": True,
            "po_id": po_id,
            "message": f"Draft PO #{po_id} created for order {order_id} — awaiting Procurement Department"
        }

    except Exception as e:
        conn.rollback()
        return {"success": False, "message": str(e)}

    finally:
        cur.close()
        conn.close()
        

# -------------------------------------------------------------------------------------

def trigger_procurement(po_id: int) -> dict:
    """
    Placeholder — hands off the draft PO to the Procurement Department.
    Procurement Department doesn't exist as a built agent yet, so for now 
    this just logs the handoff. Replace with a real trigger (e.g. a message 
    queue, an agent call, or an Orchestrator signal) once that department 
    is built.
    """
    print(f"📦 [PLACEHOLDER] PO #{po_id} handed off to Procurement Department — not yet implemented")
    return {
        "success": True,
        "message": f"PO #{po_id} marked as awaiting Procurement Department (placeholder — no real handoff yet)"
    }
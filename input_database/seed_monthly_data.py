"""
seed_monthly_data.py
Populates one month of business activity (June 2026) into Neon Postgres.
Tables: customers, orders + all 14 order satellite tables.
Run from project root: python input_database/seed_monthly_data.py
"""

import os
import random
import psycopg2
from datetime import date, timedelta
from dotenv import load_dotenv

load_dotenv()
random.seed(99)

MONTH_START = date(2026, 6, 1)
MONTH_END   = date(2026, 6, 30)

conn = psycopg2.connect(os.getenv("NEON_DB_URL"))
cur  = conn.cursor()

def rand_date(start, end):
    return start + timedelta(days=random.randint(0, (end - start).days))

def rand_phone():
    return f"9{random.randint(100000000, 999999999)}"

# ── REFERENCE DATA ─────────────────────────────────────────────────────────────
FABRIC_SUPPLIER_IDS    = [1, 3, 4, 9]
ACCESSORY_SUPPLIER_IDS = [2, 5, 6, 8]
PRODUCT_IDS            = list(range(1, 12))

FABRIC_TYPES   = ["Cotton", "Polyester", "Silk", "Linen", "Denim", "Rayon"]
COMPOSITIONS   = ["100% Cotton", "60% Cotton 40% Polyester", "100% Polyester", "80% Viscose 20% Nylon"]
FABRIC_COLORS  = ["#FFFFFF", "#000000", "#1E90FF", "#FF6347", "#228B22", "#FFD700"]
PANTONE_CODES  = ["PMS 100 C", "PMS 200 C", "PMS 300 C", "PMS 400 C", "PMS 500 C"]
WASH_TYPES     = ["Stone Wash", "Enzyme Wash", "Acid Wash", "Sand Wash", None]
FIT_TYPES      = ["Regular", "Slim", "Relaxed", "Oversized"]
SLEEVE_TYPES   = ["Full Sleeve", "Half Sleeve", "Sleeveless", "3/4 Sleeve"]
NECK_TYPES     = ["Round Neck", "V-Neck", "Collar", "Mandarin"]
CLOSURE_TYPES  = ["Button", "Zipper", "Hook & Eye", "Open"]
PACKING_TYPES  = ["Standard", "Premium", "Export"]
COURIERS       = ["BlueDart", "Delhivery", "DTDC", "FedEx", "Shiprocket"]
CITIES         = ["Mumbai", "Delhi", "Bengaluru", "Jaipur", "Surat", "Ahmedabad", "Kolkata", "Chennai"]
STATES         = {"Mumbai": "Maharashtra", "Delhi": "Delhi", "Bengaluru": "Karnataka",
                  "Jaipur": "Rajasthan", "Surat": "Gujarat", "Ahmedabad": "Gujarat",
                  "Kolkata": "West Bengal", "Chennai": "Tamil Nadu"}
PINCODES       = {"Mumbai": "400001", "Delhi": "110001", "Bengaluru": "560001",
                  "Jaipur": "302001", "Surat": "395001", "Ahmedabad": "380001",
                  "Kolkata": "700001", "Chennai": "600001"}
TAILORS        = ["Rahul Sharma", "Pooja Rani", "Vikas Rawat"]
QC_INSPECTORS  = ["Manoj Kumar", "Meena Kumari"]


# ── CUSTOMERS ──────────────────────────────────────────────────────────────────
CUSTOMERS_RAW = [
    ("Arya Fashion House",    "Priya Arya",       "Retailer"),
    ("Trendz Boutique",       "Sanjay Mehta",     "Retailer"),
    ("Style India Exports",   "Ravi Kumar",       "Exporter"),
    ("Meena Collections",     "Meena Patel",      "Wholesaler"),
    ("Kapoor Garments",       "Amit Kapoor",      "Manufacturer"),
    ("Fab Looms Pvt Ltd",     "Deepak Loom",      "Exporter"),
    ("Urban Threads",         "Neha Sharma",      "Retailer"),
    ("Desi Couture",          "Asha Rani",        "Retailer"),
    ("Bharat Textiles",       "Suresh Bharat",    "Wholesaler"),
    ("Classic Wear Co.",      "Vijay Classic",    "Retailer"),
    ("Saree Palace",          "Anita Devi",       "Retailer"),
    ("Cotton Comfort",        "Rohit Cotton",     "Retailer"),
    ("Elite Garments",        "Pooja Elite",      "Exporter"),
    ("Sunrise Fashion",       "Manoj Sunrise",    "Retailer"),
    ("Threads & Needles",     "Sunita Threads",   "Retailer"),
    ("Rajwada Collections",   "Rajesh Rajwada",   "Wholesaler"),
    ("Silk Route Pvt Ltd",    "Kavita Silk",      "Exporter"),
    ("Modern Apparel",        "Anil Modern",      "Retailer"),
    ("Heritage Handlooms",    "Geeta Heritage",   "Retailer"),
    ("Fusion Wear Studio",    "Vivek Fusion",     "Retailer"),
    ("Pink Peacock Fashion",  "Rekha Pink",       "Retailer"),
    ("Northern Knits",        "Harpreet North",   "Wholesaler"),
]

def insert_customers():
    ids = []
    for name, contact, category in CUSTOMERS_RAW:
        city  = random.choice(CITIES)
        state = STATES[city]
        pin   = PINCODES[city]
        gst   = (f"{random.randint(10,35)}AABC{name[:2].upper()}{random.randint(1000,9999)}N1Z{random.randint(1,9)}"
                 if random.random() > 0.3 else None)
        cur.execute("""
            INSERT INTO customers (
                customer_name, contact_person, phone_number, gst_number, customer_category,
                billing_address, billing_city, billing_state, billing_pincode, billing_country,
                shipping_address, shipping_city, shipping_state, shipping_pincode, shipping_country,
                delivery_contact_person, delivery_phone_number
            ) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
            RETURNING customer_id
        """, (
            name, contact, rand_phone(), gst, category,
            f"{random.randint(1,99)} Commercial Area", city, state, pin, "India",
            f"{random.randint(1,99)} Warehouse Zone",  city, state, pin, "India",
            contact, rand_phone()
        ))
        ids.append(cur.fetchone()[0])
    return ids


# ── ORDER HELPERS ──────────────────────────────────────────────────────────────
def get_stage(order_date, is_delayed=False):
    if is_delayed:
        return "delayed"
    d = order_date.day
    if d <= 7:   return "delivered"
    if d <= 14:  return "qc_packing"
    if d <= 21:  return "in_production"
    return "new"

def order_statuses(stage):
    return {
        "delivered":     ("Closed",       "Paid",    "Completed",   "Passed",      "Dispatched",     "Delivered"),
        "delayed":       ("In Progress",  "Partial", "Completed",   "Passed",      "Dispatched",     "Delayed"),
        "qc_packing":    ("In Progress",  "Advance", "Completed",   "In Progress", "Not Dispatched", "Not Delivered"),
        "in_production": ("In Progress",  "Advance", "In Progress", "Pending",     "Not Dispatched", "Not Delivered"),
        "new":           ("New",          "Pending", "Not Started", "Pending",     "Not Dispatched", "Not Delivered"),
    }[stage]

def insert_order(customer_id, product_id, order_date, stage):
    qty = random.randint(50, 300)
    os_, ps, prs, qcs, ds, dvs = order_statuses(stage)
    completion = order_date + timedelta(days=random.randint(14, 25)) if stage in ("delivered", "delayed") else None
    closed_by  = "Ramesh Gupta" if stage == "delivered" else None
    cur.execute("""
        INSERT INTO orders (
            order_date, order_type, order_source, priority,
            customer_id, product_id, total_quantity,
            order_status, payment_status, production_status,
            qc_status, dispatch_status, delivery_status,
            completion_date, closed_by
        ) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
        RETURNING order_id
    """, (
        order_date,
        random.choice(["Bulk", "Sample", "Repeat"]),
        random.choice(["WhatsApp", "Email", "Phone", "Walk-in"]),
        random.choice(["Normal", "Urgent", "Low"]),
        customer_id, product_id, qty,
        os_, ps, prs, qcs, ds, dvs,
        completion, closed_by
    ))
    return cur.fetchone()[0], qty

def insert_order_sizes(order_id, total_qty):
    s  = random.randint(total_qty // 6, total_qty // 4)
    m  = random.randint(total_qty // 5, total_qty // 3)
    l  = random.randint(total_qty // 6, total_qty // 4)
    xl = max(0, total_qty - s - m - l)
    cur.execute("""
        INSERT INTO order_sizes (order_id, size_chart_used, s_qty, m_qty, l_qty, xl_qty)
        VALUES (%s,%s,%s,%s,%s,%s)
    """, (order_id, "Indian Standard", s, m, l, xl))

def insert_garment_spec(order_id):
    cur.execute("""
        INSERT INTO garment_spec (
            order_id, fabric_type, fabric_composition, fabric_supplier_id,
            fabric_lot_number, gsm, fabric_color_code, pantone_code,
            wash_type, fit, sleeve_type, neck_type, closure_type
        ) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
    """, (
        order_id,
        random.choice(FABRIC_TYPES), random.choice(COMPOSITIONS),
        random.choice(FABRIC_SUPPLIER_IDS),
        f"LOT-{random.randint(1000,9999)}",
        random.randint(140, 280),
        random.choice(FABRIC_COLORS), random.choice(PANTONE_CODES),
        random.choice(WASH_TYPES),
        random.choice(FIT_TYPES), random.choice(SLEEVE_TYPES),
        random.choice(NECK_TYPES), random.choice(CLOSURE_TYPES)
    ))

def insert_customization(order_id):
    printing   = random.random() > 0.5
    embroidery = random.random() > 0.6
    cur.execute("""
        INSERT INTO customization (
            order_id, printing_required, print_method, print_location,
            embroidery_required, embroidery_location, applique, heat_transfer
        ) VALUES (%s,%s,%s,%s,%s,%s,%s,%s)
    """, (
        order_id, printing,
        random.choice(["Screen Print", "DTG", "Sublimation"]) if printing else None,
        random.choice(["Front Chest", "Back", "Sleeve"])       if printing else None,
        embroidery,
        random.choice(["Left Chest", "Back Neck", "Cuff"])     if embroidery else None,
        random.random() > 0.8, random.random() > 0.8
    ))

def insert_branding(order_id):
    cur.execute("""
        INSERT INTO branding (
            order_id, brand_label, neck_label, woven_label,
            size_label, care_label, hang_tag, barcode, sticker, custom_packaging
        ) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
    """, (
        order_id, True, True, random.random() > 0.4,
        True, True, random.random() > 0.3,
        f"BAR{random.randint(100000,999999)}",
        random.random() > 0.6, random.random() > 0.5
    ))

def insert_accessories(order_id):
    for acc in random.sample(["Buttons", "Zippers", "Elastic", "Lace Trim", "Thread"], k=random.randint(1, 3)):
        cur.execute("""
            INSERT INTO order_accessories (order_id, accessory_type, quantity_required)
            VALUES (%s,%s,%s)
        """, (order_id, acc, random.randint(50, 500)))

def insert_pricing(order_id, total_qty):
    unit_price   = round(random.uniform(150, 600), 2)
    fabric_cost  = round(unit_price * 0.35 * total_qty, 2)
    stitch_cost  = round(unit_price * 0.25 * total_qty, 2)
    packing_cost = round(random.uniform(2, 5) * total_qty, 2)
    shipping     = round(random.uniform(500, 2000), 2)
    discount     = round(random.uniform(0, 0.05) * unit_price * total_qty, 2)
    gst          = 5.0
    subtotal     = round(unit_price * total_qty + packing_cost + shipping - discount, 2)
    tax          = round(subtotal * gst / 100, 2)
    total        = round(subtotal + tax, 2)
    cur.execute("""
        INSERT INTO pricing (
            order_id, unit_price, fabric_cost, stitching_cost, packing_cost,
            shipping_charges, discount, gst_percent, tax_amount, total_amount
        ) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
    """, (order_id, unit_price, fabric_cost, stitch_cost, packing_cost, shipping, discount, gst, tax, total))
    return total

def insert_inventory_check(order_id):
    available = round(random.uniform(100, 500), 2)
    issued    = round(available * random.uniform(0.7, 1.0), 2)
    status    = random.choice(["Sufficient", "Partial", "Insufficient"])
    cur.execute("""
        INSERT INTO order_inventory_check (
            order_id, fabric_available, fabric_issued, fabric_balance, stock_status
        ) VALUES (%s,%s,%s,%s,%s)
    """, (order_id, available, issued, round(available - issued, 2), status))
    return status

def insert_purchase_order(order_id):
    supplier = random.choice(FABRIC_SUPPLIER_IDS + ACCESSORY_SUPPLIER_IDS)
    qty      = round(random.uniform(50, 300), 2)
    price    = round(random.uniform(50, 200), 2)
    cur.execute("""
        INSERT INTO purchase_orders (
            order_id, supplier_id, material_type, quantity,
            unit_price, total_cost, po_status, owner_approved
        ) VALUES (%s,%s,%s,%s,%s,%s,%s,%s)
    """, (
        order_id, supplier,
        random.choice(["Fabric", "Accessories"]),
        qty, price, round(qty * price, 2),
        random.choice(["Approved", "Ordered", "Received"]),
        True
    ))

def insert_production(order_id, order_date, stage):
    cut_start    = order_date + timedelta(days=2)
    cut_done     = cut_start  + timedelta(days=2)
    stitch_start = cut_done   + timedelta(days=1)
    stitch_done  = stitch_start + timedelta(days=random.randint(3, 6))
    finish_date  = stitch_done  + timedelta(days=1)
    packing_date = finish_date  + timedelta(days=1) if stage in ("qc_packing", "delivered", "delayed") else None
    cur.execute("""
        INSERT INTO production_tracking (
            order_id, production_order_number, factory_name, production_unit,
            cutting_start_date, cutting_complete_date,
            stitching_start_date, stitching_complete_date,
            finishing_date, packing_date
        ) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
    """, (
        order_id, f"PO-{random.randint(1000,9999)}", "My CEO Factory",
        random.choice(["Unit A", "Unit B"]),
        cut_start, cut_done, stitch_start, stitch_done, finish_date, packing_date
    ))

def insert_qc(order_id, order_date):
    defects = random.randint(0, 5)
    cur.execute("""
        INSERT INTO quality_control (
            order_id, qc_date, qc_inspector, defect_count, rework_required, final_approval
        ) VALUES (%s,%s,%s,%s,%s,%s)
    """, (
        order_id,
        order_date + timedelta(days=random.randint(10, 15)),
        random.choice(QC_INSPECTORS),
        defects, defects > 3, defects <= 3
    ))

def insert_packaging(order_id, total_qty):
    carton_count = max(1, total_qty // random.randint(20, 50))
    cur.execute("""
        INSERT INTO packaging (
            order_id, packing_type, polybag_required, box_required,
            carton_size, carton_count, pieces_per_carton
        ) VALUES (%s,%s,%s,%s,%s,%s,%s)
    """, (
        order_id, random.choice(PACKING_TYPES), True, random.random() > 0.4,
        random.choice(["Small", "Medium", "Large"]),
        carton_count, total_qty // max(1, carton_count)
    ))

def insert_delivery(order_id, order_date, stage):
    dispatch  = order_date + timedelta(days=random.randint(10, 14))
    expected  = dispatch   + timedelta(days=random.randint(2, 5))
    delivered = dispatch   + timedelta(days=random.randint(1, 4)) if stage == "delivered" else None
    cur.execute("""
        INSERT INTO delivery (
            order_id, expected_delivery_date, dispatch_date, delivery_date,
            courier_name, tracking_number
        ) VALUES (%s,%s,%s,%s,%s,%s)
    """, (
        order_id, expected, dispatch, delivered,
        random.choice(COURIERS),
        f"TRK{random.randint(100000000, 999999999)}"
    ))

def insert_payment(order_id, total_amount, order_date, stage):
    advance  = round(total_amount * random.uniform(0.3, 0.5), 2)
    balance  = round(total_amount - advance, 2)
    p_status = {"delivered": "Paid", "delayed": "Partial", "qc_packing": "Partial"}.get(stage, "Pending")
    cur.execute("""
        INSERT INTO payments (
            order_id, advance_amount, advance_date, payment_method,
            payment_status, balance_amount, due_date, invoice_number, invoice_date
        ) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)
    """, (
        order_id, advance,
        order_date + timedelta(days=1),
        random.choice(["NEFT", "RTGS", "UPI", "Cheque"]),
        p_status,
        0 if p_status == "Paid" else balance,
        order_date + timedelta(days=random.randint(20, 30)),
        f"INV-2026-{random.randint(1000,9999)}",
        order_date + timedelta(days=1)
    ))

def insert_internal_tracking(order_id):
    cur.execute("""
        INSERT INTO internal_tracking (
            order_id, assigned_supervisor, assigned_tailor, assigned_qc
        ) VALUES (%s,%s,%s,%s)
    """, (order_id, "Ramesh Gupta", random.choice(TAILORS), random.choice(QC_INSPECTORS)))


# ── MAIN ───────────────────────────────────────────────────────────────────────
try:
    # Step 1: Customers
    customer_ids = insert_customers()
    conn.commit()
    print(f"Customers inserted: {len(customer_ids)}")

    # Step 2: Orders distributed across June 2026
    # Week 1 (8 orders) → delivered, except index 4 → delayed
    # Week 2 (7 orders) → qc_packing
    # Week 3 (7 orders) → in_production
    # Week 4 (6 orders) → new
    order_schedule = (
        [(rand_date(date(2026,6,1),  date(2026,6,7)),  i == 4) for i in range(8)] +
        [(rand_date(date(2026,6,8),  date(2026,6,14)), False)  for _ in range(7)] +
        [(rand_date(date(2026,6,15), date(2026,6,21)), False)  for _ in range(7)] +
        [(rand_date(date(2026,6,22), date(2026,6,30)), False)  for _ in range(6)]
    )

    counts = {"delivered": 0, "delayed": 0, "qc_packing": 0, "in_production": 0, "new": 0}

    for order_date, is_delayed in order_schedule:
        stage       = get_stage(order_date, is_delayed)
        customer_id = random.choice(customer_ids)
        product_id  = random.choice(PRODUCT_IDS)

        order_id, total_qty = insert_order(customer_id, product_id, order_date, stage)

        # Every order
        insert_order_sizes(order_id, total_qty)
        insert_garment_spec(order_id)
        insert_customization(order_id)
        insert_branding(order_id)
        insert_accessories(order_id)
        total_amount = insert_pricing(order_id, total_qty)
        insert_internal_tracking(order_id)

        # In production and beyond
        if stage in ("in_production", "qc_packing", "delivered", "delayed"):
            stock_status = insert_inventory_check(order_id)
            if stock_status in ("Partial", "Insufficient"):
                insert_purchase_order(order_id)
            insert_production(order_id, order_date, stage)

        # QC/Packing and beyond
        if stage in ("qc_packing", "delivered", "delayed"):
            insert_qc(order_id, order_date)
            insert_packaging(order_id, total_qty)

        # Delivery
        if stage in ("delivered", "delayed"):
            insert_delivery(order_id, order_date, stage)

        # Payments — all orders
        insert_payment(order_id, total_amount, order_date, stage)

        counts[stage] += 1

    conn.commit()
    print(f"Orders inserted: {sum(counts.values())}")
    for stage, n in counts.items():
        print(f"  {stage:<15}: {n}")
    print("\nMonthly seed complete.")

except Exception as e:
    conn.rollback()
    print("Error:", e)
    raise
finally:
    cur.close()
    conn.close()

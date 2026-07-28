import streamlit as st
import psycopg2
from dotenv import load_dotenv
import os

load_dotenv()

def get_connection():
    return psycopg2.connect(os.getenv("NEON_DB_URL"))

st.set_page_config(page_title="My CEO — New Order", layout="centered")
st.title("New Order Entry")

# ============================================
# SESSION STATE INIT
# ============================================
if "step" not in st.session_state:
    st.session_state.step = 1
if "order_data" not in st.session_state:
    st.session_state.order_data = {}

# ============================================
# STEP 1: CUSTOMER
# ============================================
if st.session_state.step == 1:
    st.header("Step 1: Customer")
    customer_mode = st.radio("Customer type", ["Search Existing", "New Customer"])

    if customer_mode == "Search Existing":
        search_term = st.text_input("Search customer by name")
        selected_customer_id = None

        if search_term:
            conn = get_connection()
            cur = conn.cursor()
            cur.execute("""
                SELECT customer_id, customer_name FROM customers
                WHERE customer_name ILIKE %s
            """, (f"%{search_term}%",))
            results = cur.fetchall()
            cur.close()
            conn.close()

            if results:
                options = {f"{name} (ID: {cid})": cid for cid, name in results}
                choice = st.selectbox("Matching customers", list(options.keys()))
                selected_customer_id = options[choice]
            else:
                st.warning("No matching customers found.")

        if st.button("Next", key="next1_existing"):
            if selected_customer_id:
                st.session_state.order_data["customer_id"] = selected_customer_id
                st.session_state.step = 2
                st.rerun()
            else:
                st.error("Please select a customer first.")

    else:  # New Customer
        new_name = st.text_input("Customer Name")
        new_phone = st.text_input("Phone Number")
        new_email = st.text_input("Email (optional)")
        new_category = st.selectbox("Customer Category", ["Retail", "Dealer", "School", "Hospital", "Other"])

        if st.button("Next", key="next1_new"):
            if new_name and new_phone:
                conn = get_connection()
                cur = conn.cursor()
                cur.execute("""
                    INSERT INTO customers (customer_name, phone_number, email, customer_category)
                    VALUES (%s, %s, %s, %s)
                    RETURNING customer_id
                """, (new_name, new_phone, new_email, new_category))
                new_id = cur.fetchone()[0]
                conn.commit()
                cur.close()
                conn.close()

                st.session_state.order_data["customer_id"] = new_id
                st.session_state.step = 2
                st.rerun()
            else:
                st.error("Name and phone number are required.")

# ============================================
# STEP 2: PRODUCT & SIZES
# ============================================
elif st.session_state.step == 2:
    st.header("Step 2: Product & Sizes")

    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT product_id, product_name FROM products ORDER BY product_name")
    products = cur.fetchall()
    cur.close()
    conn.close()

    product_options = {name: pid for pid, name in products}
    selected_product = st.selectbox("Product", list(product_options.keys()))

    order_type = st.selectbox("Order Type", ["Retail", "Bulk", "Wholesale", "Export"])
    order_source = st.selectbox("Order Source", ["Website", "WhatsApp", "Walk-in", "Distributor", "Marketplace"])
    priority = st.selectbox("Priority", ["Normal", "Urgent"])

    st.subheader("Size Breakdown")
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        s_qty = st.number_input("S", min_value=0, value=0)
        m_qty = st.number_input("M", min_value=0, value=0)
    with col2:
        l_qty = st.number_input("L", min_value=0, value=0)
        xl_qty = st.number_input("XL", min_value=0, value=0)
    with col3:
        x2l_qty = st.number_input("2XL", min_value=0, value=0)
        x3l_qty = st.number_input("3XL", min_value=0, value=0)
    with col4:
        xs_qty = st.number_input("XS", min_value=0, value=0)

    total_qty = xs_qty + s_qty + m_qty + l_qty + xl_qty + x2l_qty + x3l_qty
    st.write(f"**Total Quantity: {total_qty}**")

    col_back, col_next = st.columns(2)
    with col_back:
        if st.button("Back"):
            st.session_state.step = 1
            st.rerun()
    with col_next:
        if st.button("Next", key="next2"):
            if total_qty > 0:
                st.session_state.order_data.update({
                    "product_id": product_options[selected_product],
                    "order_type": order_type,
                    "order_source": order_source,
                    "priority": priority,
                    "total_quantity": total_qty,
                    "sizes": {
                        "xs_qty": xs_qty, "s_qty": s_qty, "m_qty": m_qty,
                        "l_qty": l_qty, "xl_qty": xl_qty,
                        "x2l_qty": x2l_qty, "x3l_qty": x3l_qty
                    }
                })
                st.session_state.step = 3
                st.rerun()
            else:
                st.error("Total quantity must be greater than 0.")

# ============================================
# STEP 3: GARMENT SPEC & ACCESSORIES
# ============================================
elif st.session_state.step == 3:
    st.header("Step 3: Garment Specification")

    fabric_type = st.text_input("Fabric Type", value="Cotton")
    gsm = st.number_input("GSM", min_value=0, value=180)
    fabric_color = st.text_input("Fabric Color Code")
    fit = st.selectbox("Fit", ["Regular", "Slim", "Loose"])
    sleeve_type = st.selectbox("Sleeve Type", ["Half Sleeve", "Full Sleeve", "Sleeveless"])
    neck_type = st.selectbox("Neck Type", ["Round", "Collar", "V-Neck"])

    st.subheader("Accessories Needed")
    buttons_qty = st.number_input("Buttons", min_value=0, value=0)
    zippers_qty = st.number_input("Zippers", min_value=0, value=0)

    col_back, col_next = st.columns(2)
    with col_back:
        if st.button("Back"):
            st.session_state.step = 2
            st.rerun()
    with col_next:
        if st.button("Review Order"):
            st.session_state.order_data.update({
                "garment_spec": {
                    "fabric_type": fabric_type, "gsm": gsm,
                    "fabric_color_code": fabric_color, "fit": fit,
                    "sleeve_type": sleeve_type, "neck_type": neck_type
                },
                "accessories": {
                    "buttons": buttons_qty, "zippers": zippers_qty
                }
            })
            st.session_state.step = 4
            st.rerun()

# ============================================
# STEP 4: REVIEW & SUBMIT
# ============================================
elif st.session_state.step == 4:
    st.header("Step 4: Review & Submit")
    st.json(st.session_state.order_data)

    col_back, col_submit = st.columns(2)
    with col_back:
        if st.button("Back"):
            st.session_state.step = 3
            st.rerun()
    with col_submit:
        if st.button("Submit Order"):
            data = st.session_state.order_data
            conn = get_connection()
            cur = conn.cursor()

            cur.execute("""
                INSERT INTO orders (order_type, order_source, priority, customer_id,
                                     product_id, total_quantity, order_status, payment_status)
                VALUES (%s, %s, %s, %s, %s, %s, 'New', 'Pending')
                RETURNING order_id
            """, (data["order_type"], data["order_source"], data["priority"],
                  data["customer_id"], data["product_id"], data["total_quantity"]))
            order_id = cur.fetchone()[0]

            s = data["sizes"]
            cur.execute("""
                INSERT INTO order_sizes (order_id, xs_qty, s_qty, m_qty, l_qty, xl_qty, x2l_qty, x3l_qty)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            """, (order_id, s["xs_qty"], s["s_qty"], s["m_qty"], s["l_qty"],
                  s["xl_qty"], s["x2l_qty"], s["x3l_qty"]))

            g = data["garment_spec"]
            cur.execute("""
                INSERT INTO garment_spec (order_id, fabric_type, gsm, fabric_color_code, fit, sleeve_type, neck_type)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
            """, (order_id, g["fabric_type"], g["gsm"], g["fabric_color_code"],
                  g["fit"], g["sleeve_type"], g["neck_type"]))

            acc = data["accessories"]
            if acc["buttons"] > 0:
                cur.execute("""
                    INSERT INTO order_accessories (order_id, accessory_type, quantity_required)
                    VALUES (%s, 'Buttons', %s)
                """, (order_id, acc["buttons"]))
            if acc["zippers"] > 0:
                cur.execute("""
                    INSERT INTO order_accessories (order_id, accessory_type, quantity_required)
                    VALUES (%s, 'Zippers', %s)
                """, (order_id, acc["zippers"]))

            conn.commit()
            cur.close()
            conn.close()

            st.success(f"✅ Order #{order_id} created successfully!")
            st.session_state.step = 1
            st.session_state.order_data = {}

            if st.button("Create Another Order"):
                st.rerun()
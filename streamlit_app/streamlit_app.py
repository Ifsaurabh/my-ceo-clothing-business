import os
import psycopg2
import streamlit as st
from dotenv import load_dotenv

load_dotenv()

st.set_page_config(page_title="My CEO — Order Intake", layout="centered")
st.title("My CEO")
st.subheader("New Order Intake")


def get_conn():
    return psycopg2.connect(os.getenv("NEON_DB_URL"))


@st.cache_data
def load_customers():
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT customer_id, customer_name FROM customers ORDER BY customer_name")
    rows = cur.fetchall()
    conn.close()
    return rows


@st.cache_data
def load_products():
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT product_id, product_name FROM products ORDER BY product_name")
    rows = cur.fetchall()
    conn.close()
    return rows


customers = load_customers()
products  = load_products()

customer_map = {name: cid for cid, name in customers}
product_map  = {name: pid for pid, name in products}

with st.form("order_form"):
    customer_name  = st.selectbox("Customer",     list(customer_map.keys()))
    product_name   = st.selectbox("Product",      list(product_map.keys()))
    total_quantity = st.number_input("Total Quantity", min_value=1, step=1, value=100)
    order_type     = st.selectbox("Order Type",   ["Bulk", "Sample", "Repeat"])
    order_source   = st.selectbox("Order Source", ["WhatsApp", "Email", "Phone", "Walk-in"])
    priority       = st.selectbox("Priority",     ["Normal", "Urgent", "Low"])

    submitted = st.form_submit_button("Submit Order", use_container_width=True)

if submitted:
    try:
        conn = get_conn()
        cur  = conn.cursor()
        cur.execute("""
            INSERT INTO orders
                (customer_id, product_id, total_quantity, order_type, order_source, priority)
            VALUES (%s, %s, %s, %s, %s, %s)
            RETURNING order_id, order_date
        """, (
            customer_map[customer_name],
            product_map[product_name],
            int(total_quantity),
            order_type,
            order_source,
            priority
        ))
        order_id, order_date = cur.fetchone()
        conn.commit()
        conn.close()

        st.success(f"Order #{order_id} created successfully.")
        st.markdown(f"""
        | Field | Value |
        |---|---|
        | Customer | {customer_name} |
        | Product | {product_name} |
        | Quantity | {int(total_quantity)} pcs |
        | Type | {order_type} |
        | Source | {order_source} |
        | Priority | {priority} |
        | Date | {order_date} |
        | Status | New |
        | Payment | Pending |
        """)

    except Exception as e:
        st.error(f"Failed to submit order: {e}")

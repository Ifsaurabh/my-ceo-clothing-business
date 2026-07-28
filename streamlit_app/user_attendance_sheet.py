import streamlit as st
import psycopg2
from dotenv import load_dotenv
import os
import pandas as pd
from datetime import date, time

load_dotenv()

def get_connection():
    return psycopg2.connect(os.getenv("NEON_DB_URL"))

st.set_page_config(page_title="My CEO — Attendance Entry", layout="centered")
st.title("Daily Attendance Entry")

# Fetch active employees
conn = get_connection()
cur = conn.cursor()
cur.execute("""
    SELECT employee_id, employee_name, job_role 
    FROM employees 
    WHERE is_active = TRUE 
    ORDER BY employee_name
""")
employees = cur.fetchall()
cur.close()
conn.close()

if not employees:
    st.error("No active employees found in the database.")
    st.stop()

employee_options = {f"{name} ({role})": (eid, name) for eid, name, role in employees}

# Fetch active orders
conn = get_connection()
cur = conn.cursor()
cur.execute("""
    SELECT order_id, total_quantity 
    FROM orders 
    WHERE order_status NOT IN ('Delivered', 'Closed')
    ORDER BY order_id DESC
""")
active_orders = cur.fetchall()
cur.close()
conn.close()

order_options = {"None (no specific order)": None}
order_options.update({f"Order #{oid} (target: {qty})": oid for oid, qty in active_orders})

# Form
st.header("Entry Details")

report_date = st.date_input("Date", value=date.today())

selected_employee = st.selectbox("Employee", list(employee_options.keys()))
employee_id, employee_name = employee_options[selected_employee]

selected_order_label = st.selectbox("Order (which order are these pieces for?)", list(order_options.keys()))
selected_order_id = order_options[selected_order_label]

col1, col2 = st.columns(2)
with col1:
    log_in_time = st.time_input("Log In Time", value=time(9, 0))
with col2:
    log_out_time = st.time_input("Log Out Time", value=time(18, 0))

pieces_completed = st.number_input("Pieces Completed", min_value=0, value=0)
supervisor_name = st.text_input("Supervisor Name", value="Ramesh Gupta")

was_absent = st.checkbox("Mark as Absent (no login/logout today)")

# Submit
if st.button("Submit Attendance"):
    conn = get_connection()
    cur = conn.cursor()

    try:
        if was_absent:
            cur.execute("""
                INSERT INTO daily_attendance (employee_id, report_date, order_id, log_in_time, 
                                                log_out_time, pieces_completed, supervisor_name)
                VALUES (%s, %s, %s, NULL, NULL, 0, %s)
                ON CONFLICT (employee_id, report_date) 
                DO UPDATE SET order_id = EXCLUDED.order_id, log_in_time = NULL, log_out_time = NULL, 
                              pieces_completed = 0, supervisor_name = EXCLUDED.supervisor_name
            """, (employee_id, report_date, selected_order_id, supervisor_name))
        else:
            cur.execute("""
                INSERT INTO daily_attendance (employee_id, report_date, order_id, log_in_time, 
                                                log_out_time, pieces_completed, supervisor_name)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
                ON CONFLICT (employee_id, report_date) 
                DO UPDATE SET order_id = EXCLUDED.order_id,
                              log_in_time = EXCLUDED.log_in_time, 
                              log_out_time = EXCLUDED.log_out_time,
                              pieces_completed = EXCLUDED.pieces_completed,
                              supervisor_name = EXCLUDED.supervisor_name
            """, (employee_id, report_date, selected_order_id, log_in_time, log_out_time, 
                  pieces_completed, supervisor_name))

        conn.commit()
        st.success(f"✅ Attendance recorded for {employee_name} on {report_date}")

    except Exception as e:
        conn.rollback()
        st.error(f"❌ Failed to save: {e}")

    finally:
        cur.close()
        conn.close()

# View recent entries
st.divider()
st.subheader("Recent Entries")

conn = get_connection()
cur = conn.cursor()
cur.execute("""
    SELECT da.report_date, e.employee_name, da.order_id, da.log_in_time, da.log_out_time, 
           da.working_hours, da.pieces_completed
    FROM daily_attendance da
    JOIN employees e ON da.employee_id = e.employee_id
    ORDER BY da.report_date DESC, e.employee_name
    LIMIT 10
""")
recent = cur.fetchall()
cur.close()
conn.close()

if recent:
    df = pd.DataFrame(recent, columns=[
        "Date", "Employee", "Order ID", "Log In", "Log Out", "Working Hours", "Pieces Completed"
    ])
    st.dataframe(df, use_container_width=True)
else:
    st.info("No attendance records yet.")
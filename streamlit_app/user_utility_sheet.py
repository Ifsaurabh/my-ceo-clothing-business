import streamlit as st
import psycopg2
from dotenv import load_dotenv
import os
from datetime import date
import pandas as pd

load_dotenv()

def get_connection():
    return psycopg2.connect(os.getenv("NEON_DB_URL"))

st.set_page_config(page_title="My CEO — Utility Entry", layout="centered")
st.title("Daily Utility Entry")

# Fetch current rates (for reference + snapshotting)
conn = get_connection()
cur = conn.cursor()
cur.execute("""
    SELECT item_type, rate_value FROM rates
    WHERE effective_from <= CURRENT_DATE 
      AND (effective_to IS NULL OR effective_to >= CURRENT_DATE)
""")
rate_rows = cur.fetchall()
cur.close()
conn.close()

current_rates = {item_type: float(rate_value) for item_type, rate_value in rate_rows}

if not current_rates:
    st.error("No active rates found in the rates table.")
    st.stop()

st.caption(f"Current rates — Electricity: ₹{current_rates.get('electricity', 0)}/unit | "
           f"Water: ₹{current_rates.get('water', 0)}/unit | "
           f"Meals: ₹{current_rates.get('meals', 0)}/meal | "
           f"Misc: ₹{current_rates.get('misc', 0)}/unit")

# Form
st.header("Entry Details")

report_date = st.date_input("Date", value=date.today())

col1, col2 = st.columns(2)
with col1:
    electricity_units = st.number_input("Electricity Units", min_value=0.0, value=0.0, step=0.5)
    meals_count = st.number_input("Meals Count", min_value=0, value=0)
with col2:
    water_units = st.number_input("Water Units", min_value=0.0, value=0.0, step=1.0)
    misc_units = st.number_input("Misc Units", min_value=0.0, value=0.0, step=1.0)

recorded_by = st.text_input("Recorded By", value="Ramesh Gupta")

# Live cost preview (calculated in Python just for display — Postgres does the real calc)
preview_total = (
    electricity_units * current_rates.get('electricity', 0) +
    water_units * current_rates.get('water', 0) +
    meals_count * current_rates.get('meals', 0) +
    misc_units * current_rates.get('misc', 0)
)
st.write(f"**Estimated Total Cost: ₹{preview_total:.2f}**")

# Submit
if st.button("Submit Utility Reading"):
    conn = get_connection()
    cur = conn.cursor()

    try:
        cur.execute("""
            INSERT INTO daily_utility (report_date, electricity_units, water_units, meals_count, 
                                         misc_units, electricity_rate, water_rate, meals_rate, 
                                         misc_rate, recorded_by)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            ON CONFLICT (report_date) 
            DO UPDATE SET electricity_units = EXCLUDED.electricity_units,
                          water_units = EXCLUDED.water_units,
                          meals_count = EXCLUDED.meals_count,
                          misc_units = EXCLUDED.misc_units,
                          electricity_rate = EXCLUDED.electricity_rate,
                          water_rate = EXCLUDED.water_rate,
                          meals_rate = EXCLUDED.meals_rate,
                          misc_rate = EXCLUDED.misc_rate,
                          recorded_by = EXCLUDED.recorded_by
        """, (report_date, electricity_units, water_units, meals_count, misc_units,
              current_rates.get('electricity', 0), current_rates.get('water', 0),
              current_rates.get('meals', 0), current_rates.get('misc', 0), recorded_by))

        conn.commit()
        st.success(f"✅ Utility reading recorded for {report_date}")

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
    SELECT report_date, electricity_units, water_units, meals_count, misc_units, 
           total_cost, recorded_by
    FROM daily_utility
    ORDER BY report_date DESC
    LIMIT 10
""")
recent = cur.fetchall()
cur.close()
conn.close()

if recent:
    df = pd.DataFrame(recent, columns=[
        "Date", "Electricity Units", "Water Units", "Meals Count", 
        "Misc Units", "Total Cost", "Recorded By"
    ])
    st.dataframe(df, use_container_width=True)
else:
    st.info("No utility records yet.")
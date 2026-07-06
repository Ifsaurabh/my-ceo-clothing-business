"""
Reads daily attendance and utility data from Google Sheets,
validates each row, and inserts valid rows into Neon Postgres.

This is not throwaway seed code — it becomes the real
Attendance Agent + Utility Agent logic in production.

Run from project root: python input_database/seed_and_sync_daily_data.py
"""

import os
import gspread
import psycopg2
from dotenv import load_dotenv
from google.oauth2.service_account import Credentials

load_dotenv()

ATTENDANCE_SHEET_ID = "1UmI63LHLnTZGP4jDLqqobqOKlN3XhGkZtjqwIPeSv6w"
UTILITY_SHEET_ID    = "1JwuH_yzNFqW6vAeTqyBRiMTny8O6BXO_BcSPyqAITF8"
KEY_PATH            = "input_database/gcp_service_account_key.json"

SCOPES = ["https://www.googleapis.com/auth/spreadsheets"]
creds  = Credentials.from_service_account_file(KEY_PATH, scopes=SCOPES)
gc     = gspread.authorize(creds)

conn = psycopg2.connect(os.getenv("NEON_DB_URL"))
cur  = conn.cursor()


def log_error(agent_name, error_type, message):
    cur.execute(
        "INSERT INTO error_log (agent_name, error_type, error_message) VALUES (%s, %s, %s)",
        (agent_name, error_type, message)
    )
    print(f"  [SKIPPED] [{error_type}] {message}")


def get_rates():
    cur.execute("""
        SELECT item_type, rate_value FROM rates
        WHERE effective_to IS NULL OR effective_to >= CURRENT_DATE
    """)
    return {row[0]: row[1] for row in cur.fetchall()}


def sync_attendance():
    ws   = gc.open_by_key(ATTENDANCE_SHEET_ID).worksheet("Attendance_Production")
    rows = ws.get_all_records()

    inserted = skipped = 0

    for row in rows:
        date    = str(row.get("date", "")).strip()
        emp_id  = row.get("employee_id", "")
        log_in  = str(row.get("log_in_time", "")).strip()
        log_out = str(row.get("log_out_time", "")).strip()
        pieces  = row.get("pieces_completed", "")

        if not date or not emp_id:
            log_error("AttendanceAgent", "MISSING_KEY",
                      f"Missing date or employee_id — row: {row}")
            skipped += 1
            continue

        if not log_in:
            log_error("AttendanceAgent", "MISSING_LOGIN",
                      f"employee_id={emp_id} date={date}: log_in_time is blank")
            skipped += 1
            continue

        if not log_out:
            log_error("AttendanceAgent", "MISSING_LOGOUT",
                      f"employee_id={emp_id} date={date}: log_out_time is blank")
            skipped += 1
            continue

        try:
            cur.execute("""
                INSERT INTO daily_attendance
                    (employee_id, report_date, log_in_time, log_out_time, pieces_completed)
                VALUES (%s, %s, %s, %s, %s)
                ON CONFLICT (employee_id, report_date) DO NOTHING
            """, (
                int(emp_id), date, log_in, log_out,
                int(pieces) if pieces != "" else None
            ))
            inserted += 1
        except Exception as e:
            log_error("AttendanceAgent", "INSERT_ERROR",
                      f"employee_id={emp_id} date={date}: {e}")
            skipped += 1

    conn.commit()
    print(f"Attendance — inserted: {inserted}, skipped: {skipped}")


def sync_utility():
    rates = get_rates()
    ws    = gc.open_by_key(UTILITY_SHEET_ID).worksheet("Utility")
    rows  = ws.get_all_records()

    inserted = skipped = 0

    for row in rows:
        date        = str(row.get("date", "")).strip()
        elec_units  = row.get("electricity_units", "")
        water_units = row.get("water_units", "")
        meals_count = row.get("meals_count", "")
        misc_units  = row.get("misc_units", "")
        recorded_by = str(row.get("recorded_by", "")).strip()

        if not date:
            log_error("UtilityAgent", "MISSING_DATE", f"Row has no date: {row}")
            skipped += 1
            continue

        if elec_units == "" or water_units == "":
            log_error("UtilityAgent", "MISSING_UNITS",
                      f"date={date}: electricity_units or water_units is blank")
            skipped += 1
            continue

        try:
            cur.execute("""
                INSERT INTO daily_utility (
                    report_date,
                    electricity_units, water_units, meals_count, misc_units,
                    electricity_rate, water_rate, meals_rate, misc_rate,
                    recorded_by
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                ON CONFLICT (report_date) DO NOTHING
            """, (
                date,
                float(elec_units), float(water_units),
                int(meals_count) if meals_count != "" else None,
                float(misc_units) if misc_units != "" else None,
                rates.get("electricity"), rates.get("water"),
                rates.get("meals"), rates.get("misc"),
                recorded_by or None
            ))
            inserted += 1
        except Exception as e:
            log_error("UtilityAgent", "INSERT_ERROR", f"date={date}: {e}")
            skipped += 1

    conn.commit()
    print(f"Utility    — inserted: {inserted}, skipped: {skipped}")


try:
    print("Syncing attendance...")
    sync_attendance()
    print("Syncing utility...")
    sync_utility()
    print("\nSync complete.")
except Exception as e:
    conn.rollback()
    print("Fatal error:", e)
finally:
    cur.close()
    conn.close()

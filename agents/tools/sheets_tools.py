import gspread
from google.oauth2.service_account import Credentials
import os
from dotenv import load_dotenv

load_dotenv()

SCOPES = ["https://www.googleapis.com/auth/spreadsheets"]
ATTENDANCE_SHEET_ID = "1UmI63LHLnTZGP4jDLqqobqOKlN3XhGkZtjqwIPeSv6w"
UTILITY_SHEET_ID    = "1JwuH_yzNFqW6vAeTqyBRiMTny8O6BXO_BcSPyqAITF8"
KEY_PATH            = "input_database/gcp_service_account_key.json"

def get_sheets_client():
    creds  = Credentials.from_service_account_file(KEY_PATH, scopes=SCOPES)
    return gspread.authorize(creds)


def read_utility_sheet() -> list:
    """Read all rows from the Utility Google Sheet, returns as list of dicts."""
    client = get_sheets_client()
    sheet = client.open_by_key(UTILITY_SHEET_ID).sheet1
    return sheet.get_all_records()


def read_attendance_sheet() -> list:
    """Read all rows from the Utility Google Sheet, returns as list of dicts."""
    client = get_sheets_client()
    sheet = client.open_by_key(ATTENDANCE_SHEET_ID).sheet1
    return sheet.get_all_records()
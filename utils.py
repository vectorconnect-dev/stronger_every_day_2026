
import streamlit as st
from datetime import datetime, date, timedelta, time
import pandas as pd
import streamlit as st
import gspread
from oauth2client.service_account import ServiceAccountCredentials

def connect_to_sheet():
    creds = st.secrets["gcp_service_account"]
    scope = ["https://spreadsheets.google.com/feeds","https://www.googleapis.com/auth/drive"]
    credentials = ServiceAccountCredentials.from_json_keyfile_dict(creds, scope)
    client = gspread.authorize(credentials)

    sheet_id = st.secrets["app"]["spreadsheet_id"]
    return client.open_by_key(sheet_id)

REQUIRED_HEADERS = {

    "settings": ["Key", "Value"],

    "daily_entries": [
        "Date","Name","Protein","Veggies","Satiety","Sugar","Snacks",
        "Water","Steps","Sleep","Exercise","Status","Time"
    ],

    "weekly_weight": ["Week","Name","Weight"],

    "initial_final_tracker": ["Name","Phase","Timestamp"],

    "resources": ["Category","Title","Link","Added_By","Added_On"]
}


def safe_load_sheet(ws, sheet_name):
    sheet = ws[sheet_name]
    records = sheet.get_all_records()

    if not records:
        # No headers or empty → force restore headers
        sheet.clear()
        sheet.append_row(REQUIRED_HEADERS[sheet_name])
        return pd.DataFrame(columns=REQUIRED_HEADERS[sheet_name])

    df = pd.DataFrame(records)
    df.columns = df.columns.str.strip()

    # If headers corrupted or missing
    if set(REQUIRED_HEADERS[sheet_name]) - set(df.columns):
        sheet.clear()
        sheet.append_row(REQUIRED_HEADERS[sheet_name])
        return pd.DataFrame(columns=REQUIRED_HEADERS[sheet_name])

    return df


def get_program_dates(ws):
    settings_ws = ws["settings"]
    settings_df = pd.DataFrame(settings_ws.get_all_records())

    if settings_df.empty:
        return None, None

    start = settings_df.loc[settings_df["Key"] == "Program_Start", "Value"]
    end = settings_df.loc[settings_df["Key"] == "Program_End", "Value"]

    if start.empty or end.empty:
        return None, None

    return (
        pd.to_datetime(start.values[0]).date(),
        pd.to_datetime(end.values[0]).date()
    )


def get_program_week(today, program_start):
    """
    Returns the week number relative to the program start date.
    Week 1 starts from program_start.
    """
    delta_days = (today - program_start).days
    week_num = (delta_days // 7) + 1
    return week_num



def init_session():
    if "user" not in st.session_state: st.session_state.user=None
    if "role" not in st.session_state: st.session_state.role=None

def log_action(action, details):
    # Placeholder log function
    print(f"{datetime.now()} - {action}: {details}")

def is_daily_locked(entry_date):
    now = datetime.now()
    deadline = datetime.combine(entry_date + timedelta(days=1), time(12,0))
    return now > deadline

def is_tracker_open(today, initial_start, initial_end, final_start):
    if initial_start <= today <= initial_end:
        return "Initial"
    if today >= final_start:
        return "Final"
    return None



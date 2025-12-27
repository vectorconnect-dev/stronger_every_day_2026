
import streamlit as st
import gspread
from oauth2client.service_account import ServiceAccountCredentials

@st.cache_resource
def connect_sheets():
    scope = ["https://spreadsheets.google.com/feeds","https://www.googleapis.com/auth/drive"]
    creds = ServiceAccountCredentials.from_json_keyfile_name(
        "stronger-every-day-2026-1f2b721fcb41.json", scope)
    client = gspread.authorize(creds)
    sheet = client.open("Stronger_Every_Day_2026_DB")
    ws_dict = {}
    expected_ws = ["Users","Daily_Entries","Weekly_Weight","Login_Log","Activity_Log",
                   "Resources","Health_Markers","Settings","Initial_Final_Tracker","Settings_Change_Log"]
    for ws_name in expected_ws:
        try:
            ws_dict[ws_name.lower()] = sheet.worksheet(ws_name)
        except gspread.WorksheetNotFound:
            ws_dict[ws_name.lower()] = sheet.add_worksheet(title=ws_name, rows="100", cols="20")
    return ws_dict

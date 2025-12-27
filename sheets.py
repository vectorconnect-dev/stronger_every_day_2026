import streamlit as st
import gspread
from oauth2client.service_account import ServiceAccountCredentials

@st.cache_resource
def connect_sheets():

    scope = [
        "https://spreadsheets.google.com/feeds",
        "https://www.googleapis.com/auth/drive"
    ]

    # Load credentials from Streamlit Secrets
    creds_dict = st.secrets["gcp_service_account"]
    creds = ServiceAccountCredentials.from_json_keyfile_dict(creds_dict, scope)

    client = gspread.authorize(creds)

    # Load spreadsheet from Secrets
    sheet_name = st.secrets["app"]["spreadsheet_name"]
    sheet = client.open(sheet_name)

    ws_dict = {}
    expected_ws = [
        "Users","Daily_Entries","Weekly_Weight","Login_Log","Activity_Log",
        "Resources","Health_Markers","Settings","Initial_Final_Tracker","Settings_Change_Log"
    ]

    for ws_name in expected_ws:
        try:
            ws_dict[ws_name.lower()] = sheet.worksheet(ws_name)
        except gspread.WorksheetNotFound:
            ws_dict[ws_name.lower()] = sheet.add_worksheet(title=ws_name, rows="100", cols="20")

    return ws_dict

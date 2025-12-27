import streamlit as st
import pandas as pd
from datetime import date, datetime
from utils import get_program_dates

# -------------------------
# Helper: Program week
# -------------------------
def get_program_week(today, program_start):
    delta_days = (today - program_start).days
    return (delta_days // 7) + 1

def render(user, ws):
    st.header("⚖️ Weekly Weight Tracker")

    # -------------------------
    # Program Timeline
    # -------------------------
    program_start, program_end = get_program_dates(ws)
    if not program_start:
        st.warning("Program dates are not configured by Admin.")
        return

    today = date.today()
    week_num = get_program_week(today, program_start)

    week_start = program_start + pd.Timedelta(days=(week_num - 1) * 7)
    week_end = week_start + pd.Timedelta(days=6)

    st.info(f"🗓️ **Program Week {week_num}**  ({week_start} → {week_end})")

    # -------------------------
    # Load data
    # -------------------------
    weekly_ws = ws["weekly_weight"]
    df = pd.DataFrame(weekly_ws.get_all_records())

    if not df.empty:
        df.columns = df.columns.str.strip()
        df["Name"] = df["Name"].astype(str).str.strip()
        df["Week"] = df["Week"].astype(str).str.strip()
    else:
        df = pd.DataFrame(columns=["Week", "Name", "Weight", "Timestamp"])

    # -------------------------
    # Show previous weeks (read-only)
    # -------------------------
    user_history = df[df["Name"] == user].copy()
    if not user_history.empty:
        st.subheader("📜 Your Past Weekly Entries")
        st.dataframe(user_history.sort_values("Week"))

    # -------------------------
    # Check current week submission
    # -------------------------
    existing = df[(df["Name"] == user) & (df["Week"] == str(week_num))]

    if not existing.empty:
        st.success("You have already submitted this week’s weight ✅")
        st.dataframe(existing)
        return

    # -------------------------
    # Entry Form
    # -------------------------
    with st.form("weekly_weight_form"):
        weight_val = st.number_input("Current Weight (kg)", 30.0, 200.0, 70.0)
        submitted = st.form_submit_button("Save Weekly Weight")

    if submitted:
        weekly_ws.append_row([
            str(week_num),
            user,
            str(weight_val),
            datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        ])
        st.success("Weekly weight saved successfully 💪")
        st.rerun()

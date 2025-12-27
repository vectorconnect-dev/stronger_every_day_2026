import streamlit as st
import pandas as pd
from datetime import date, datetime, timedelta, time
from utils import is_daily_locked, get_program_dates, safe_load_sheet

# -------------------------
# Helper
# -------------------------
def explain(text):
    st.caption(text)

# -------------------------
# Main Render
# -------------------------
def render(user, ws):

    st.header("🏃 Daily Check-in")

    program_start, program_end = get_program_dates(ws)
    today = date.today()
    today_str = today.isoformat()

    st.markdown(f"### 🗓️ Logging for: **{today_str}**")

    # --- Load data safely
    daily_ws = ws["daily_entries"]
    df = safe_load_sheet(ws, "daily_entries")

    df["Name"] = df["Name"].astype(str)
    df["Date"] = df["Date"].astype(str)

    # --- Past history viewer
    with st.expander("📜 View Previous Check-ins"):
        if not df.empty:
            selected = st.date_input("Select Date", today)
            history = df[(df["Name"] == user) & (df["Date"] == selected.isoformat())]
            if history.empty:
                st.info("No entry for this date.")
            else:
                st.dataframe(history, use_container_width=True)
        else:
            st.info("No entries yet.")

    # --- Lock logic
    now = datetime.now()
    deadline = datetime.combine(today + timedelta(days=1), time(12,0))
    locked = now > deadline

    if locked:
        st.warning("Daily check-in is now closed for today 💙")
        return

    existing = df[(df["Name"] == user) & (df["Date"] == today_str)]
    row = existing.iloc[-1] if not existing.empty else {}

    if not existing.empty:
        st.info("You have already submitted today’s check-in. Review below.")

    # --- Auto fill missed
    all_users = df["Name"].unique().tolist() if not df.empty else [user]

    for check_day in pd.date_range(program_start, today - timedelta(days=1)):
        check_date = check_day.date().isoformat()

        for person in all_users:
            exists = df[(df["Name"] == person) & (df["Date"] == check_date)]
            if exists.empty:
                daily_ws.append_row([
                    check_date, person,
                    "Poor", "Poor", "Poor", "Poor", "OffPlan",
                    "<1L", "<5k", "<5h", "None", "Missed",
                    now.strftime("%H:%M:%S")
                ])

    # -------------------------
    # Form
    # -------------------------
    with st.form("daily_checkin_form"):

        protein = st.selectbox("Protein Intake", ["Poor","Moderate","Good"], index=["Poor","Moderate","Good"].index(row.get("Protein","Moderate")))
        explain("How well you met your protein target today.")

        veggies = st.selectbox("Vegetable Intake", ["Poor","Moderate","Good"], index=["Poor","Moderate","Good"].index(row.get("Veggies","Moderate")))
        explain("Quality and quantity of vegetables consumed.")

        satiety = st.selectbox("Satiety Level", ["Poor","Moderate","Good"], index=["Poor","Moderate","Good"].index(row.get("Satiety","Moderate")))
        explain("How satisfied you felt after meals.")

        sugar = st.selectbox("Sugar Control", ["Poor","Moderate","Good"], index=["Poor","Moderate","Good"].index(row.get("Sugar","Moderate")))
        explain("How well you avoided added sugars.")

        snacks = st.selectbox("Snacking", ["OnPlan","OffPlan"], index=["OnPlan","OffPlan"].index(row.get("Snacks","OnPlan")))
        explain("Did your snacks follow the program plan?")

        water = st.selectbox("Water Intake", ["<1L","1–1.5L","1.5–2L","2–3L",">3L"], index=["<1L","1–1.5L","1.5–2L","2–3L",">3L"].index(row.get("Water","1.5–2L")))
        explain("Approximate total water consumed today.")

        steps = st.selectbox("Steps", ["<5k","5–8k","8–10k",">10k"], index=["<5k","5–8k","8–10k",">10k"].index(row.get("Steps","8–10k")))
        explain("Total steps walked today.")

        sleep = st.selectbox("Sleep Duration", ["<5h","5–6h","6–7h","7–8h",">8h"], index=["<5h","5–6h","6–7h","7–8h",">8h"].index(row.get("Sleep","6–7h")))
        explain("Total hours slept last night.")

        exercise = st.selectbox("Exercise Duration", ["None","<30m","30–40m","40–60m",">60m"], index=["None","<30m","30–40m","40–60m",">60m"].index(row.get("Exercise","30–40m")))
        explain("Total planned exercise time today.")

        submit = st.form_submit_button("Save Daily Check-in")

    if submit:
        if not existing.empty:
            st.warning("Today's entry already exists and cannot be edited.")
            return

        # --- Status Logic
        if today == now.date():
            status = "On Time"
        elif now <= deadline:
            status = "Pending"
        else:
            status = "Missed"

        daily_ws.append_row([
            today_str, user, protein, veggies, satiety, sugar, snacks,
            water, steps, sleep, exercise, status,
            now.strftime("%H:%M:%S")
        ])

        st.success("Daily Check-in saved successfully ✅")
        st.rerun()

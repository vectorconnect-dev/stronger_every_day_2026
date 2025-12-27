import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import date, timedelta
from utils import safe_load_sheet

# -------------------------
# Mapping values
# -------------------------
steps_map = {"<5k": 2500, "5–8k": 6500, "8–10k": 9000, ">10k": 11000}
sleep_map = {"<5h": 4.5, "5–6h": 5.5, "6–7h": 6.5, "7–8h": 7.5, ">8h": 8.5}
water_map = {"<1L": 0.5, "1–1.5L": 1.25, "1.5–2L": 1.75, "2–3L": 2.5, ">3L": 3.5}

def render(user, ws):

    st.header("📈 My Progress")

    # -------------------------
    # Load Program Dates (Safe)
    # -------------------------
    settings = safe_load_sheet(ws, "settings")

    if settings.empty or "Key" not in settings.columns:
        st.error("Program settings not configured yet.")
        return

    start_row = settings[settings["Key"] == "Program_Start"]
    end_row   = settings[settings["Key"] == "Final_Start"]

    if start_row.empty or end_row.empty:
        st.error("Program dates missing in settings.")
        return

    start = pd.to_datetime(start_row["Value"].values[0]).date()
    end   = pd.to_datetime(end_row["Value"].values[0]).date()

    st.info(f"Program Duration: {start} → {end}")

    # -------------------------
    # Load Daily Data
    # -------------------------
    daily = safe_load_sheet(ws, "daily_entries")

    if daily.empty:
        st.info("No daily check-in data available yet.")
        return

    daily["Date"] = pd.to_datetime(daily["Date"], errors="coerce").dt.date
    daily = daily[daily["Name"] == user]

    if daily.empty:
        st.info("You have not logged any daily check-ins yet.")
        return

    # -------------------------
    # Time Filters
    # -------------------------
    view = st.selectbox("View Progress By", ["Overall", "This Week", "This Month", "Custom Range"])

    if view == "This Week":
        today = date.today()
        week_start = today - timedelta(days=today.weekday())
        daily = daily[daily["Date"] >= week_start]

    elif view == "This Month":
        today = date.today()
        daily = daily[(daily["Date"].apply(lambda d: d.month == today.month and d.year == today.year))]

    elif view == "Custom Range":
        c1, c2 = st.columns(2)
        start_d = c1.date_input("From", start)
        end_d   = c2.date_input("To", end)
        daily = daily[(daily["Date"] >= start_d) & (daily["Date"] <= end_d)]

    if daily.empty:
        st.info("No daily data in selected range.")
        return

    # -------------------------
    # Numeric conversions
    # -------------------------
    daily["Steps_val"] = daily["Steps"].map(steps_map)
    daily["Sleep_val"] = daily["Sleep"].map(sleep_map)
    daily["Water_val"] = daily["Water"].map(water_map)

    # -------------------------
    # Fix Date Axis
    # -------------------------
    daily["Date"] = pd.to_datetime(daily["Date"]).dt.strftime("%Y-%m-%d")
    daily = daily.sort_values("Date")

    # -------------------------
    # Charts
    # -------------------------
    st.subheader("📊 Daily Trends")

    for title, col in [("Steps", "Steps_val"), ("Sleep (Hours)", "Sleep_val"), ("Water (Liters)", "Water_val")]:
        if col in daily.columns and not daily[col].isna().all():
            fig = px.line(daily, x="Date", y=col, markers=True, title=title)
            fig.update_xaxes(type="category")
            st.plotly_chart(fig, use_container_width=True)

    st.subheader("🍎 Nutrition Consistency")

    for col in ["Protein", "Veggies", "Satiety", "Sugar", "Snacks"]:
        if col in daily.columns:
            fig = px.pie(daily, names=col, title=col)
            st.plotly_chart(fig, use_container_width=True)

    # -------------------------
    # Weekly Weight
    # -------------------------
    st.subheader("⚖️ Weekly Weight")

    weekly = safe_load_sheet(ws, "weekly_weight")
    weekly = weekly[weekly["Name"] == user]

    if not weekly.empty:
        weekly["Week"] = weekly["Week"].astype(int)
        weekly["Weight"] = weekly["Weight"].astype(float)

        fig = px.line(weekly, x="Week", y="Weight", markers=True, title="Weekly Weight Change")
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("No weekly weight data yet.")

    # -------------------------
    # Initial / Final Summary
    # -------------------------
    st.subheader("🧬 Transformation Summary")

    tracker = safe_load_sheet(ws, "initial_final_tracker")
    user_t = tracker[tracker["Name"] == user]

    if not user_t.empty:
        initial = user_t[user_t["Phase"] == "Initial"]
        final   = user_t[user_t["Phase"] == "Final"]

        summary = []
        for col in initial.columns:
            if col not in ["Name", "Phase", "Timestamp"]:
                iv = initial[col].values[0] if not initial.empty else ""
                fv = final[col].values[0] if not final.empty else ""
                summary.append([col, iv, fv])

        st.table(pd.DataFrame(summary, columns=["Metric", "Initial", "Final"]))
    else:
        st.info("Initial / Final data not available.")

    # -------------------------
    # Weekly Consistency Leaderboard
    # -------------------------
    st.subheader("🏆 Weekly Consistency Leaderboard")

    all_daily = safe_load_sheet(ws, "daily_entries")

    if all_daily.empty:
        st.info("No leaderboard data yet.")
        return

    all_daily["Date"] = pd.to_datetime(all_daily["Date"]).dt.date
    this_week = all_daily[all_daily["Date"] >= (date.today() - timedelta(days=date.today().weekday()))]

    if this_week.empty:
        st.info("No check-ins yet this week.")
        return

    leaderboard = this_week.groupby("Name")["Date"].count().reset_index(name="Check-ins")
    leaderboard = leaderboard.sort_values("Check-ins", ascending=False)
    leaderboard["Rank"] = leaderboard["Check-ins"].rank(method="dense", ascending=False).astype(int)

    st.dataframe(leaderboard, use_container_width=True)

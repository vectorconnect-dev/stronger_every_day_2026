import streamlit as st
import pandas as pd
from datetime import date
from utils import get_program_week
from utils import REQUIRED_HEADERS



def render(user, ws):

    # 🔐 HARD SECURITY GATE
    if st.session_state.get("role") != "Admin":
        st.error("⛔ Access Denied")
        return

    st.header("⚙️ Admin Panel")

    # ---------- USERS ----------
    st.subheader("👥 Manage Users")

    users_ws = ws["users"]
    users_df = pd.DataFrame(users_ws.get_all_records())
    if users_df.empty:
        users_df = pd.DataFrame(columns=["Name", "PIN", "Role", "Join_Date"])

    st.dataframe(users_df, use_container_width=True)

    with st.expander("Add / Edit User"):
        name = st.text_input("Name")
        pin = st.text_input("PIN")
        role = st.selectbox("Role", ["Admin", "User"])
        join_date = st.date_input("Join Date", value=date.today())

        if st.button("Save User"):
            existing = users_df[users_df["Name"] == name]
            if not existing.empty:
                idx = existing.index[0]
                users_ws.update_cell(idx+2, 2, pin)
                users_ws.update_cell(idx+2, 3, role)
                users_ws.update_cell(idx+2, 4, join_date.isoformat())
            else:
                users_ws.append_row([name, pin, role, join_date.isoformat()])
            st.success("User saved")
            st.rerun()

    with st.expander("Delete User"):
        if not users_df.empty:
            del_name = st.selectbox("Select User", users_df["Name"])
            if st.button("Delete"):
                row = users_df[users_df["Name"] == del_name].index[0]
                users_ws.delete_rows(row+2)
                st.success("User deleted")
                st.rerun()

    # ---------- SETTINGS ----------
    st.subheader("⚙️ Program Settings")

    settings_ws = ws["settings"]
    settings_df = pd.DataFrame(settings_ws.get_all_records())

    st.dataframe(settings_df, use_container_width=True)

    if not settings_df.empty:
        selected_key = st.selectbox("Setting Key", settings_df["Key"])
        current_value = settings_df.loc[settings_df["Key"] == selected_key, "Value"].values[0]
        new_value = st.text_input("Value", current_value)

        if st.button("Update Setting"):
            idx = settings_df.index[settings_df["Key"] == selected_key][0]
            settings_ws.update_cell(idx+2, 2, new_value)
            st.success("Setting updated")
            st.rerun()

    # ---------- PROGRAM WEEK ----------
    today = date.today()
    program_start = pd.to_datetime(
        settings_df.loc[settings_df["Key"] == "Program_Start", "Value"].values[0]
    ).date()

    current_week = get_program_week(today, program_start)

    # ---------- DAILY SUBMISSION ----------
    st.subheader("📆 Daily Check-in Status")

    daily_df = pd.DataFrame(ws["daily_entries"].get_all_records())
    selected_date = st.date_input("Select Date", today)

    if not daily_df.empty:
        daily_df["Date"] = pd.to_datetime(daily_df["Date"]).dt.date

    submitted = set(daily_df[daily_df["Date"] == selected_date]["Name"]) if not daily_df.empty else set()
    pending = set(users_df["Name"]) - submitted

    st.write("Submitted:", sorted(submitted))
    st.write("Pending:", sorted(pending))

    # ---------- WEEKLY WEIGHT ----------
    st.subheader("📊 Weekly Weight Status")

    weekly_df = pd.DataFrame(ws["weekly_weight"].get_all_records())

    if not weekly_df.empty:
        weekly_df["Week"] = weekly_df["Week"].astype(int)
        all_weeks = sorted(weekly_df["Week"].unique())
    else:
        all_weeks = [current_week]

    selected_week = st.selectbox("Select Program Week", all_weeks)

    submitted_week = set(weekly_df[weekly_df["Week"] == selected_week]["Name"]) if not weekly_df.empty else set()
    pending_week = set(users_df["Name"]) - submitted_week

    st.write("Submitted:", sorted(submitted_week))
    st.write("Pending:", sorted(pending_week))

    # ---------- INITIAL / FINAL ----------
    st.subheader("🧬 Initial & Final Assessments")

    tracker_df = pd.DataFrame(ws["initial_final_tracker"].get_all_records())

    for phase in ["Initial", "Final"]:
        done = set(tracker_df[tracker_df["Phase"] == phase]["Name"]) if not tracker_df.empty else set()
        pending = set(users_df["Name"]) - done

        st.markdown(f"**{phase}**")
        st.write("Submitted:", sorted(done))
        st.write("Pending:", sorted(pending))

    # ---------- RESET ----------
    st.subheader("⚠️ Reset Program Data")

    confirm = st.checkbox("I understand this will permanently delete all tracking data")

    if st.button("RESET DATA") and confirm:
        for sheet in ["daily_entries", "weekly_weight", "initial_final_tracker", "resources"]:
            ws[sheet].clear()
            ws[sheet].append_row(REQUIRED_HEADERS[sheet])
        st.success("All tracker data reset")
        st.rerun()

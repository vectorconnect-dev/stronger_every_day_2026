import streamlit as st
from sheets import connect_sheets
from utils import init_session, log_action
from forms import initial_tracker, daily_checkin, weekly_weight, resources, my_progress, admin_panel

st.set_page_config("Stronger Every Day", layout="wide")
ws = connect_sheets()
init_session()

st.title("💪 Stronger Every Day")

# ---------------- LOGIN SCREEN ----------------
if not st.session_state.user:

    name = st.text_input("Name", key="login_name")
    pin = st.text_input("PIN", type="password", key="login_pin")

    if st.button("Login"):
        users_ws = ws["users"]
        users_df = users_ws.get_all_records()

        matched_user = None
        for row in users_df:
            if row["Name"] == name and str(row["PIN"]) == str(pin):
                matched_user = row
                break

        if matched_user:
            st.session_state.user = matched_user["Name"]
            st.session_state.role = matched_user["Role"]
            log_action("Login", f'{name} logged in as {matched_user["Role"]}')
            st.rerun()
        else:
            st.error("❌ Invalid Name or PIN")

# ---------------- MAIN APP ----------------
else:
    st.sidebar.success(f"👋 {st.session_state.user}")

    menu_items = ["Initial Tracker", "Daily Check-in", "Weekly Weight", "Resources", "My Progress"]

    if st.session_state.role == "Admin":
        menu_items.append("Admin")

    menu = st.sidebar.radio("Menu", menu_items)

    if st.sidebar.button("Logout"):
        log_action("Logout", f"{st.session_state.user} logged out")
        st.session_state.user = None
        st.session_state.role = None
        st.rerun()

    if menu == "Initial Tracker":
        initial_tracker.render(st.session_state.user, ws)

    elif menu == "Daily Check-in":
        daily_checkin.render(st.session_state.user, ws)

    elif menu == "Weekly Weight":
        weekly_weight.render(st.session_state.user, ws)

    elif menu == "My Progress":
        my_progress.render(st.session_state.user, ws)

    elif menu == "Resources":
        resources.render(st.session_state.user, ws)

    elif menu == "Admin":
        admin_panel.render(st.session_state.user, ws)

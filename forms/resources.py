import streamlit as st
import pandas as pd
from datetime import date

def render(user, ws):
    st.header("📚 Resources")

    resources_ws = ws["resources"]
    df = pd.DataFrame(resources_ws.get_all_records())

    if not df.empty:
        df.columns = df.columns.str.strip()
    else:
        df = pd.DataFrame(columns=["Category","Title","Link","AddedBy","Date"])

    # -------------------------
    # Admin: Add Resource
    # -------------------------
    if st.session_state.role == "Admin":
        st.subheader("➕ Add New Resource")

        with st.form("resources_form"):
            category = st.text_input("Category (e.g. Recipe, Nutrition, Workout, Mindset)")
            title = st.text_input("Title")
            link = st.text_input("Link")
            submitted = st.form_submit_button("Add Resource")

            if submitted:
                if not category.strip() or not title.strip() or not link.strip():
                    st.warning("All fields are required.")
                else:
                    resources_ws.append_row([
                        category.strip(),
                        title.strip(),
                        link.strip(),
                        user,
                        str(date.today())
                    ])
                    st.success("Resource added successfully ✅")
                    st.rerun()

    # -------------------------
    # User View + Filters
    # -------------------------
    st.subheader("📂 Available Resources")

    if df.empty:
        st.info("No resources added yet.")
        return

    categories = ["All"] + sorted(df["Category"].unique().tolist())
    selected_category = st.selectbox("Filter by Category", categories)

    view_df = df.copy()
    if selected_category != "All":
        view_df = view_df[view_df["Category"] == selected_category]

    view_df = view_df.sort_values("Date", ascending=False)

    display_df = view_df[["Category","Title","Link"]]

    st.dataframe(
        display_df,
        column_config={
            "Link": st.column_config.LinkColumn("Resource Link")
        },
        use_container_width=True
    )

import streamlit as st
import pandas as pd
from datetime import datetime, date
from utils import is_tracker_open

def safe_index(options, value, default=0):
    try:
        return options.index(value)
    except:
        return default

def render(user, ws):

    st.header("🧬 Initial / Final Health Assessment")

    # -------------------------
    # Load Tracker Data Safely
    # -------------------------
    tracker_ws = ws["initial_final_tracker"]
    df = pd.DataFrame(tracker_ws.get_all_records())

    if df.empty:
        df = pd.DataFrame(columns=[
            "Phase","Name","Age","Gender","Height","Weight","Waist_Hip","BP","Sugar",
            "HbA1c","Lipids","Thyroid","Avg_Steps","Exercise_Days","Sleep","Water",
            "Sugar_Frequency","Protein","Fruit_Veg","Energy","Mood","Stress",
            "Confidence","Body_Satisfaction","Timestamp"
        ])

    # -------------------------
    # Phase Logic (Admin Controlled)
    # -------------------------
    settings_ws = ws["settings"]
    sdf = pd.DataFrame(settings_ws.get_all_records())
    sdf.columns = sdf.columns.astype(str).str.strip()

    if "Key" not in sdf.columns or "Value" not in sdf.columns:
        st.warning("⚠️ Program settings not configured by Admin.")
        return

    def get_setting(name):
        row = sdf[sdf["Key"] == name]
        if row.empty:
            return None
        return pd.to_datetime(row["Value"].values[0]).date()

    initial_start = get_setting("Initial_Start")
    initial_end   = get_setting("Initial_End")
    final_start   = get_setting("Final_Start")

    today = date.today()
    phase = is_tracker_open(today, initial_start, initial_end, final_start)

    if phase is None:
        st.warning("🔒 Assessment window is currently closed.")
        return

    st.subheader(f"🧪 Current Phase: **{phase} Assessment**")

    # -------------------------
    # Existing Entry Check
    # -------------------------
    existing = df[(df["Name"] == user) & (df["Phase"] == phase)]
    row = existing.iloc[-1] if not existing.empty else {}

    if not existing.empty:
        st.info("You have already submitted this assessment. You may review below but cannot submit again.")

    # -------------------------
    # Explanation & Legends
    # -------------------------
    with st.expander("ℹ️ How to answer these questions"):
        st.markdown("""
        - **Medical values**: Enter latest known readings.
        - **Lifestyle metrics**: Answer honestly for your *typical* week.
        - **Sliders (1–10)**:  
          1 = very low / poor  
          10 = excellent
        """)

    # -------------------------
    # Assessment Form
    # -------------------------
    with st.form("initial_tracker_form", clear_on_submit=False):

        st.markdown("### 🧍 Body & Health")

        age = st.number_input("Age", 0, 100, int(row.get("Age", 25)))
        gender_opts = ["Male","Female","Other"]
        gender = st.selectbox("Gender", gender_opts, index=safe_index(gender_opts, row.get("Gender","Male")))

        height = st.number_input("Height (cm)", 100.0, 250.0, float(row.get("Height",170)))
        weight = st.number_input("Weight (kg)", 30.0, 200.0, float(row.get("Weight",70)))

        waist_hip = st.text_input("Waist / Hip Ratio or Measurements", row.get("Waist_Hip",""))
        bp = st.text_input("Blood Pressure", row.get("BP",""))
        sugar = st.text_input("Fasting Blood Sugar", row.get("Sugar",""))
        hba1c = st.text_input("HbA1c", row.get("HbA1c",""))
        lipids = st.text_input("Lipid Profile", row.get("Lipids",""))
        thyroid = st.text_input("Thyroid Levels", row.get("Thyroid",""))

        st.markdown("### 🏃 Lifestyle & Habits")

        step_opts = ["<3k","3-6k","6-10k",">10k"]
        steps = st.selectbox("Average Daily Steps", step_opts, index=safe_index(step_opts, row.get("Avg_Steps","6-10k")))

        exercise_days = st.number_input("Exercise Days per Week", 0, 7, int(row.get("Exercise_Days",3)))
        sleep = st.number_input("Average Sleep Hours", 0.0, 12.0, float(row.get("Sleep",7)))
        water = st.number_input("Average Daily Water Intake (Liters)", 0.0, 6.0, float(row.get("Water",2)))

        sugar_opts = ["Rare","Weekly","Often","Daily"]
        sugar_freq = st.selectbox("Sugar Consumption Frequency", sugar_opts, index=safe_index(sugar_opts, row.get("Sugar_Frequency","Weekly")))

        protein_opts = ["Low","Moderate","High"]
        protein = st.selectbox("Protein Intake Level", protein_opts, index=safe_index(protein_opts, row.get("Protein","Moderate")))

        fruit_opts = ["Low","Moderate","High"]
        fruit_veg = st.selectbox("Fruit & Vegetable Intake", fruit_opts, index=safe_index(fruit_opts, row.get("Fruit_Veg","Moderate")))

        st.markdown("### 🧠 Mental & Emotional Well-Being")

        energy = st.slider("Energy Level", 1, 10, int(row.get("Energy",5)))
        mood = st.slider("Mood Stability", 1, 10, int(row.get("Mood",5)))
        stress = st.slider("Stress Level", 1, 10, int(row.get("Stress",5)))
        confidence = st.slider("Self Confidence", 1, 10, int(row.get("Confidence",5)))
        body_sat = st.slider("Body Satisfaction", 1, 10, int(row.get("Body_Satisfaction",5)))

        submitted = st.form_submit_button("Save Assessment")

    # -------------------------
    # Save Logic
    # -------------------------
    if submitted:

        if not existing.empty:
            st.warning("This assessment has already been submitted and cannot be edited.")
            return

        tracker_ws.append_row([
            phase, user, age, gender, height, weight, waist_hip, bp, sugar, hba1c,
            lipids, thyroid, steps, exercise_days, sleep, water, sugar_freq,
            protein, fruit_veg, energy, mood, stress, confidence, body_sat,
            datetime.now().isoformat()
        ])

        st.success("Assessment saved successfully! 🎉")
        st.rerun()

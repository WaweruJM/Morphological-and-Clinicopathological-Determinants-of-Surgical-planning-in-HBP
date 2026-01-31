import streamlit as st
import pandas as pd
import sqlite3 # Using SQLite for this demo; easily swappable for MySQL/PostgreSQL
from datetime import datetime

# --- CONFIGURATION & DATABASE SETUP ---
st.set_page_config(page_title="HPB Study Data Portal", layout="centered")

def init_db():
    conn = sqlite3.connect('hpb_study.db', check_same_thread=False)
    c = conn.cursor()
    # Create main data table
    c.execute('''CREATE TABLE IF NOT EXISTS study_data (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    collector_id TEXT, institution TEXT, timestamp TEXT,
                    age INTEGER, gender TEXT, occupation TEXT,
                    pain TEXT, swelling TEXT, jaundice TEXT, weight_loss TEXT,
                    bilirubin REAL, alp REAL, ast REAL, alt REAL, ggt REAL, urea REAL, creatinine REAL,
                    afp REAL, ca199 REAL, other_markers TEXT,
                    t_size REAL, t_location TEXT, vascular TEXT, variations TEXT,
                    h_type TEXT, grade TEXT, margin TEXT, lymph TEXT,
                    approach TEXT, resectability TEXT, complications TEXT, survival_6m TEXT
                )''')
    conn.commit()
    return conn

conn = init_db()

# --- AUTHENTICATION & LOGIN ---
if 'logged_in' not in st.session_state:
    st.session_state.logged_in = False

def login_ui():
    st.title("MORPHOLOGICAL AND CLINICOPATHOLOGICAL DETERMINANTS OF SURGICAL PLANNING")
    st.subheader("Data Collector Login")
    user = st.text_input("Data Collector Name (Unique ID)")
    inst = st.selectbox("Institution", ["KNH", "MTRH", "AKU"])
    if st.button("Access Portal"):
        if user:
            st.session_state.logged_in = True
            st.session_state.user = user
            st.session_state.inst = inst
            st.rerun()

# --- MAIN APP ---
if not st.session_state.logged_in:
    login_ui()
else:
    st.sidebar.info(f"Collector: {st.session_state.user}\n\nSite: {st.session_state.inst}")
    if st.sidebar.button("Logout"):
        st.session_state.logged_in = False
        st.rerun()

    menu = ["New Entry", "Edit My Entries"]
    choice = st.sidebar.selectbox("Navigation", menu)

    # --- FORM: NEW ENTRY ---
    if choice == "New Entry":
        st.header("New Clinical Record")
        
        with st.form("data_form"):
            # Biodata
            st.subheader("1. Biodata")
            col1, col2 = st.columns(2)
            age = col1.number_input("Age", min_value=0, max_value=120)
            gender = col2.selectbox("Gender", ["Male", "Female", "Other"])
            occ = st.text_input("Occupation")

            # Clinical
            st.subheader("2. Clinical Symptomatology")
            pain = st.selectbox("Abdominal Pain", ["None", "Mild", "Moderate", "Severe"])
            swelling = st.selectbox("Abdominal Swelling", ["No", "Yes"])
            jaundice = st.selectbox("Jaundice", ["No", "Yes"])
            weight = st.selectbox("Significant Weight Loss", ["No", "Yes"])

            # Labs
            st.subheader("3. Laboratory Investigations")
            c1, c2, c3 = st.columns(3)
            bili = c1.number_input("Bilirubin", format="%.2f")
            alp = c2.number_input("ALP", format="%.2f")
            ast = c3.number_input("AST", format="%.2f")
            
            # Morphological
            st.subheader("4. Morphological Variables")
            t_size = st.number_input("Tumor Size (cm)")
            t_loc = st.selectbox("Location", ["Liver - Left Lobe", "Liver - Right Lobe", "Pancreas - Head", "Pancreas - Body/Tail"])
            vascular = st.selectbox("Vascular Involvement", ["None", "Abutment", "Encasement"])

            # Outcomes
            st.subheader("5. Outcome Variables")
            resect = st.selectbox("Resectability", ["Resectable", "Borderline", "Unresectable"])
            surv = st.selectbox("6 Months Survival", ["Alive", "Deceased", "Lost to Follow-up"])

            if st.form_submit_button("Submit Record"):
                query = "INSERT INTO study_data (collector_id, institution, timestamp, age, gender, occupation, pain, swelling, jaundice, weight_loss, bilirubin, alp, ast, t_size, t_location, vascular, resectability, survival_6m) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)"
                data = (st.session_state.user, st.session_state.inst, datetime.now().strftime("%Y-%m-%d %H:%M"), age, gender, occ, pain, swelling, jaundice, weight, bili, alp, ast, t_size, t_loc, vascular, resect, surv)
                conn.cursor().execute(query, data)
                conn.commit()
                st.success("Entry Saved Successfully!")

    # --- EDITING RECORDS ---
    elif choice == "Edit My Entries":
        st.header("My Submitted Records")
        # Ensure only current user can see/edit their data
        df = pd.read_sql(f"SELECT * FROM study_data WHERE collector_id='{st.session_state.user}'", conn)
        
        if df.empty:
            st.warning("No records found for your ID.")
        else:
            selected_id = st.selectbox("Select Record ID to Update", df['id'].tolist())
            st.write("Current data for this ID:")
            st.dataframe(df[df['id'] == selected_id])
            
            new_occ = st.text_input("Update Occupation")
            if st.button("Update Record"):
                conn.cursor().execute(f"UPDATE study_data SET occupation = ? WHERE id = ?", (new_occ, selected_id))
                conn.commit()
                st.success("Updated!")

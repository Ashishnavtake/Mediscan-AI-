import streamlit as st
import sqlite3
import pandas as pd
import os
import requests # Needed to talk to main.py

st.set_page_config(page_title="MediScan Pro | Doctor Portal", layout="wide")
st.title("👨‍⚕️ MediScan Pro: Internal Physician Dashboard")

db_path = 'mediscan.db'
doctor_login = st.sidebar.selectbox("Select Doctor Login", ["Dr. Arati Sharma", "Dr. Sneha Kapoor"])

if st.sidebar.button("Access Records"):
    if not os.path.exists(db_path):
        st.error("Database not found! Run an analysis in the Patient Dashboard first.")
    else:
        conn = sqlite3.connect(db_path)
        try:
            # IMPORTANT: We added 'id' to the query so we can delete specific rows
            query = "SELECT id, symptoms, severity, status, timestamp FROM records WHERE doctor_assigned = ?"
            df = pd.read_sql_query(query, conn, params=(doctor_login,))
            
            if not df.empty:
                st.subheader(f"Assigned Patients for {doctor_login}")
                
                # Create a professional list with action buttons
                for index, row in df.iterrows():
                    with st.container():
                        c1, c2, c3, c4 = st.columns([4, 1, 2, 1])
                        c1.write(f"**Symptoms:** {row['symptoms']}")
                        c2.write(f"**Score:** {row['severity']}%")
                        c3.write(f"**Time:** {row['timestamp']}")
                        
                        # The Completion Button
                        if c4.button("✅ Done", key=f"rec_{row['id']}"):
                            # Send request to FastAPI backend
                            requests.delete(f"http://127.0.0.1:8000/complete_treatment/{row['id']}")
                            st.success(f"Treatment for Record #{row['id']} Completed!")
                            st.rerun() # Refresh list
            else:
                st.info(f"No active patients assigned to {doctor_login}.")
        except Exception as e:
            st.error(f"Error fetching records: {e}")
        finally:
            conn.close()
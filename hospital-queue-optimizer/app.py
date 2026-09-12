import streamlit as st
import pandas as pd
import plotly.express as px
from queue_engine import AIQueueOptimizer

# UI Configuration
st.set_page_config(page_title="AI Hospital Queue Optimizer", page_icon="🏥", layout="wide")

# State Management
if 'patients' not in st.session_state:
    st.session_state.patients = pd.DataFrame([
        {"Patient_ID": "P-101", "Name": "Aisha Khan", "Age": 68, "Department": "Cardiology", "Severity": 4, "Predicted_Duration_Mins": 32.5, "Wait_Time_Mins": 25},
        {"Patient_ID": "P-102", "Name": "Bilal Ahmed", "Age": 24, "Department": "General Medicine", "Severity": 1, "Predicted_Duration_Mins": 5.0, "Wait_Time_Mins": 40},
        {"Patient_ID": "P-103", "Name": "Zainab Fatima", "Age": 4, "Department": "Pediatrics", "Severity": 3, "Predicted_Duration_Mins": 19.8, "Wait_Time_Mins": 15},
        {"Patient_ID": "P-104", "Name": "Tariq Mahmood", "Age": 52, "Department": "Orthopedics", "Severity": 2, "Predicted_Duration_Mins": 11.5, "Wait_Time_Mins": 30},
        {"Patient_ID": "P-105", "Name": "Usman Ali", "Age": 35, "Department": "Neurology", "Severity": 5, "Predicted_Duration_Mins": 50.0, "Wait_Time_Mins": 5}
    ])

if 'doctors' not in st.session_state:
    st.session_state.doctors = pd.DataFrame([
        {"Doctor_ID": "DOC-01", "Name": "Dr. Sarah Miller", "Department": "Cardiology", "Status": "Available", "Current_Busy_Mins": 0},
        {"Doctor_ID": "DOC-02", "Name": "Dr. Raza Hassan", "Department": "General Medicine", "Status": "Available", "Current_Busy_Mins": 5},
        {"Doctor_ID": "DOC-03", "Name": "Dr. Elena Rostova", "Department": "Pediatrics", "Status": "Available", "Current_Busy_Mins": 10},
        {"Doctor_ID": "DOC-04", "Name": "Dr. Hamza Malik", "Department": "Orthopedics", "Status": "Available", "Current_Busy_Mins": 0},
        {"Doctor_ID": "DOC-05", "Name": "Dr. Amara Khan", "Department": "Neurology", "Status": "Available", "Current_Busy_Mins": 15}
    ])

optimizer = AIQueueOptimizer()

# Header & Sidebar
st.title("🏥 Smart Patient Flow & AI Queue Optimizer")
st.caption("AI-Powered Triage, Doctor Workload Balancing, and Real-Time Wait Predictions")

st.sidebar.header("📋 Register New Patient")
with st.sidebar.form("patient_entry"):
    name = st.text_input("Full Name", placeholder="e.g. Sameer Afzal")
    age = st.number_input("Age", min_value=0, max_value=110, value=30)
    dept = st.selectbox("Department", ["General Medicine", "Cardiology", "Neurology", "Pediatrics", "Orthopedics"])
    severity = st.select_slider("Triage Severity", options=[1, 2, 3, 4, 5], value=2, 
                                help="1: Routine, 2: Standard, 3: Moderate, 4: Urgent, 5: Critical Emergency")
    submitted = st.form_submit_button("➕ Queue Patient")

if submitted and name:
    pred_time = optimizer.predict_consultation_time(age, severity, dept)
    new_patient = {
        "Patient_ID": f"P-{len(st.session_state.patients) + 101}",
        "Name": name, "Age": age, "Department": dept, 
        "Severity": severity, "Predicted_Duration_Mins": pred_time, "Wait_Time_Mins": 0
    }
    st.session_state.patients = pd.concat([st.session_state.patients, pd.DataFrame([new_patient])], ignore_index=True)
    st.sidebar.success(f"Added {name}! Est. Duration: {pred_time} mins")

# Optimization Calculation
optimized_df, updated_docs = optimizer.optimize_queue(st.session_state.patients, st.session_state.doctors)

# Dashboard Summary Metrics
c1, c2, c3, c4 = st.columns(4)
c1.metric("Active Waiting Patients", len(optimized_df))
c2.metric("Critical / Emergency Cases", len(optimized_df[optimized_df['Severity'] >= 4]) if not optimized_df.empty else 0)
avg_wait = round(optimized_df['Est_Wait_Mins'].mean(), 1) if not optimized_df.empty else 0
c3.metric("Avg Expected Wait Time", f"{avg_wait} mins")
c4.metric("Active On-Duty Doctors", len(st.session_state.doctors))

st.markdown("---")

# Navigation Tabs
t_queue, t_doctors, t_analytics = st.tabs(["🚦 Dynamic Priority Queue", "👨‍⚕️ Doctor Workloads", "📊 Analytics"])

with t_queue:
    st.subheader("Dynamic Patient Queue")
    if not optimized_df.empty:
        st.dataframe(
            optimized_df[['Patient_ID', 'Name', 'Department', 'Severity', 'Predicted_Duration_Mins', 'Priority_Score', 'Assigned_Doctor', 'Est_Wait_Mins']]
            .rename(columns={'Predicted_Duration_Mins': 'Est. Duration (mins)', 'Est_Wait_Mins': 'Expected Wait (mins)'}),
            use_container_width=True, hide_index=True
        )
        
        col_sel, col_btn = st.columns([3, 1])
        with col_sel:
            patient_to_call = st.selectbox("Select Patient to Discharge / Complete", optimized_df['Patient_ID'] + " - " + optimized_df['Name'])
        with col_btn:
            st.write(" ")
            st.write(" ")
            if st.button("✅ Mark Completed"):
                p_id = patient_to_call.split(" - ")[0]
                st.session_state.patients = st.session_state.patients[st.session_state.patients['Patient_ID'] != p_id].reset_index(drop=True)
                st.rerun()

with t_doctors:
    st.subheader("Doctor Workload Management")
    fig = px.bar(updated_docs, x="Name", y="Total_Workload_Mins", color="Department", title="Assigned Doctor Workload (Minutes)", text_auto=True)
    st.plotly_chart(fig, use_container_width=True)

with t_analytics:
    st.subheader("Operational Insights")
    if not optimized_df.empty:
        ca1, ca2 = st.columns(2)
        with ca1:
            st.plotly_chart(px.pie(optimized_df, names='Severity', title='Patient Severity Distribution'), use_container_width=True)
        with ca2:
            st.plotly_chart(px.scatter(optimized_df, x="Predicted_Duration_Mins", y="Est_Wait_Mins", size="Severity", color="Department", hover_name="Name", title="Consultation Time vs Wait Time"), use_container_width=True)
import numpy as np
import pandas as pd
from datetime import datetime

class AIQueueOptimizer:
    def __init__(self):
        # Base consultation time (minutes) per triage severity (1: Routine to 5: Critical)
        self.severity_multiplier = {
            1: 5,   # Minor prescription / Routine follow-up
            2: 10,  # Standard Consultation
            3: 18,  # Moderate symptoms
            4: 25,  # Urgent Care
            5: 40   # Critical Emergency
        }

    def predict_consultation_time(self, patient_age, severity, specialty):
        """Predicts expected doctor consult time based on medical urgency and demographic factors."""
        base_time = self.severity_multiplier.get(severity, 15)
        age_factor = 1.25 if (patient_age >= 65 or patient_age <= 5) else 1.0
        
        specialty_weights = {
            "Cardiology": 1.3,
            "Neurology": 1.25,
            "Pediatrics": 1.1,
            "General Medicine": 1.0,
            "Orthopedics": 1.15
        }
        spec_factor = specialty_weights.get(specialty, 1.0)
        return round(base_time * age_factor * spec_factor, 1)

    def calculate_priority_score(self, severity, arrival_time_minutes, age):
        """Multi-factor prioritization score combining medical severity, wait duration, and age vulnerability."""
        severity_weight = severity * 25.0
        wait_weight = arrival_time_minutes * 0.75
        age_weight = 5.0 if (age >= 70 or age <= 2) else 0.0
        return round(severity_weight + wait_weight + age_weight, 2)

    def optimize_queue(self, patient_df, doctors_df):
        """Balances queue sequence across doctors to optimize wait times."""
        if patient_df.empty:
            return pd.DataFrame(), doctors_df

        df = patient_df.copy()
        df['Priority_Score'] = df.apply(
            lambda row: self.calculate_priority_score(row['Severity'], row['Wait_Time_Mins'], row['Age']), 
            axis=1
        )
        df = df.sort_values(by=['Priority_Score'], ascending=False).reset_index(drop=True)
        
        assigned_doctors = []
        estimated_waits = []
        
        doc_schedules = {doc['Doctor_ID']: doc['Current_Busy_Mins'] for doc in doctors_df.to_dict('records')}
        doc_dept_map = {doc['Doctor_ID']: doc['Department'] for doc in doctors_df.to_dict('records')}
        
        for idx, row in df.iterrows():
            dept = row['Department']
            eligible_docs = [doc_id for doc_id, d_dept in doc_dept_map.items() if d_dept == dept]
            
            if not eligible_docs:
                eligible_docs = list(doc_schedules.keys())
                
            best_doc = min(eligible_docs, key=lambda d: doc_schedules[d])
            wait_time = doc_schedules[best_doc]
            
            assigned_doctors.append(best_doc)
            estimated_waits.append(round(wait_time, 1))
            doc_schedules[best_doc] += row['Predicted_Duration_Mins']

        df['Assigned_Doctor'] = assigned_doctors
        df['Est_Wait_Mins'] = estimated_waits
        
        updated_docs = doctors_df.copy()
        updated_docs['Total_Workload_Mins'] = updated_docs['Doctor_ID'].map(doc_schedules)
        
        return df, updated_docs
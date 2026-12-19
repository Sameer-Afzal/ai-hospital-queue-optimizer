[README (1).md](https://github.com/user-attachments/files/36597190/README.1.md)

# 🏥 AI Hospital Queue Optimizer

A Streamlit dashboard that prioritizes hospital patients, balances doctor workloads and estimates waiting times in real time. Built as a hackathon project for the **Pak Angels Generative & Agentic AI Training**.

## 📋 Overview

Hospital waiting rooms treat very different cases the same way: first come, first served. This project ranks patients using medical urgency, how long they have waited and how vulnerable they are, then assigns each one to the least-busy doctor in the right department.

## ✨ Features

- **Patient registration:** add a patient with name, age, department and triage severity (1 = routine, 5 = critical).
- **Consultation time estimate:** predicts how long a visit will take from severity, age and specialty.
- **Dynamic priority queue:** patients are ranked by a multi-factor priority score.
- **Doctor assignment:** each patient goes to the least-busy doctor in their department, with an expected wait time.
- **Dashboard metrics:** waiting patients, critical cases, average wait and on-duty doctors.
- **Analytics:** doctor workload chart, severity distribution and consultation time vs wait time (Plotly).
- **Mark completed:** remove a patient from the queue and the schedule updates instantly.

## ⚙️ How It Works

**1. Consultation time estimate**

A base time is set by severity (5, 10, 18, 25 or 40 minutes for severity 1 to 5). It is multiplied by an age factor (1.25 for patients aged 65 or over, or 5 or under) and a specialty factor (for example Cardiology 1.3, Neurology 1.25, Pediatrics 1.1).

**2. Priority score**

```
priority = severity × 25  +  wait time (minutes) × 0.75  +  age bonus (5 if age ≥ 70 or ≤ 2)
```

Patients are sorted by this score, highest first.

**3. Doctor assignment**

Patients are taken in priority order. Each one is assigned to the doctor in their department with the lowest current workload. The doctor's workload then grows by the patient's estimated consultation time, which gives the next patient's expected wait.

## 🛠️ Tech Stack

- **Python**
- **Streamlit:** web dashboard
- **pandas / NumPy:** data handling
- **Plotly:** interactive charts

## 📂 Project Structure

```
hospital-queue-optimizer/
├── app.py              # Streamlit dashboard
├── queue_engine.py     # Priority scoring, time estimate and doctor assignment
├── requirements.txt
└── README.md
```

## 🚀 Run Locally

```bash
# Clone the repository
git clone https://github.com/Sameer-Afzal/ai-hospital-queue-optimizer.git
cd ai-hospital-queue-optimizer/hospital-queue-optimizer

# Install dependencies
pip install -r requirements.txt

# Run the app
streamlit run app.py
```

## ⚠️ Limitations

- The app starts with sample patients and doctors for demonstration. It does not use real hospital data.
- Time estimates and priority scores come from rule-based weights, not from a trained machine learning model.
- This is an educational prototype and not a medical or clinical decision tool.

## 🔮 Future Improvements

- Train a model on historical consultation data to predict visit durations.
- Let waiting time increase automatically as time passes.
- Add live data entry for doctors and shift schedules.

## 👨‍💻 Author

**Muhammad Sameer Afzal**
BS Artificial Intelligence student, Air University Islamabad
[GitHub](https://github.com/Sameer-Afzal) · [LinkedIn](https://www.linkedin.com/in/sameer-afzal-b7532b382/)

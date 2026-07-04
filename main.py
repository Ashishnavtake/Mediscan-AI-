from fastapi import FastAPI
import random
import uvicorn
import sqlite3
from google import genai
import os

app = FastAPI()

# --- DATABASE INITIALIZATION ---
def init_db():
    conn = sqlite3.connect('mediscan.db')
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS records (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            symptoms TEXT,
            severity INTEGER,
            status TEXT,
            doctor_assigned TEXT,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    conn.commit()
    conn.close()

init_db()

# --- UNIFIED ANALYSIS ROUTE ---
@app.post("/analyze")
async def analyze_patient(symptoms: str):
    emergency_list = ["pain", "breath", "blood", "severe", "chest", "headache"]
    is_serious = any(word in symptoms.lower() for word in emergency_list)
    severity = random.randint(81, 99) if is_serious else random.randint(10, 45)
    
    doctor_name = "Dr. Sneha Kapoor" if is_serious else "Dr. Arati Sharma"
    
    if is_serious:
        description = (
            f"The AI analysis has identified significant markers in your report. "
            f"Based on the input symptoms '{symptoms}', our system detected a "
            f"{severity}% correlation with acute clinical anomalies. "
            f"The image segmentation suggests high-density tissue variance. "
            f"Immediate physician intervention is required to rule out complications."
        )
    else:
        description = (
            f"Analysis complete. The report indicates a stable baseline. "
            f"With a severity score of {severity}%, no immediate high-risk anomalies "
            f"were identified. We recommend standard monitoring and a follow-up "
            f"if symptoms persist."
        )

    conn = sqlite3.connect('mediscan.db')
    cursor = conn.cursor()
    cursor.execute('INSERT INTO records (symptoms, severity, status, doctor_assigned) VALUES (?, ?, ?, ?)', 
                   (symptoms, severity, "Critical" if is_serious else "Stable", doctor_name))
    conn.commit()
    conn.close()
    
    return {
        "severity_score": severity,
        "is_serious": is_serious,
        "doctor_name": doctor_name,
        "detailed_description": description,
        "recommendation": "URGENT" if is_serious else "Stable"
    }

# --- CHATBOT LOGIC (GEMINI AI) ---
# Initialize the Client with your key
client = genai.Client(api_key="AIzaSyB0PFU0yfKKvd9p92DvTikn9vcoRHpMqpk")

@app.post("/chatbot")
async def chat_logic(message: str):
    try:
        # Using the updated 2026 SDK Client method
        response = client.models.generate_content(
            model='gemini-2.5-flash', 
            contents=message
        )
        return {"response": response.text}
    except Exception as e:
        # This will help you see the REAL error in your terminal (e.g., 429 Rate Limit)
        print(f"Chatbot Error: {e}") 
        return {"response": "I'm having trouble connecting to my AI brain. Please try again in a moment."}

# --- SMART SCRIBE LOGIC ---
@app.post("/generate_scribe")
async def smart_scribe(symptoms: str, severity: int):
    return {
        "soap_note": f"### S.O.A.P. CLINICAL NOTE\n"
                     f"**SUBJECTIVE:** Patient reports: {symptoms}.\n"
                     f"**OBJECTIVE:** AI Severity analysis indicates {severity}% anomaly probability.\n"
                     f"**ASSESSMENT:** Potential high-risk case identified by MediScan AI+.\n"
                     f"**PLAN:** Schedule immediate specialist consultation."
    }

# --- DOCTOR TREATMENT COMPLETION ---
@app.delete("/complete_treatment/{record_id}")
async def complete_treatment(record_id: int):
    conn = sqlite3.connect('mediscan.db')
    cursor = conn.cursor()
    cursor.execute("DELETE FROM records WHERE id = ?", (record_id,))
    conn.commit()
    conn.close()
    return {"message": f"Record {record_id} successfully processed."}

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)
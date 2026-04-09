from __future__ import annotations

from copy import deepcopy


PATIENT_PROFILE = {
    "id": "patient-001",
    "name": "Arun Kumar",
    "age": 42,
    "gender": "Male",
    "blood_group": "O+",
    "email": "patient@proactivecare.local",
    "phone": "+91 98765 43210",
    "city": "Bengaluru, Karnataka",
    "conditions": ["Hypertension", "Pre-Diabetes"],
    "medications": ["Amlodipine 5mg", "Metformin 500mg", "Vitamin D3"],
    "goals": ["Lower blood pressure", "Improve sleep consistency", "Walk 8,000 steps daily"],
    "doctor": {
        "name": "Dr. Priya Sharma",
        "specialty": "Cardiology",
        "email": "doctor@proactivecare.local",
    },
}

PATIENT_DASHBOARD = {
    "greeting": "Good morning, Arun. Here is your latest patient health overview.",
    "alerts": [
        {
            "level": "high",
            "title": "High Blood Pressure Detected",
            "message": "Your systolic reading is 142 mmHg. Keep medication timing strict and message your doctor if this persists.",
        },
        {
            "level": "medium",
            "title": "Follow-up Due",
            "message": "Your cardiology review is scheduled for tomorrow at 10:30 AM with Dr. Priya Sharma.",
        },
    ],
    "vitals": [
        {"name": "Blood Pressure", "value": "142/88", "unit": "mmHg", "status": "High", "tone": "high"},
        {"name": "Heart Rate", "value": "72", "unit": "bpm", "status": "Stable", "tone": "good"},
        {"name": "SpO2", "value": "98", "unit": "%", "status": "Normal", "tone": "good"},
        {"name": "Glucose", "value": "118", "unit": "mg/dL", "status": "Watch", "tone": "warn"},
    ],
    "goals": [
        {"name": "Steps", "value": 2100, "target": 8000, "unit": "steps"},
        {"name": "Water Intake", "value": 1.4, "target": 2.5, "unit": "L"},
        {"name": "Sleep", "value": 6.2, "target": 8, "unit": "hrs"},
        {"name": "Medication Adherence", "value": 2, "target": 3, "unit": "doses"},
    ],
    "trend": [
        {"day": "Mon", "heart_rate": 74},
        {"day": "Tue", "heart_rate": 70},
        {"day": "Wed", "heart_rate": 78},
        {"day": "Thu", "heart_rate": 72},
        {"day": "Fri", "heart_rate": 68},
        {"day": "Sat", "heart_rate": 75},
        {"day": "Sun", "heart_rate": 72},
    ],
    "score": {
        "value": 70,
        "label": "Needs attention",
        "insight": "The fastest way to improve your health score is better blood-pressure control, daily walking, and more consistent sleep.",
    },
    "reminders": [
        {"title": "Amlodipine 5mg", "time": "Today, 8:00 PM"},
        {"title": "Cardiologist Appointment", "time": "Tomorrow, 10:30 AM"},
        {"title": "Upload symptom note", "time": "Tonight before 9:00 PM"},
    ],
}

PATIENT_PLAN = {
    "headline": "Your 7-day patient recovery plan",
    "summary": "This plan is personalized to help stabilize blood pressure, improve glucose control, and prepare for your doctor visit.",
    "steps": [
        {
            "title": "Low-sodium meals",
            "description": "Prioritize home-cooked meals, avoid packaged snacks, and keep sodium low at lunch and dinner.",
        },
        {
            "title": "Three short walks",
            "description": "Take 10-minute walks after breakfast, lunch, and dinner to improve blood sugar and activity levels.",
        },
        {
            "title": "Sleep protection",
            "description": "Aim for screens off by 10:00 PM and target at least 7.5 hours of sleep.",
        },
        {
            "title": "Doctor prep",
            "description": "Log symptoms, latest blood-pressure readings, and any missed medication before tomorrow's consultation.",
        },
    ],
}

PATIENT_INSURANCE = [
    {
        "name": "Star Comprehensive",
        "price": "INR 12,400 / year",
        "price_value": 12400,
        "sum_insured": "10 Lakhs",
        "match_score": "96%",
        "recommended": True,
        "fit_reason": "Best fit for hypertension management and strong hospital network access.",
        "features": ["Blood pressure cover included", "Cashless at 9,900+ hospitals", "Good chronic-care support"],
    },
    {
        "name": "Optima Restore",
        "price": "INR 10,800 / year",
        "price_value": 10800,
        "sum_insured": "8 Lakhs",
        "match_score": "84%",
        "recommended": False,
        "fit_reason": "Balanced cost and network size, but weaker long-term BP support.",
        "features": ["13,000+ hospital network", "Restoration benefits", "Moderate diabetes coverage"],
    },
    {
        "name": "ICICI iCare",
        "price": "INR 9,200 / year",
        "price_value": 9200,
        "sum_insured": "7 Lakhs",
        "match_score": "74%",
        "recommended": False,
        "fit_reason": "Lower premium, but fewer chronic condition benefits for your profile.",
        "features": ["Affordable premium", "Mental health support", "Limited BP-specific coverage"],
    },
]

DOCTOR_OVERVIEW = {
    "doctor": {
        "name": "Dr. Priya Sharma",
        "specialty": "Cardiology",
        "facility": "adhereAI Heart Clinic",
    },
    "stats": [
        {"label": "Assigned patients", "value": "24"},
        {"label": "High-risk follow-ups", "value": "6"},
        {"label": "Today's consults", "value": "8"},
        {"label": "Unread updates", "value": "4"},
    ],
    "patients": [
        {
            "id": "patient-001",
            "name": "Arun Kumar",
            "risk": "High",
            "last_bp": "142/88",
            "status": "Needs review",
            "notes": "Elevated BP for 3 days, symptom log mentions headache and fatigue.",
            "conditions": ["Hypertension", "Pre-Diabetes"],
            "medications": ["Amlodipine 5mg", "Metformin 500mg"],
            "next_visit": "Apr 10, 10:30 AM",
        },
        {
            "id": "patient-002",
            "name": "Meera Nair",
            "risk": "Medium",
            "last_bp": "132/84",
            "status": "Stable",
            "notes": "Adherence improved after last medication change.",
            "conditions": ["Type 2 Diabetes"],
            "medications": ["Metformin 500mg", "Atorvastatin 10mg"],
            "next_visit": "Apr 10, 12:00 PM",
        },
        {
            "id": "patient-003",
            "name": "Rohit Sen",
            "risk": "Low",
            "last_bp": "118/76",
            "status": "Routine check",
            "notes": "No urgent concerns. Next review in 2 weeks.",
            "conditions": ["Mild Hyperlipidemia"],
            "medications": ["Rosuvastatin 5mg"],
            "next_visit": "Apr 14, 9:00 AM",
        },
    ],
    "appointments": [
        {"time": "10:30 AM", "patient": "Arun Kumar", "reason": "Blood pressure follow-up", "mode": "In person"},
        {"time": "12:00 PM", "patient": "Meera Nair", "reason": "Medication review", "mode": "Video consult"},
        {"time": "3:30 PM", "patient": "Rohit Sen", "reason": "Routine lipid review", "mode": "In person"},
    ],
    "updates": [
        {"patient": "Arun Kumar", "message": "Logged dizziness and headache last night.", "tone": "warn"},
        {"patient": "Meera Nair", "message": "Uploaded glucose readings for the past 5 days.", "tone": "good"},
        {"patient": "Rohit Sen", "message": "Requested reschedule for next week's check-in.", "tone": "neutral"},
    ],
}

SEED_CHAT_INTRO = [
    {
        "role": "assistant",
        "content": "Hello Arun. I can help you understand your care plan, prepare notes for your doctor, and explain your daily readings.",
    },
    {
        "role": "assistant",
        "content": "If you want, ask me to summarize today's condition for Dr. Priya Sharma.",
    },
]

SEED_USERS = {
    "patient@proactivecare.local": {
        "password": "patient123",
        "role": "patient",
        "name": "Arun Kumar",
    },
    "doctor@proactivecare.local": {
        "password": "doctor123",
        "role": "doctor",
        "name": "Dr. Priya Sharma",
    },
}


def clone_seed_state() -> dict:
    return {
        "users": deepcopy(SEED_USERS),
        "profile": deepcopy(PATIENT_PROFILE),
        "dashboard": deepcopy(PATIENT_DASHBOARD),
        "health_plan": deepcopy(PATIENT_PLAN),
        "insurance": deepcopy(PATIENT_INSURANCE),
        "doctor_overview": deepcopy(DOCTOR_OVERVIEW),
        "chat_intro": deepcopy(SEED_CHAT_INTRO),
    }

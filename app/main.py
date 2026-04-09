from __future__ import annotations

import json
import os
from pathlib import Path
from urllib import error, request

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from app.data import clone_seed_state


BASE_DIR = Path(__file__).resolve().parents[1]
STATIC_DIR = BASE_DIR / "static"


def load_env_file() -> None:
    env_path = BASE_DIR / ".env"
    if not env_path.exists():
        return

    for raw_line in env_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip().strip("\"'"))


load_env_file()
STATE = clone_seed_state()

app = FastAPI(title="adhereAI", version="2.1.0")
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


class LoginPayload(BaseModel):
    email: str
    password: str
    role: str


class ProfilePayload(BaseModel):
    name: str
    age: int
    gender: str
    blood_group: str
    email: str
    phone: str
    city: str
    conditions: list[str] = Field(default_factory=list)
    medications: list[str] = Field(default_factory=list)
    goals: list[str] = Field(default_factory=list)


class SymptomPayload(BaseModel):
    symptoms: str
    duration_days: int = 1
    severity: str = "moderate"


class ChatPayload(BaseModel):
    message: str
    role: str = "patient"


class InsuranceComparePayload(BaseModel):
    age: int
    city: str
    budget: int
    family_members: int = 1
    conditions: list[str] = Field(default_factory=list)


def score_insurance_plan(plan: dict, payload: InsuranceComparePayload) -> dict:
    score = 60
    conditions = {item.lower() for item in payload.conditions}

    yearly_cost = int(plan["price_value"])
    if yearly_cost <= payload.budget:
        score += 15
    else:
        score -= 8

    if "hypertension" in conditions and "Blood pressure cover included" in plan["features"]:
        score += 12
    if any(item in conditions for item in ["pre-diabetes", "type 2 diabetes"]) and any("diabetes" in feature.lower() for feature in plan["features"]):
        score += 10

    if payload.family_members > 2 and yearly_cost < payload.budget * 0.9:
        score += 6

    if payload.city.lower() in {"bengaluru", "bangalore", "bengaluru, karnataka"}:
        score += 4

    compared = dict(plan)
    compared["comparison_score"] = max(1, min(score, 99))
    if compared["comparison_score"] >= 90:
        compared["comparison_summary"] = "Excellent fit for your stated needs and budget."
    elif compared["comparison_score"] >= 78:
        compared["comparison_summary"] = "Strong option with a few tradeoffs worth reviewing."
    else:
        compared["comparison_summary"] = "Usable, but weaker for your profile than the leading plans."
    return compared


def extract_output_text(response_body: dict) -> str:
    if response_body.get("output_text"):
        return response_body["output_text"]

    texts: list[str] = []
    for item in response_body.get("output", []):
        for content in item.get("content", []):
            text = content.get("text")
            if text:
                texts.append(text)
    return "\n".join(texts).strip()


def fallback_ai_reply(message: str, role: str, profile: dict, doctor_overview: dict) -> str:
    prompt = message.lower()

    if role == "doctor":
        if "appointment" in prompt or "schedule" in prompt:
            return (
                "Your next key review is Arun Kumar at 10:30 AM for blood-pressure follow-up. "
                "Bring up the recent dizziness note, medication adherence, and home BP trend first."
            )
        if "arun" in prompt or "summary" in prompt:
            return (
                "Arun Kumar remains the highest-priority review today. Blood pressure is 142/88, "
                "recent symptoms include headache and dizziness, and the next visit is scheduled for Apr 10 at 10:30 AM."
            )
        if "risk" in prompt:
            return (
                "High-risk patients should be prioritized by persistent hypertension, symptom escalation, and missed medication patterns. "
                "Arun Kumar currently fits that follow-up profile most strongly."
            )
        return (
            "Doctor assistant mode is active. I can summarize patient status, organize appointment prep, "
            "and highlight the most urgent follow-up items from today's panel."
        )

    if "blood pressure" in prompt or "bp" in prompt:
        return (
            "Your strongest next steps are low-sodium meals, taking Amlodipine on time, and short daily walks. "
            "If readings stay high for several days or symptoms worsen, contact Dr. Priya Sharma."
        )
    if "insurance" in prompt:
        return (
            "For your profile, plans with chronic-condition support and strong cashless hospital coverage are the safest choices. "
            "Use the insurance comparison form to check budget, city, and family size before deciding."
        )
    if "doctor" in prompt or "summary" in prompt:
        return (
            "Doctor summary: blood pressure remains elevated, glucose is borderline, activity is below target, "
            "and dizziness with headache was reported recently."
        )
    if "symptom" in prompt or "dizzy" in prompt or "headache" in prompt:
        return (
            "Because you reported dizziness and headache, reduce exertion, hydrate, and check your blood pressure again. "
            "If symptoms intensify or chest pain appears, seek urgent medical help."
        )
    return (
        "Patient assistant mode is active. Ask me about your health plan, symptom follow-up, insurance fit, "
        "or how to prepare for your next doctor appointment."
    )


def generate_ai_reply(message: str, role: str, profile: dict, doctor_overview: dict) -> str:
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        return fallback_ai_reply(message, role, profile, doctor_overview)

    model = os.getenv("OPENAI_MODEL", "gpt-5-mini")
    if role == "doctor":
        instructions = (
            "You are a concise clinical assistant inside a doctor portal. "
            "Summarize patient status clearly, avoid diagnosis claims, and recommend practical next steps."
        )
        context = {
            "doctor": doctor_overview["doctor"],
            "patients": doctor_overview["patients"],
            "appointments": doctor_overview["appointments"],
            "updates": doctor_overview["updates"],
        }
    else:
        instructions = (
            "You are a supportive healthcare assistant inside a patient portal. "
            "Use plain language, stay practical, avoid definitive diagnosis, and suggest when to contact a clinician."
        )
        context = profile

    payload = {
        "model": model,
        "instructions": instructions,
        "input": [
            {
                "role": "user",
                "content": [
                    {
                        "type": "input_text",
                        "text": (
                            f"Portal role: {role}\n"
                            f"Context: {json.dumps(context)}\n"
                            f"User message: {message}\n"
                            "Respond in 3 to 6 short sentences."
                        ),
                    }
                ],
            }
        ],
    }

    req = request.Request(
        "https://api.openai.com/v1/responses",
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        method="POST",
    )

    try:
        with request.urlopen(req, timeout=45) as resp:
            body = json.loads(resp.read().decode("utf-8"))
    except error.HTTPError as exc:
        return fallback_ai_reply(message, role, profile, doctor_overview)
    except error.URLError as exc:
        return fallback_ai_reply(message, role, profile, doctor_overview)

    output_text = extract_output_text(body)
    if not output_text:
        return fallback_ai_reply(message, role, profile, doctor_overview)
    return output_text


@app.get("/")
def serve_index() -> FileResponse:
    return FileResponse(STATIC_DIR / "index.html")


@app.post("/api/auth/login")
def login(payload: LoginPayload) -> dict:
    user = STATE["users"].get(payload.email.lower())
    if not user or user["password"] != payload.password or user["role"] != payload.role:
        raise HTTPException(status_code=401, detail="Invalid credentials for the selected role.")

    return {
        "message": "Login successful.",
        "user": {
            "email": payload.email.lower(),
            "role": user["role"],
            "name": user["name"],
        },
    }


@app.get("/api/patient/dashboard")
def get_patient_dashboard() -> dict:
    return STATE["dashboard"]


@app.get("/api/patient/profile")
def get_profile() -> dict:
    return STATE["profile"]


@app.post("/api/patient/profile")
def save_profile(payload: ProfilePayload) -> dict:
    updated_profile = payload.model_dump()
    updated_profile["id"] = STATE["profile"]["id"]
    updated_profile["doctor"] = STATE["profile"]["doctor"]
    STATE["profile"] = updated_profile
    return {"message": "Patient profile updated successfully.", "profile": STATE["profile"]}


@app.get("/api/patient/health-plan")
def get_health_plan() -> dict:
    return STATE["health_plan"]


@app.get("/api/patient/insurance")
def get_patient_insurance() -> dict:
    return {"plans": STATE["insurance"]}


@app.post("/api/patient/insurance/compare")
def compare_patient_insurance(payload: InsuranceComparePayload) -> dict:
    compared_plans = [score_insurance_plan(plan, payload) for plan in STATE["insurance"]]
    compared_plans.sort(key=lambda item: item["comparison_score"], reverse=True)
    return {"plans": compared_plans}


@app.post("/api/patient/symptoms/analyze")
def analyze_symptoms(payload: SymptomPayload) -> dict:
    symptoms = payload.symptoms.lower()
    risk = "Low"
    advice = "Monitor the symptoms, rest, hydrate, and update your doctor if anything changes."

    if any(token in symptoms for token in ["chest pain", "shortness of breath", "fainting"]):
        risk = "High"
        advice = "This symptom set needs urgent medical attention. Contact your doctor or seek emergency care immediately."
    elif any(token in symptoms for token in ["headache", "dizziness", "fatigue"]):
        risk = "Medium"
        advice = "Check your blood pressure, reduce activity, and send an update to your doctor if symptoms continue for the rest of the day."

    return {
        "risk": risk,
        "severity": payload.severity.title(),
        "duration_days": payload.duration_days,
        "advice": advice,
    }


@app.get("/api/patient/chat/bootstrap")
def get_chat_bootstrap() -> dict:
    return {"messages": STATE["chat_intro"]}


@app.post("/api/chat")
def send_chat(payload: ChatPayload) -> dict:
    reply = generate_ai_reply(payload.message, payload.role, STATE["profile"], STATE["doctor_overview"])
    return {"reply": reply}


@app.get("/api/doctor/overview")
def get_doctor_overview() -> dict:
    return STATE["doctor_overview"]

# adhereAI Full-Stack Website

This project turns the provided `proactivecare.html` concept into a runnable full-stack healthcare portal using FastAPI and a responsive frontend.

## What is included

- A styled frontend for patient and doctor workflows
- FastAPI backend routes for login, patient dashboard, profile saving, health plans, symptom analysis, doctor overview, and AI-style chat
- Seeded demo users so both roles work immediately without extra setup

## Project structure

```text
.
|-- app/
|   |-- __init__.py
|   |-- data.py
|   `-- main.py
|-- static/
|   |-- app.js
|   |-- index.html
|   `-- styles.css
|-- README.md
`-- requirements.txt
```

## Run locally

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Then open [http://127.0.0.1:8000](http://127.0.0.1:8000).

To enable the live AI assistant, create a `.env` file in the project root and add:

```env
OPENAI_API_KEY=your_openai_api_key_here
OPENAI_MODEL=gpt-5-mini
```

## API endpoints

- `POST /api/auth/login`
- `GET /api/patient/dashboard`
- `GET /api/patient/profile`
- `POST /api/patient/profile`
- `GET /api/patient/health-plan`
- `GET /api/patient/insurance`
- `POST /api/patient/insurance/compare`
- `POST /api/patient/symptoms/analyze`
- `GET /api/patient/chat/bootstrap`
- `POST /api/chat`
- `GET /api/doctor/overview`

## Notes

- Data is stored in memory for demo purposes.
- The AI assistant uses the OpenAI Responses API when `OPENAI_API_KEY` is configured.
- Demo credentials:
- Patient: `patient@proactivecare.local` / `patient123`
- Doctor: `doctor@proactivecare.local` / `doctor123`

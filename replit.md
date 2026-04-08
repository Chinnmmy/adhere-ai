# Workspace

## Overview

pnpm workspace monorepo using TypeScript. Each package manages its own dependencies.

## Stack

- **Monorepo tool**: pnpm workspaces
- **Node.js version**: 24
- **Package manager**: pnpm
- **TypeScript version**: 5.9
- **API framework**: Express 5
- **Database**: PostgreSQL + Drizzle ORM
- **Validation**: Zod (`zod/v4`), `drizzle-zod`
- **API codegen**: Orval (from OpenAPI spec)
- **Build**: esbuild (CJS bundle)

## Project: AdhereAI

AI-powered preventive healthcare platform with role-based dashboards for patients and doctors.

### Demo Accounts
- **Patient**: patient@adhereai.com / patient123
- **Doctor**: doctor@adhereai.com / doctor123

### Architecture

**Frontend** (`artifacts/adhere-ai`):
- React + Vite + Wouter (routing)
- Tailwind CSS with custom deep teal/emerald theme, glassmorphism
- Framer Motion animations
- Recharts for health data visualization

**Backend** (`artifacts/api-server`):
- Express.js + PostgreSQL (Drizzle ORM)
- JWT auth (stored in localStorage)
- Google Gemini AI (gemini-1.5-flash) for: chat, wellness plans, summaries, note polishing, health scores

**API Client** (`lib/api-client-react`):
- Generated from OpenAPI spec via Orval
- TanStack Query hooks for all endpoints

### Pages / Routes
- `/` — LandingPage
- `/login` — LoginPage (demo credential buttons)
- `/signup` — SignupPage (patient/doctor role selector)
- `/patient` — PatientDashboard (8-section sidebar)
- `/doctor` — DoctorDashboard (patient panel + detail view)

### Patient Dashboard Sections
- Overview (health score, alerts, vitals, AI insight, achievements)
- Log Health (symptoms, mood, notes)
- Medications (add, mark taken, delete, adherence %)
- AI Chat (Gemini-powered health Q&A)
- Wellness Plan (AI-generated weekly plan)
- Progress (7-day charts for all vitals)
- Messages (doctor communication)
- Settings (health profile)

### Doctor Dashboard Sections
- Patient Panel (status overview, at-risk/critical filter)
- Patient Detail View (AI summary, vitals, charts, notes, AI polishing, message)
- Alerts (real-time health alerts)
- Messages (patient communications)
- Settings

### Auth Flow
- Auth stored in localStorage: `adhereai_token` (JWT), `adhereai_user` (JSON)
- Role-based redirect: doctor → /doctor, patient → /patient
- Unauthenticated users → /login

### DB Tables
- `users` — patients and doctors
- `health_data` — vitals (heart rate, steps, sleep, SpO2, blood pressure, mood)
- `symptom_logs` — patient-reported symptoms/mood/notes
- `medications` — prescriptions with taken tracking
- `messages` — patient-doctor messaging
- `alerts` — health alerts by severity

## Key Commands

```bash
# Install deps
pnpm install

# Run API server (port 8080)
pnpm --filter @workspace/api-server run dev

# Run frontend (dynamic port from PORT env)
pnpm --filter @workspace/adhere-ai run dev

# Push DB schema
pnpm --filter @workspace/api-server run db:push

# Seed demo data
pnpm --filter @workspace/api-server run db:seed

# Regenerate API client from OpenAPI spec
pnpm --filter @workspace/api-client-react run generate
```

## Structure

```
/
├── artifacts/
│   ├── adhere-ai/          # React frontend
│   │   └── src/
│   │       ├── pages/      # LandingPage, LoginPage, SignupPage, PatientDashboard, DoctorDashboard
│   │       ├── lib/        # auth.ts, apiClient.ts
│   │       └── components/ # UI components (shadcn)
│   └── api-server/         # Express backend
│       └── src/
│           ├── routes/     # auth, users, healthData, symptoms, medications, messages, alerts, gemini
│           ├── services/   # gemini.ts (AI service)
│           └── db/         # schema, seed
└── lib/
    ├── api-spec/           # openapi.yaml
    └── api-client-react/   # Generated TanStack Query hooks
```

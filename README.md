<p align="center">
  <img src="public/brand/logo-full.svg" alt="MAWRED · مورد" width="360">
</p>

# MAWRED · مورد

**An AI decision-support platform that helps Algeria choose the right sustainable project for any location.**

Pick any point in Algeria's 69 wilayas. MAWRED reads live climate data for that spot, scores its solar, wind and
water resources, recommends a suitable project, and estimates what a given budget would deliver. Available in
English, French and Arabic.

It is a **pre-feasibility** tool: it helps decide where to send a field study, and does not replace one.

## What it does

- **Scores any location** from 0 to 100 for solar, wind and water, with fixed formulas and live data.
- **Recommends a project** that fits the local resources: solar farm, agrivoltaics, wind farm, Barrage Vert
  restoration or solar desalination, with a 3-step roadmap.
- **Estimates the impact of a budget** (50 million to 5 billion DZD): capacity, homes powered, jobs, gas saved, CO₂.
- **Compares two locations** side by side.
- **Answers questions** about the project in a chat, which can circle similar places on the map.
- **Exports a PDF report** and shareable links.

The AI (Groq, then Gemini) writes the plan but never changes a score. Without AI keys, a rule-based plan is used,
so the platform still works.

## Try it

You need [Node.js](https://nodejs.org) 20 or later, [Python](https://www.python.org) 3 (tested with 3.14) and an
internet connection.

**1. Start the backend**

Windows:

```powershell
cd backend
python -m venv venv
venv\Scripts\python -m pip install -r requirements.txt
venv\Scripts\python -m uvicorn main:app --port 8000
```

macOS / Linux:

```bash
cd backend
python3 -m venv venv
venv/bin/python -m pip install -r requirements.txt
venv/bin/python -m uvicorn main:app --port 8000
```

**2. Start the frontend**, in a second terminal at the root of the project:

```bash
npm install
npm run dev
```

**3. Sign in** at http://localhost:5173 with the demo account:

| Email | Password |
|---|---|
| `demo@mawred.local` | `MawredDemo2026!` |

**Optional, for AI-written plans:** copy `backend/.env.example` to `backend/.env`, add a `GROQ_API_KEY` or
`GEMINI_API_KEY`, and restart the backend.

## Built with

- **Frontend:** React, Vite, Tailwind CSS, Leaflet, Recharts
- **Backend:** Python, FastAPI
- **Data:** Open-Meteo, CAMS air quality, NASA POWER, OpenStreetMap, geoBoundaries

## Documentation

| File | Contents |
|---|---|
| [MAWRED.md](MAWRED.md) | Full documentation: formulas, data sources, architecture, what each file does, limits |
| [backend/README.md](backend/README.md) | Backend and API |
| [DEMO_ACCOUNT.md](DEMO_ACCOUNT.md) | About the demo account |
| [COLORS.md](COLORS.md) | Colour system |

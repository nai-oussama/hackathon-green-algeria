# MAWRED — FastAPI Geo-AI backend

Live data only (Open-Meteo current conditions + 5-day window, CAMS dust, NASA POWER), 69-wilaya geolocation, scoring,
DZD budget & gas-savings simulator, 2026–2035 projections and EN/FR/AR action plans.

## Run

```bash
cd backend
python -m venv venv
./venv/bin/pip install -r requirements.txt
cp .env.example .env            # optional: GROQ_API_KEY (tried first) and/or GEMINI_API_KEY for AI-suggested plans
./venv/bin/uvicorn main:app --reload --port 8000
```

API docs: http://localhost:8000/docs. The frontend calls it when `USE_FASTAPI_BACKEND = true`
in `src/services/api.js` (falls back to the in-browser engine if the backend is unreachable).

## Endpoints

| Method | Path | Purpose |
|---|---|---|
| GET | `/health` | Status and cache size |
| POST | `/api/analyze` | `{lat, lon, budgetDzd, targetYear, lang}` → full analysis |
| POST | `/api/compare` | `{pinA, pinB, budgetDzd, targetYear, lang}` → both analyses + winners |
| POST | `/api/auth/login` | `{email, password}` → `{token, expiresAt, email}` (government sign-in; 5 failed attempts lock the IP for 15 min) |
| GET | `/api/auth/me` | Checks the session token (`Authorization: Bearer …`) |
| POST | `/api/chat` | `{lang, messages, context}` → `{reply, areas, source}` (project assistant; `areas` are map circles) |
| GET | `/api/presets?lang=en` | 8 demo sites with localized labels |

## Live data and AI

* Every analysis reads live data. If Open-Meteo cannot be reached, `/api/analyze` answers
  **503** `{"error": "live_data_unavailable"}`; no stored values are ever substituted.
* The AI (Groq, then Gemini) chooses the project and writes the plan from the live facts and the
  simulated results of every project type. Without keys, or past the limits below, the rule-based plan is used.
* Token limits: one call per new analysis, `LLM_MAX_OUTPUT_TOKENS`, a 6-hour cache,
  `LLM_DAILY_TOKEN_LIMIT` and `LLM_CALLS_PER_MINUTE`. Current use is shown in `GET /health` (`ai_usage`).

## Tests

```bash
pip install -r requirements-dev.txt
pytest            # all HTTP is mocked: no network, no keys needed
```


## Government sign-in

When `AUTH_EMAIL`, `AUTH_PASSWORD_HASH` and `AUTH_SECRET` are set in `backend/.env`, `/api/analyze`, `/api/compare`
and `/api/chat` require `Authorization: Bearer <token>` (from `/api/auth/login`, valid 12 hours). The password is
stored only as a salted PBKDF2 hash. Create or change the account with `python scripts/set_password.py <email>`,
then restart the backend.

A public **demo account** (`backend/demo_account.json`, hash only) works out of the box; its email and password are
in [`DEMO_ACCOUNT.md`](../DEMO_ACCOUNT.md). Switch it off on a server with `AUTH_DEMO=0`. Without any account the API
stays open. If `AUTH_SECRET` is not set, a random one is made at start-up (sessions end when the server restarts).

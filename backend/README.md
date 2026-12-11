# MAWRED — FastAPI Geo-AI backend

Live satellite/climate ingestion (Open-Meteo + NASA POWER), 69-wilaya geolocation, Geo-AI scoring,
DZD budget & gas-savings simulator, 2026–2035 projections and EN/FR/AR action plans.

## Run

```bash
cd backend
python -m venv venv
./venv/bin/pip install -r requirements.txt
cp .env.example .env            # optional: GROQ_API_KEY (tried first) and/or GEMINI_API_KEY for AI-written summaries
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
| GET | `/api/presets?lang=en` | 8 demo sites with localized labels |

# Algeria GreenOS — FastAPI Geo-AI backend

Live satellite/climate ingestion (Open-Meteo + NASA POWER), 58-wilaya geolocation, Geo-AI scoring,
DZD budget & gas-savings simulator, 2026–2035 projections and EN/FR/AR action plans.

## Run

```bash
cd backend
python -m venv venv
./venv/bin/pip install -r requirements.txt
cp .env.example .env            # optional: ANTHROPIC_API_KEY or GEMINI_API_KEY for AI-enriched summaries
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
| GET | `/api/rank?budgetDzd=5000000000&priority=balanced&topK=5&lang=en` | 58-wilaya portfolio: top-k wilayas for a priority (`solar`, `wind`, `water`, `reforestation`, `balanced`) with the budget split across them |

## AI engine

Scoring, simulation, action plans, comparison and ranking come from `services/ai_engine/`, a vendored
copy of the standalone `ai-engine` package (see `../ai-engine/README.md`). Additions to the response,
all optional and additive: `scores.hydrogenScore`, `scores.scoreBreakdown`, `scores.waterIntervention`,
`scores.structuralWildfireRisk`, `scores.structuralWaterStress`, extra `simulation` fields
(`packageName`, `irrigatedOrReforestedHectares`, `annualWaterM3`, `capexBreakdownDzd`, …),
`actionPlan.executiveInsights`, `comparison.categories` / `gasWinner`, and the `HYBRID_WIND_SOLAR`
project type.

`scores.waterShield` is now an urgency score (higher = more water stress, more impact for water-shield
technology). The LLM enrichment budget is 3.5 s (`LLM_TIMEOUT_S` can only lower it).

## Tests

```bash
./venv/bin/pip install -r requirements-dev.txt
./venv/bin/pytest -q tests      # offline: satellite and geocoding are stubbed
```

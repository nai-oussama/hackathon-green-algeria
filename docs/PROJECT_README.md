# 🛰️ Algeria GreenOS

**Geo-AI decision platform for sustainable infrastructure across Algeria's 58 wilayas.**
Click any point in the country. Within about a second, GreenOS fuses live climate telemetry with long-term satellite climatology and returns:

- four explainable 0–100 scores;
- a recommended project and a DZD budget simulation, including the natural gas freed for export;
- a 2026–2035 impact trajectory;
- an institutional action plan in **English, French or Arabic (RTL)**.

> Built by a 5-person ESI team for the ESI Hackathon 2026. Engine version `greenos-geoai-2.0`, API version `2.0.0`.

---

## Contents
1. [Features](#features)
2. [System architecture](#system-architecture)
3. [Repository layout](#repository-layout)
4. [Quickstart](#quickstart)
5. [API reference & examples](#api-reference--examples)
6. [The Geo-AI engine](#the-geo-ai-engine)
7. [Resilience & demo safety](#resilience--demo-safety)
8. [Configuration](#configuration)
9. [Known limitations & roadmap](#known-limitations--roadmap)
10. [Team](#team)

---

## Features

| Feature | Where it lives |
|---|---|
| Interactive Leaflet map of Algeria with click validation against the national border | `src/components/AlgeriaMap.jsx`, `src/services/api.js` (`isInsideAlgeria`) |
| 5 quick-jump presets in the UI: Adrar, Algiers, Tizi Ouzou, Ghardaïa, Biskra. The API offers 8 (adds Tamanrasset, Tindouf, Béjaïa). | `PRESETS` in `src/services/api.js`, `backend/services/i18n.py` |
| 4 thematic layers:<br>• **Clean energy & agrivoltaics**<br>• **Water & drought shield**<br>• **Green Dam & wildfire risk**<br>• **Ministry plug-in (Sonelgaz grid / ANRH water)** | `LAYER_DEFS` in `AlgeriaMap.jsx` |
| Live telemetry: Open-Meteo forecast + NASA POWER climatology + OSM Nominatim | `backend/services/satellite.py` |
| 4 Geo-AI scores: Solar & Agrivoltaics, Wind Energy, Water/Drought Shield, Wildfire & Heat Risk + overall sustainability | `compute_scores()` in `backend/services/scoring.py` |
| 7 project types: Solar Farm, Agrivoltaics, Wind Farm, Forest Shield, Green Dam, Urban Rooftop, Solar Desalination | `recommend_project()`, `PROJECT_ECONOMICS` |
| What-if DZD budget slider (log scale, 10M–5B DZD) → MW, homes, jobs, gas freed, CO₂, payback, land, reforestation | `BudgetSection` in `DashboardPanel.jsx`, `simulate_budget()` |
| 2026–2035 projection with target-year slider (Recharts) | `ProjectionSection`, `build_projections()` |
| Compare Mode: Site A vs Site B, winner per metric + best overall | `CompareSection` in the UI, `POST /api/compare` |
| Ministry layers: Sonelgaz grid readiness (RIN/PIAT/SKTM), ANRH aquifer stress, Barrage Vert proximity | `ministry_layers()` |
| EN / FR / AR interface with full RTL; plans generated natively per language | `src/utils/translations.js`, `backend/services/i18n.py` |
| One-click PDF report (print stylesheet) | `PrintReport` in `DashboardPanel.jsx`, `handleExport` in `App.jsx` |
| Optional LLM enrichment (Claude or Gemini) of the plan summary. It never changes numbers. | `enrich_summary()` |

---

## System architecture

```
┌───────────────────────────────────────────────────────────────────────────────┐
│                      FRONTEND  (React 18 · Vite 6 · Tailwind 4)                │
│                                                                                │
│  AlgeriaMap.jsx (Leaflet)          DashboardPanel.jsx (Recharts)               │
│  ├─ presets bar + Compare toggle   ├─ live climate strip (LIVE / CACHED badge) │
│  ├─ 4 thematic layers              ├─ 4 score bars                             │
│  └─ Pin A / Pin B markers          ├─ What-if DZD slider + target-year slider  │
│                                    ├─ AI action plan + Algerian context        │
│  translations.js  EN · FR · AR     ├─ Site A vs Site B table                   │
│  (html dir="rtl" for AR)           └─ PrintReport → window.print() → PDF       │
│                                                                                │
│  services/api.js ── USE_FASTAPI_BACKEND = true ──┐                             │
│        └─ in-browser engine (fallback) ◀─ on error┘                            │
└───────────────────────────────┬───────────────────────────────────────────────┘
                                │ POST /api/analyze {lat, lon, budgetDzd, targetYear, lang}
                                ▼ (20 s timeout)
┌───────────────────────────────────────────────────────────────────────────────┐
│                 BACKEND  (FastAPI 2.0.0 · Pydantic v2 · async httpx)           │
│                                                                                │
│  main.py ── /health · /api/analyze · /api/compare · /api/presets               │
│     │        CORS · GZip · structured 422/500 errors                           │
│     ▼                                                                          │
│  services/satellite.py  (asyncio.gather, TTL cache 30 min, never raises)       │
│     ├─ Open-Meteo forecast   3-day daily+hourly          timeout 6 s           │
│     ├─ NASA POWER climatology  GHI + WS50M → 100 m        timeout 3 s           │
│     └─ OSM Nominatim reverse   1 req/s lock               timeout 2.5 s         │
│          └─ fallback: offline haversine over data/wilayas.py (58 seats)        │
│     ▼                                                                          │
│  services/scoring.py  ── GEO-AI ENGINE (greenos-geoai-2.0) ──                   │
│     Layer A  compute_scores()      physics-informed, deterministic            │
│     Layer B  recommend_project() → simulate_budget() → build_projections()     │
│              ministry_layers()  → build_action_plan() (services/i18n.py)       │
│              enrich_summary()   optional Claude / Gemini, text only            │
└───────────────────────────────────────────────────────────────────────────────┘
```

---

## Repository layout

GitHub: **`nai-oussama/hackathon-green-algeria`**

| Branch | Contents |
|---|---|
| `frontend` | React/Leaflet app (repository root) |
| `backend` | FastAPI Geo-AI engine (under `backend/`) |
| `pitch/hackathon-kit` | Frontend + pitch kit (`research/`, `pitch/`, `docs/`) + gas factor aligned to 235 m³/MWh |
| `main` | Pointer only. The code lives on the branches above. |

```
hackathon-green-algeria/
├── index.html                     # Vite entry
├── package.json                   # react 18, leaflet 1.9, recharts 2, lucide-react, tailwind 4, vite 6
├── vite.config.js                 # dev server on :5173
├── src/
│   ├── main.jsx
│   ├── App.jsx                    # state: lang, compareMode, layers, budgetDzd, targetYear, sites A/B
│   ├── index.css                  # theme + print stylesheet
│   ├── components/
│   │   ├── AlgeriaMap.jsx         # Leaflet map, presets, Compare toggle, 4 layers, pins
│   │   └── DashboardPanel.jsx     # scores, budget simulator, projection, plan, compare, PrintReport
│   ├── services/
│   │   └── api.js                 # backend client + in-browser fallback engine + presets
│   └── utils/
│       └── translations.js        # EN / FR / AR UI strings, plan & context templates
│
├── backend/                       # (backend branch)
│   ├── main.py                    # FastAPI app, endpoints, error handlers
│   ├── schemas.py                 # strict Pydantic v2 request/response models
│   ├── requirements.txt           # fastapi, uvicorn[standard], httpx, pydantic, python-dotenv, cachetools
│   ├── .env.example
│   ├── data/
│   │   └── wilayas.py             # 58 wilayas: codes, EN/FR/AR names, seats, eco-zones, haversine
│   └── services/
│       ├── satellite.py           # Open-Meteo + NASA POWER + Nominatim ingestion, caching, fallbacks
│       ├── scoring.py             # ← Geo-AI engine: scores, simulator, projections, ministry layers, plans
│       └── i18n.py                # trilingual plans, context, presets, compare text
│
├── research/algeria_2026_policy_brief.md   # (pitch branch) national alignment & market brief
├── pitch/                                  # (pitch branch)
│   ├── PITCH_DECK.md                       # 10-slide Marp deck
│   ├── 3MIN_STAGE_SCRIPT.md                # word-for-word script + click choreography
│   ├── JUDGE_QA_BATTLECARD.md              # 12 jury questions
│   └── ONE_PAGER_HANDOUT.html              # printable 1-page summary
└── docs/PROJECT_README.md                  # this file
```

> **Where is the "Geo-AI engine"?** It is `backend/services/scoring.py` together with `satellite.py`. The local folder `~/algeria-greenos-ai` contains only a Python virtualenv, not source code. Keep all engine code in `backend/services/` so the frontend and the API stay on one contract.

---

## Quickstart

**Prerequisites:** Node.js ≥ 18, Python ≥ 3.10, internet access for live data. The app still runs offline on fallbacks.

```bash
git clone https://github.com/nai-oussama/hackathon-green-algeria.git
cd hackathon-green-algeria
```

### 1 · Backend (terminal 1)
```bash
git worktree add ../greenos-backend backend      # or: git checkout backend
cd ../greenos-backend/backend
python -m venv venv
./venv/bin/pip install -r requirements.txt
cp .env.example .env                              # optional: ANTHROPIC_API_KEY or GEMINI_API_KEY
./venv/bin/uvicorn main:app --reload --port 8000
# → http://localhost:8000/docs   (interactive OpenAPI)
# → http://localhost:8000/health
```

### 2 · Frontend (terminal 2)
```bash
cd hackathon-green-algeria
git checkout pitch/hackathon-kit                  # or frontend
npm install
npm run dev                                       # → http://localhost:5173
```

`src/services/api.js` ships with `USE_FASTAPI_BACKEND = true` and `BACKEND_URL = "http://localhost:8000/api/analyze"`. If the backend is unreachable, the UI falls back to the in-browser engine automatically.

### 3 · Production build
```bash
npm run build && npm run preview
```

---

## API reference & examples

Base URL: `http://localhost:8000`. All bodies are JSON. Unknown fields are rejected (`extra="forbid"`).

| Method | Path | Body / query | Returns |
|---|---|---|---|
| `GET` | `/health` | – | `status`, `service`, `cache_size`, `version`, `llm_provider` |
| `POST` | `/api/analyze` | `{lat, lon, budgetDzd?, targetYear?, lang?}` | `AnalyzeResponse` |
| `POST` | `/api/compare` | `{pinA:{lat,lon}, pinB:{lat,lon}, budgetDzd?, targetYear?, lang?}` | `{pinA, pinB, comparison}` |
| `GET` | `/api/presets?lang=en` | `lang` ∈ `en` · `fr` · `ar` | 8 localized demo sites |

**Validation bounds:**
- `lat` must be between 18.8 and 37.3; `lon` between −8.8 and 12.1.
- `budgetDzd` must be between 1,000,000 and 100,000,000,000. The default is 500,000,000.
- `targetYear` must be between 2026 and 2035. The default is 2030.
- `lang` must be `en`, `fr` or `ar`. The default is `en`.

### Analyze a site
```bash
curl -s -X POST localhost:8000/api/analyze \
  -H 'content-type: application/json' \
  -d '{"lat":27.87,"lon":-0.28,"budgetDzd":1500000000,"targetYear":2030,"lang":"en"}'
```
Response excerpt (live run, 11 Dec 2026):
```json
{
  "location":  { "wilayaCode": "01", "wilayaName": "Adrar", "ecoZone": "deep_sahara", "wilayaMethod": "nominatim" },
  "satellite": { "source": "Open-Meteo + NASA POWER Live", "liveTelemetry": true, "forecastDays": 3,
                 "solarRadiationMj": 14.39, "nasaClimatology": { "solarAnnualMj": 21.98, "wind100mAnnualKmh": 26.27 } },
  "scores":    { "solar": 79, "wind": 57, "waterShield": 29, "wildfireRisk": 20, "overallSustainability": 62 },
  "simulation": { "projectType": "SOLAR_FARM", "capacityMw": 13.64, "capacityFactor": 0.231, "annualEnergyGwh": 27.61,
                  "annualNaturalGasSavedM3": 6487397, "annualGasExportValueUsd": 2075967,
                  "homesPowered": 11502, "jobsCreated": 123, "annualCo2SavedTons": 15183, "paybackYears": 5.9 },
  "projections": [ { "year": 2035, "cumulativeGasSavedMillionM3": 60.19, "cumulativeSavingsBillionDzd": 2.581,
                     "cumulativeCo2Tons": 140870, "cumulativeEnergyGwh": 256.13, "isTargetYear": false } ],
  "ministryLayers": { "nearestSubstation": "Adrar", "gridNetwork": "PIAT", "sonelgazGridDistanceKm": 1.0,
                      "gridReadinessLevel": "high", "aquiferSystem": "sass", "aquiferStressLevel": "high",
                      "barrageVertZone": false },
  "actionPlan": { "title": "Utility-scale solar PV plant for Adrar", "primaryAgency": "Sonelgaz / SKTM, with CEREFE oversight",
                  "priorityLevel": "high", "generator": "deterministic" },
  "meta": { "engine": "greenos-geoai-2.0", "latencyMs": 761.6, "assumptions": { "gasM3PerMwh": 235.0, "gasExportUsdPerM3": 0.32, "dzdPerUsd": 134.0, "gridEmissionTPerMwh": 0.55 } }
}
```

### Compare two sites
```bash
curl -s -X POST localhost:8000/api/compare \
  -H 'content-type: application/json' \
  -d '{"pinA":{"lat":34.85,"lon":5.73},"pinB":{"lat":36.75,"lon":3.05},"budgetDzd":1500000000,"lang":"en"}'
```
```json
"comparison": { "solarWinner": "A", "windWinner": "B", "waterWinner": "B", "saferSite": "A",
                "overallWinner": "B", "distanceKm": 321.0,
                "recommendation": "Prioritise site B (Algiers): overall sustainability 58/100 vs 56/100. ..." }
```

### Arabic output
```bash
curl -s -X POST localhost:8000/api/analyze -H 'content-type: application/json' \
  -d '{"lat":27.87,"lon":-0.28,"lang":"ar"}' | python3 -c "import json,sys; print(json.load(sys.stdin)['actionPlan']['title'])"
# محطة طاقة شمسية كهروضوئية كبرى لولاية أدرار
```

### Validation error
```bash
curl -s -X POST localhost:8000/api/analyze -H 'content-type: application/json' -d '{"lat":48.8,"lon":2.3}'
# {"error":"validation_error","message":"Invalid request payload","details":[{"field":"lat","message":"Input should be less than or equal to 37.3"}]}
```

---

## The Geo-AI engine

### Layer A: scores (0–100, deterministic)
| Score | Formula (`services/scoring.py`) |
|---|---|
| **Solar & Agrivoltaics** | `0.55·structural(NASA annual GHI, 14→23.5 MJ) + 0.30·clearness(live / FAO-56 clear-sky) + 0.15·live_abs(8→26 MJ) − 1.2·max(0, Tmax−42 °C)` |
| **Wind Energy** | `blended = ½ live 100 m + ½ NASA 50 m normal × (100/50)^(1/7)` → `(blended−10)/(30−10)·100` + 6 pts in wind-corridor wilayas |
| **Water / Drought Shield** | rain (≤30) + humidity (≤25) + soil moisture 0–7 cm (≤25) + ET₀ deficit (≤20) |
| **Wildfire & Heat Risk** | `(0.35 heat + 0.25 dryness + 0.15 rain deficit + 0.15 soil dryness + 0.10 gust)·100·(0.3 + 0.7·fuel)`; fuel = 1.0 Tell forest … 0.15 deep Sahara |
| **Overall** | `0.45·energy + 0.30·water + 0.25·(100 − fire)` where `energy = 0.75·max(solar,wind) + 0.25·min` |

### Layer B: simulator & trajectory
| Assumption | Value |
|---|---|
| Gas burned per MWh (Sonelgaz fleet) | **235 m³** |
| Gas export price | $0.32/m³ |
| DZD per USD | 134 |
| Grid emissions | 0.55 t CO₂/MWh |
| Household consumption | 2.4 MWh/yr |
| Forest sequestration | 5 t CO₂/ha/yr, maturing over 6 years |
| O&M | 1.5% of capex per year |
| Degradation | 0.5%/yr PV, 0.3%/yr wind |
| Desalination capex | 165,000 DZD per m³/day |

| Project | Capex DZD/MW | ha/MW | Energy share | Jobs/MW | Extra |
|---|---|---|---|---|---|
| Solar Farm | 110M | 2.0 | 100% | 9 | – |
| Agrivoltaics | 135M | 1.8 | 100% | 12 | 1.8 ha irrigated/MW |
| Urban Rooftop | 140M | 0 | 100% | 14 | – |
| Wind Farm | 175M | 0.4 | 100% | 7 | – |
| Forest Shield | 120M | 0 | 30% | 10 | 280,000 DZD/ha reforested |
| Green Dam | 115M | 0 | 35% | 10 | 220,000 DZD/ha |
| Solar Desalination | 115M | 2.0 | 55% | 9 | rest → SWRO capacity |

**Capacity factor:**
- Solar: `(0.16 + 0.09·solar/100)·cfFactor·(1 − 0.004·max(0, Tmean−35))`.
- Wind: `0.12 + 0.30·wind/100`.

**Trajectory:** 2026 counts as a half-year of commissioning; each year to 2035 then applies degradation and sapling maturity.

### Ministry layers
- **Grid readiness.** Distance to the nearest of 38 Sonelgaz nodes on three networks: RIN (national interconnected grid), PIAT (Adrar–In Salah–Timimoun pole) and SKTM (isolated southern grids). High readiness means ≤ 40 km.
- **ANRH aquifer.** The aquifer system is `sass`, `hoggar`, `steppe` or `coastal`. Stress is taken from the water score. SASS is never rated `low`.
- **Barrage Vert.** Distance to a 9-point axis: inside ≤ 60 km, edge ≤ 120 km.

---

## Resilience & demo safety

| Failure | Behaviour |
|---|---|
| Open-Meteo slow or down | NASA POWER current-month normals for the energy variables, otherwise an offline eco-zone climatology. `liveTelemetry: false`; the UI shows **CACHED DEMO DATA**. |
| NASA POWER down | Open-Meteo only; the structural solar term uses a latitude fit. |
| Nominatim down or rate-limited | Offline haversine lookup over the 58 wilaya seats (`wilayaMethod: "haversine"`). |
| Backend down | The frontend catches the error and runs the in-browser engine (`analyzeLocation` in `api.js`). |
| Repeated clicks | 30-minute TTL caches keyed at 0.01°. Only live results are cached, so outages are retried. |
| Out-of-scope click | UI toast "outside Algeria"; the API returns a 422 with the field and the reason. |

**Live latency measured on 11 Dec 2026:** 0.39–1.42 s per uncached site, milliseconds when cached.

---

## Configuration

`backend/.env` (all optional):

| Variable | Default | Purpose |
|---|---|---|
| `ANTHROPIC_API_KEY` / `ANTHROPIC_MODEL` | – / `claude-haiku-5-5` | Claude enrichment of the summary (takes precedence) |
| `GEMINI_API_KEY` / `GEMINI_MODEL` | – / `gemini-2.5-flash` | Gemini enrichment |
| `LLM_TIMEOUT_S` | 6.0 | LLM timeout. On failure the deterministic text is kept. |
| `DZD_PER_USD` | 134.0 | Exchange rate |
| `GAS_EXPORT_USD_PER_M3` | 0.32 | Gas export price |
| `OPEN_METEO_TIMEOUT_S` | 6.0 | Open-Meteo timeout |
| `CORS_ORIGINS` | – | Extra allowed origins |
| `LOG_LEVEL` | INFO | Log level |

---

## Known limitations & roadmap

**Known limitations (v2.0)**
- **No composite Green Hydrogen Readiness score yet.** Hydrogen siting is done by combining the solar, wind, water/desalination and grid layers in Compare Mode.
- **Ministry plug-in data is illustrative.** The HV corridor and the plug-in point are samples; the grid nodes are approximate public locations.
- **Two payback bases.**
  - The dashboard card uses a domestic tariff of 6,500 DZD/MWh.
  - The API uses the gas export value net of O&M.
- **Forecast window label.** With the backend on, the forecast window is 3 days, but the UI strip still reads "7-day mean". The label belongs to the in-browser engine.
- **Screening grade only.** Open-Meteo is ~10 km over Algeria and NASA POWER ≈0.5°. Every action plan starts with a ground measurement campaign.

**90-day roadmap**
| Days | Deliverable |
|---|---|
| 0–30 | Green Hydrogen Readiness score (electrons + water + distance to Arzew/Skikda/Béjaïa) · single payback toggle · fix the forecast-window label |
| 31–60 | One-wilaya pilot · real Sonelgaz HV / ANRH GeoJSON in the plug-in slot · daily 58-wilaya wildfire batch for Protection Civile |
| 61–90 | Sentinel-2 land-cover mask · Global Solar Atlas cross-check · calibration on the yield of plants commissioned in 2026 · signed CBAM evidence pack · Docker on-premise deployment |

---

## Team

Team ESI, 5 engineers from École nationale Supérieure d'Informatique (Algiers).

| Role | Owns |
|---|---|
| **Product & Pitch Lead** | Product vision, pitch deck, stage script, jury Q&A, pilot partnerships |
| **Frontend / Map Engineer** | `src/`: Leaflet map, layers, Compare Mode, DZD slider, Recharts projection, EN/FR/AR RTL, PDF report |
| **Backend Engineer** | `backend/main.py`, `schemas.py`: FastAPI, Pydantic contracts, caching, error handling, deployment |
| **Geo-AI & Data Engineer** | `backend/services/scoring.py`, `satellite.py`: scoring physics, NASA/Open-Meteo fusion, simulator, projections |
| **Domain Research & QA** | `services/i18n.py` institutional content, `research/` policy brief, demo-safety testing, data validation |

**Data credits:** [Open-Meteo](https://open-meteo.com) (CC BY 4.0) · [NASA POWER](https://power.larc.nasa.gov) (NASA LaRC) · [OpenStreetMap Nominatim](https://nominatim.openstreetmap.org) (ODbL) · Esri basemap tiles.

# Algeria GreenOS — AI engine

Geo-AI scoring, DZD techno-economic simulation, trilingual (EN / FR / AR) policy advisor and
58-wilaya portfolio optimiser for the Algeria GreenOS platform. Pure Python, offline by default,
~0.15 ms per full analysis.

```bash
python -m venv venv
./venv/bin/pip install -r requirements.txt
./venv/bin/pytest -v                 # 95 tests, no network
./venv/bin/python benchmark_cli.py   # Adrar · Algiers · Tizi Ouzou · Ghardaïa · Biskra, EN/FR/AR + latency
```

## Usage

```python
from ai_engine import analyze_site, compare_sites, rank_best_wilayas, representative_telemetry

telemetry = {  # backend names (evapotranspirationMm, forecastDays) are accepted as aliases
    "lat": 27.87, "lon": -0.29, "tempMaxC": 24.1, "tempMinC": 9.0, "solarRadiationMj": 15.8,
    "windSpeed100mKmh": 24.5, "humidityPct": 24, "precipitationMm": 0.0,
    "et0EvapotranspirationMm": 18.0, "soilMoisture": 0.04, "windowDays": 3,
}
site = analyze_site(telemetry, budget_dzd=500_000_000, target_year=2030, lang="fr")
site["scores"]["scoreBreakdown"]["wind"]      # raw metric, adjustment, confidence, dominant driver
site["simulation"]["projectType"]             # auto-selected package (or project_override=...)
site["actionPlan"]["steps"]                   # 3 phased steps

compare_sites(site, analyze_site(representative_telemetry("15", "summer")), lang="ar")
rank_best_wilayas(5_000_000_000, priority="water", top_k=5)
```

`analyze_site_async(..., use_llm=True)` adds optional LLM enrichment when `ANTHROPIC_API_KEY` or
`GEMINI_API_KEY` is set (see `.env.example`): strict 3.5 s budget, any failure falls back to the
deterministic plan.

## Modules

| Module | Role |
|---|---|
| `wilaya_kb.py` | 58 wilayas: EN/FR/AR names, seat centroid, elevation, climate zone, Sonelgaz grid tier, fuel load, climate normals, flagship infrastructure; coastline, export hubs, SoutH2 corridor, Barrage Vert axis |
| `scoring.py` | `solar` (logistic GHI yield, −0.42 %/°C derating, +8…+14 agrivoltaic bonus), `wind` (Weibull ½ρ·EPF·v³ with air density + corridors), `waterShield` (aridity/stress urgency + intervention), `wildfireRisk` (VPD fire weather × fuel load), `hydrogenScore` (hybrid CF × export logistics) |
| `simulator.py` | CAPEX 110 / 145 / 135 M DZD per MW (PV / wind / agrivoltaics), SWRO, Barrage Vert fire-shield & reforestation; impact-ROI package selection; 2026–2035 S-curve projections |
| `advisor.py`, `advisor_texts.py` | Mode 1 LLM enrichment (Claude or Gemini) + Mode 2 deterministic trilingual plans citing Sonelgaz, CEREFE, DGF, ANRH, AEC, ADE, Protection Civile |
| `optimizer.py` | `compare_sites` (5 categories, localised verdict), `rank_best_wilayas` (priority-weighted top-k, budget split, re-simulated totals) |
| `pipeline.py` | `analyze_site` / `analyze_site_async` orchestration |
| `schemas.py` | Pydantic v2 models; field names match the FastAPI backend and `src/services/api.js` |

## Score semantics

* `waterShield` is an **urgency / impact** score: higher means more water stress and more impact
  for water-shield technology (desalination on the coast, solar aquifer pumping + AI drip in oases,
  hill reservoirs + wastewater reuse on the steppe).
* `wildfireRisk` reflects current weather; `structuralWildfireRisk` is the fire-season (summer)
  climatology used for infrastructure planning.
* Climate normals in the knowledge base are planning-grade orders of magnitude, not bankable
  resource assessments.

## Backend integration

The package is vendored at `backend/services/ai_engine/` (relative imports only, so it works as
`services.ai_engine`). After changing the engine, copy it again:

```bash
cp ai_engine/*.py ../algeria-greenos-backend/services/ai_engine/
```

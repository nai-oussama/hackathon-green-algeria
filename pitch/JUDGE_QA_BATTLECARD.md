# Algeria GreenOS — ESI Jury & Technical Judge Q&A Battlecard

**Rule of three:** answer in about 20 seconds, give one proof point, then stop. If a judge digs deeper, hand over to the named owner.
**Owners:** PL = Product & Pitch Lead · FE = Frontend Engineer · BE = Backend Engineer · GEO = Geo-AI & Data Engineer · RES = Domain Research & QA

All figures below come from the code (`greenos-geoai-2.0`) or from live `/api/analyze` runs on 11 Dec 2026.

---

### Q1. "You call it AI. Isn't this just a weighted formula? Where's the machine learning?" (GEO)
**Answer (20 s):** "Deliberately so. A ministry won't sign off a 1.5-billion-dinar decision on a black box. Layer A is a physics-informed scoring engine: FAO-56 solar geometry, PV thermal derating, wind shear to hub height, FAO-56 evapotranspiration. Every weight is published and returned in the API. Layer B generates the plan and the trajectory, and an optional LLM rewrites the summary text only. ML comes next, calibrated on real yield data, not as a replacement for the physics."
**Proof points:**
- `compute_scores()` in `services/scoring.py`. Solar = 0.55 × structural (NASA annual) + 0.30 × clearness index (live / FAO-56 clear-sky) + 0.15 × live absolute − thermal penalty of 1.2 pts per °C above 42 °C.
- Every response carries `meta.assumptions` and `scores.details` (clearness index, blended wind, ET₀, heat index, fuel factor).
- The LLM (Claude Haiku or Gemini Flash) is optional, has a 6 s timeout, keeps the deterministic text on failure and **never changes a number**. The prompt says "keep every number exactly".

### Q2. "How do you know the scores are right? What did you validate against?" (GEO)
**Answer:** "We validate in three ways. First, physical sanity: the solar ranking follows Algeria's known irradiance gradient, from Tamanrasset down to Algiers. Second, cross-source agreement: every request fuses live Open-Meteo with NASA's long-term normals, so one bad forecast can't flip a score. Third, every plan's first step is a ground measurement campaign. We are a screening tool, not a bankable yield study."
**Proof points:**
- NASA POWER annual GHI returned live:
  - Tamanrasset 23.1 MJ/m²/day (6.4 kWh/m²/day), Adrar 22.0 (6.1), Biskra 19.9 (5.5), Algiers 17.4 (4.8).
  - These are consistent with the Global Solar Atlas.
- Resulting solar scores: Tamanrasset 91 > Tindouf 81 > Adrar 79 > Ghardaïa 72 > Biskra 61 > Algiers 39 > Tizi Ouzou 35.
- Roadmap (days 61–90): calibrate the capacity-factor mapping against measured output of the plants commissioned in 2026 (El Foulia 300 MW, Laghrouss 200 MW).

### Q3. "Open-Meteo is about a 10 km grid. Why not Sentinel-2 at 10 m, or Sonelgaz's real grid data?" (GEO)
**Answer:** "Different questions. Sun, wind, rain and heat are mesoscale phenomena; a 10 km weather model is the right resolution for them. Sentinel-2 at 10 m tells you about land cover: is this parcel sand, crops or forest? That's on our 90-day roadmap as a land mask. Sonelgaz grid data is private, so we built a GeoJSON plug-in slot rather than pretending to have it."
**Proof points:**
- Open-Meteo forecast models are roughly 2–25 km; for Algeria they are around 10 km. NASA POWER is coarser (≈0.5°), which is why we use it only for long-term structural potential.
- Grid readiness today uses 38 approximate Sonelgaz nodes on three networks (RIN national grid, PIAT Adrar–In Salah–Timimoun pole, SKTM isolated southern grids). The **Ministry plug-in** layer is labelled "illustrative" in the UI. We never present it as real Sonelgaz data.
- Cache keys are rounded to 0.01° (≈1.1 km), which matches the input resolution, so neighbouring clicks share one fetch.

### Q4. "What happens when the free APIs rate-limit you, or the network dies on stage?" (BE)
**Answer:** "Four layers of defence. Hard timeouts on every call. A 30-minute cache that only stores live results, so an outage is retried on the next click. A fallback chain: live data, then NASA climatology, then an offline eco-zone climatology. And if our server is unreachable, the frontend runs the same engine in the browser. The UI always tells you which data you're seeing."
**Proof points:**
- Timeouts: Open-Meteo 6 s, NASA POWER 3 s, Nominatim 2.5 s, browser→backend 20 s.
- Caches: climate cache of 500 sites and geocoding cache of 1,500 sites, both with a 1,800 s TTL. The `/health` endpoint exposes `cache_size`.
- Nominatim's 1 request per second policy is enforced with an async lock (`NOMINATIM_MIN_INTERVAL_S = 1.0`). If Nominatim fails, the wilaya comes from an offline haversine lookup over the 58 wilaya seats.
- Open-Meteo's free tier is 10,000 calls/day. One ministry licence covers the commercial plan.
- UI badges: **LIVE SATELLITE DATA** vs **CACHED DEMO DATA**; `plan.confidence` is `high` (live) or `medium` (fallback).

### Q5. "Your 235 m³ of gas per MWh: where does that come from?" (RES)
**Answer:** "It's thermodynamics. A cubic metre of Algerian gas holds about 10 kWh of heat. Sonelgaz's fleet mixes efficient combined-cycle plants with older open-cycle turbines, for an average of about 42.5% efficiency. One MWh of electricity divided by 0.425 is about 2.35 MWh of heat, which is 235 cubic metres. It's a constant in our code, and the jury can change it."
**Proof points:**
- `ASSUMPTIONS["gasM3PerMwh"] = 235.0` in `services/scoring.py`. The dashboard footnote prints "235 m³ of gas … per MWh" (aligned in `src/services/api.js` on branch `pitch/hackathon-kit`).
- 1 MWh ÷ 0.425 ÷ 10 kWh/m³ ≈ 235 m³. Per MW of Saharan PV (CF 23.1%): 8,760 × 0.231 × 235 ≈ **475,000 m³/yr ≈ $152k ≈ 20.4M DZD/yr** at $0.32/m³.
- CO₂: 235 m³ × ≈1.9 kg CO₂/m³ ≈ 0.45 t at the busbar. Including transmission and distribution losses, that becomes the 0.55 t/MWh we use.

### Q6. "Unit economics. What does 1.5B DZD actually buy, and does it pay back?" (PL)
**Answer:** "In Adrar: 13.6 megawatts of tracking PV at 110 million dinars per megawatt, 27.6 gigawatt-hours a year, and 6.5 million cubic metres of gas freed, worth about 2.1 million dollars a year at export prices. That's a payback of about 6 years on gas opportunity value, net of O&M. By 2035: 60 million cubic metres and 2.6 billion dinars cumulative."
**Proof points:**
- Capex: 110M DZD/MW ≈ $820k/MW at 134 DZD/$. That is conservative against Algeria's 2024 tender range of €0.54–0.81/W.
- O&M is 1.5% of capex per year. The commissioning year counts as a half-year, and PV degrades 0.5% per year.
- Other technologies: Agrivoltaics 135M DZD/MW, Wind 175M DZD/MW, desalination capex 165,000 DZD per m³/day.

### Q7. "The dashboard shows a different payback than you just said. Which is it?" (BE)
**Answer:** "Both are right; they answer different questions. The dashboard card is conservative: it values electricity at a domestic wholesale price of 6,500 dinars per MWh, about 8.4 years in Adrar. The API values the gas we stop burning at its export price, net of O&M, about 5.9 years. The first is what Sonelgaz earns; the second is what Algeria earns. Unifying both into one toggle is a day-one roadmap item."
**Proof points:**
- Browser payback: `energyBudget / (annualMwh × 6,500)` in `src/services/api.js`.
- API payback: `energy_budget / (gas_value_usd × 134 − 1.5% O&M)` in `services/scoring.py`.

### Q8. "Why would a ministry adopt a student tool? And does the Arabic actually work?" (PL + FE)
**Answer:** "Because it speaks their language, literally and institutionally. The whole interface switches to Arabic with true right-to-left layout. The action plan names the right bodies in each language: Sonelgaz, SKTM, CEREFE, ANRH, DGF, Protection Civile. And adoption starts small: a free three-month pilot with one wilaya directorate, deployed on their own server."
**Proof points:**
- `document.documentElement.dir = "rtl"` for AR; the map stays LTR so geography doesn't mirror.
- The language choice is saved in `localStorage` and triggers a backend re-fetch, so plans are generated natively in AR/FR rather than translated client-side.
- The backend has 464 lines of trilingual templates in `services/i18n.py`, including Arabic wilaya names for all 58 wilayas.
- Example live AR output for Adrar: "سونلغاز / شركة كهرباء وطاقات متجددة (SKTM) بإشراف محافظة الطاقات المتجددة والفعالية الطاقوية (CEREFE)".

### Q9. "What about data privacy and sovereignty? Ministry data on a foreign cloud?" (BE)
**Answer:** "GreenOS processes coordinates, not people. No accounts, no personal data, no tracking. The only things that leave the server are a latitude and longitude, sent to public weather and geocoding services. Ministry layers load on-premise through the plug-in slot and never leave the building. The LLM is off by default; when enabled, it only sees scores and place names."
**Proof points:**
- The request schema is only `{lat, lon, budgetDzd, targetYear, lang}`. Pydantic `extra="forbid"` rejects anything else.
- Coordinates are bounded to Algeria's box (lat 18.8–37.3, lon −8.8–12.1). Paris returns a 422 `validation_error`.
- The LLM key is unset in `.env.example`, so the engine reports `llm_provider: null` and runs 100% deterministic.

### Q10. "Green hydrogen: you mention SoutH2. Do you actually score hydrogen?" (RES)
**Answer:** "Not as a single score yet, and we won't pretend otherwise. Today GreenOS scores each ingredient: solar and wind electrons, water and desalination, grid distance. Compare Mode pairs a Saharan generation site with a coastal export hub. The composite Green Hydrogen Readiness score, with distance to Arzew, Skikda and Béjaïa, is our first 30-day roadmap item."
**Proof points:**
- The Algiers Ministerial Declaration was signed on 1 October 2026 by Algeria, Italy, Germany, Austria and Tunisia. It targets 4 Mt H₂/yr over a ≈3,000 km corridor, with a secretariat supported by UNIDO.
- Building blocks already in the API: `scores.solar`, `scores.wind`, `ministryLayers.aquiferStressLevel`, `simulation.desalinationM3PerDay`, `comparison.distanceKm`.

### Q11. "The wildfire score for Tizi Ouzou is low. Isn't that wrong for Algeria's worst fire wilaya?" (GEO)
**Answer:** "It's December and it's been raining, so today's risk *is* low, and a live system should say so. The score is dynamic. The eco-zone fuel factor already gives Tizi Ouzou the maximum weight of 1.0. Feed it an August heatwave profile, 36 °C, 30% humidity, dry soil, and it scores 78, Severe, and the plan raises a Protection Civile alert. A static hazard map can't do that."
**Proof points:**
- Live today: fire 18, humidity 86.9%, ET₀ 3.1 mm over 3 days.
- Fire risk = (0.35 heat + 0.25 dryness + 0.15 rain deficit + 0.15 soil dryness + 0.10 gust) × 100 × (0.3 + 0.7 × fuel). Alert at 60 or above, watch at 35 or above.
- The **Green Dam & wildfire risk** layer marks the 8 hotspot wilayas regardless of season.

### Q12. "What's defensible here? Couldn't Esri or a big consultancy build this in a month?" (PL)
**Answer:** "They could build a map. They don't have the Algerian decision layer: eco-zone fuel factors, the SASS fossil-water rule, the Barrage Vert axis, the RIN/PIAT/SKTM grid logic, DZD economics, and action plans that name our institutions in Arabic and French. That local knowledge is encoded, tested and running. Every pilot adds ministry GeoJSON that only we integrate."
**Proof points:**
- 58-wilaya reference table with official codes and FR/AR names, plus four eco-zones.
- 7 project types with Algerian cost models, 38 grid nodes, a 9-point Barrage Vert axis, and wind-corridor and forest wilaya sets.
- The full stack runs on one VPS. Year-1 target ≈57M DZD ARR from 3 B2G licences + 10 exporters + 20 EPC seats.

---

## Danger zone: never say this
- "We use Sonelgaz grid data." **No.** The grid nodes are approximate public locations; the plug-in corridor is labelled illustrative.
- "We have a hydrogen score." **No.** It's on the roadmap.
- "Satellite imagery." Say **satellite-derived telemetry**. Open-Meteo and NASA POWER are reanalysis and model products that use satellite inputs; we don't process raw imagery.
- "7-day forecast" when the backend is on. The backend uses a **3-day** window (`FORECAST_DAYS = 3`). The UI label "7-day mean" comes from the in-browser engine.
- Any payback number without saying which basis (Q7).

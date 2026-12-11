---
marp: true
theme: default
paginate: true
size: 16:9
backgroundColor: "#071014"
color: "#e2e8f0"
style: |
  section { font-family: "Inter", "Segoe UI", system-ui, sans-serif; padding: 56px 72px; }
  h1 { color: #34d399; font-size: 46px; letter-spacing: -0.5px; }
  h2 { color: #f2b84b; font-size: 34px; }
  h3 { color: #22d3ee; font-size: 24px; }
  strong { color: #ffffff; }
  table { font-size: 20px; }
  th { background: #0f1f26; color: #34d399; }
  td { background: #0b161b; }
  code { background: #0f1f26; color: #f2b84b; }
  footer { color: #64748b; }
  section.lead h1 { font-size: 58px; }
footer: "Algeria GreenOS · ESI Hackathon 2026"
---

<!-- _class: lead -->

# Algeria GreenOS

## Turning Satellite Telemetry into Sovereign Green Infrastructure Decisions

**One click. Any of 58 wilayas. Live data → 4 Geo-AI scores → DZD plan → 2035 impact.**

Team ESI · 5 engineers · Live demo, not mock-ups

<!--
Visual layout: full-bleed dark map screenshot of Algeria with the 4 layers on, 40% black overlay. Title top-left, the "One click" line in amber at the bottom. ESI logo bottom-right.

Speaker notes:
"Algeria is about to spend billions of dollars deciding where to put solar plants, trees and water. Today that decision takes months per site. We built a platform that makes it in about a second, for any point in the country, with live satellite data. Let me show you why that matters."
-->

---

## The Billion-Dinar Blind Spot

- **Fragmented GIS.** Sonelgaz, DGF, ANRH and the wilayas each keep their own maps. None of them sees energy, water and fire together.
- **Slow feasibility.** 3–9 months and 10–60M DZD per consultant study, *before* a single panel is ordered.
- **Gas opportunity cost.** Every MWh from gas burns **≈235 m³** that could have been exported. The 15 GW programme at stake is worth **≈7.1 bcm/year ≈ $2.27B/year** of exportable gas.
- **Reactive spending.** Wildfire and drought budgets are spent *after* the fire or the dry well. They are not prioritised before it.

<!--
Visual layout: 4 icon tiles in a 2×2 grid (map-layers, hourglass, gas flame, fire). Each tile has one bold number: "4 silos", "3–9 months", "7.1 bcm/yr", "after, not before". Amber accent on the gas tile: it is our hook.

Speaker notes:
"Four problems. The data is split across institutions. Studies are slow and expensive. Every unit of power we make from gas is gas we don't sell. With the engine's own constants, the 15,000 MW programme frees about 7 billion cubic metres a year, worth over 2 billion dollars. And fire and drought money is spent after the disaster. The blind spot isn't a lack of data. It's that nobody fuses it into a decision."
-->

---

## Our Solution: One Geo-AI Command Center for All 58 Wilayas

| Click anywhere → in ~1 s you get | |
|---|---|
| **Live telemetry** | Open-Meteo forecast + NASA POWER climatology + OSM Nominatim place name |
| **4 Geo-AI scores (0–100)** | Solar & Agrivoltaics · Wind Energy · Water/Drought Shield · Wildfire & Heat Risk |
| **Recommended project** | 7 types: Solar Farm, Agrivoltaics, Wind Farm, Forest Shield, Green Dam, Urban Rooftop, Solar Desalination |
| **What-if DZD simulator** | 10M → 5B DZD slider: MW, homes, jobs, gas freed, CO₂, payback |
| **2026–2035 trajectory** | Cumulative CO₂ & energy to any target year |
| **Compare Mode** | Site A vs Site B: winner per metric + best overall |
| **Institutional action plan** | Sonelgaz/SKTM, CEREFE, ANRH, DGF, Protection Civile, in **EN · FR · AR (RTL)** |

<!--
Visual layout: left 55%, a screenshot of the dashboard (scores + budget card). Right 45%, this table as 7 stacked chips. Pulse dot animation on "LIVE SATELLITE DATA".

Speaker notes:
"GreenOS is a single map. Click any point and we fetch live weather from Open-Meteo, 20-year climatology from NASA, and the place name from OpenStreetMap. The engine returns four scores, picks one of seven project types, turns your dinar budget into megawatts and gas freed, projects to 2035, and writes the action plan with the right Algerian institutions, in English, French or Arabic."
-->

---

## Live Architecture & Technical Moat

```
 React 18 + Leaflet + Recharts (Vite, Tailwind)   ──POST /api/analyze──▶   FastAPI (Pydantic v2, async httpx)
  4 map layers · Compare · DZD slider · EN/FR/AR                            │
  in-browser fallback engine if backend down        ◀── JSON (strict) ──    ├─ Open-Meteo  (3-day, 6 s timeout)
                                                                            ├─ NASA POWER  (climatology, 3 s)
                                                                            ├─ Nominatim   (1 req/s, 2.5 s)
                                                                            ├─ Geo-AI engine: physics-informed scoring
                                                                            ├─ Ministry layers: 38 Sonelgaz nodes, SASS, Barrage Vert
                                                                            └─ Optional LLM (Claude/Gemini) rewrites summary only
```

- **Physics-informed, not black-box.** FAO-56 clear-sky radiation, PV thermal derating, Hellmann 1/7 wind shear 50→100 m, FAO-56 ET₀.
- **Zero-crash.** Parallel fetch, hard timeouts, 30-min TTL cache, 4-level fallback (live → NASA → offline eco-zone → in-browser).
- **Ministry GIS plug-in.** GeoJSON slot for the Sonelgaz HV grid and ANRH wells, kept on-premise.

<!--
Visual layout: architecture diagram as boxes. Frontend box left (green), FastAPI box centre (amber), 3 data-source clouds right (cyan). One red dashed arrow "fallback" from the frontend to its own in-browser engine. Measured latency badge: "0.4–1.4 s live".

Speaker notes:
"Our moat is three things. First, it's physics, not a black box: FAO-56 solar geometry, PV heat derating, wind shear to hub height. Every weight is public in the code and returned in the API. Second, it never crashes: four levels of fallback, down to an offline climatology per eco-zone. Third, a ministry can plug its private grid and well data in as GeoJSON without it ever leaving their servers. The LLM is optional and only rewrites prose. It never touches a number."
-->

---

## Use Case 1: Saharan Solar, Wind & SoutH2 Hydrogen Corridors

**Adrar** (live, 11 Dec 2026): Solar **79** · Wind **57** · Grid: Adrar PIAT node **1 km** → *High priority*
**Tindouf**: Solar **81** · SKTM isolated grid · inside our wind-corridor wilayas (+6 wind bonus)

| 1.5B DZD in Adrar | Result |
|---|---|
| Utility PV, single-axis trackers | **13.6 MW** · 27.6 GWh/yr |
| Gas freed for export | **6.5M m³/yr ≈ $2.1M/yr** |
| By 2035 | **60M m³ gas · 2.58B DZD · 141,000 t CO₂** |

**SoutH2 pairing:** Compare Mode puts Pin A on Adrar/Tindouf electrons and Pin B on the Arzew, Skikda or Béjaïa export coast, with the Water layer's desalination plants. Electrons + water + port in one view.

<!--
Visual layout: map crop of the Sahara with the Clean Energy layer on (amber solar hotspots, cyan wind circles at Kabertene and Tindouf). A dashed arrow from Adrar to Arzew labelled "SoutH2: 4 Mt H₂/yr target (Algiers Declaration, 1 Oct 2026)".

Speaker notes:
"Adrar scores 79 on solar today, one kilometre from the PIAT grid node. One and a half billion dinars buys 13.6 megawatts and frees 6.5 million cubic metres of gas a year. Over the decade that's 60 million cubic metres and 2.6 billion dinars. For hydrogen, the Algiers Declaration of October 1st targets 4 million tonnes a year to Europe. Hydrogen needs electrons, water and a port. Compare Mode puts all three on one screen. A single hydrogen-readiness score is the first item on our roadmap. Today we show it with the layers we already have."
-->

---

## Use Case 2: Barrage Vert & AI Wildfire Shield

**Layer "Green Dam & wildfire risk"** shows the Barrage Vert belt + 8 fire hotspots: Tizi Ouzou, Béjaïa, Jijel, Skikda, El Tarf, Blida, Tlemcen, Bouira.

- **Wildfire & Heat Risk** = heat 35% + dryness 25% + rain deficit 15% + soil dryness 15% + gusts 10%, × eco-zone **fuel factor** (Tell forest 1.0 → deep Sahara 0.15)
- Fire ≥ 60 → **Protection Civile alert** · ≥ 35 → watch
- **Tizi Ouzou today: 18 (Low)**, winter rain. An August heatwave profile scores **75+ (Severe)**. Live, not a static hazard map.
- **Forest Shield, 1.5B DZD:** **3,750 ha reforested + 3.75 MW solar** · ≈21,900 t CO₂/yr
- DGF 2026–27: **47,917 ha** programmed, **34,318 ha / 27.45M seedlings** for the Barrage Vert. GreenOS ranks *which* parcels.

<!--
Visual layout: split screen. Left: Tizi Ouzou with red hotspot circles. Right: a gauge reading 18 (green) beside a ghost gauge at 78 (red) labelled "same engine, August profile".

Speaker notes:
"Northern maquis wilayas burn every summer. Our fire score fuses five live drivers and weights them by how much fuel the landscape has. Today, in December, Tizi Ouzou reads 18, low, because it's been raining. That's the point: it's live. Feed it an August heatwave and it goes red, and the plan raises a Protection Civile alert. For the Barrage Vert, the DGF has 47,917 hectares to plant this season. GreenOS tells them which parcels have water, low fire risk and grid power for pumping."
-->

---

## Use Case 3: Oasis Agrivoltaics & Water Shield

**Biskra** (Ziban dates) · **Ghardaïa** (M'zab): oases on the fossil **SASS/NWSAS** aquifer, ET₀ up to 9–12 mm/day

- **Water/Drought Shield** = rain 30 + humidity 25 + soil moisture 25 + ET₀ deficit 20
- ANRH layer: aquifer system + stress level. **SASS is never "low"** (fossil water).
- **Agrivoltaics** auto-recommended: elevated PV shades drip-irrigated crops and cuts evaporation

| 1.5B DZD | Biskra | Ghardaïa |
|---|---|---|
| Capacity | 11.1 MW | 11.1 MW |
| Irrigated, shaded crops | 20 ha | 20 ha |
| Energy / Gas freed per yr | 19.9 GWh / 4.67M m³ | 20.8 GWh / 4.88M m³ |
| Jobs | 133 | 133 |

Biskra sits **16.7 km** from the Barrage Vert axis: one site, three programmes.

<!--
Visual layout: date-palm photo strip at the top, washed dark. The Water layer is on: the SASS dashed polygon in sky-blue. The table on the right.

Speaker notes:
"In the oases every drop is fossil water. Our water shield combines rain, humidity, soil moisture and evaporation, and our ANRH layer flags the aquifer: SASS is never rated low stress. The engine recommends agrivoltaics: panels high enough to farm under, shading the crops. In Biskra, 1.5 billion dinars gives 11 megawatts over 20 hectares of irrigated crops and 133 jobs. And Biskra is inside the Barrage Vert belt, so the same click serves energy, water and forestry."
-->

---

## Techno-Economic Impact Simulator

**What-if DZD slider:** log scale, **10M → 5B DZD** · **Target-year slider:** 2026 → 2035

```
capacity_MW  = budget × energy_share / cost_per_MW        (110M DZD/MW utility PV … 175M wind)
energy_MWh   = MW × 8760 × CF                              (CF from live score + heat derating)
gas_freed_m³ = energy_MWh × 235                            → × $0.32/m³ × 134 DZD/$
CO₂_t        = energy_MWh × 0.55  + reforested_ha × 5
trajectory   = 2026 half-year ramp, −0.5 %/yr PV degradation, saplings mature over 6 yrs
```

| National scale (engine constants) | Gas freed / yr | Value / yr |
|---|---|---|
| Phase 1: 3,200 MW | **1.52 bcm** | $485M · 65B DZD |
| Full 15,000 MW | **7.10 bcm** | $2.27B · 305B DZD |

<!--
Visual layout: a GIF/screen-capture of the budget slider moving from 500M to 1.5B with the stat tiles updating. The Recharts 2026–2035 area chart below it. The formulas in a monospace card.

Speaker notes:
"Drag the slider and every number recomputes in the browser in real time. The maths is transparent: budget to megawatts by technology cost, megawatts to energy with a capacity factor driven by the live score and derated for heat, energy to gas at 235 cubic metres per megawatt-hour, priced at the export price. Scale that to the national programme: phase one alone frees 1.5 billion cubic metres a year. The full 15 gigawatts frees 7 billion, about 2.3 billion dollars every year."
-->

---

## Go-To-Market & B2G/B2B Monetization

| Customer | Offer | Price |
|---|---|---|
| **Ministry of Energy · Sonelgaz · CEREFE** | Site ranking for the remaining 11.8 GW (≈$9.8B to 2035), off-grid kit targeting | **18M DZD/yr** national licence |
| **DGF · Ministry of Agriculture · Protection Civile** | Barrage Vert parcel ranking + daily fire score | **9M DZD/yr** |
| **ANRH · Ministry of Water Resources** | Aquifer stress + desalination siting | **7.5M DZD/yr** |
| **CBAM-exposed exporters** (fertiliser, steel, cement) | Captive-solar sizing + CO₂ evidence pack | **1.2M DZD/yr/plant** + 350k/pack |
| **EPC developers & IPPs** | Pre-tender screening + API | **45k DZD/seat/month** · 15 DZD/call |

**Entry:** a 3-month free pilot with one wilaya directorate → a national licence. **Year-1 target ≈ 57M DZD ARR.**

<!--
Visual layout: a funnel graphic. Top "Pilot (free, 1 wilaya)", middle "Ministry licence", bottom "B2B API". The table sits to the right. Small CBAM badge: "definitive since 1 Jan 2026".

Speaker notes:
"We sell to the state first, because the state is the one placing solar, trees and water. A free pilot with one wilaya, then a national licence: 18 million dinars a year for energy, less than half of a single consultant study. Then B2B. Since January, EU CBAM charges carbon at the border, so fertiliser and steel exporters need numbers on avoided CO₂. And EPC firms bidding Sonelgaz tenders pay per seat and per API call. Year one target: 57 million dinars recurring."
-->

---

## Team ESI & 90-Day Post-Hackathon Pilot Roadmap

**Team (5):** Product & Pitch Lead · Frontend/Map Engineer (React, Leaflet, RTL) · Backend Engineer (FastAPI, caching) · Geo-AI & Data Engineer (scoring, NASA/Open-Meteo) · Domain Research & QA (policy, institutions, demo safety)

| Days | Milestone |
|---|---|
| **0–30** | **Green Hydrogen Readiness** composite score (electrons + water + port distance to Arzew/Skikda/Béjaïa) · unify browser & API payback |
| **31–60** | Pilot MoU with one wilaya (Biskra or Tizi Ouzou) · load real Sonelgaz HV / ANRH GeoJSON in the plug-in slot · daily 58-wilaya fire batch for Protection Civile |
| **61–90** | Sentinel-2 land-cover mask + Global Solar Atlas cross-check · signed PDF/JSON CBAM evidence pack · on-premise Docker deployment |

**Ask:** one ministry or wilaya directorate as a pilot partner, and access to one GeoJSON layer.

<!--
Visual layout: 5 avatar circles with role labels in a row. Below them, a 3-column timeline (30/60/90) with icons: H₂ molecule, handshake, satellite.

Speaker notes:
"We are five ESI engineers covering product, frontend, backend, Geo-AI and domain research. In 90 days: first the hydrogen-readiness score. Then a pilot in one wilaya with real Sonelgaz and ANRH layers. Then Sentinel-2 land cover and a signed CBAM evidence pack. Our ask is simple: one directorate willing to pilot, and one data layer. Give us that and in 90 days you'll have a decision engine for your own territory. Thank you."
-->

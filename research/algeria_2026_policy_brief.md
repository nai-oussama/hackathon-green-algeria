# Algeria GreenOS — 2026 National Alignment & Market Research Brief

**Prepared for:** ESI Hackathon jury, Ministry of Energy and Renewable Energies, Sonelgaz, DGF, ANRH
**Date:** 11 December 2026 · **Product version:** Geo-AI engine `greenos-geoai-2.0` (FastAPI) + React/Leaflet frontend
**Team:** ESI Algiers, 5-person computer science team

---

## 0. Executive summary

Algeria is executing four large state programmes at the same time, and they all depend on the same question: *what should be built at this point on the map?* Those programmes are the 15 GW solar rollout, the SoutH2 hydrogen corridor, the Barrage Vert relaunch and the water-security agenda. Today each ministry answers that question with its own GIS, its own consultants and its own months-long feasibility studies.

**Algeria GreenOS answers it in about one second for any point in the 58 wilayas.** One click fetches live telemetry from Open-Meteo, long-term climatology from NASA POWER and the place name from OpenStreetMap Nominatim. The deterministic, physics-informed Geo-AI engine then returns:

- four 0–100 scores: Solar & Agrivoltaics, Wind Energy, Water/Drought Shield, Wildfire & Heat Risk;
- a recommended project type and an institutional action plan in EN, FR or AR;
- a DZD budget simulation that values the natural gas freed for export at **235 m³ per MWh**;
- a year-by-year 2026–2035 trajectory.

**Economic hook.** The engine's own constants say every MW of Saharan solar frees about **475,000 m³ of gas per year**. Applied to the full 15,000 MW programme at a 23% capacity factor, that is **≈7.1 billion m³ of gas per year** freed for export. At the engine's $0.32/m³ pipeline price, that is worth **≈$2.27 billion (≈305 billion DZD) per year**.

---

## 1. Energy transition & solar rollout

### 1.1 The national programme
| Item | Status (December 2026) | Source |
|---|---|---|
| National target | **15,000 MW** of renewable capacity by **2035** | Ministry of Energy and Renewable Energies (MEER), 2026 Finance Bill statement |
| First phase | **3,200 MW** across 14 wilayas, under way (contracted as 3,000 MW / 20 plants in March 2024) | MEER; Sonelgaz contracts, March 2024 |
| Investment horizon | **≈$9.8 billion** estimated for the remaining **11.8 GW** to 2035 | Algérie-Eco, August 2026, citing official data |
| 2026 commissioning | El Foulia (El Oued, 300 MW, October 2026); Laghrouss (Biskra, 200 MW) and Tendla (El M'Ghair, 200 MW) in the 2026 commissioning list | Enerdata; MEER |
| Storage | Sonelgaz tender for **300 MW of battery storage** at three existing plants, bids due 30 December 2026 | Enerdata / Algérie360 |
| Off-grid | **1,970 stand-alone solar systems with batteries** for non-connected households in **17 wilayas** (first phase, announced December 2026). Sonelgaz also funds indoor wiring and appliances. | Algérie-Eco, 9 December 2026; Awras |

> **Source note for the team.** The pitch brief we were given cited "$24.5B to 2035" for the whole programme. I could not find a public source for that figure, so we **do not quote it on stage**. The defensible figure is **$9.8B for the remaining 11.8 GW**. The brief also cited "38.8M shrubs" for the Barrage Vert; the published 2026–2027 figure is **27.45M seedlings on 34,318 ha**, and that is the one we use.

### 1.2 Why gas substitution is the #1 economic hook
Algeria generates almost all of its electricity from natural gas. Every MWh a solar panel produces is a MWh Sonelgaz does not burn gas for, and that gas can be sold to Europe through Transmed/Medgaz or as LNG from Arzew and Skikda.

The GreenOS simulator makes this explicit (`backend/services/scoring.py`, `ASSUMPTIONS`):

| Constant | Value | Meaning |
|---|---|---|
| `gasM3PerMwh` | **235 m³/MWh** | gas burned per MWh by the Sonelgaz fleet (blend of CCGT and open-cycle) |
| `gasExportUsdPerM3` | **$0.32/m³** | ≈ $9/MMBtu pipeline export price |
| `dzdPerUsd` | **134** | exchange rate |
| `gridEmissionTPerMwh` | **0.55 t CO₂/MWh** | gas-dominated grid, losses included |
| `householdMwhPerYear` | **2.4 MWh** | average Algerian household |

**National scale (engine constants, 23% CF):**

| Scenario | Energy/yr | Gas freed/yr | Export value/yr | CO₂ avoided/yr |
|---|---|---|---|---|
| Phase 1: 3,200 MW | 6,447 GWh | **1.52 bcm** | $485M (65B DZD) | 3.55 Mt |
| Full programme: 15,000 MW | 30,222 GWh | **7.10 bcm** | $2.27B (305B DZD) | 16.6 Mt |

**Site scale (live `/api/analyze` run, 11 Dec 2026, budget 1.5B DZD):**

| Site | Project | Capacity | Energy/yr | Gas freed/yr | Export value/yr | Payback* |
|---|---|---|---|---|---|---|
| Adrar | Utility solar PV | 13.6 MW | 27.6 GWh | 6.49M m³ | $2.08M | 5.9 yrs |
| Tamanrasset | Utility solar PV | 13.6 MW | 28.9 GWh | 6.79M m³ | $2.17M | 5.6 yrs |
| Tindouf | Utility solar PV | 13.6 MW | 27.8 GWh | 6.54M m³ | $2.09M | 5.8 yrs |
| Ghardaïa | Agrivoltaics | 11.1 MW | 20.8 GWh | 4.88M m³ | $1.56M | 8.0 yrs |
| Biskra | Agrivoltaics | 11.1 MW | 19.9 GWh | 4.67M m³ | $1.49M | 8.4 yrs |

*API payback is calculated on the **gas-export opportunity value**, net of O&M at 1.5% of capex per year. The dashboard card shows a more conservative **domestic-tariff payback** (6,500 DZD/MWh). See the Q&A battlecard, Q7.

### 1.3 What GreenOS adds
- **Site pre-qualification in seconds.** Today a CEREFE/Sonelgaz feasibility study takes months. GreenOS is a screening layer that ranks candidate sites before money is spent on a ground irradiance campaign. The action plan's first step is "12-month ground irradiance campaign".
- **Grid readiness for every click.** `ministryLayers.sonelgazGridDistanceKm` and `gridNetwork` classify each site against 38 Sonelgaz HV and isolated-grid nodes on three networks:
  - **RIN**: the national interconnected grid;
  - **PIAT**: the Adrar–In Salah–Timimoun pole;
  - **SKTM**: isolated southern grids.
- **Off-grid targeting.** Low grid readiness (`gridReadinessLevel: "low"`) combined with a high solar score marks a candidate for the stand-alone solar-kit programme.

---

## 2. Green hydrogen & the EU CBAM shield

### 2.1 Context
- **EU CBAM** has been in its **definitive period since 1 January 2026**. EU importers of cement, iron and steel, aluminium, fertilisers, hydrogen and electricity must surrender CBAM certificates for embedded emissions. Algerian exporters of fertilisers (Arzew, Annaba), steel (Bellara, Oran) and cement are directly exposed.
- **SoutH2 Corridor.** On **1 October 2026**, energy ministers from Algeria, Italy, Germany, Austria and Tunisia signed the **Algiers Ministerial Declaration**. It creates a secretariat supported by UNIDO for a ≈3,000 km pipeline targeting **4 million tonnes of hydrogen per year** to Europe, about 10% of projected EU clean-hydrogen demand by 2040. It is a declaration of political intent, not a financing commitment.

### 2.2 How GreenOS serves the hydrogen value chain today
Green hydrogen needs three things in the same place: **cheap electrons, water, and a route to export.** GreenOS already scores each of them:

| Hydrogen input | GreenOS signal (built) | Field in API |
|---|---|---|
| Cheap solar electrons | Solar & Agrivoltaics score (NASA POWER annual + live clearness + PV thermal penalty) | `scores.solar`, `scores.details.solarAnnualMj` |
| Wind for higher electrolyser load factor | Wind score at 100 m hub height (live + NASA 50 m long-term normal sheared to 100 m) + corridor bonus | `scores.wind`, `details.blendedWind100mKmh` |
| Water for electrolysis | Water/Drought Shield + ANRH aquifer system & stress | `scores.waterShield`, `ministryLayers.aquiferStressLevel` |
| Coastal desalination | `SOLAR_DESALINATION` project type (SWRO at 165,000 DZD per m³/day) | `simulation.desalinationM3PerDay` |
| Grid / evacuation | Distance to nearest Sonelgaz node | `ministryLayers.sonelgazGridDistanceKm` |

**Pairing logic the team demos.** With **Compare Mode**, put Pin A on a high-yield Saharan generation site (Adrar or Tindouf, solar score ~80) and Pin B on a coastal export hub (Arzew/Oran, Skikda or Béjaïa, with a desalination plant on the Water layer). GreenOS shows the energy winner, the water winner and the distance between the two pins in km. That is exactly the generation-to-export pairing a SoutH2 pre-feasibility study needs.

**Not yet built (roadmap).** A single composite **Green Hydrogen Readiness** score does not exist in v2.0. It is the first item on the 90-day roadmap: a weighted blend of `max(solar, wind)`, water/desalination access, grid distance and haversine distance to Arzew, Skikda and Béjaïa. **On stage we present hydrogen as a use case of existing layers, never as a finished score.**

### 2.3 CBAM shield for industrial exporters
A CBAM-exposed plant needs to know where it can source verifiable renewable electricity, and how much carbon it avoids. GreenOS returns `annualCo2SavedTons` and a 2026–2035 `cumulativeCo2Tons` trajectory for any site and budget, so an exporter can size a captive solar plant and estimate the avoided emissions. The roadmap tier adds a signed PDF/JSON evidence pack for the exporter's MRV (monitoring, reporting and verification) file.

---

## 3. Barrage Vert & wildfire prevention

### 3.1 Context
- **Barrage Vert relaunch.** The programme was relaunched on **29 October 2023** in Djelfa with a **75 billion DZD** budget. It covers **4.7M ha across 13 steppe wilayas**. **42,376 ha** were planted across the 2023–2026 programmes (DGF, reported October 2026).
- **DGF 2026–2027 campaign.** **47,917 ha** are programmed in total, including **34,318 ha and 27.45M seedlings** for the Barrage Vert.
- **Wildfire.** Northern maquis and cork-oak wilayas carry most of the burned area each summer: Tizi Ouzou, Béjaïa, Jijel, Skikda and El Tarf. **Protection Civile** pre-positions columns there from June to October.

### 3.2 What GreenOS does (built)
- **Map layer "Green Dam & wildfire risk"** draws the Barrage Vert belt polygon and eight wildfire hotspots:
  - Tizi Ouzou, Béjaïa, Jijel, Skikda, El Tarf, Blida, Tlemcen, Bouira.
- **Wildfire & Heat Risk score** (0–100, higher means more danger). It combines five live drivers:
  - heat 35%, humidity dryness 25%, rain deficit 15%, soil dryness 15%, peak 100 m wind 10%.
  - The result is scaled by a **fuel factor** per eco-zone: 1.0 for the Tell forest belt, 0.15 for the deep Sahara.
  - Fire ≥ 60 generates a **Protection Civile alert** in the local context. Fire ≥ 35 generates a watch.
- **Barrage Vert proximity.** Each site's distance to the Barrage Vert axis is reported as `barrageVertDistanceKm`:
  - inside ≤ 60 km, edge ≤ 120 km, outside beyond that.
  - Example: Biskra is **16.7 km** from the axis, so it is *inside*.
- **Budget split.** The `FOREST_SHIELD` and `GREEN_DAM` project types split the budget between energy and planting:
  - Forest Shield: 30% solar / 70% reforestation at 280,000 DZD/ha.
  - Green Dam: 35% / 65% at 220,000 DZD/ha.
  - Example: 1.5B DZD in Tizi Ouzou returns **3,750 ha reforested plus 3.75 MW of solar**, and **≈21,900 t CO₂ avoided per year**.
- **Seasonality is a feature.** Tizi Ouzou reads **fire risk 18 (Low)** on 11 December 2026, under winter rain and 70%+ humidity. The same inputs in an August heatwave (40 °C, 20% RH, no rain, dry soil) push the score above 75, the **Severe** band. The score is live, not a static hazard map.

### 3.3 Value for DGF & Protection Civile
GreenOS turns the DGF planting target into a **site-ranked list**: which plateau communes sit inside the belt, have the best water shield and are closest to grid power for pumping. For Protection Civile, the daily fire score of the five maquis wilayas becomes a dispatch-priority signal. The 90-day roadmap adds a scheduled job that computes the score for all 58 wilaya seats every morning.

---

## 4. Water security & oasis agrivoltaics

### 4.1 Context
- **High plateaus.** Water stress comes from low rain, high evapotranspiration and overdrawn steppe aquifers (Djelfa, M'Sila, Laghouat).
- **Saharan oases.** Biskra (Ziban dates), Ghardaïa (M'zab) and El Oued (Souf) irrigate from the **North-Western Sahara Aquifer System (NWSAS/SASS)**. That water is fossil and is not recharged at human timescales. Evaporation runs to **9–12 mm/day** of reference ET₀.
- **ANRH** (Agence Nationale des Ressources Hydrauliques) manages the borehole and aquifer data. **ADE** and **ONA** operate the networks, and the coastal SWRO desalination plants are El Magtaa, El Hamma, Fouka, Cap Djinet and Souk Tlata.

### 4.2 What GreenOS does (built)
- **Water/Drought Shield score** (0–100, higher means more water-secure). It sums rain (30 pts), humidity (25), soil moisture 0–7 cm (25) and the FAO-56 ET₀ deficit (20).
- **ANRH aquifer intelligence.** Each site is classified into one of four aquifer systems: `sass`, `hoggar`, `steppe` or `coastal`. It also gets a stress level: `critical`, `high`, `moderate` or `low`. **SASS is never "low"**, because fossil water is always at least "moderate".
- **Agrivoltaics.** Panels raised above crops cut evaporation and heat stress on the plants:
  - cost 135M DZD/MW, 1.8 ha/MW, **1.8 ha of drip-irrigated crops per MW**, 12 jobs/MW;
  - recommended automatically for oasis wilayas unless wind dominates;
  - Biskra and Ghardaïa at 1.5B DZD each give **11.1 MW and 20 ha of shaded, irrigated crops**, ≈20 GWh/yr and ≈4.7–4.9M m³ gas/yr.
- **Water layer.** It shows the NWSAS/SASS polygon, the 750 km In Salah–Tamanrasset transfer, five major dams and five desalination plants.
- **Solar desalination.** The `SOLAR_DESALINATION` project is recommended for non-forest, non-metropolitan coastal wilayas. 55% of the budget goes to PV and 45% to SWRO capacity.

---

## 5. B2G & B2B business model

| Target customer | Value proposition | Pricing / licensing tier (DZD) | Data plug-in API |
|---|---|---|---|
| **Ministry of Energy / Sonelgaz / CEREFE** | Screen and rank candidate sites for the 11.8 GW still to tender. Grid readiness against RIN/PIAT/SKTM. Off-grid targeting for the 1,970-kit programme and its next phases. | **National Energy licence: 18M DZD/year.** Unlimited users, on-premise deployment, Sonelgaz HV GeoJSON plugged in. Pilot: 3 months free. | `POST /api/analyze`, `POST /api/compare`. Plug-in slot ingests the Sonelgaz HV grid GeoJSON (replaces the illustrative corridor). |
| **DGF / Ministry of Agriculture** | Rank Barrage Vert planting parcels by water shield and fire risk. Daily wildfire score for the maquis wilayas. Forest Shield / Green Dam budget split. | **Forest & Steppe licence: 9M DZD/year.** 13 Barrage Vert wilayas + 5 maquis wilayas. Protection Civile seats included. | Batch scoring job (roadmap) + `wildfireRisk`, `barrageVertDistanceKm` fields. |
| **ANRH / Ministry of Water Resources** | Aquifer stress per site, ET₀ and soil-moisture monitoring, desalination siting for coastal wilayas. | **Water licence: 7.5M DZD/year.** | Plug-in slot ingests ANRH wells, piezometers and dams GeoJSON. `aquiferSystem`, `aquiferStressLevel` fields. |
| **CBAM-exposed industrial exporters** (fertiliser, steel, cement) | Size captive solar plants, quantify avoided CO₂ for 2026–2035, prepare an evidence pack for EU importers. | **Industrial tier: 1.2M DZD/year per plant**, plus **350,000 DZD per evidence pack**. | `simulation.annualCo2SavedTons`, `projections[].cumulativeCo2Tons`. Exported PDF report. |
| **EPC developers & IPPs** bidding Sonelgaz tenders | Pre-screen sites before ground campaigns. Compare candidate sites side by side. Defend yield and gas-value numbers in bids. | **Pro seat: 45,000 DZD/month.** **API: 15 DZD per analysis call** above 2,000 calls/month. | Full REST API with OpenAPI docs at `/docs`. JSON schema fixed by Pydantic models. |

**Revenue logic, year 1 target.** One energy licence, one forest licence and one water licence give 34.5M DZD of B2G revenue. Ten exporters give 12M DZD. Twenty EPC seats give 10.8M DZD. **Total ≈57M DZD (≈$425k) ARR.** The run cost is low: Open-Meteo, NASA POWER and Nominatim are free under their fair-use terms, and the engine runs on one VPS. Commercial-scale Open-Meteo use requires their paid API plan, which we budget at about €1,000/year.

---

## 6. Competitive matrix

| Capability | **Algeria GreenOS** | ArcGIS Pro / QGIS | Static weather apps (Windy, Meteoblue, AccuWeather) | Consultant feasibility study |
|---|---|---|---|---|
| Time to a site decision | **~1 s per click** (0.4–1.4 s measured live) | Days to weeks (analyst builds the model) | Instant, but no decision | 3–9 months |
| Live telemetry (Open-Meteo) + NASA POWER climatology fused | **Yes**, merged per request | Manual data import | Live only, no long-term normals | Snapshot |
| Algeria-specific scoring (eco-zones, fuel factor, Barrage Vert, SASS) | **Yes**, all 58 wilayas | No, must be built | No | Yes, per project |
| Budget in DZD → MW, GWh, gas freed, jobs, CO₂ | **Yes**, live slider | No | No | Yes, static |
| 2026–2035 trajectory | **Yes** | No | No | Sometimes |
| Two-site comparison | **Yes**, Compare Mode (Pin A vs Pin B) | Manual | No | No |
| Institutional action plan (Sonelgaz, CEREFE, ANRH, DGF, Protection Civile) | **Yes**, EN/FR/AR | No | No | Yes, FR only typically |
| Arabic RTL interface | **Yes** | Partial | Partial | No |
| Works offline / degraded network | **Yes**: cached readings, NASA-only and offline eco-zone climatology fallbacks | Yes (desktop) | No | n/a |
| Ministry GeoJSON plug-in | **Yes** (slot built, sample loaded) | Yes | No | n/a |
| Cost | 45k DZD/month per seat to 18M DZD/year per national licence | ≈$700–4,000 per seat per year (ArcGIS); QGIS free but needs GIS staff | Free to low | 10–60M DZD per study |

**Positioning.** GreenOS does not replace ArcGIS for cadastral work or a bankable yield study. It is the **decision layer before both**: it tells a ministry which 20 sites out of 2,000 deserve a study.

---

## 7. Risks & mitigations

| Risk | Mitigation |
|---|---|
| Open-Meteo grid resolution is ≈1–11 km, depending on the model | GreenOS is a screening tool. Step 1 of every plan is a ground campaign. The roadmap adds Sentinel-2 land cover and the Global Solar Atlas. |
| Ministry data is not public (Sonelgaz HV, ANRH wells) | The plug-in slot ingests GeoJSON on-premise. Data never leaves the ministry server. |
| API outage on stage or in the field | Hard timeouts (Open-Meteo 6 s, NASA 3 s, Nominatim 2.5 s), TTL caches (30 min), and fallback chain: live → NASA climatology → offline eco-zone climatology → in-browser engine. |
| Over-trust in a "black box AI" | The scores are deterministic, published formulas. The weights are in `scoring.py` and the assumptions are returned in every response (`meta.assumptions`). The optional LLM (Claude or Gemini) only rewrites the summary text. It never changes a number. |

---

## Sources

- Algérie-Eco, *Sonelgaz équipe 1 970 foyers de systèmes solaires autonomes dans 17 wilayas*, 9 Dec 2026 — https://algerie-eco.com/2026/12/09/algerie-sonelgaz-equipe-1-970-foyers-de-systemes-solaires-autonomes-dans-17-wilayas/
- Algérie360, *Sonelgaz : électrification solaire de 17 wilayas* — https://www.algerie360.com/sonelgaz-electrification-solaire-17-wilayas/
- APS, *2nd meeting of energy ministers wraps up in Algiers* (SoutH2), Oct 2026 — https://www.aps.dz/en/economy/industry-energy-mining/mur1s4i3-2nd-meeting-of-energy-ministers-wraps-up-in-algiers
- German Federal Ministry for Economic Affairs, joint political declaration of intent, 1 Oct 2026 — https://www.bundeswirtschaftsministerium.de/Redaktion/DE/Pressemitteilungen/2026/10/20261001-gemeinsame-politische-absichtserklaerung.html
- Energynews, *Five countries sign political declaration on SoutH2 corridor in Algiers* — https://energynews.pro/en/five-countries-sign-political-declaration-on-south2-hydrogen-corridor-in-algiers
- Algérie360, *DGF reboisement Barrage vert 2026-2027* — https://www.algerie360.com/dgf-reboisement-barrage-vert-2026-2027/
- Algérie-Eco, *Réhabilitation du Barrage vert : plus de 42 000 hectares plantés entre 2023 et 2026*, 23 Oct 2026 — https://algerie-eco.com/2026/10/23/rehabilitation-du-barrage-vert-plus-de-42-000-hectares-plantes-entre-2023-et-2026/
- MEER, Minister's statement on the 2026 Finance Bill — https://www.energy.gov.dz/en/2505/statement-dr-mourad-adjal-minister-of-energy-and-renewable-energies-presents-the-sectors-budget-before-the-finance-and-budget-committee-of-the-national-peoples-assembly-in-light-of-the-2026-finance-bill
- Algérie-Eco, *9,84 milliards de dollars pour achever le programme de 15 GW*, 4 Aug 2026 — https://algerie-eco.com/2026/08/04/energies-renouvelables-en-algerie-984-milliards-de-dollars-pour-achever-le-programme-de-15-gw/
- Enerdata, *Algeria commissions its largest solar PV plant (300 MW)* — https://www.enerdata.net/publications/daily-energy-news/algeria-commissions-its-largest-solar-pv-plant-300-mw.html
- Enerdata, *Sonelgaz launches tender for 300 MW battery storage* — https://www.enerdata.net/publications/daily-energy-news/sonelgaz-launches-tender-300-mw-battery-storage-algeria.html
- Enerdata, *Sonelgaz signs deals for 3 GW of solar* — https://www.enerdata.net/publications/daily-energy-news/sonelgaz-signs-deals-development-3-gw-solar-capacity-algeria.html
- pv magazine, *Algeria's path to 15 GW of solar*, Jul 2026 — https://www.pv-magazine.com/2026/07/08/algerias-path-to-15-gw-of-solar/
- Codebase: `algeria-greenos-backend/services/scoring.py`, `services/satellite.py`, `schemas.py`; frontend `src/services/api.js`, `src/components/AlgeriaMap.jsx`, `src/components/DashboardPanel.jsx`. Site figures come from live `/api/analyze` runs on 11 Dec 2026.

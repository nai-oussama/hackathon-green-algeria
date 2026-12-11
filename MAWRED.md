# GREEN VISION

> **A Geo-AI decision platform for Algeria's 69 wilayas.**
> Pick any point in Algeria and GREEN VISION reads live climate data for that spot. It scores the site's
> potential for solar, wind, water security and wildfire risk, recommends the most suitable green project,
> estimates what a given budget would achieve, and produces a printable report. All of this works in
> English, French and Arabic.

---

## 1. Main idea

Decisions about renewable energy, water and land in Algeria are usually made from scattered sources:
climate tables, ministry maps, expert reports and rules of thumb. GREEN VISION brings these together
on one screen. It answers one question for any location in the country:

**"What is the best sustainable project to build here, why, and what would it deliver?"**

The platform looks at **all** of a site's resources: sun, wind, water, soil, land and fire risk. That
is why its palette is not only green (see §11). It follows a **two-layer Geo-AI architecture**:

| Layer | What it does | Nature |
|---|---|---|
| **Layer A: scoring engine** | Turns live climate and satellite readings into four 0–100 scores | Deterministic, explainable formulas |
| **Layer B: action plan generator** | Picks the project type, simulates a budget, and writes a localized plan with an execution roadmap | Rule-based templates. An LLM (Claude or Gemini) can optionally enrich the summary |

So every recommendation can be traced back to numbers and rules. The AI part never invents the scores.

## 2. Role and target users

- **Ministries and public agencies** (energy, water resources, agriculture, environment): screen sites
  and compare wilayas before commissioning field studies.
- **Wilaya and commune administrations**: identify local green projects that fit national programmes
  (the 15,000 MW renewable plan, the Barrage Vert).
- **Investors and developers**: get a first-pass estimate of capacity, jobs, payback and CO₂ for a budget in DZD.
- **Students, researchers and hackathon juries**: an educational, transparent view of Algeria's resources.

GREEN VISION is a **pre-feasibility and decision-support** tool. It does not replace field surveys:
every report says so.

---

## 3. How it works (user journey)

1. **Choose a place.** Click anywhere inside Algeria, pick a demo site in the sidebar, or use the
   **search bar** (wilaya, commune, coordinates or any place name).
2. **Live data is fetched.** The app reads Open-Meteo forecasts (and NASA POWER climatology on the backend),
   plus the place and wilaya name from OpenStreetMap.
3. **Scores are computed:** solar, wind, water shield and wildfire risk, each 0–100.
4. **A project is recommended** with a rationale, the Algerian institutional context and a 3-step roadmap.
5. **The budget simulator** shows what an investment of 10 million to 5 billion DZD would deliver.
6. **Compare mode** puts two sites side by side and declares a winner per criterion and overall.
7. **Export** a PDF report in the platform's own design.

---

## 4. Features and options

### 4.1 Interactive map of Algeria (Algeria only)
- **Only Algeria is shown.** Everything outside the national border is masked in the sand background
  colour, and the view cannot drift away from the country.
- **All 69 wilayas** (2026 administrative division) are drawn with their official **code and name**.
  - Labels appear progressively: large Saharan wilayas first, small northern ones as you zoom in.
  - From zoom 9 the basemap's own town and road names take over.
- **Hover any wilaya** to highlight it and see its code, its names in two languages, its number of
  communes and its approximate area (km²).
- **Basemap:** a label-free relief map up to zoom 8, then a light-grey street map with town names from zoom 9
  (keyless Esri services).
- **Smooth zoom:** fine zoom steps (0.25), gentle mouse-wheel response and an eased zoom animation.
- **Controls:** zoom in and out, "reset view to Algeria", live cursor coordinates, and a click hint.
- **Site pins:** site **A** is gold with a dark outline. Site **B** (compare mode) is olive, and a
  dashed line links the two.
- Clicking outside Algeria shows a warning instead of analysing.

### 4.2 Place search (like Google Maps)
- Search **69 wilayas** and **1,541 communes (baladiyat)** instantly and offline, in **English, French or
  Arabic**. Accents, diacritics and Arabic letter variants are handled (e.g. `bou saa`, `بوسعادة`).
  Old OpenStreetMap spellings also work as aliases (e.g. "Tulqa" → Tolga).
- **Coordinates** in any common format: `36.75, 3.05`, `36.75 3.05`, `36,75; 3,05`, `36.75N 3.05E` and
  `36°45'N 3°03'E`.
- **"Search other places (OpenStreetMap)"**: an on-demand Nominatim search, restricted to Algeria, for
  villages, landmarks or anything not in the offline list.
- Keyboard navigation (↑ ↓ Enter Esc). Each result shows its type (Wilaya / Commune / Coordinates / Place)
  and its wilaya.
- **Selecting a result** flies the map there and analyses it, just like a click:
  - a **wilaya** zooms to fit the whole wilaya and analyses its capital;
  - a **commune** or **coordinates** result zooms in on the point.

### 4.3 Sidebar
- GREEN VISION logo and tagline.
- **Quick jump:** five demo sites with their wilaya codes. Each one shows a different case:

  | Site | Wilaya | Case |
  |---|---|---|
  | Adrar | 01 | Sahara solar |
  | Algiers | 16 | Coastal urban |
  | Tizi Ouzou | 15 | Forest / wildfire |
  | Ghardaïa | 47 | Oasis / water |
  | Biskra | 07 | Agrivoltaics |

- **Language switcher:** EN / FR / AR. The choice is remembered between visits. Arabic switches the whole
  interface to right-to-left.

### 4.4 Site analysis panel
- **Site card:** place name, wilaya, climate zone, exact coordinates and a data badge. The badge reads
  **Live satellite data** (high confidence) or **Cached demo data** (medium confidence).
- **Live climate readings** (7-day mean): max temperature, solar radiation (MJ/m²), wind at 100 m (km/h),
  humidity (%) and 7-day rain (mm).
- **Suitability scores** (0–100) with a rating word, a bar and a radar chart:
  - **Solar & agrivoltaics**
  - **Wind energy**
  - **Water / drought shield**
  - **Wildfire & heat risk** (for this one, a higher score means more danger)
- **What-if budget simulator** (single-site mode only). It has a logarithmic slider from **10 M to 5 B DZD**
  (default 500 M DZD) and shows:
  - installed capacity (MW, solar PV or wind)
  - homes powered
  - jobs created
  - natural gas saved per year (m³)
  - CO₂ avoided per year (t)
  - payback (years)
  - land used (ha)
  - reforested area (ha) or annual energy (GWh)
- **AI action plan:**
  - the recommended project, with its confidence level and rationale;
  - budget figures (hidden in compare mode);
  - the **Algerian context**: Sonelgaz grid / SKTM, Barrage Vert eligibility, Protection Civile fire
    alerts, ANRH water status and ODAS agrivoltaic incentives;
  - an **execution roadmap**: months 0–6, 6–18 and 18–36.
- **Export PDF report** (the gold button).

### 4.5 Compare mode (site A vs site B)
- Turn on **Compare**, then click, search or pick a preset to place **site B**.
- Shows both site cards, B values under every score bar, both shapes on the radar chart, and a comparison
  table with a **winner for each metric** (solar, wind, water, fire safety).
- Gives a **best overall** verdict with the average score of each site.
- **The budget estimate is hidden** while comparing, because it applies to a single project.
- "Clear site B" removes the second site.

### 4.6 Map layers (with legend)

| Layer | Content | Colour |
|---|---|---|
| **L1: Clean energy & agrivoltaics** (on by default) | 8 solar hotspots, 6 wind corridors, 4 agrivoltaic farming zones | Sun / olive |
| **L2: Water & drought shield** | NWSAS/SASS aquifer outline, the In Salah → Tamanrasset water transfer (~750 km), 5 major dams, 5 seawater desalination plants | Water blue |
| **L3: Ministry plug-in** (Sonelgaz grid / ANRH water) | An illustrative 400 kV HV corridor and sample GeoJSON features. Shows how ministries can plug in their private GIS layers (Sonelgaz HV grid, ANRH wells, ANBT dams, DGF forests) | Dark green |

Each active layer adds its symbols to a **legend** on the map. Every feature has a tooltip.

> **What L2 is (and isn't).** L2 is a **static reference layer**: real infrastructure placed by hand. It is
> not a live feed and does **not** change the Water score. That score is computed separately from live
> rainfall, humidity, soil moisture and evapotranspiration.
>
> - The **dam positions** are checked against Wikipedia.
> - The **desalination plant positions** and the **transfer route** are approximate.
> - The **aquifer outline** is simplified. The real SASS covers about 700,000 km² in Algeria.

### 4.7 PDF report (same design as the platform)
- **Header:** dark green band with the GREEN VISION logo, the report title and the generation date.
- **Site card(s):** pins, wilaya, zone, coordinates and data badge.
- **Suitability scores:** coloured bars (B values included in compare mode).
- **Mini map** of the 69 wilayas, with the analysed wilaya(s) highlighted and the A/B pins.
- **Climate readings** as tiles.
- **AI action plan:** recommended option with a gold side accent, context notes (alerts in red) and the roadmap.
- **Budget results** (single-site mode), or the **A vs B table and overall winner** (compare mode).
- **Footer:** data note. Pages are A4 with no blank margins and keep the platform colours. Works in all three
  languages, including Arabic right-to-left.

### 4.8 Robustness ("zero-crash demo")
- Every network call has a hard timeout.
- If the backend is unreachable, the frontend switches automatically to its **built-in engine**.
- If Open-Meteo fails, cached readings from the nearest demo site are used, and the badge changes to "Cached".
- If place lookup fails, coordinates are shown instead. A failed analysis shows a retry button.

---

## 5. Scoring methodology (Layer A)

Two engines produce the same output shape: the **FastAPI backend** (main) and an **in-browser fallback**.

### Backend engine (`greenvision-geoai-2.0`)
- **Solar** = 55 % structural potential (NASA annual irradiance, 14 → 23.5 MJ/m²/day)
  + 30 % live clearness (radiation ÷ FAO-56 clear-sky radiation)
  + 15 % live absolute radiation
  − a heat penalty above 42 °C (PV efficiency loss).
- **Wind**: wind speed at 100 m, blending the live forecast 50/50 with the NASA long-term mean,
  mapped from 10 km/h → 0 to 30 km/h → 100. Wilayas in the national wind atlas corridors get +6.
- **Water shield** (higher = safer) = precipitation (30) + humidity (25) + soil moisture (25)
  + low evapotranspiration (20).
- **Wildfire & heat risk** (higher = more dangerous) = heat 35 % + dryness 25 % + rain deficit 15 %
  + soil dryness 15 % + wind gusts 10 %, multiplied by a vegetation "fuel factor" for the zone.
- **Overall sustainability** = 45 % energy + 30 % water + 25 % fire safety.

### In-browser engine (fallback)
- **Solar**: 55 % live clearness index + 45 % latitude potential.
- **Wind**: 10 → 30 km/h at 100 m.
- **Water**: rain (55) + humidity (45).
- **Fire**: heat, dryness and rain deficit, weighted by a fuel factor for the climate zone.

### Climate zones
Coastal Tell, Tell forest belt, High plateaus (steppe / Barrage Vert belt), Pre-Saharan oasis and Sahara.

---

## 6. Recommendations (Layer B)

| Project type | Typical choice |
|---|---|
| **Utility-scale solar PV farm** | Deep Sahara |
| **Agrivoltaic farm** (panels + crops) | Oases, steppe with enough water, Tell farmland |
| **Onshore wind farm** | Steppe or Sahara when wind clearly beats solar |
| **Forest shield** (wildfire prevention + reforestation) | Forested coastal wilayas (Kabylie, Babors, cork-oak belt) |
| **Urban rooftop solar & water efficiency** | Dense metropolitan wilayas (Algiers, Oran, Constantine, Annaba, Blida) |
| **Barrage Vert restoration with solar pumping** | Dry steppe (water shield < 40) |
| **Solar desalination** (backend) | Other coastal wilayas |

Each plan includes a rationale built from the site's own numbers, the Algerian institutional context,
a 3-phase roadmap and a confidence level. With an `ANTHROPIC_API_KEY` or `GEMINI_API_KEY`, the backend
can enrich the summary with an LLM. Without one, the deterministic text is used.

### Budget simulator assumptions

| Item | Value |
|---|---|
| Grid emission factor | 0.55 t CO₂ / MWh (gas-dominated Algerian grid) |
| Gas saved | 104 m³ / MWh |
| Household consumption | 2.4 MWh / year |
| Payback tariff | 6,500 DZD / MWh |
| Plantation sequestration | 5 t CO₂ / ha / year |
| Panel degradation | 0.5 % / year |
| Capacity factor | 16–25 % for solar (by score), 12–42 % for wind (by score) |

Cost and land per project type:

| Project type | Cost | Land | Jobs |
|---|---|---|---|
| Solar farm | 110 M DZD/MW | 2 ha/MW | 9 jobs/MW |
| Agrivoltaics | 135 M DZD/MW | 1.8 ha/MW | 12 jobs/MW |
| Urban rooftop | 140 M DZD/MW | none | 14 jobs/MW |
| Wind farm | 175 M DZD/MW | 0.4 ha/MW | 7 jobs/MW |
| Forest shield | 30 % energy, the rest reforestation at 280,000 DZD/ha | | |
| Barrage Vert | 35 % energy, the rest reforestation at 220,000 DZD/ha | | |

---

## 7. Geography data

- **69 wilayas**, per **Loi 26-06 of 4 April 2026** (Journal officiel n°25), numbered by decree 26-206.
  Eleven wilayas were created from ten existing ones:

| Code | New wilaya | Split from |
|---|---|---|
| 59 | Aflou | 03 Laghouat |
| 60 | Barika | 05 Batna |
| 61 | El Kantara | 07 Biskra |
| 62 | Bir El Ater | 12 Tébessa |
| 63 | El Aricha | 13 Tlemcen |
| 64 | Ksar Chellala | 14 Tiaret |
| 65 | Aïn Oussera | 17 Djelfa |
| 66 | Messaâd | 17 Djelfa |
| 67 | Ksar El Boukhari | 26 Médéa |
| 68 | Bou Saâda | 28 M'Sila |
| 69 | El Abiodh Sidi Cheikh | 32 El Bayadh |

- **How the boundaries were built:** 1,540 commune polygons (geoBoundaries / OpenStreetMap) were merged
  into wilayas using the official commune lists. Every wilaya has its official number of communes.
  - The commune Menaa (Batna) is missing from OpenStreetMap; its gap was filled as part of Batna.
  - The data was simplified to about 150 KB, keeping shared borders exact.
- **1,541 communes** with Latin and Arabic names, wilaya code and a map position, used by the search.
- **Files:** `src/data/wilayas.js` (shapes, codes, EN/FR/AR names, area, number of communes, national outline)
  and `src/data/communes.js` (search index). The backend has the same 69 wilayas in `backend/data/wilayas.py`.

## 8. Data sources

| Source | Used for |
|---|---|
| **Open-Meteo** | Live forecast: temperature, radiation, wind at 100 m, humidity, precipitation, soil moisture, evapotranspiration |
| **NASA POWER** (backend) | Long-term solar and wind climatology |
| **OpenStreetMap Nominatim** | Place and wilaya names (reverse geocoding) and the online place search |
| **Esri** World Hillshade / Light Gray Canvas | Basemap tiles |
| **geoBoundaries** (ADM3, OSM 2021) | Commune and wilaya boundaries |
| **Journal officiel / islam-re dataset** | Official 69-wilaya commune lists |
| **Public references** (Wikipedia, OSS, BGS, press) | Layer features: dams, plants, aquifer, transfer |

---

## 9. Architecture

```
Browser (React + Leaflet)  ──POST /api/analyze──▶  FastAPI backend (Python)
   │  in-browser fallback engine                     ├─ satellite.py: Open-Meteo, NASA POWER, Nominatim (cache + timeouts)
   │  offline search (69 wilayas + 1,541 communes)   ├─ scoring.py: Layer A scores, Layer B plan, simulator, optional LLM
   └─ print-ready PDF report                         └─ data/wilayas.py: 69 wilayas, zones, thematic groupings
```

- **Frontend:** React 18, Vite 6, Tailwind CSS 4, Leaflet 1.9, Recharts, lucide-react icons.
  - The PDF is produced with the browser's print dialog ("Save as PDF").
- **Backend:** FastAPI, Uvicorn, httpx (parallel async fetching), Pydantic v2 (strict response schema),
  cachetools (TTL cache) and python-dotenv.
- **Switch:** `USE_FASTAPI_BACKEND` in `src/services/api.js` is `true` by default. The frontend falls back
  to its built-in engine automatically.

### API endpoints (backend, port 8000)

| Method | Path | Purpose |
|---|---|---|
| GET | `/health` | Status and cache size |
| POST | `/api/analyze` | `{lat, lon, budgetDzd, targetYear, lang}` → full analysis |
| POST | `/api/compare` | `{pinA, pinB, budgetDzd, targetYear, lang}` → both analyses + winners |
| GET | `/api/presets?lang=en` | Demo sites with localized labels |
| GET | `/docs` | Interactive API documentation |

> The backend still computes a 2026–2035 trajectory. The projection view was removed from the interface
> and the PDF, so it is not displayed.

---

## 10. Languages

English, French and Arabic cover everything: interface, wilaya and commune names, the action plans, the
institutional context and the PDF. Arabic uses full right-to-left layout with the IBM Plex Sans Arabic font.
The Latin font is Manrope.

## 11. Design system

All colours come from **`COLORS.md`** (the single source of truth). Components never contain colour codes.
They use the tokens in `src/styles/colors.css` and, for map and chart code, `src/lib/colors.js`.

| Token | Hex | Role |
|---|---|---|
| Primary (dark cedar) | `#1F2D13` | Sidebar, titles, logo, borders on the map |
| Secondary (olive) | `#384929` | Selected items, active toggles, wind, high scores |
| Sun gold | `#D9A23B` | Solar data, site A pin, the single highlight button (Export PDF) |
| Water | `#2E7DA1` | Water data and layer |
| Earth | `#B8643C` | Soil, land and temperature data, jobs |
| Sand | `#F5F1E6` | App background, map mask |
| Surface | `#FFFFFF` | Cards and panels |
| Track | `#E6E0CF` | Borders, bar tracks |
| Danger | `#A63D2F` | Wildfire risk, alerts, errors |

**Rules:**
- Flat design: no gradients and no heavy shadows. Cards have a 1px border and 12px radius.
- About 60 % sand and white, 30 % greens, 10 % gold.
- Never gold text on a light background, and never white text on gold.
- Scores always show a number; layers always have a legend.

**Layout:** full page with three columns: dark sidebar, white analysis panel (420 px) and the map.
On phones they stack vertically.

---

## 12. Project structure

> In the git branch **`green-vision-moh`** everything is in one branch: the frontend is at the repository
> root and the backend is in `backend/`. On the developer machine, they are the two folders shown below.

```
green_algeria/
├─ COLORS.md                     colour system (source of truth)
├─ GREEN_VISION.md               this document
├─ hackathon-green-algeria/      frontend (branch: frontend)
│  ├─ index.html
│  └─ src/
│     ├─ App.jsx                 layout, state, analysis flow, compare mode, print
│     ├─ components/
│     │  ├─ Sidebar.jsx          logo, quick-jump presets, language switcher
│     │  ├─ AlgeriaMap.jsx       map, 69 wilayas, mask, layers, legend, pins, zoom
│     │  ├─ PlaceSearch.jsx      wilaya / commune / coordinates / OSM search box
│     │  └─ DashboardPanel.jsx   analysis panel + PDF report
│     ├─ services/api.js         backend client + in-browser fallback engine
│     ├─ lib/search.js           offline search, coordinate parser, Nominatim
│     ├─ lib/colors.js           palette for Leaflet / Recharts / SVG (reads CSS variables)
│     ├─ styles/colors.css       COLORS.md tokens
│     ├─ data/wilayas.js         69 wilaya boundaries + national outline
│     ├─ data/communes.js        1,541 communes for search
│     ├─ utils/translations.js   EN / FR / AR text, number formatting
│     └─ index.css               global styles, map styles, PDF styles
└─ hackathon-green-algeria-backend/backend/   FastAPI backend (branch: backend)
   ├─ main.py                    app, CORS, endpoints
   ├─ schemas.py                 strict request / response models
   ├─ data/wilayas.py            69 wilayas, zones, wind corridors, name matching
   └─ services/                  satellite.py, scoring.py, i18n.py
```

## 13. Running the project

**Backend** (terminal 1):
```bash
cd hackathon-green-algeria-backend/backend
./venv/Scripts/python.exe -m uvicorn main:app --port 8000      # Windows (venv already installed)
```

**Frontend** (terminal 2):
```bash
cd hackathon-green-algeria
npm install        # first time only
npm run dev        # opens http://localhost:5173
```

**Production build:** run `npm run build` (output in `dist/`).

**Optional backend settings** (`backend/.env`, copied from `.env.example`):

| Setting | Purpose |
|---|---|
| `ANTHROPIC_API_KEY` / `GEMINI_API_KEY` | LLM-enriched plan summaries (and their model names) |
| `DZD_PER_USD`, `GAS_EXPORT_USD_PER_M3` | Economic assumptions |
| `OPEN_METEO_TIMEOUT_S`, `LLM_TIMEOUT_S` | Network timeouts |
| `CORS_ORIGINS` | Extra allowed origins |
| `LOG_LEVEL` | Logging detail |

---

## 14. Limits and honest notes
- **Scores** are screening indicators from a 7-day forecast (plus long-term climatology on the backend),
  not bankable resource assessments. Confirm with field surveys.
- **Map layers** are static reference positions. Only the dams are verified to the exact coordinate. The
  aquifer outline, transfer route and desalination plant positions are approximate. The L3 grid corridor
  is illustrative.
- **Wilaya boundaries** come from OpenStreetMap commune data (2021) regrouped per the 2026 law. Small
  border differences with official cadastral maps are possible.
- **Online search** depends on the public Nominatim service, which limits automated use.

## 15. Version notes
- Platform renamed from **Algeria GreenOS** to **GREEN VISION** (all local files; remote repositories untouched).
- Upgraded from 58 to **69 wilayas** (2026 division), in both frontend and backend.
- **Added:** commune, wilaya and coordinate search; Algeria-only map with all wilaya details; legends;
  smoother zoom; a PDF in the platform's design; the COLORS.md colour system; full-page layout.
- **Removed:** the world map, the 2026–2035 impact projection view, the L3 "Green Dam & wildfire risk"
  layer, the "FastAPI backend" badge, and the budget estimate in compare mode.

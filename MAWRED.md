# MAWRED · مورد

> **A Geo-AI decision platform for Algeria's 69 wilayas.**
> Pick any point in Algeria. MAWRED reads **live** data for that spot, scores its solar, wind and water
> resources, lets an AI design the green project that fits those resources, estimates what a budget would
> deliver, answers questions about the project in a chat that can circle similar places on the map, and
> produces a printable report, in English, French and Arabic.

MAWRED (مورد) means “resource”. The logo files are in `public/brand/` (see section 8). Formerly GREEN VISION / Algeria GreenOS.

---

## 1. Main idea and role

Decisions about renewable energy, water and land are usually made from scattered sources. MAWRED answers one
question for any location in Algeria: **what is the best sustainable project to build here, why, and what
would it deliver?**

**For:**
- ministries and agencies (screening sites before field studies);
- wilaya and commune administrations;
- investors (a first estimate in DZD);
- researchers and students.

**What it is:** a **pre-feasibility** tool, not a substitute for field surveys.

### Two layers
| Layer | What it does | How |
|---|---|---|
| **A: scores** | Solar, wind, water shield (0–100) | Fixed, published formulas fed only by **live data** |
| **B: plan** | Chooses the project, writes the plan, lists alternatives | **AI** (Groq, then Gemini) from the live facts and the simulated results of every project type; **rules** if no AI answers |

The AI never changes a score or a number. The app always shows whether a plan was AI-suggested or rule-based.

---

## 2. Live data (no stored values)

| Source (free) | Used for | Freshness |
|---|---|---|
| **Open-Meteo forecast** (keyless) | Current conditions (temperature, humidity, wind at 100 m, radiation, soil moisture) + last 2 days + 3-day forecast | Current conditions every 15 min |
| **Open-Meteo Air Quality (CAMS)** | Saharan dust: aerosol optical depth (lowers solar output) | Hourly |
| **NASA POWER** | Long-term solar and wind normals | Multi-year averages |
| **OpenStreetMap Nominatim** | Place name; “search other places” | Live |
| **Esri** | Basemap tiles | Provider-maintained |
| **Groq / Gemini** | AI-suggested plan | At each new analysis (cached) |
| geoBoundaries + Journal officiel (Loi 26-06, 2026) | 69 wilaya boundaries, 1,541 communes | Fixed (administrative data) |

- **Caching:** live climate is cached for only **10 minutes**.
- **Refresh:** the open analysis refreshes itself every **10 minutes** while the tab is visible.
- **No internet:** the whole site is replaced by one minimal message (“No internet connection · Reconnect to
  continue · Try again”). It returns by itself when the connection is back.
- **Live source down (but online):** the app says “Live data could not be loaded right now. Please try again.”
- **Never:** technical errors or invented values.
- **Backend unreachable:** the browser computes the scores itself from live Open-Meteo data, with a rule-based plan.

---

## 3. Scores (Layer A)

| Score | Formula (live inputs) |
|---|---|
| **Solar & agrivoltaics** | 55 % NASA long-term potential + 30 % live clearness (radiation ÷ FAO-56 clear-sky) + 15 % live radiation − heat penalty above 42 °C − **live dust penalty** (AOD). Without NASA: 65 % clearness + 35 % live radiation. |
| **Wind** | Wind at 100 m: live window (75 %) + **current reading** (25 %), blended 50/50 with NASA's long-term mean; 10 → 30 km/h maps to 0 → 100. No fixed bonus. |
| **Water shield** (higher = safer) | Precipitation (30) + humidity (25) + soil moisture (25, window blended with **current** topsoil) + low evapotranspiration (20). |
| **Overall** | 60 % energy + 40 % water. |

Confidence is **high** when the forecast, long-term climatology and air-quality sources all answered, and
**medium** otherwise.

## 4. Plan and budget (Layer B)

- **Catalogue (5 types), sustainable resource projects only:** utility-scale solar, agrivoltaics, onshore wind,
  Barrage Vert restoration with solar pumping, solar desalination. No buildings (no rooftops, housing, centres…)
  and nothing about fire: AI plans that propose either are rejected and the rule-based plan is used.
- **Resource compatibility:** only project types the place's resources support are offered (e.g. wind needs a
  wind score ≥ 50, desalination needs a sea-coast wilaya and water < 50, Barrage Vert needs the green belt or
  high plateaus and water < 50). Each is ranked by a resource-fit score; the AI may only pick from this list.
- **Every type is simulated** for the user's budget (50 M – 5 B DZD): capacity, energy, homes, jobs, gas saved,
  CO₂, payback, land.
- **The AI** receives these results plus the site facts (scores, live readings, grid distance, aquifer stress,
  Barrage Vert, coast, forest, city) and is asked to design one concrete, place-specific project (not a generic
  technology label). It returns JSON: project, title, summary, 3-step roadmap and up to 2 alternatives. The
  response is validated: unknown or incompatible types and any fire wording are rejected, and figures must be
  copied from the facts.
- **Rules** are used when no AI answers: Sahara → solar farm; oases and steppe with water → agrivoltaics; strong
  wind → wind farm; dry steppe → Barrage Vert; dry sea coast → solar desalination; other coast (including the
  large cities) and the forested Tell → agrivoltaics.
- **Project assistant (chat):** "Ask about this project" opens a chat about the suggested project. When the user
  asks where else it could be done, the backend scores all 69 wilaya seats from one live batched request and the
  map draws circles on the best-fitting places (with fit %). It speaks to government officials (formal tone,
  public-interest framing: national programmes, public bodies, procedures, public benefits, risks), names only a
  fixed list of real institutions, grounds detailed answers on the plan, local facts and budget estimate, stays
  within MAWRED's topics, never reveals its instructions, and only opens the map when the message really asks
  for other places. The panel can be dragged inside the map; conversations are kept in `sessionStorage` (gone
  when the tab closes) with a history view. Same token limits as the plan; rule-based answers (greeting, key
  facts, places) when no AI is available.
- **Compare mode:** the budget estimate is hidden; two search boxes (A and B); scores shown as two equal bars per score, A in gold and B in
  green (same as the map pins), with the same colours and a legend under the radar and in the PDF.

**Budget assumptions:**

| Item | Value |
|---|---|
| Grid emissions | 0.55 t CO₂/MWh |
| Gas saved | 104 m³/MWh (browser engine) / 235 m³/MWh (backend) |
| Household consumption | 2.4 MWh/yr |
| Payback tariff | 6,500 DZD/MWh |
| Plantation sequestration | 5 t CO₂/ha/yr |
| Solar capacity factor | 16–25 % |
| Wind capacity factor | 12–42 % |

### AI token limits
| Limit | Default (setting) |
|---|---|
| Calls per analysis | 1 |
| Output size | 900 tokens (`LLM_MAX_OUTPUT_TOKENS`) |
| Cache | 6 h per site / budget / score band (`LLM_CACHE_TTL_S`) |
| Daily token budget | 150,000 (`LLM_DAILY_TOKEN_LIMIT`), about 100 new plans/day at ~1,400 tokens each |
| Calls per minute | 10 (`LLM_CALLS_PER_MINUTE`) |

Usage is visible in `GET /health` → `ai_usage`. When a limit is reached, the rule-based plan is used.

---

## 5. Features
- **Website:** landing page, About, Data & sources, FAQ, government sign-in and 404
  (no contact page), all in **EN / FR / AR** with full right-to-left layout and a 375 px phone layout.
- **Map:** Algeria only, 69 wilayas with codes and names, hover details, three layers with a legend (clean
  energy, water, ministry plug-in), smooth zoom.
- **Search:**
  - 69 wilayas and 1,541 communes (EN/FR/AR);
  - coordinates (decimal or degrees);
  - OpenStreetMap for other places.
- **Analysis:** live readings with a “Now” row (current conditions and dust), scores with a radar chart, the
  budget simulator, the action plan with alternatives, compare mode (A vs B).
- **Sharing:**
  - shareable URLs: `/app?lat=..&lon=..&lang=..&b_lat=..&b_lon=..`;
  - a “Copy link” button;
  - a PDF report in the platform's design, with a wilaya mini-map.
- **Accessibility:** ARIA on score bars and the radar chart, keyboard-friendly search, contrast following `COLORS.md`.

## 6. Security
- **Government sign-in:** the map app and the analysis, compare and chat services require signing in (one
  account in `backend/.env`: email + salted PBKDF2 password hash + token secret; signed sessions of 12 hours;
  5 failed attempts lock the IP for 15 minutes). `scripts/set_password.py` creates or changes the account.
  A public **demo account** to try the platform is in [`DEMO_ACCOUNT.md`](DEMO_ACCOUNT.md) (switch it off with
  `AUTH_DEMO=0`).
- **API keys** only in `backend/.env` (git-ignored), never in the browser or the logs. `.env.example` has empty
  placeholders.
- **CORS** is limited to the frontend's address (`CORS_ORIGINS` adds more).
- **Rate limit:** 30 requests per minute per IP on `/api/analyze`, `/api/compare` and `/api/chat`.

## 7. Architecture
```
Browser (React 18 + Vite + Tailwind 4 + Leaflet + react-router)
  ├─ public pages (/ /about /data /faq /login, 404)
  ├─ map app (/app): search, analysis, compare, PDF, shareable URL
  ├─ in-browser engine (live Open-Meteo) if the backend is unreachable
  └─ ConnectionGate: minimal offline screen
        │  POST /api/analyze
FastAPI backend (Python)
  ├─ services/satellite.py   live data (Open-Meteo, CAMS, NASA POWER, Nominatim), 10-min cache
  ├─ services/scoring.py     scores, rules, budget simulator, orchestration
  ├─ services/ai_planner.py  AI plan + chat (Groq → Gemini), validation, token limits, cache
  └─ data/wilayas.py         69 wilayas
```

| Method | Path | Purpose |
|---|---|---|
| GET | `/health` | Status, cache, AI providers and usage |
| POST | `/api/analyze` | `{lat, lon, budgetDzd, targetYear, lang}` → full analysis (503 if live data is unavailable) |
| POST | `/api/compare` | Two sites + winners |
| POST | `/api/chat` | `{lang, messages, context}` → `{reply, areas, source}`; `areas` are circles to draw on the map |
| GET | `/api/presets?lang=` | Demo sites |
| GET | `/docs` | Interactive API docs |

## 8. Design system
All colours come from **`COLORS.md`** (tokens in `src/styles/colors.css`; JS reads them through
`src/lib/colors.js`).

**Logo:** `public/brand/` holds the vector logo (`logo-icon.svg`, `logo-full.svg` and their `-light` versions
for dark backgrounds), favicons (`favicon.svg`, `favicon.ico`, `apple-touch-icon.png`, `icon-192/512.png`),
`site.webmanifest` and `og-image.png` (link previews). `logo-source.png` is the reference only. In code, use
`<Logo variant="full|icon" tone="dark|light" />`; it is never mirrored in Arabic. Leaf colours are the tokens
`--color-leaf` and `--color-leaf-light`.

## 9. Running
In the git branch, the frontend is at the repository root and the backend in `backend/`.

**Backend:**
```bash
cd backend
python -m venv venv
venv\Scripts\pip install -r requirements-dev.txt     # Windows
venv\Scripts\python -m uvicorn main:app --port 8000
```

**Frontend:**
```bash
npm install
npm run dev        # http://localhost:5173 (the address allowed by the backend's CORS)
```

**Checks:** `npm run build`, `npm run lint`, and `pytest` in `backend/` (all HTTP mocked).

## 10. Limits and notes
- **Screening only:** scores are pre-feasibility indicators. Confirm with field surveys.
- **Fixed parameters:** the budget assumptions and the compatibility thresholds are model parameters, not live
  data.
- **Static map layers:** dams are verified; the aquifer outline, transfer route and desalination plants are
  approximate; the L3 grid corridor is illustrative.
- **Boundaries:** wilaya boundaries come from 2021 OpenStreetMap commune data, regrouped per the 2026 law.
- **TODO:** team members.

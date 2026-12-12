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
| **Groq / Gemini** | AI-suggested plan and project assistant (chat) | At each new analysis (plans cached 6 h) and each question |
| geoBoundaries + Journal officiel (Loi 26-06, 2026) | 69 wilaya boundaries, 1,541 communes | Fixed (administrative data) |

- **Caching:** live climate is cached for only **10 minutes** (place names: 30 minutes).
- **Refresh:** the open analysis refreshes itself every **10 minutes** while the tab is visible.
- **No internet:** the whole site is replaced by one minimal message (“No internet connection · Reconnect to
  continue · Try again”). It returns by itself when the connection is back.
- **Live source down (but online):** the app says “Live data could not be loaded right now. Please try again.”
- **Never:** technical errors or invented values.
- **Backend unreachable or failing:** the browser computes a simpler analysis itself from live Open-Meteo data:
  solar from clearness and latitude, water from rain and humidity, a rule-based plan (4 project types, no
  desalination) and medium confidence. The chat needs the backend. So does signing in, so this only helps users
  who are already signed in. A refused session (401) never falls back: the user is sent to the sign-in page.

---

## 3. Scores (Layer A)

These are the backend's formulas (`backend/services/scoring.py`).

| Score | Formula (live inputs) |
|---|---|
| **Solar & agrivoltaics** | 55 % NASA long-term potential + 30 % live clearness (radiation ÷ FAO-56 clear-sky) + 15 % live radiation − heat penalty above 42 °C − **live dust penalty** (AOD). Without NASA: 65 % clearness + 35 % live radiation. |
| **Wind** | Wind at 100 m: live window (75 %) + **current reading** (25 %), blended 50/50 with NASA's long-term mean; 10 → 30 km/h maps to 0 → 100. No fixed bonus. |
| **Water shield** (higher = safer) | Precipitation (30) + humidity (25) + soil moisture (25, window blended with **current** topsoil) + low evapotranspiration (20). |
| **Overall** (API only) | 60 % energy + 40 % water, where energy = 75 % of the better of solar and wind + 25 % of the other. The app's compare view uses the plain average of the three scores instead. |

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

**Budget assumptions:** there are two simulators. The figures **on screen, in the PDF and sent to the chat** come
from the browser (`simulateBudget` in `src/services/api.js`), so the slider answers instantly. The **backend**
(`simulate_budget` in `scoring.py`) computes the figures given to the AI and returned by the API.

| Item | Browser (shown to the user) | Backend (AI and API) |
|---|---|---|
| Grid emissions | 0.55 t CO₂/MWh | same |
| Gas saved | 104 m³/MWh | 235 m³/MWh |
| Household consumption | 2.4 MWh/yr | same |
| Payback | Energy sold at 6,500 DZD/MWh | Export value of the gas saved (0.32 USD/m³, 134 DZD/USD) minus 1.5 %/yr upkeep |
| Plantation sequestration | 5 t CO₂/ha/yr | same |
| Solar capacity factor | 16–25 % | same, reduced when the mean daily maximum is above 35 °C |
| Wind capacity factor | 12–42 % | same |
| Solar desalination | Not modelled: shown with solar-farm figures | 55 % of the budget for solar, 45 % for the plant |

### AI token limits
| Limit | Default (setting) |
|---|---|
| Calls per analysis | 1 (a second one, to Gemini, only if Groq fails) |
| Output size | 900 tokens per plan (`LLM_MAX_OUTPUT_TOKENS`), 1,400 per chat reply (`LLM_CHAT_MAX_OUTPUT_TOKENS`) |
| Cache | 6 h per site / budget / score band (`LLM_CACHE_TTL_S`) |
| Daily token budget | 400,000 (`LLM_DAILY_TOKEN_LIMIT`), shared by plans and chat: about 280 new plans/day at ~1,400 tokens each |
| Calls per minute | 30 (`LLM_CALLS_PER_MINUTE`) |

Usage is visible in `GET /health` → `ai_usage`. When a limit is reached, the rule-based plan is used; a chat
question first waits up to 20 s for a free slot. Default models: Groq `openai/gpt-oss-120b`, Gemini
`gemini-3.1-flash-lite` (`GROQ_MODEL`, `GEMINI_MODEL`).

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
- **Government sign-in:** the map app (`/app`) and the analysis, compare and chat services require signing in (one
  account in `backend/.env`: email + salted PBKDF2 password hash + token secret; signed sessions of 12 hours;
  5 failed attempts lock the IP for 15 minutes). `scripts/set_password.py` creates or changes the account.
  A public **demo account** to try the platform is in [`DEMO_ACCOUNT.md`](DEMO_ACCOUNT.md) (switch it off with
  `AUTH_DEMO=0`).
- **API keys** only in `backend/.env` (git-ignored), never in the browser or the logs. `.env.example` has empty
  placeholders.
- **CORS** is limited to the frontend's address (`CORS_ORIGINS` adds more).
- **Rate limit:** 30 requests per minute per IP on `/api/analyze`, `/api/compare`, `/api/chat` and
  `/api/auth/login` (`RATE_LIMIT_PER_MIN`).

## 7. Architecture
```
Browser (React 18 + Vite + Tailwind 4 + Leaflet + react-router)
  ├─ public pages (/ /about /data /faq /login, 404)
  ├─ map app (/app, signed-in users): search, analysis, compare, chat, PDF, shareable URL
  └─ in-browser engine (live Open-Meteo) if the backend is unreachable
        │  src/services/api.js  →  POST /api/analyze, /api/chat
        │  src/lib/auth.js      →  POST /api/auth/login, GET /health
FastAPI backend (Python, backend/)
  main.py → services/scoring.py → satellite.py (live data) + ai_planner.py (AI) + i18n.py (texts)
```

**How an analysis runs:** a click, search or preset calls `runAnalysis` in `App.jsx` → `analyzeLocation` in
`api.js` → `POST /api/analyze` → `main.py` checks the session → `scoring.analyze` finds the wilaya, reads the live
data, computes the scores, simulates every project type and asks the AI → the JSON comes back to `App.jsx`, which
passes it to the panel, the map and the report.

**Frontend (`src/`)**

| File | Part of the platform |
|---|---|
| `main.jsx` | Entry point: routes, language provider, offline screen, sign-in guard |
| `App.jsx` | The map app: holds sites A and B, the budget, the shareable URL and the 10-minute refresh |
| `components/Sidebar.jsx` | Logo, demo sites, language switch, sign-out |
| `components/DashboardPanel.jsx`, `ScoreRadar.jsx` | Analysis panel: readings, scores, budget, plan, compare, and the PDF report |
| `components/AlgeriaMap.jsx`, `PlaceSearch.jsx` | Map, layers, pins, chat circles, and the search box |
| `components/ChatPanel.jsx` | Project assistant |
| `components/RequireAuth.jsx`, `ConnectionGate.jsx`, `Logo.jsx` | Sign-in guard, offline screen, logo |
| `pages/Pages.jsx`, `components/site/Site.jsx` | Public pages, and their header, footer and shared blocks |
| `content/site.js`, `utils/translations.js` | EN/FR/AR texts: public pages / map app |
| `services/api.js` | Calls to the backend, in-browser engine, budget simulator |
| `lib/` | `auth.js` session, `lang.jsx` language, `search.js` place search, `colors.js` colours for JS, `meta.js` page titles and SEO |
| `data/` | `wilayas.js` 69 wilaya boundaries, `communes.js` 1,541 communes |
| `index.css`, `styles/colors.css` | Global and print styles, colour tokens |

**Backend (`backend/`)**

| File | Role |
|---|---|
| `main.py` | API routes, sign-in check, CORS, rate limit, error answers |
| `schemas.py` | Shape and validation of requests and responses |
| `services/satellite.py` | Live data (Open-Meteo, CAMS, NASA POWER, Nominatim), 10-min cache |
| `services/scoring.py` | Scores, rules, budget simulator, similar places, orchestration |
| `services/ai_planner.py` | AI plan and chat (Groq → Gemini), validation, token limits, cache |
| `services/auth.py` | Accounts, password check, signed session tokens |
| `services/i18n.py` | EN/FR/AR texts of plans and rule-based chat answers |
| `data/wilayas.py` | The 69 wilayas: position, climate zone, coast, forest |
| `demo_account.json`, `scripts/set_password.py` | Public demo account (hash only); tool to set the private account |
| `tests/` | Automated tests |

| Method | Path | Purpose |
|---|---|---|
| GET | `/health` | Status, cache, AI providers and usage, whether sign-in is required |
| POST | `/api/auth/login` | `{email, password}` → `{token, expiresAt, email}` |
| GET | `/api/auth/me` | Checks the session token |
| POST | `/api/analyze` | `{lat, lon, budgetDzd, targetYear, lang}` → full analysis (503 if live data is unavailable) |
| POST | `/api/compare` | Two sites + winners (not used by the app, which analyses A and B separately) |
| POST | `/api/chat` | `{lang, messages, context}` → `{reply, areas, source}`; `areas` are circles to draw on the map |
| GET | `/api/presets?lang=` | 8 demo sites (not used by the app, which has its own 5) |
| GET | `/docs` | Interactive API docs |

`/api/analyze`, `/api/compare` and `/api/chat` need `Authorization: Bearer <token>`. The API also still returns
2026–2035 projections, which the app no longer shows.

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
copy .env.example .env                              # first time only; optional: AI keys, private account
venv\Scripts\python -m uvicorn main:app --port 8000
```

**Frontend:**
```bash
npm install
npm run dev        # http://localhost:5173 (the address allowed by the backend's CORS)
```
The frontend calls `http://localhost:8000`; set `VITE_API_BASE` for another server. Sign in with the account in
[`DEMO_ACCOUNT.md`](DEMO_ACCOUNT.md).

**Checks:** `npm run build`, `npm run lint`, and `pytest` in `backend/` (all HTTP mocked).

## 10. Limits and notes
- **Screening only:** scores are pre-feasibility indicators. Confirm with field surveys.
- **Fixed parameters:** the budget assumptions and the compatibility thresholds are model parameters, not live
  data.
- **Static map layers:** dams are verified; the aquifer outline, transfer route and desalination plants are
  approximate; the L3 grid corridor is illustrative.
- **Boundaries:** wilaya boundaries come from 2021 OpenStreetMap commune data, regrouped per the 2026 law.
- **TODO:** team members.

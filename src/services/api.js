/**
 * MAWRED: data & scoring service layer.
 *
 * USE_FASTAPI_BACKEND = false  -> runs fully in the browser:
 *   1. Live climate from Open-Meteo (no API key)
 *   2. Place / wilaya name from OSM Nominatim (isolated try/catch, never breaks the app)
 *   3. Deterministic 0–100 scoring engine (solar, wind, water shield) from live data
 *   4. Structured "AI Action Plan" JSON
 *
 * USE_FASTAPI_BACKEND = true   -> POSTs { lat, lon, budgetDzd, targetYear, lang } to BACKEND_URL
 *   and expects the exact same JSON shape returned by `analyzeLocation` below.
 *
 * Zero-crash demo rule: every network call has a hard timeout, and Open-Meteo failures
 * fall back to a cached dataset for the nearest demo site.
 */
import { ALGERIA_OUTLINE } from "../data/wilayas";
import { planTexts, contextTexts, interpolate } from "../utils/translations";

/* ------------------------------------------------------------------ */
/* Configuration                                                       */
/* ------------------------------------------------------------------ */

export const USE_FASTAPI_BACKEND = true; // FastAPI Geo-AI engine (MAWRED backend); falls back to the in-browser engine if unreachable
/** Backend address (not a secret). Override with VITE_API_BASE, e.g. for a deployed server. */
export const API_BASE = import.meta.env.VITE_API_BASE ?? "http://localhost:8000";
export const BACKEND_URL = `${API_BASE}/api/analyze`;
export const CHAT_URL = `${API_BASE}/api/chat`;

/* Sign-in session (imported lazily below to avoid a circular import with lib/auth.js). */
let authModule = null;
async function auth() {
  authModule ??= await import("../lib/auth.js");
  return authModule;
}

const OPEN_METEO_URL = "https://api.open-meteo.com/v1/forecast";
const NOMINATIM_URL = "https://nominatim.openstreetmap.org/reverse";
const OPEN_METEO_TIMEOUT_MS = 6000;
const NOMINATIM_TIMEOUT_MS = 5000;
const BACKEND_TIMEOUT_MS = 20000;
const CHAT_TIMEOUT_MS = 45000; // AI reply + live scoring of the 69 wilaya seats

export const BUDGET_MIN_DZD = 50_000_000; // 50 million DZD
export const BUDGET_MAX_DZD = 5_000_000_000; // 5 billion DZD
export const DEFAULT_BUDGET_DZD = 500_000_000;
export const DEFAULT_TARGET_YEAR = 2030; // still sent to the backend API

/** Engineering assumptions used by the simulator (documented for the jury). */
export const ASSUMPTIONS = {
  gridEmissionTPerMwh: 0.55, // Algerian gas-dominated grid
  gasM3PerMwh: 104, // ≈ 200,000 m³ natural gas saved per MW of solar per year
  householdMwhPerYear: 2.4, // average Algerian household consumption
  tariffDzdPerMwh: 6500, // indicative wholesale value used for payback
  forestCo2TPerHaYear: 5, // sequestration of a mature semi-arid plantation
};

/** Cost & land model per recommended project type. */
const PROJECT_ECONOMICS = {
  SOLAR_FARM: { tech: "solar", costPerMw: 110e6, haPerMw: 2.0, energyShare: 1, cfFactor: 1, jobsPerMw: 9 },
  AGRIVOLTAICS: { tech: "solar", costPerMw: 135e6, haPerMw: 1.8, energyShare: 1, cfFactor: 0.95, jobsPerMw: 12 },
  WIND_FARM: { tech: "wind", costPerMw: 175e6, haPerMw: 0.4, energyShare: 1, cfFactor: 1, jobsPerMw: 7 },
  GREEN_DAM: { tech: "solar", costPerMw: 115e6, haPerMw: 0, energyShare: 0.35, cfFactor: 1, jobsPerMw: 10, costPerHa: 220_000 },
};

/** Quick-jump demo presets (coordinates only: every analysis uses live data). */
export const PRESETS = [
  { id: "adrar", name: "Adrar", lat: 27.87, lon: -0.28 },
  { id: "algiers", name: "Algiers", lat: 36.75, lon: 3.05 },
  { id: "tizi", name: "Tizi Ouzou", lat: 36.71, lon: 4.05 },
  { id: "ghardaia", name: "Ghardaïa", lat: 32.49, lon: 3.67 },
  { id: "biskra", name: "Biskra", lat: 34.85, lon: 5.73 },
];

/* ------------------------------------------------------------------ */
/* Geometry helpers                                                    */
/* ------------------------------------------------------------------ */

/** Click / search validation against the precise national border (same outline as the map mask). */
export function isInsideAlgeria(lat, lon) {
  return ALGERIA_OUTLINE.some((ring) => {
    let inside = false;
    for (let i = 0, j = ring.length - 1; i < ring.length; j = i++) {
      const [yi, xi] = ring[i];
      const [yj, xj] = ring[j];
      if (yi > lat !== yj > lat && lon < ((xj - xi) * (lat - yi)) / (yj - yi) + xi) inside = !inside;
    }
    return inside;
  });
}

/** Climate zone classifier used to tailor the action plan. */
export function classifyZone(lat, lon) {
  if (lat >= 35.8) return lon >= 3.6 && lon <= 8.7 ? "tellForest" : "tell";
  if (lat >= 33.8) return "steppe"; // high plateaus / Barrage Vert belt
  if (lat >= 31.0) return "oasis";
  return "sahara";
}

/* ------------------------------------------------------------------ */
/* Generic utilities                                                   */
/* ------------------------------------------------------------------ */

const clamp = (v, min = 0, max = 100) => Math.min(max, Math.max(min, v));
const round = (v, d = 0) => {
  const f = 10 ** d;
  return Math.round(v * f) / f;
};

function mean(values) {
  const nums = (values ?? []).filter((v) => typeof v === "number" && Number.isFinite(v));
  if (!nums.length) return NaN;
  return nums.reduce((s, v) => s + v, 0) / nums.length;
}

function sum(values) {
  const nums = (values ?? []).filter((v) => typeof v === "number" && Number.isFinite(v));
  return nums.reduce((s, v) => s + v, 0);
}

/** No internet connection: the app shows its minimal offline screen. */
export class OfflineError extends Error {
  constructor() {
    super("offline");
    this.name = "OfflineError";
  }
}

/** Online, but live data could not be obtained right now: the app shows a short "try again" message. */
export class DataUnavailableError extends Error {
  constructor() {
    super("data unavailable");
    this.name = "DataUnavailableError";
  }
}

/** fetch() with a timeout. Errors carry a `kind`: "network" (no connection), "timeout" or "http". */
async function fetchJson(url, options = {}, timeoutMs = 6000) {
  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), timeoutMs);
  try {
    const res = await fetch(url, { ...options, signal: controller.signal });
    if (!res.ok) throw Object.assign(new Error(`HTTP ${res.status}`), { kind: "http", status: res.status });
    return await res.json();
  } catch (err) {
    if (err.kind) throw err;
    if (err.name === "AbortError") throw Object.assign(new Error("timeout"), { kind: "timeout" });
    throw Object.assign(new Error("network"), { kind: "network" });
  } finally {
    clearTimeout(timer);
  }
}

function dayOfYear(date) {
  const start = Date.UTC(date.getUTCFullYear(), 0, 0);
  return Math.floor((date.getTime() - start) / 86_400_000);
}

/** FAO-56 clear-sky daily shortwave radiation (MJ/m²/day) for a latitude & date. */
function clearSkyRadiation(latDeg, date = new Date()) {
  const doy = dayOfYear(date);
  const phi = (latDeg * Math.PI) / 180;
  const dr = 1 + 0.033 * Math.cos((2 * Math.PI * doy) / 365);
  const delta = 0.409 * Math.sin((2 * Math.PI * doy) / 365 - 1.39);
  const ws = Math.acos(clamp(-Math.tan(phi) * Math.tan(delta), -1, 1));
  const ra =
    ((24 * 60) / Math.PI) * 0.082 * dr *
    (ws * Math.sin(phi) * Math.sin(delta) + Math.cos(phi) * Math.cos(delta) * Math.sin(ws));
  return 0.75 * ra;
}

/* ------------------------------------------------------------------ */
/* Data sources                                                        */
/* ------------------------------------------------------------------ */

async function fetchOpenMeteo(lat, lon) {
  const params = new URLSearchParams({
    latitude: lat.toFixed(4),
    longitude: lon.toFixed(4),
    daily: "temperature_2m_max,precipitation_sum,shortwave_radiation_sum",
    hourly: "wind_speed_100m,relative_humidity_2m",
    current: "temperature_2m,relative_humidity_2m,wind_speed_100m",
    wind_speed_unit: "kmh",
    timezone: "Africa/Algiers",
    past_days: "2",
    forecast_days: "3",
  });
  const data = await fetchJson(`${OPEN_METEO_URL}?${params.toString()}`, {}, OPEN_METEO_TIMEOUT_MS);
  const daily = data?.daily ?? {};
  const hourly = data?.hourly ?? {};

  const tempMaxSeries = daily.temperature_2m_max ?? [];
  const metrics = {
    tempMax: mean(tempMaxSeries),
    tempPeak: Math.max(...tempMaxSeries.filter(Number.isFinite)),
    radiation: mean(daily.shortwave_radiation_sum),
    wind100: mean(hourly.wind_speed_100m),
    windPeak: Math.max(...(hourly.wind_speed_100m ?? []).filter(Number.isFinite)),
    humidity: mean(hourly.relative_humidity_2m),
    rainTotal: sum(daily.precipitation_sum),
  };

  if (![metrics.tempMax, metrics.radiation, metrics.wind100, metrics.humidity].every(Number.isFinite)) {
    throw Object.assign(new Error("incomplete"), { kind: "http" });
  }
  const cur = data?.current ?? {};
  const num = (v) => (typeof v === "number" && Number.isFinite(v) ? v : null);

  const days = (daily.time ?? []).map((date, i) => ({
    date,
    tempMax: daily.temperature_2m_max?.[i] ?? null,
    rain: daily.precipitation_sum?.[i] ?? null,
    radiation: daily.shortwave_radiation_sum?.[i] ?? null,
  }));

  return {
    tempMax: round(metrics.tempMax, 1),
    tempPeak: Number.isFinite(metrics.tempPeak) ? round(metrics.tempPeak, 1) : round(metrics.tempMax, 1),
    radiation: round(metrics.radiation, 1),
    wind100: round(metrics.wind100, 1),
    windPeak: Number.isFinite(metrics.windPeak) ? round(metrics.windPeak, 1) : round(metrics.wind100, 1),
    humidity: round(metrics.humidity, 0),
    rainTotal: round(metrics.rainTotal, 1),
    days,
    current: {
      time: cur.time ?? null,
      temperatureC: num(cur.temperature_2m),
      humidityPct: num(cur.relative_humidity_2m),
      windSpeed100mKmh: num(cur.wind_speed_100m),
    },
    dustAod: null,
    source: "live",
    fallbackFrom: null,
    fetchedAt: new Date().toISOString(),
  };
}

/** Reverse geocoding. Isolated: any failure returns coordinates, never throws. */
async function fetchPlaceName(lat, lon, lang = "en") {
  const coordsLabel = `${lat.toFixed(3)}°, ${lon.toFixed(3)}°`;
  try {
    const params = new URLSearchParams({
      format: "jsonv2",
      lat: lat.toFixed(5),
      lon: lon.toFixed(5),
      zoom: "10",
      addressdetails: "1",
      "accept-language": lang === "ar" ? "ar" : lang === "fr" ? "fr" : "en",
    });
    const data = await fetchJson(`${NOMINATIM_URL}?${params.toString()}`, { headers: { Accept: "application/json" } }, NOMINATIM_TIMEOUT_MS);
    if (!data || data.error) throw new Error(data?.error ?? "Empty Nominatim response");
    const a = data.address ?? {};
    const wilaya = a.state ?? a.province ?? a.region ?? null;
    const name = a.city ?? a.town ?? a.village ?? a.municipality ?? a.county ?? wilaya ?? data.name ?? coordsLabel;
    return { name, wilaya, country: a.country ?? null, displayName: data.display_name ?? name, source: "nominatim" };
  } catch (err) {
    console.warn("[MAWRED] Place-name lookup failed, showing coordinates:", err.kind ?? err.message);
    return { name: coordsLabel, wilaya: null, country: null, displayName: coordsLabel, source: "coordinates" };
  }
}

/* ------------------------------------------------------------------ */
/* Layer A: deterministic scoring engine                               */
/* ------------------------------------------------------------------ */

export function computeScores(metrics, lat, zone, date = new Date()) {
  const { radiation, wind100, humidity, rainTotal } = metrics;

  // Solar: live clearness index vs. FAO-56 clear sky + structural latitude potential.
  const clearSky = Math.max(clearSkyRadiation(lat, date), 1);
  const clearness = clamp(radiation / clearSky, 0, 1.05);
  const latitudePotential = clamp(40 + ((37 - lat) / 18) * 60, 40, 100);
  const solar = clamp(0.55 * clearness * 100 + 0.45 * latitudePotential);

  // Wind: 10 km/h (cut-in economics) -> 0, 30 km/h (≈8.3 m/s, excellent) -> 100.
  // Real time: the current 100 m reading is blended in (25 %).
  const nowWind = metrics.current?.windSpeed100mKmh;
  const windEff = nowWind == null ? wind100 : 0.75 * wind100 + 0.25 * nowWind;
  const wind = clamp(((windEff - 10) / 20) * 100);

  // Water / drought shield: higher = better water security.
  const rainPart = clamp((rainTotal / 25) * 55, 0, 55);
  const humidityPart = clamp(((humidity - 15) / 60) * 45, 0, 45);
  const water = clamp(rainPart + humidityPart);

  return {
    solar: Math.round(solar),
    wind: Math.round(wind),
    water: Math.round(water),
    details: {
      clearSkyMj: round(clearSky, 1),
      clearnessIndex: round(clearness, 2),
      latitudePotential: Math.round(latitudePotential),
    },
  };
}

export function recommendProject(zone, scores) {
  if (scores.wind >= 65 && scores.wind > scores.solar) return "WIND_FARM";
  if (zone === "tellForest") return "AGRIVOLTAICS";
  if (zone === "tell") return "AGRIVOLTAICS";
  if (zone === "steppe") return scores.solar >= 55 ? "AGRIVOLTAICS" : "GREEN_DAM";
  if (zone === "oasis") return scores.solar >= 55 ? "AGRIVOLTAICS" : "SOLAR_FARM";
  return "SOLAR_FARM";
}

/* ------------------------------------------------------------------ */
/* Simulator & projection (shared by plan + dashboard)                 */
/* ------------------------------------------------------------------ */

export function simulateBudget(budgetDzd, scores, type) {
  const econ = PROJECT_ECONOMICS[type] ?? PROJECT_ECONOMICS.SOLAR_FARM;
  const energyBudget = budgetDzd * econ.energyShare;
  const landBudget = budgetDzd - energyBudget;
  const capacityMw = energyBudget / econ.costPerMw;
  const capacityFactor =
    econ.tech === "wind"
      ? 0.12 + 0.3 * (scores.wind / 100)
      : (0.16 + 0.09 * (scores.solar / 100)) * econ.cfFactor;
  const annualMwh = capacityMw * 8760 * capacityFactor;
  const reforestedHa = econ.costPerHa ? landBudget / econ.costPerHa : 0;
  const landHa = capacityMw * econ.haPerMw + reforestedHa;
  const co2EnergyT = annualMwh * ASSUMPTIONS.gridEmissionTPerMwh;
  const co2ForestT = reforestedHa * ASSUMPTIONS.forestCo2TPerHaYear;

  return {
    type,
    tech: econ.tech,
    budgetDzd,
    capacityMw,
    capacityFactor,
    annualMwh,
    annualGwh: annualMwh / 1000,
    landHa,
    reforestedHa,
    homesPowered: annualMwh / ASSUMPTIONS.householdMwhPerYear,
    jobs: Math.round(capacityMw * econ.jobsPerMw + reforestedHa / 12),
    gasSavedM3: annualMwh * ASSUMPTIONS.gasM3PerMwh,
    co2EnergyT,
    co2ForestT,
    co2SavedTons: co2EnergyT + co2ForestT,
    paybackYears: annualMwh > 0 ? energyBudget / (annualMwh * ASSUMPTIONS.tariffDzdPerMwh) : null,
  };
}

/* ------------------------------------------------------------------ */
/* Layer B: action plan generator                                      */
/* ------------------------------------------------------------------ */

function buildContext(zone, scores, type, lang) {
  const c = contextTexts[lang] ?? contextTexts.en;
  const vars = { water: scores.water };
  const items = [];

  items.push(zone === "sahara" ? { id: "sktm", tone: "info", text: c.sktm } : { id: "grid", tone: "info", text: c.grid15000 });

  if (zone === "steppe" || type === "GREEN_DAM") items.push({ id: "barrageVert", tone: "good", text: c.barrageVert });


  items.push(
    scores.water < 35
      ? { id: "anrh", tone: "warning", text: interpolate(c.anrhStress, vars) }
      : { id: "anrh", tone: "info", text: interpolate(c.anrhOk, vars) }
  );

  if (type === "AGRIVOLTAICS" && (zone === "oasis" || zone === "sahara")) items.push({ id: "odas", tone: "good", text: c.odas });

  return items;
}

export function buildActionPlan(site, lang = "en", budgetDzd = DEFAULT_BUDGET_DZD) {
  const texts = planTexts[lang] ?? planTexts.en;
  const type = recommendProject(site.zone, site.scores);
  const tpl = texts[type];
  const vars = {
    name: site.location?.name ?? `${site.lat.toFixed(2)}, ${site.lon.toFixed(2)}`,
    radiation: site.metrics.radiation,
    wind: Math.round(site.metrics.wind100),
  };
  const sim = simulateBudget(budgetDzd, site.scores, type);

  return {
    type,
    title: tpl.title,
    rationale: interpolate(tpl.rationale, vars),
    planSource: { kind: "rules", provider: null, model: null },
    alternatives: [],
    estimate: {
      budgetDzd,
      tech: sim.tech,
      capacityMw: round(sim.capacityMw, 2),
      hectares: round(sim.landHa, 1),
      annualGwh: round(sim.annualGwh, 2),
      homesPowered: Math.round(sim.homesPowered),
      jobs: sim.jobs,
      gasSavedM3: Math.round(sim.gasSavedM3),
      co2SavedTons: Math.round(sim.co2SavedTons),
    },
    context: buildContext(site.zone, site.scores, type, lang),
    roadmap: tpl.steps.map((text, i) => ({ step: i + 1, duration: texts.durations[i], text })),
    confidence: "medium", // browser engine: live forecast only (no long-term climatology or dust data)
  };
}

/** Re-generate the plan in another language without refetching (local mode). */
export function localizeResult(result, lang, budgetDzd = DEFAULT_BUDGET_DZD) {
  if (!result) return result;
  return { ...result, plan: buildActionPlan(result, lang, budgetDzd) };
}

/* ------------------------------------------------------------------ */
/* Public entry point                                                  */
/* ------------------------------------------------------------------ */

async function analyzeViaBackend(lat, lon, { budgetDzd, targetYear, lang }) {
  const { authHeaders } = await auth();
  const data = await fetchJson(
    BACKEND_URL,
    {
      method: "POST",
      headers: { "Content-Type": "application/json", Accept: "application/json", ...authHeaders() },
      body: JSON.stringify({ lat, lon, budgetDzd, targetYear, lang }),
    },
    BACKEND_TIMEOUT_MS
  );
  if (!data?.scores || !data?.metrics || !data?.plan) throw new Error("Backend response does not match the MAWRED schema");
  return { ...data, lat: data.lat ?? lat, lon: data.lon ?? lon };
}

/**
 * Analyse a point. Returned JSON shape (same for local engine and FastAPI backend):
 * {
 *   id, lat, lon, zone,
 *   location: { name, wilaya, country, displayName, source },
 *   metrics:  { tempMax, tempPeak, radiation, wind100, windPeak, humidity, rainTotal, days[], source, fallbackFrom, fetchedAt },
 *   scores:   { solar, wind, water, details },
 *   plan:     { type, title, rationale, estimate{}, context[], roadmap[], confidence },
 *   meta:     { engine, generatedAt, targetYear }
 * }
 */
export async function analyzeLocation(
  lat,
  lon,
  { budgetDzd = DEFAULT_BUDGET_DZD, targetYear = DEFAULT_TARGET_YEAR, lang = "en" } = {}
) {
  if (typeof navigator !== "undefined" && navigator.onLine === false) throw new OfflineError();

  if (USE_FASTAPI_BACKEND) {
    try {
      return await analyzeViaBackend(lat, lon, { budgetDzd, targetYear, lang });
    } catch (err) {
      // A refused session is not a server outage: never bypass sign-in with the in-browser engine.
      if (err.status === 401) {
        const { sessionRefused, AuthError } = await auth();
        sessionRefused();
        throw new AuthError();
      }
      console.warn("[MAWRED] Backend unavailable, using the in-browser engine:", err.kind ?? err.message);
    }
  }

  // In-browser engine: live Open-Meteo data only. No stored readings are ever substituted.
  let metrics;
  try {
    metrics = await fetchOpenMeteo(lat, lon);
  } catch (err) {
    if (err.kind === "network" || (typeof navigator !== "undefined" && navigator.onLine === false)) throw new OfflineError();
    throw new DataUnavailableError();
  }
  const location = await fetchPlaceName(lat, lon, lang);

  const zone = classifyZone(lat, lon);
  const scores = computeScores(metrics, lat, zone);
  const site = {
    id: `${lat.toFixed(4)},${lon.toFixed(4)}`,
    lat,
    lon,
    zone,
    location,
    metrics,
    scores,
    meta: { engine: "local-deterministic-v1", generatedAt: new Date().toISOString(), targetYear },
  };
  return { ...site, plan: buildActionPlan(site, lang, budgetDzd) };
}

/**
 * Project assistant. Returns { reply, areas: [{ lat, lon, radiusKm, name, wilayaCode, fit, scores }] }.
 * Throws OfflineError without a connection, DataUnavailableError for any other failure.
 */
export async function askAssistant({ messages, context, lang }) {
  if (typeof navigator !== "undefined" && navigator.onLine === false) throw new OfflineError();
  const { authHeaders, sessionRefused } = await auth();
  try {
    const data = await fetchJson(
      CHAT_URL,
      {
        method: "POST",
        headers: { "Content-Type": "application/json", Accept: "application/json", ...authHeaders() },
        body: JSON.stringify({ lang, messages, context }),
      },
      CHAT_TIMEOUT_MS
    );
    if (typeof data?.reply !== "string" || !Array.isArray(data?.areas)) throw new Error("bad response");
    return data;
  } catch (err) {
    if (err.kind === "network" && typeof navigator !== "undefined" && navigator.onLine === false) throw new OfflineError();
    if (err.status === 401) sessionRefused();
    // reason: "missing" = this server has no assistant (an older server version), "busy" = too many requests.
    const reason = err.status === 404 || err.status === 405 ? "missing" : err.status === 429 ? "busy" : "failed";
    throw Object.assign(new DataUnavailableError(), { reason });
  }
}

/**
 * Algeria GreenOS: data & scoring service layer.
 *
 * USE_FASTAPI_BACKEND = false  -> runs fully in the browser:
 *   1. Live climate from Open-Meteo (no API key)
 *   2. Place / wilaya name from OSM Nominatim (isolated try/catch, never breaks the app)
 *   3. Deterministic 0–100 scoring engine (solar, wind, water shield, wildfire & heat risk)
 *   4. Structured "AI Action Plan" JSON
 *
 * USE_FASTAPI_BACKEND = true   -> POSTs { lat, lon, budgetDzd, targetYear, lang } to BACKEND_URL
 *   and expects the exact same JSON shape returned by `analyzeLocation` below.
 *
 * Zero-crash demo rule: every network call has a hard timeout, and Open-Meteo failures
 * fall back to a cached dataset for the nearest demo site.
 */
import { planTexts, contextTexts, interpolate } from "../utils/translations";

/* ------------------------------------------------------------------ */
/* Configuration                                                       */
/* ------------------------------------------------------------------ */

export const USE_FASTAPI_BACKEND = true; // FastAPI Geo-AI engine (algeria-greenos-backend); falls back to the in-browser engine if unreachable
export const BACKEND_URL = "http://localhost:8000/api/analyze";

const OPEN_METEO_URL = "https://api.open-meteo.com/v1/forecast";
const NOMINATIM_URL = "https://nominatim.openstreetmap.org/reverse";
const OPEN_METEO_TIMEOUT_MS = 6000;
const NOMINATIM_TIMEOUT_MS = 5000;
const BACKEND_TIMEOUT_MS = 20000;

export const ALGERIA_CENTER = [28.0339, 1.6596];
export const ALGERIA_ZOOM = 5;

export const BUDGET_MIN_DZD = 10_000_000; // 10 million DZD
export const BUDGET_MAX_DZD = 5_000_000_000; // 5 billion DZD
export const DEFAULT_BUDGET_DZD = 500_000_000;
export const PROJECTION_START_YEAR = 2026;
export const PROJECTION_END_YEAR = 2035;
export const DEFAULT_TARGET_YEAR = 2030;

/** Engineering assumptions used by the simulator (documented for the jury). */
export const ASSUMPTIONS = {
  gridEmissionTPerMwh: 0.55, // Algerian gas-dominated grid
  gasM3PerMwh: 235, // aligned with the FastAPI engine: gas burned per MWh by the Sonelgaz turbine fleet
  householdMwhPerYear: 2.4, // average Algerian household consumption
  tariffDzdPerMwh: 6500, // indicative wholesale value used for payback
  forestCo2TPerHaYear: 5, // sequestration of a mature semi-arid plantation
  panelDegradation: 0.005, // 0.5 % / year
};

/** Cost & land model per recommended project type. */
const PROJECT_ECONOMICS = {
  SOLAR_FARM: { tech: "solar", costPerMw: 110e6, haPerMw: 2.0, energyShare: 1, cfFactor: 1, jobsPerMw: 9 },
  AGRIVOLTAICS: { tech: "solar", costPerMw: 135e6, haPerMw: 1.8, energyShare: 1, cfFactor: 0.95, jobsPerMw: 12 },
  URBAN_ROOFTOP: { tech: "solar", costPerMw: 140e6, haPerMw: 0, energyShare: 1, cfFactor: 0.9, jobsPerMw: 14 },
  WIND_FARM: { tech: "wind", costPerMw: 175e6, haPerMw: 0.4, energyShare: 1, cfFactor: 1, jobsPerMw: 7 },
  FOREST_SHIELD: { tech: "solar", costPerMw: 120e6, haPerMw: 0, energyShare: 0.3, cfFactor: 0.9, jobsPerMw: 10, costPerHa: 280_000 },
  GREEN_DAM: { tech: "solar", costPerMw: 115e6, haPerMw: 0, energyShare: 0.35, cfFactor: 1, jobsPerMw: 10, costPerHa: 220_000 },
};

/**
 * Quick-jump demo presets. `fallback` = realistic cached 7-day readings (early-winter
 * conditions) used only if Open-Meteo is unreachable during the live demo.
 */
export const PRESETS = [
  { id: "adrar", name: "Adrar", lat: 27.87, lon: -0.28, fallback: { tempMax: 24.1, radiation: 15.8, wind100: 24.5, humidity: 24, rainTotal: 0 } },
  { id: "algiers", name: "Algiers", lat: 36.75, lon: 3.05, fallback: { tempMax: 17.4, radiation: 9.4, wind100: 19.2, humidity: 72, rainTotal: 18.6 } },
  { id: "tizi", name: "Tizi Ouzou", lat: 36.71, lon: 4.05, fallback: { tempMax: 15.2, radiation: 8.8, wind100: 14.1, humidity: 77, rainTotal: 31.5 } },
  { id: "ghardaia", name: "Ghardaïa", lat: 32.49, lon: 3.67, fallback: { tempMax: 18.3, radiation: 13.4, wind100: 20.3, humidity: 40, rainTotal: 1.2 } },
  { id: "biskra", name: "Biskra", lat: 34.85, lon: 5.73, fallback: { tempMax: 19.6, radiation: 12.2, wind100: 17.4, humidity: 47, rainTotal: 2.4 } },
];

/* ------------------------------------------------------------------ */
/* Geometry helpers                                                    */
/* ------------------------------------------------------------------ */

/** Simplified Algerian border ([lat, lon]) for click validation. */
const ALGERIA_POLYGON = [
  [35.1, -2.21], [34.75, -1.75], [33.7, -1.65], [32.75, -1.05], [32.1, -1.25], [31.9, -2.8],
  [31.3, -3.75], [30.6, -4.9], [29.7, -6.8], [28.8, -8.67], [27.29, -8.67], [26.0, -6.5],
  [25.0, -4.82], [21.8, 0.2], [21.1, 1.2], [19.8, 3.2], [19.14, 4.24], [19.4, 5.8],
  [21.0, 7.4], [23.52, 11.98], [24.4, 10.8], [24.9, 10.1], [26.4, 9.4], [28.3, 9.85],
  [30.23, 9.53], [31.2, 8.95], [32.1, 8.3], [33.2, 7.8], [33.8, 7.5], [34.4, 8.25],
  [35.2, 8.35], [36.3, 8.35], [36.94, 8.62], [37.08, 7.3], [36.9, 6.9], [37.08, 6.45],
  [36.83, 5.8], [36.75, 5.1], [36.9, 4.1], [36.8, 3.05], [36.62, 2.2], [36.52, 1.3],
  [36.05, 0.2], [35.85, -0.1], [35.75, -0.6], [35.35, -1.3],
];

export function isInsideAlgeria(lat, lon) {
  let inside = false;
  for (let i = 0, j = ALGERIA_POLYGON.length - 1; i < ALGERIA_POLYGON.length; j = i++) {
    const [yi, xi] = ALGERIA_POLYGON[i];
    const [yj, xj] = ALGERIA_POLYGON[j];
    const intersects = yi > lat !== yj > lat && lon < ((xj - xi) * (lat - yi)) / (yj - yi) + xi;
    if (intersects) inside = !inside;
  }
  return inside;
}

function distanceKm(lat1, lon1, lat2, lon2) {
  const R = 6371;
  const toRad = (d) => (d * Math.PI) / 180;
  const dLat = toRad(lat2 - lat1);
  const dLon = toRad(lon2 - lon1);
  const a = Math.sin(dLat / 2) ** 2 + Math.cos(toRad(lat1)) * Math.cos(toRad(lat2)) * Math.sin(dLon / 2) ** 2;
  return 2 * R * Math.asin(Math.sqrt(a));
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

async function fetchJson(url, options = {}, timeoutMs = 6000) {
  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), timeoutMs);
  try {
    const res = await fetch(url, { ...options, signal: controller.signal });
    if (!res.ok) throw new Error(`HTTP ${res.status} from ${new URL(url).hostname}`);
    return await res.json();
  } catch (err) {
    if (err.name === "AbortError") throw new Error(`Request timed out after ${timeoutMs / 1000}s`);
    throw err;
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
    wind_speed_unit: "kmh",
    timezone: "auto",
    forecast_days: "7",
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
    throw new Error("Open-Meteo returned incomplete data");
  }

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
    source: "live",
    fallbackFrom: null,
    fetchedAt: new Date().toISOString(),
  };
}

function fallbackClimate(lat, lon) {
  const nearest = PRESETS.reduce((best, p) =>
    distanceKm(lat, lon, p.lat, p.lon) < distanceKm(lat, lon, best.lat, best.lon) ? p : best
  );
  const f = nearest.fallback;
  return {
    tempMax: f.tempMax,
    tempPeak: round(f.tempMax + 2.5, 1),
    radiation: f.radiation,
    wind100: f.wind100,
    windPeak: round(f.wind100 * 1.8, 1),
    humidity: f.humidity,
    rainTotal: f.rainTotal,
    days: [],
    source: "fallback",
    fallbackFrom: nearest.name,
    fetchedAt: new Date().toISOString(),
  };
}

async function fetchClimate(lat, lon) {
  try {
    return await fetchOpenMeteo(lat, lon);
  } catch (err) {
    console.warn("[GreenOS] Open-Meteo failed, using cached demo data:", err.message);
    return fallbackClimate(lat, lon);
  }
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
    console.warn("[GreenOS] Nominatim failed, using coordinates:", err.message);
    return { name: coordsLabel, wilaya: null, country: null, displayName: coordsLabel, source: "coordinates" };
  }
}

/* ------------------------------------------------------------------ */
/* Layer A: deterministic scoring engine                               */
/* ------------------------------------------------------------------ */

const FUEL_FACTOR = { tellForest: 1, tell: 0.85, steppe: 0.8, oasis: 0.65, sahara: 0.55 };

export function computeScores(metrics, lat, zone, date = new Date()) {
  const { radiation, wind100, humidity, rainTotal, tempMax } = metrics;

  // Solar: live clearness index vs. FAO-56 clear sky + structural latitude potential.
  const clearSky = Math.max(clearSkyRadiation(lat, date), 1);
  const clearness = clamp(radiation / clearSky, 0, 1.05);
  const latitudePotential = clamp(40 + ((37 - lat) / 18) * 60, 40, 100);
  const solar = clamp(0.55 * clearness * 100 + 0.45 * latitudePotential);

  // Wind: 10 km/h (cut-in economics) -> 0, 30 km/h (≈8.3 m/s, excellent) -> 100.
  const wind = clamp(((wind100 - 10) / 20) * 100);

  // Water / drought shield: higher = better water security.
  const rainPart = clamp((rainTotal / 25) * 55, 0, 55);
  const humidityPart = clamp(((humidity - 15) / 60) * 45, 0, 45);
  const water = clamp(rainPart + humidityPart);

  // Wildfire & heat risk: higher = more dangerous.
  const heat = clamp(((tempMax - 12) / 30) * 100);
  const dryness = clamp(((65 - humidity) / 55) * 100);
  const rainDeficit = clamp(100 - rainTotal * 8);
  const raw = 0.45 * heat + 0.35 * dryness + 0.2 * rainDeficit;
  const fire = clamp(raw * (0.55 + 0.45 * (FUEL_FACTOR[zone] ?? 0.7)));

  return {
    solar: Math.round(solar),
    wind: Math.round(wind),
    water: Math.round(water),
    fire: Math.round(fire),
    details: {
      clearSkyMj: round(clearSky, 1),
      clearnessIndex: round(clearness, 2),
      latitudePotential: Math.round(latitudePotential),
      heatIndex: Math.round(heat),
      drynessIndex: Math.round(dryness),
    },
  };
}

export function recommendProject(zone, scores) {
  if (zone === "tellForest") return "FOREST_SHIELD";
  if (scores.wind >= 65 && scores.wind > scores.solar) return "WIND_FARM";
  if (zone === "tell") return "URBAN_ROOFTOP";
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

export function buildProjection(sim) {
  const rows = [];
  let co2Cum = 0;
  let energyCumMwh = 0;
  for (let year = PROJECTION_START_YEAR; year <= PROJECTION_END_YEAR; year += 1) {
    const i = year - PROJECTION_START_YEAR;
    const ramp = i === 0 ? 0.5 : 1; // half-year of operation during commissioning
    const degradation = (1 - ASSUMPTIONS.panelDegradation) ** i;
    const energyMwh = sim.annualMwh * ramp * degradation;
    const forestCo2 = sim.reforestedHa * ASSUMPTIONS.forestCo2TPerHaYear * Math.min(1, (i + 1) / 6);
    co2Cum += energyMwh * ASSUMPTIONS.gridEmissionTPerMwh + forestCo2;
    energyCumMwh += energyMwh;
    rows.push({
      year,
      energyGwh: round(energyMwh / 1000, 2),
      energyCumGwh: round(energyCumMwh / 1000, 1),
      co2Cum: Math.round(co2Cum),
    });
  }
  return rows;
}

/* ------------------------------------------------------------------ */
/* Layer B: action plan generator                                      */
/* ------------------------------------------------------------------ */

function buildContext(zone, scores, type, lang) {
  const c = contextTexts[lang] ?? contextTexts.en;
  const vars = { fire: scores.fire, water: scores.water };
  const items = [];

  items.push(zone === "sahara" ? { id: "sktm", tone: "info", text: c.sktm } : { id: "grid", tone: "info", text: c.grid15000 });

  if (zone === "steppe" || type === "GREEN_DAM") items.push({ id: "barrageVert", tone: "good", text: c.barrageVert });

  if (scores.fire >= 60) items.push({ id: "protectionCivile", tone: "alert", text: interpolate(c.fireAlert, vars) });
  else if (scores.fire >= 35) items.push({ id: "protectionCivile", tone: "warning", text: interpolate(c.fireWatch, vars) });
  else items.push({ id: "protectionCivile", tone: "good", text: interpolate(c.fireLow, vars) });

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
    confidence: site.metrics.source === "live" ? "high" : "medium",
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
  const data = await fetchJson(
    BACKEND_URL,
    {
      method: "POST",
      headers: { "Content-Type": "application/json", Accept: "application/json" },
      body: JSON.stringify({ lat, lon, budgetDzd, targetYear, lang }),
    },
    BACKEND_TIMEOUT_MS
  );
  if (!data?.scores || !data?.metrics || !data?.plan) throw new Error("Backend response does not match the GreenOS schema");
  return { ...data, lat: data.lat ?? lat, lon: data.lon ?? lon };
}

/**
 * Analyse a point. Returned JSON shape (same for local engine and FastAPI backend):
 * {
 *   id, lat, lon, zone,
 *   location: { name, wilaya, country, displayName, source },
 *   metrics:  { tempMax, tempPeak, radiation, wind100, windPeak, humidity, rainTotal, days[], source, fallbackFrom, fetchedAt },
 *   scores:   { solar, wind, water, fire, details },
 *   plan:     { type, title, rationale, estimate{}, context[], roadmap[], confidence },
 *   meta:     { engine, generatedAt, targetYear }
 * }
 */
export async function analyzeLocation(
  lat,
  lon,
  { budgetDzd = DEFAULT_BUDGET_DZD, targetYear = DEFAULT_TARGET_YEAR, lang = "en" } = {}
) {
  if (USE_FASTAPI_BACKEND) {
    try {
      return await analyzeViaBackend(lat, lon, { budgetDzd, targetYear, lang });
    } catch (err) {
      console.warn("[GreenOS] FastAPI backend unavailable, using in-browser engine:", err.message);
    }
  }

  // Parallel fetch; both helpers swallow their own errors, so this never rejects.
  const [metrics, location] = await Promise.all([fetchClimate(lat, lon), fetchPlaceName(lat, lon, lang)]);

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

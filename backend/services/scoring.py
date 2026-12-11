"""Algeria GreenOS Geo-AI engine — FastAPI orchestration layer.

The science lives in the vendored :mod:`services.ai_engine` package (identical to the standalone
``algeria-greenos-ai`` repository):

Layer A — physics/climate-grounded explainable scoring (solar & agrivoltaics, wind power density,
          water & drought shield urgency, wildfire & heat stress, green-hydrogen readiness).
Layer B — DZD CAPEX/OPEX simulator with automatic highest-impact-ROI package selection,
          2026–2035 S-curve trajectory, and a hybrid LLM + deterministic trilingual action plan.

This module adds what needs I/O or backend context: live satellite telemetry, reverse geocoding,
Sonelgaz / ANRH / Barrage Vert ministry layers, and the frontend-compatibility blocks of
``AnalyzeResponse``.
"""

from __future__ import annotations

import asyncio
import logging
import math
import os
import time
from datetime import date, datetime, timezone
from typing import Any

from data.wilayas import FOREST_WILAYAS, ZONE_LABELS, Wilaya, haversine_km, nearest_wilaya
from services import ai_engine, i18n
from services.ai_engine import advisor as ai_advisor
from services.ai_engine.simulator import ASSUMPTIONS as ENGINE_ASSUMPTIONS
from services.ai_engine.wilaya_kb import BARRAGE_VERT_AXIS, distance_to_polyline_km
from services.satellite import satellite_service

log = logging.getLogger("greenos.scoring")

ENGINE_VERSION = ai_engine.ENGINE_VERSION
PROJECTION_START_YEAR = 2026
PROJECTION_END_YEAR = 2035
LLM_TIMEOUT_S = min(float(os.getenv("LLM_TIMEOUT_S", "3.5")), 3.5)  # strict 3.5 s ceiling

# Exposed in `meta.assumptions` for the jury (all floats, single source of truth = ai_engine).
ASSUMPTIONS: dict[str, float] = {k: float(v) for k, v in ENGINE_ASSUMPTIONS.items()}

# Simplified Sonelgaz HV nodes (400/220 kV substations & isolated-grid power stations).
GRID_NODES: tuple[tuple[str, float, float, str], ...] = (
    ("Alger (Hamma)", 36.75, 3.06, "RIN"), ("Oran (Ravin Blanc)", 35.70, -0.63, "RIN"), ("Constantine", 36.36, 6.61, "RIN"),
    ("Annaba", 36.90, 7.76, "RIN"), ("Sétif", 36.19, 5.41, "RIN"), ("Béjaïa", 36.75, 5.06, "RIN"), ("Tizi Ouzou", 36.71, 4.05, "RIN"),
    ("Tlemcen", 34.88, -1.31, "RIN"), ("Chlef", 36.16, 1.33, "RIN"), ("Tiaret", 35.37, 1.32, "RIN"), ("Djelfa", 34.67, 3.26, "RIN"),
    ("M'Sila", 35.71, 4.54, "RIN"), ("Batna", 35.56, 6.17, "RIN"), ("Tébessa", 35.40, 8.12, "RIN"), ("Saïda", 34.83, 0.15, "RIN"),
    ("Naâma", 33.27, -0.31, "RIN"), ("El Bayadh", 33.68, 1.02, "RIN"), ("Laghouat", 33.80, 2.87, "RIN"), ("Biskra", 34.85, 5.73, "RIN"),
    ("El Oued", 33.37, 6.87, "RIN"), ("Touggourt", 33.10, 6.06, "RIN"), ("Ouargla", 31.95, 5.33, "RIN"), ("Hassi Messaoud", 31.68, 6.07, "RIN"),
    ("Ghardaïa", 32.49, 3.67, "RIN"), ("Hassi R'Mel", 32.93, 3.27, "RIN"), ("Béchar", 31.62, -2.22, "RIN"), ("El Meniaa", 30.58, 2.88, "RIN"),
    ("Adrar", 27.87, -0.29, "PIAT"), ("Timimoun", 29.26, 0.23, "PIAT"), ("In Salah", 27.20, 2.48, "PIAT"), ("Kabertene", 28.45, -0.05, "PIAT"),
    ("Tamanrasset", 22.79, 5.52, "SKTM"), ("Tindouf", 27.67, -8.15, "SKTM"), ("Illizi", 26.48, 8.47, "SKTM"), ("Djanet", 24.55, 9.49, "SKTM"),
    ("In Guezzam", 19.57, 5.77, "SKTM"), ("Bordj Badji Mokhtar", 21.33, 0.95, "SKTM"), ("In Amenas", 28.05, 9.55, "SKTM"),
)

_TELEMETRY_BOUNDS: dict[str, tuple[float, float]] = {
    "tempMaxC": (-20, 60), "tempMinC": (-30, 50), "solarRadiationMj": (0, 40), "windSpeed100mKmh": (0, 200),
    "humidityPct": (0, 100), "precipitationMm": (0, 2000), "evapotranspirationMm": (0, 500), "soilMoisture": (0, 0.7),
}


def _clamp(v: float, lo: float = 0.0, hi: float = 100.0) -> float:
    return max(lo, min(hi, v))


def clear_sky_radiation_mj(lat: float, day: date | None = None) -> float:
    """FAO-56 clear-sky shortwave radiation (MJ/m²/day), Rso ≈ 0.75·Ra."""
    day = day or date.today()
    doy = day.timetuple().tm_yday
    phi = math.radians(lat)
    dr = 1 + 0.033 * math.cos(2 * math.pi * doy / 365)
    delta = 0.409 * math.sin(2 * math.pi * doy / 365 - 1.39)
    ws = math.acos(_clamp(-math.tan(phi) * math.tan(delta), -1, 1))
    ra = (24 * 60 / math.pi) * 0.0820 * dr * (ws * math.sin(phi) * math.sin(delta) + math.cos(phi) * math.cos(delta) * math.sin(ws))
    return 0.75 * ra


# ---------------------------------------------------------------------------
# Layer A — scoring (delegated to ai_engine)
# ---------------------------------------------------------------------------
def telemetry_from_satellite(sat: dict[str, Any], lat: float, lon: float) -> dict[str, Any]:
    """Map the satellite payload to ai_engine telemetry, clamping any out-of-range live reading."""
    nasa = sat.get("nasaClimatology") or {}
    t: dict[str, Any] = {"lat": lat, "lon": lon}
    for key, (lo, hi) in _TELEMETRY_BOUNDS.items():
        value = sat.get(key)
        t[key] = _clamp(float(value), lo, hi) if isinstance(value, (int, float)) and math.isfinite(value) else lo
    if t["tempMinC"] > t["tempMaxC"]:
        t["tempMinC"] = t["tempMaxC"]
    t["windowDays"] = int(sat.get("forecastDays") or 3)
    t["elevationM"] = _clamp(float(sat["elevationM"]), -100, 3500) if isinstance(sat.get("elevationM"), (int, float)) else None
    t["solarAnnualMj"] = _clamp(float(nasa["solarAnnualMj"]), 0, 40) if nasa.get("solarAnnualMj") else None
    t["windAnnualKmh"] = _clamp(float(nasa["wind100mAnnualKmh"]), 0, 200) if nasa.get("wind100mAnnualKmh") else None
    t["liveTelemetry"] = bool(sat.get("liveTelemetry"))
    return t


def compute_scores(sat: dict[str, Any], lat: float, lon: float, wilaya: Wilaya) -> dict[str, Any]:
    """Return the ai_engine score result extended with the backend ``details`` block."""
    eng = ai_engine.score_location(telemetry_from_satellite(sat, lat, lon), wilaya_code=wilaya.code)
    b = eng["scoreBreakdown"]
    sol, wnd, fire = b["solar"]["subFactors"], b["wind"]["subFactors"], b["wildfireRisk"]["subFactors"]
    clear_sky = max(clear_sky_radiation_mj(lat), 1.0)
    eng["details"] = {
        "solarAnnualMj": round(sol["longTermGhiMj"], 2),
        "clearSkyMj": round(clear_sky, 2),
        "clearnessIndex": round(_clamp(sat["solarRadiationMj"] / clear_sky, 0, 1), 2),
        "solarStructural": round(sol["yieldIndex"]),
        "thermalPenalty": round(sol["thermalDeratePct"], 1),
        "blendedWind100mKmh": round(wnd["effectiveWindMs"] * 3.6, 1),
        "windCorridorBonus": round(wnd["corridorBonus"], 1),
        "et0DailyMm": round(b["waterShield"]["subFactors"]["et0DailyMm"], 2),
        "heatIndex": round(fire["heatStressIndex"]),
        "drynessIndex": round(fire["dryness"] / 0.35),
        "fuelFactor": fire["fuelLoad"],
    }
    return eng


# ---------------------------------------------------------------------------
# Ministry geospatial layers
# ---------------------------------------------------------------------------
def ministry_layers(lat: float, lon: float, zone: str, water_urgency: int, lang: str) -> dict[str, Any]:
    name, n_lat, n_lon, network = min(GRID_NODES, key=lambda n: haversine_km(lat, lon, n[1], n[2]))
    km = round(haversine_km(lat, lon, n_lat, n_lon), 1)
    if km <= 40 and network in ("RIN", "PIAT"):
        level = "high"
    elif km <= (120 if network in ("RIN", "PIAT") else 60):
        level = "medium"
    else:
        level = "low"

    if zone == "deep_sahara" and lat < 26.0:
        aquifer = "hoggar"
    elif zone in ("deep_sahara", "saharan_oasis"):
        aquifer = "sass"
    elif zone == "high_plateaus":
        aquifer = "steppe"
    else:
        aquifer = "coastal"
    # waterShield is an urgency score (higher = more water stress).
    stress = "critical" if water_urgency >= 80 else "high" if water_urgency >= 60 else "moderate" if water_urgency >= 35 else "low"
    if aquifer == "sass" and stress == "low":
        stress = "moderate"  # fossil water is never "low stress"

    bv_km = distance_to_polyline_km(lat, lon, BARRAGE_VERT_AXIS)
    bv_state = "inside" if bv_km <= 60 else "edge" if bv_km <= 120 else "outside"

    return {
        "sonelgazGridDistanceKm": km,
        "gridReadiness": i18n.GRID_READINESS[level][lang].format(net=network, km=km),
        "gridReadinessLevel": level,
        "gridNetwork": network,
        "nearestSubstation": name,
        "anrhAquiferStatus": i18n.AQUIFERS[aquifer][lang].format(level=i18n.STRESS_LEVELS[stress][lang]),
        "aquiferSystem": aquifer,
        "aquiferStressLevel": stress,
        "barrageVertZone": bv_state == "inside",
        "barrageVertDistanceKm": round(bv_km, 1),
        "barrageVertStatus": i18n.BARRAGE_VERT_NOTE[bv_state][lang].format(km=round(bv_km)),
    }


def llm_provider() -> str | None:
    return ai_advisor.llm_provider()


# ---------------------------------------------------------------------------
# Orchestrator
# ---------------------------------------------------------------------------
FRONTEND_ZONE = {"high_plateaus": "steppe", "saharan_oasis": "oasis", "deep_sahara": "sahara"}
_COUNTRY = {"en": "Algeria", "fr": "Algérie", "ar": "الجزائر"}
_SIM_EXCLUDE = ("projections", "candidates")


def _frontend_zone(zone: str, wilaya: Wilaya) -> str:
    if zone == "coastal_tell":
        return "tellForest" if wilaya.code in FOREST_WILAYAS else "tell"
    return FRONTEND_ZONE[zone]


async def analyze(lat: float, lon: float, budget_dzd: float, target_year: int, lang: str) -> dict[str, Any]:
    started = time.perf_counter()

    geo, geo_hit = await _geo_then_climate(lat, lon, lang)
    wilaya: Wilaya = geo["wilaya"]
    zone = wilaya.zone
    sat, sat_hit = geo["_climate"]

    scores = compute_scores(sat, lat, lon, wilaya)
    sim = ai_engine.simulate(scores, budget_dzd, target_year, lang)
    projections = sim["projections"]
    layers = ministry_layers(lat, lon, zone, scores["waterShield"], lang)
    place = geo["place"] or wilaya.name(lang)

    plan = await ai_engine.generate_action_plan_async(
        scores, sim, lang, place=place, client=satellite_service.client, timeout_s=LLM_TIMEOUT_S,
    )
    # Replace the engine's generic grid item with the precise nearest-substation context.
    grid_item = {"id": "sonelgaz", "tone": "info",
                 "text": i18n.CONTEXT[f"grid_{layers['gridNetwork'].lower()}"][lang].format(km=layers["sonelgazGridDistanceKm"])}
    context = [grid_item if c["id"] == "sonelgaz" else c for c in plan["localContext"]]
    plan["localContext"] = context

    live = bool(sat["liveTelemetry"])
    display_name = geo["displayName"] or f"{place}, {wilaya.name(lang)}, {_COUNTRY[lang]}"
    simulation = {k: v for k, v in sim.items() if k not in _SIM_EXCLUDE}

    return {
        # ---- spec contract -------------------------------------------------
        "location": {
            "lat": lat,
            "lon": lon,
            "wilayaCode": wilaya.code,
            "wilayaName": wilaya.name(lang),
            "displayName": display_name,
            "ecoZone": zone,
            "ecoZoneLabel": ZONE_LABELS[zone][lang],
            "wilayaMethod": geo["wilayaMethod"],
            # frontend (api.js) compatibility
            "name": place,
            "wilaya": wilaya.name(lang),
            "country": geo["country"] or _COUNTRY[lang],
            "source": geo["source"],
        },
        "satellite": {k: v for k, v in sat.items() if k != "days"},
        "scores": {
            **{k: scores[k] for k in ("solar", "wind", "waterShield", "wildfireRisk", "overallSustainability", "hydrogenScore",
                                      "waterIntervention", "structuralWildfireRisk", "structuralWaterStress", "scoreBreakdown")},
            "water": scores["waterShield"],
            "fire": scores["wildfireRisk"],
            "details": scores["details"],
        },
        "simulation": simulation,
        "projections": projections,
        "actionPlan": plan,
        "ministryLayers": layers,
        # ---- frontend (api.js / DashboardPanel.jsx) compatibility ---------
        "id": f"{lat:.4f},{lon:.4f}",
        "lat": lat,
        "lon": lon,
        "zone": _frontend_zone(zone, wilaya),
        "metrics": {
            "tempMax": sat["tempMaxMeanC"],
            "tempPeak": sat["tempMaxC"],
            "radiation": sat["solarRadiationMj"],
            "wind100": sat["windSpeed100mKmh"],
            "windPeak": sat["windPeak100mKmh"],
            "humidity": sat["humidityPct"],
            "rainTotal": sat["precipitationMm"],
            "days": sat.get("days", []),
            "source": "live" if live else "fallback",
            "fallbackFrom": None if live else sat["source"],
            "fetchedAt": sat["timestamp"],
        },
        "plan": {
            "type": sim["projectType"],
            "title": plan["title"],
            "rationale": plan["summary"],
            "estimate": {
                "budgetDzd": simulation["budgetDzd"],
                "tech": simulation["tech"],
                "capacityMw": simulation["capacityMw"],
                "hectares": simulation["landHectares"],
                "annualGwh": simulation["annualEnergyGwh"],
                "homesPowered": simulation["homesPowered"],
                "jobs": simulation["jobsCreated"],
                "gasSavedM3": simulation["annualNaturalGasSavedM3"],
                "co2SavedTons": simulation["annualCo2SavedTons"],
            },
            "context": context,
            "roadmap": [{"step": s["stepNumber"], "duration": s["timeline"], "text": f"{s['title']}: {s['description']}"} for s in plan["steps"]],
            "confidence": "high" if live else "medium",
        },
        "meta": {
            "engine": ENGINE_VERSION,
            "generator": plan["generator"],
            "generatedAt": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "targetYear": target_year,
            "lang": lang,
            "cacheHit": sat_hit and geo_hit,
            "latencyMs": round((time.perf_counter() - started) * 1000, 2),
            "assumptions": ASSUMPTIONS,
        },
    }


async def _geo_then_climate(lat: float, lon: float, lang: str) -> tuple[dict[str, Any], bool]:
    """Run reverse geocoding and climate ingestion concurrently.

    The climate fallback needs the eco-zone, which comes from the offline Haversine wilaya, so the
    zone is resolved first (pure CPU, microseconds) and both network calls start together.
    """
    provisional_zone = nearest_wilaya(lat, lon)[0].zone
    (geo, geo_hit), climate = await asyncio.gather(
        satellite_service.reverse_geocode(lat, lon, lang),
        satellite_service.get_climate(lat, lon, provisional_zone),
    )
    geo = dict(geo)
    geo["_climate"] = climate
    return geo, geo_hit

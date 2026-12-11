"""MAWRED Geo-AI engine.

Layer A — deterministic, explainable scoring (solar, wind, water shield, wildfire & heat risk).
Layer B — DZD budget simulator, natural-gas substitution KPI, 2026–2035 trajectory,
          ministry geospatial layers and a trilingual institutional action plan
          (optionally rewritten by Groq, then Gemini, when an API key is configured).
"""

from __future__ import annotations

import asyncio
import logging
import math
import os
import time
from datetime import date, datetime, timezone
from typing import Any

import httpx
from cachetools import TTLCache

from data.wilayas import (
    FOREST_WILAYAS,
    SEA_COAST_WILAYAS,
    URBAN_WILAYAS,
    WIND_CORRIDOR_WILAYAS,
    ZONE_LABELS,
    Wilaya,
    haversine_km,
    nearest_wilaya,
)
from services import i18n
from services.satellite import satellite_service

log = logging.getLogger("mawred.scoring")

ENGINE_VERSION = "mawred-geoai-2.0"
PROJECTION_START_YEAR = 2026
PROJECTION_END_YEAR = 2035

# ---------------------------------------------------------------------------
# Engineering & economic assumptions (exposed in `meta.assumptions` for the jury)
# ---------------------------------------------------------------------------
ASSUMPTIONS: dict[str, float] = {
    "dzdPerUsd": float(os.getenv("DZD_PER_USD", "134.0")),
    "gasM3PerMwh": 235.0,  # gas burned by Sonelgaz's turbine fleet per MWh (blend of CCGT and open-cycle)
    "gasExportUsdPerM3": float(os.getenv("GAS_EXPORT_USD_PER_M3", "0.32")),  # ≈ 9 USD/MMBtu pipeline price
    "gridEmissionTPerMwh": 0.55,  # gas-dominated Algerian grid incl. losses
    "householdMwhPerYear": 2.4,
    "forestCo2TPerHaYear": 5.0,
    "omShareOfCapexPerYear": 0.015,
    "solarDegradationPerYear": 0.005,
    "windDegradationPerYear": 0.003,
    "desalDzdPerM3Day": 165_000.0,  # SWRO capex per m³/day of capacity
}

PROJECT_ECONOMICS: dict[str, dict[str, float | str]] = {
    "SOLAR_FARM": {"tech": "solar", "costPerMw": 110e6, "haPerMw": 2.0, "irrigatedHaPerMw": 0.0, "energyShare": 1.0, "cfFactor": 1.0, "jobsPerMw": 9},
    "AGRIVOLTAICS": {"tech": "solar", "costPerMw": 135e6, "haPerMw": 1.8, "irrigatedHaPerMw": 1.8, "energyShare": 1.0, "cfFactor": 0.95, "jobsPerMw": 12},
    "URBAN_ROOFTOP": {"tech": "solar", "costPerMw": 140e6, "haPerMw": 0.0, "irrigatedHaPerMw": 0.0, "energyShare": 1.0, "cfFactor": 0.9, "jobsPerMw": 14},
    "WIND_FARM": {"tech": "wind", "costPerMw": 175e6, "haPerMw": 0.4, "irrigatedHaPerMw": 0.0, "energyShare": 1.0, "cfFactor": 1.0, "jobsPerMw": 7},
    "FOREST_SHIELD": {"tech": "solar", "costPerMw": 120e6, "haPerMw": 0.0, "irrigatedHaPerMw": 0.0, "energyShare": 0.3, "cfFactor": 0.9, "jobsPerMw": 10, "costPerHa": 280_000},
    "GREEN_DAM": {"tech": "solar", "costPerMw": 115e6, "haPerMw": 0.0, "irrigatedHaPerMw": 0.0, "energyShare": 0.35, "cfFactor": 1.0, "jobsPerMw": 10, "costPerHa": 220_000},
    "SOLAR_DESALINATION": {"tech": "solar", "costPerMw": 115e6, "haPerMw": 2.0, "irrigatedHaPerMw": 0.0, "energyShare": 0.55, "cfFactor": 1.0, "jobsPerMw": 9},
}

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

# Approximate Barrage Vert axis (west -> east), the 1970s Green Dam belt across the steppe.
BARRAGE_VERT_AXIS: tuple[tuple[float, float], ...] = (
    (33.2, -1.6), (33.4, -0.3), (33.7, 1.0), (34.3, 2.2), (34.7, 3.3), (34.9, 4.6), (35.0, 5.6), (35.0, 6.8), (35.1, 8.2),
)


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
# Layer A — scoring
# ---------------------------------------------------------------------------
def fuel_factor(zone: str, wilaya: Wilaya, lat: float) -> float:
    if zone == "coastal_tell":
        if lat > 34.5 and wilaya.code in FOREST_WILAYAS:
            return 1.0
        return 0.8 if lat > 34.5 else 0.7
    return {"high_plateaus": 0.6, "saharan_oasis": 0.35, "deep_sahara": 0.15}.get(zone, 0.5)


def compute_scores(sat: dict[str, Any], lat: float, wilaya: Wilaya, zone: str) -> dict[str, Any]:
    nasa = sat.get("nasaClimatology") or {}
    radiation = sat["solarRadiationMj"]
    t_max = sat["tempMaxC"]
    humidity = sat["humidityPct"]
    precip = sat["precipitationMm"]
    soil = sat["soilMoisture"]
    et0_daily = sat["evapotranspirationMm"] / max(1, sat.get("forecastDays", 3))

    # --- Solar & agrivoltaics: structural potential (annual) + live clearness + live absolute.
    annual = nasa.get("solarAnnualMj") or (16.9 + (36.75 - lat) * 0.58)
    structural = _clamp((annual - 14.0) / (23.5 - 14.0) * 100)
    clear_sky = max(clear_sky_radiation_mj(lat), 1.0)
    clearness = _clamp(radiation / clear_sky, 0, 1.0)
    live_abs = _clamp((radiation - 8.0) / (26.0 - 8.0) * 100)
    thermal_penalty = max(0.0, t_max - 42.0) * 1.2  # PV temp. coefficient ≈ -0.4 %/°C on hot cells
    solar = _clamp(0.55 * structural + 0.30 * clearness * 100 + 0.15 * live_abs - thermal_penalty)

    # --- Wind at 100 m hub height: blend live forecast with NASA long-term normal.
    live_wind = sat["windSpeed100mKmh"]
    blended_wind = 0.5 * live_wind + 0.5 * nasa["wind100mAnnualKmh"] if nasa.get("wind100mAnnualKmh") else live_wind
    corridor_bonus = 6.0 if wilaya.code in WIND_CORRIDOR_WILAYAS else 0.0
    wind = _clamp((blended_wind - 10.0) / (30.0 - 10.0) * 100 + corridor_bonus)

    # --- Water & drought shield (higher = more water-secure).
    precip_part = _clamp(precip / 15.0 * 30, 0, 30)
    humidity_part = _clamp((humidity - 15) / 65 * 25, 0, 25)
    soil_part = _clamp((soil - 0.02) / 0.33 * 25, 0, 25)
    et_part = _clamp((1 - (et0_daily - 1.5) / 6.0) * 20, 0, 20)
    water = _clamp(precip_part + humidity_part + soil_part + et_part)

    # --- Wildfire & heat risk (higher = more dangerous).
    heat = _clamp((t_max - 15) / 25, 0, 1)
    dryness = _clamp((70 - humidity) / 55, 0, 1)
    rain_deficit = _clamp(1 - precip / 10, 0, 1)
    soil_dryness = _clamp(1 - (soil - 0.05) / 0.25, 0, 1)
    gust = _clamp((sat.get("windPeak100mKmh", live_wind) - 20) / 40, 0, 1)
    raw = 0.35 * heat + 0.25 * dryness + 0.15 * rain_deficit + 0.15 * soil_dryness + 0.10 * gust
    fuel = fuel_factor(zone, wilaya, lat)
    fire = _clamp(raw * 100 * (0.3 + 0.7 * fuel))

    energy = 0.75 * max(solar, wind) + 0.25 * min(solar, wind)
    overall = _clamp(0.45 * energy + 0.30 * water + 0.25 * (100 - fire))

    return {
        "solar": round(solar),
        "wind": round(wind),
        "waterShield": round(water),
        "wildfireRisk": round(fire),
        "overallSustainability": round(overall),
        "details": {
            "solarAnnualMj": round(annual, 2),
            "clearSkyMj": round(clear_sky, 2),
            "clearnessIndex": round(clearness, 2),
            "solarStructural": round(structural),
            "thermalPenalty": round(thermal_penalty, 1),
            "blendedWind100mKmh": round(blended_wind, 1),
            "windCorridorBonus": corridor_bonus,
            "et0DailyMm": round(et0_daily, 2),
            "heatIndex": round(heat * 100),
            "drynessIndex": round(dryness * 100),
            "fuelFactor": fuel,
        },
    }


def recommend_project(zone: str, wilaya: Wilaya, lat: float, scores: dict[str, Any]) -> str:
    solar, wind, water = scores["solar"], scores["wind"], scores["waterShield"]
    if zone == "coastal_tell":
        if wilaya.code in FOREST_WILAYAS and lat > 34.5:
            return "FOREST_SHIELD"
        if wilaya.code in URBAN_WILAYAS:
            return "URBAN_ROOFTOP"
        if wilaya.code in SEA_COAST_WILAYAS:
            return "SOLAR_DESALINATION"
        return "AGRIVOLTAICS"
    if zone == "high_plateaus":
        if wind >= 70 and wind >= solar:
            return "WIND_FARM"
        return "GREEN_DAM" if water < 40 else "AGRIVOLTAICS"
    if zone == "saharan_oasis":
        return "WIND_FARM" if wind >= 75 and wind > solar + 10 else "AGRIVOLTAICS"
    return "WIND_FARM" if wind >= 70 and wind > solar else "SOLAR_FARM"


# ---------------------------------------------------------------------------
# Layer B — simulator & trajectory
# ---------------------------------------------------------------------------
def simulate_budget(budget_dzd: float, scores: dict[str, Any], project: str, t_max_mean: float) -> dict[str, Any]:
    econ = PROJECT_ECONOMICS[project]
    a = ASSUMPTIONS
    energy_budget = budget_dzd * float(econ["energyShare"])
    rest_budget = budget_dzd - energy_budget
    capacity_mw = energy_budget / float(econ["costPerMw"])

    if econ["tech"] == "wind":
        cf = 0.12 + 0.30 * scores["wind"] / 100
    else:
        thermal_derate = 1 - 0.004 * max(0.0, t_max_mean - 35.0)
        cf = (0.16 + 0.09 * scores["solar"] / 100) * float(econ["cfFactor"]) * thermal_derate
    annual_mwh = capacity_mw * 8760 * cf

    reforested_ha = rest_budget / float(econ["costPerHa"]) if "costPerHa" in econ else 0.0
    desal_m3_day = rest_budget / a["desalDzdPerM3Day"] if project == "SOLAR_DESALINATION" else 0.0
    irrigated_ha = capacity_mw * float(econ["irrigatedHaPerMw"]) + (reforested_ha if project == "GREEN_DAM" else 0.0)

    gas_m3 = annual_mwh * a["gasM3PerMwh"]
    gas_value_usd = gas_m3 * a["gasExportUsdPerM3"]
    co2_energy = annual_mwh * a["gridEmissionTPerMwh"]
    co2_forest = reforested_ha * a["forestCo2TPerHaYear"]
    net_value_dzd = gas_value_usd * a["dzdPerUsd"] - energy_budget * a["omShareOfCapexPerYear"]
    payback = energy_budget / net_value_dzd if net_value_dzd > 0 else None
    jobs = capacity_mw * float(econ["jobsPerMw"]) + reforested_ha / 12 + desal_m3_day / 1000 * 6

    return {
        "budgetDzd": round(budget_dzd),
        "budgetUsdEquivalent": round(budget_dzd / a["dzdPerUsd"]),
        "projectType": project,
        "tech": econ["tech"],
        "capacityMw": round(capacity_mw, 2),
        "capacityFactor": round(cf, 3),
        "annualEnergyGwh": round(annual_mwh / 1000, 2),
        "landHectares": round(capacity_mw * float(econ["haPerMw"]) + reforested_ha, 1),
        "irrigatedHectares": round(irrigated_ha, 1),
        "reforestedHectares": round(reforested_ha, 1),
        "desalinationM3PerDay": round(desal_m3_day),
        "homesPowered": round(annual_mwh / a["householdMwhPerYear"]),
        "jobsCreated": round(jobs),
        "annualCo2SavedTons": round(co2_energy + co2_forest),
        "annualNaturalGasSavedM3": round(gas_m3),
        "annualGasExportValueUsd": round(gas_value_usd),
        "paybackYears": round(payback, 1) if payback is not None else None,
        "_annualMwh": annual_mwh,
        "_reforestedHa": reforested_ha,
    }


def build_projections(sim: dict[str, Any], target_year: int) -> list[dict[str, Any]]:
    a = ASSUMPTIONS
    degradation = a["windDegradationPerYear"] if sim["tech"] == "wind" else a["solarDegradationPerYear"]
    rows: list[dict[str, Any]] = []
    co2 = energy = gas = savings = 0.0
    for year in range(PROJECTION_START_YEAR, PROJECTION_END_YEAR + 1):
        i = year - PROJECTION_START_YEAR
        ramp = 0.5 if i == 0 else 1.0  # commissioning year: half a year of output
        mwh = sim["_annualMwh"] * ramp * (1 - degradation) ** i
        forest_co2 = sim["_reforestedHa"] * a["forestCo2TPerHaYear"] * min(1.0, (i + 1) / 6)  # saplings mature over ~6 years
        gas_m3 = mwh * a["gasM3PerMwh"]
        co2 += mwh * a["gridEmissionTPerMwh"] + forest_co2
        energy += mwh / 1000
        gas += gas_m3 / 1e6
        savings += gas_m3 * a["gasExportUsdPerM3"] * a["dzdPerUsd"] / 1e9
        rows.append({
            "year": year,
            "annualEnergyGwh": round(mwh / 1000, 2),
            "cumulativeCo2Tons": round(co2),
            "cumulativeEnergyGwh": round(energy, 2),
            "cumulativeGasSavedMillionM3": round(gas, 3),
            "cumulativeSavingsBillionDzd": round(savings, 3),
            "isTargetYear": year == target_year,
        })
    return rows


# ---------------------------------------------------------------------------
# Ministry geospatial layers
# ---------------------------------------------------------------------------
def _distance_to_polyline_km(lat: float, lon: float, line: tuple[tuple[float, float], ...]) -> float:
    """Approximate distance to a polyline by sampling each segment (adequate at this scale)."""
    best = float("inf")
    for (la1, lo1), (la2, lo2) in zip(line, line[1:]):
        for k in range(21):
            t = k / 20
            best = min(best, haversine_km(lat, lon, la1 + (la2 - la1) * t, lo1 + (lo2 - lo1) * t))
    return best


def ministry_layers(lat: float, lon: float, wilaya: Wilaya, zone: str, water: int, lang: str) -> dict[str, Any]:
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
    stress = "critical" if water < 20 else "high" if water < 40 else "moderate" if water < 65 else "low"
    if aquifer == "sass" and stress == "low":
        stress = "moderate"  # fossil water is never "low stress"

    bv_km = _distance_to_polyline_km(lat, lon, BARRAGE_VERT_AXIS)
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


# ---------------------------------------------------------------------------
# Action plan
# ---------------------------------------------------------------------------
def _fmt_int(value: float, lang: str) -> str:
    s = f"{round(value):,}"
    return s.replace(",", " ") if lang == "fr" else s


def build_local_context(scores: dict[str, Any], sat: dict[str, Any], project: str, zone: str, layers: dict[str, Any], lang: str) -> list[dict[str, str]]:
    c = i18n.CONTEXT
    fire, water = scores["wildfireRisk"], scores["waterShield"]
    km = layers["sonelgazGridDistanceKm"]
    items = [{"id": "sonelgaz", "tone": "info", "text": c[f"grid_{layers['gridNetwork'].lower()}"][lang].format(km=km)}]
    if layers["barrageVertZone"] or project == "GREEN_DAM":
        items.append({"id": "barrageVert", "tone": "good", "text": c["barrage_vert"][lang]})
    if fire >= 60:
        items.append({"id": "protectionCivile", "tone": "alert", "text": c["fire_alert"][lang].format(fire=fire)})
    elif fire >= 35:
        items.append({"id": "protectionCivile", "tone": "warning", "text": c["fire_watch"][lang].format(fire=fire)})
    else:
        items.append({"id": "protectionCivile", "tone": "good", "text": c["fire_low"][lang].format(fire=fire)})
    key = "water_stress" if water < 40 else "water_ok"
    items.append({"id": "anrh", "tone": "warning" if water < 40 else "info", "text": c[key][lang].format(water=water)})
    if sat["tempMaxC"] > 42:
        items.append({"id": "thermal", "tone": "warning", "text": c["heat_derate"][lang].format(temp=sat["tempMaxC"])})
    if project == "AGRIVOLTAICS" and zone in ("saharan_oasis", "deep_sahara"):
        items.append({"id": "odas", "tone": "good", "text": c["odas"][lang]})
    if project == "SOLAR_DESALINATION":
        items.append({"id": "desalination", "tone": "info", "text": c["desal"][lang]})
    return items


def build_action_plan(*, project: str, lang: str, place: str, wilaya: Wilaya, scores: dict[str, Any], sat: dict[str, Any],
                      sim: dict[str, Any], target_year: int, context: list[dict[str, str]]) -> dict[str, Any]:
    tpl = i18n.PLANS[project][lang]
    vars_ = {
        "place": place,
        "wilaya": wilaya.name(lang),
        "radiation": f"{sat['solarRadiationMj']:.1f}",
        "wind": f"{sat['windSpeed100mKmh']:.0f}",
        "solar": scores["solar"],
        "windScore": scores["wind"],
        "water": scores["waterShield"],
        "fire": scores["wildfireRisk"],
        "capacity": f"{sim['capacityMw']:.1f}",
        "gas": _fmt_int(sim["annualNaturalGasSavedM3"], lang),
        "homes": _fmt_int(sim["homesPowered"], lang),
        "year": target_year,
    }
    fire, overall = scores["wildfireRisk"], scores["overallSustainability"]
    level = "critical" if fire >= 70 or scores["waterShield"] < 15 else "high" if max(scores["solar"], scores["wind"]) >= 70 or fire >= 50 else "strategic"
    timelines = [t.format(y0=PROJECTION_START_YEAR, year=target_year) for t in i18n.TIMELINES[lang]]
    steps = [
        {"stepNumber": i + 1, "title": title.format(**vars_), "description": desc.format(**vars_), "timeline": timelines[i]}
        for i, (title, desc) in enumerate(tpl["steps"])
    ]
    return {
        "projectType": project,
        "title": tpl["title"].format(**vars_),
        "summary": tpl["summary"].format(**vars_),
        "primaryAgency": tpl["agency"],
        "priorityTag": f"{i18n.PRIORITY_LEVELS[level][lang]} · {tpl['theme']}",
        "priorityLevel": level,
        "steps": steps,
        "localContext": context,
        "overallSustainability": overall,
        "generator": "deterministic",
    }


# ---------------------------------------------------------------------------
# Optional LLM summary: Groq first, then Gemini, then the deterministic text.
# Never blocks or breaks the response. Keys are read from the environment only and never logged.
# ---------------------------------------------------------------------------
LLM_TIMEOUT_S = float(os.getenv("LLM_TIMEOUT_S", "6.0"))
GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"
GEMINI_URL = "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
# Defaults checked against the live model lists (Groq GET /openai/v1/models, Gemini GET /v1beta/models).
DEFAULT_GROQ_MODEL = "openai/gpt-oss-120b"
DEFAULT_GEMINI_MODEL = "gemini-3.1-flash-lite"
_llm_cache: TTLCache = TTLCache(maxsize=300, ttl=3600)
_LANG_NAMES = {"en": "English", "fr": "French", "ar": "Modern Standard Arabic"}


def llm_providers() -> list[str]:
    """Configured providers, in the order they are tried."""
    order = [("groq", "GROQ_API_KEY"), ("gemini", "GEMINI_API_KEY")]
    return [name for name, env in order if os.getenv(env)]


def llm_model(provider: str) -> str:
    if provider == "groq":
        return os.getenv("GROQ_MODEL") or DEFAULT_GROQ_MODEL
    return os.getenv("GEMINI_MODEL") or DEFAULT_GEMINI_MODEL


async def _call_groq(client: httpx.AsyncClient, prompt: str) -> str:
    resp = await client.post(
        GROQ_URL,
        headers={"Authorization": f"Bearer {os.environ['GROQ_API_KEY']}", "content-type": "application/json"},
        json={"model": llm_model("groq"), "messages": [{"role": "user", "content": prompt}],
              "max_completion_tokens": 600, "temperature": 0.4, "reasoning_effort": "low"},
        timeout=LLM_TIMEOUT_S,
    )
    resp.raise_for_status()
    return resp.json()["choices"][0]["message"]["content"] or ""


async def _call_gemini(client: httpx.AsyncClient, prompt: str) -> str:
    resp = await client.post(
        GEMINI_URL.format(model=llm_model("gemini")),
        headers={"x-goog-api-key": os.environ["GEMINI_API_KEY"], "content-type": "application/json"},
        json={"contents": [{"parts": [{"text": prompt}]}], "generationConfig": {"maxOutputTokens": 400, "temperature": 0.4}},
        timeout=LLM_TIMEOUT_S,
    )
    resp.raise_for_status()
    parts = resp.json()["candidates"][0]["content"].get("parts", [])
    return "".join(p.get("text", "") for p in parts)


_CALLERS = {"groq": _call_groq, "gemini": _call_gemini}


async def enrich_summary(plan: dict[str, Any], wilaya: Wilaya, scores: dict[str, Any], sim: dict[str, Any], lang: str) -> tuple[str, str, str] | None:
    """Return (summary, provider, model), or None when no LLM answered (deterministic text is kept)."""
    providers = llm_providers()
    if not providers:
        return None
    key = (wilaya.code, plan["projectType"], lang, scores["solar"] // 5, scores["wind"] // 5,
           scores["waterShield"] // 5, scores["wildfireRisk"] // 5, round(sim["capacityMw"]))
    if key in _llm_cache:
        return _llm_cache[key]

    prompt = (
        f"You are an Algerian energy and environment planning advisor. Rewrite the following project summary "
        f"for decision-makers of the wilaya of {wilaya.name_en} in {_LANG_NAMES[lang]}. Use 3 concise sentences, "
        f"keep every number exactly, and use only the facts given below: do not add new numbers, sources, "
        f"standards or claims, and never attribute a figure to an institution. You may name the institution that "
        f"would act (Sonelgaz, CEREFE, ANRH, DGF, Protection Civile) only where clearly relevant. "
        f"Output only the summary text.\n\n"
        f"Project: {plan['title']}\nSummary: {plan['summary']}\n"
        f"Scores (0-100): solar {scores['solar']}, wind {scores['wind']}, water shield {scores['waterShield']}, "
        f"wildfire risk {scores['wildfireRisk']}. Capacity {sim['capacityMw']} MW, gas saved "
        f"{sim['annualNaturalGasSavedM3']} m3/year, payback {sim['paybackYears']} years."
    )
    client = satellite_service.client
    for provider in providers:
        try:
            text = (await _CALLERS[provider](client, prompt)).strip()
            if len(text) < 40:
                raise ValueError("summary too short")
            result = (text, provider, llm_model(provider))
            _llm_cache[key] = result
            return result
        except Exception as exc:  # noqa: BLE001 - enrichment is best-effort
            status = getattr(getattr(exc, "response", None), "status_code", None)
            log.warning("LLM summary via %s failed (%s%s); trying the next option", provider, type(exc).__name__,
                        f", HTTP {status}" if status else "")
    return None


# ---------------------------------------------------------------------------
# Orchestrator
# ---------------------------------------------------------------------------
FRONTEND_ZONE = {"high_plateaus": "steppe", "saharan_oasis": "oasis", "deep_sahara": "sahara"}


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

    scores = compute_scores(sat, lat, wilaya, zone)
    project = recommend_project(zone, wilaya, lat, scores)
    sim = simulate_budget(budget_dzd, scores, project, sat["tempMaxMeanC"])
    projections = build_projections(sim, target_year)
    layers = ministry_layers(lat, lon, wilaya, zone, scores["waterShield"], lang)
    place = geo["place"] or wilaya.name(lang)
    context = build_local_context(scores, sat, project, zone, layers, lang)
    plan = build_action_plan(project=project, lang=lang, place=place, wilaya=wilaya, scores=scores, sat=sat,
                             sim=sim, target_year=target_year, context=context)

    summary_source = {"kind": "rules", "provider": None, "model": None}
    enriched = await enrich_summary(plan, wilaya, scores, sim, lang)
    if enriched:
        plan["summary"], provider, model = enriched
        plan["generator"] = f"{provider}-enriched"
        summary_source = {"kind": "llm", "provider": provider, "model": model}

    tech_label = i18n.TECH_LABELS[project][lang]
    target_row = next(r for r in projections if r["year"] == target_year)
    live = bool(sat["liveTelemetry"])
    display_name = geo["displayName"] or f"{place}, {wilaya.name(lang)}, " + {"en": "Algeria", "fr": "Algérie", "ar": "الجزائر"}[lang]

    simulation = {k: v for k, v in sim.items() if not k.startswith("_")}
    simulation["recommendedTech"] = tech_label
    simulation["targetYearSnapshot"] = target_row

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
            "country": geo["country"] or {"en": "Algeria", "fr": "Algérie", "ar": "الجزائر"}[lang],
            "source": geo["source"],
        },
        "satellite": {k: v for k, v in sat.items() if k != "days"},
        "scores": {
            **{k: scores[k] for k in ("solar", "wind", "waterShield", "wildfireRisk", "overallSustainability")},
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
            "type": project,
            "title": plan["title"],
            "rationale": plan["summary"],
            "summarySource": summary_source,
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

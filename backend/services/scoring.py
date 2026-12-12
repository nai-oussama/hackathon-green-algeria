"""MAWRED Geo-AI engine.

Layer A — deterministic, explainable scoring (solar, wind, water shield) from live data.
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


from data.wilayas import (
    FOREST_WILAYAS,
    SEA_COAST_WILAYAS,
    URBAN_WILAYAS,
    WILAYAS,
    ZONE_LABELS,
    Wilaya,
    haversine_km,
)
from services import ai_planner, i18n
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
def compute_scores(sat: dict[str, Any], lat: float, wilaya: Wilaya, zone: str) -> dict[str, Any]:
    """Three 0-100 scores from live data only (current conditions, last 2 days + 3-day forecast, dust, NASA normals)."""
    nasa = sat.get("nasaClimatology") or {}
    cur = sat.get("current") or {}
    dust = sat.get("dust") or {}
    radiation = sat["solarRadiationMj"]
    t_max = sat["tempMaxC"]
    humidity = sat["humidityPct"]
    precip = sat["precipitationMm"]
    soil = sat["soilMoisture"]
    et0_daily = sat["evapotranspirationMm"] / max(1, sat.get("forecastDays", 5))

    # --- Solar & agrivoltaics: long-term potential (NASA) + live clearness + live absolute radiation,
    #     minus heat losses on the cells and the live Saharan-dust (aerosol) loss.
    annual = nasa.get("solarAnnualMj")
    clear_sky = max(clear_sky_radiation_mj(lat), 1.0)
    clearness = _clamp(radiation / clear_sky, 0, 1.0)
    live_abs = _clamp((radiation - 8.0) / (26.0 - 8.0) * 100)
    thermal_penalty = max(0.0, t_max - 42.0) * 1.2  # PV temp. coefficient ≈ -0.4 %/°C on hot cells
    aod = dust.get("aodMean")
    dust_penalty = _clamp((aod - 0.3) / 0.7 * 12, 0, 12) if aod is not None else 0.0
    if annual:
        structural = _clamp((annual - 14.0) / (23.5 - 14.0) * 100)
        solar = _clamp(0.55 * structural + 0.30 * clearness * 100 + 0.15 * live_abs - thermal_penalty - dust_penalty)
    else:  # NASA unavailable: live data only
        structural = None
        solar = _clamp(0.65 * clearness * 100 + 0.35 * live_abs - thermal_penalty - dust_penalty)

    # --- Wind at 100 m: live window blended with the current reading, then with NASA's long-term mean.
    live_wind = sat["windSpeed100mKmh"]
    now_wind = cur.get("windSpeed100mKmh")
    live_blend = 0.75 * live_wind + 0.25 * now_wind if now_wind is not None else live_wind
    blended_wind = 0.5 * live_blend + 0.5 * nasa["wind100mAnnualKmh"] if nasa.get("wind100mAnnualKmh") else live_blend
    wind = _clamp((blended_wind - 10.0) / (30.0 - 10.0) * 100)

    # --- Water & drought shield (higher = more water-secure), with the current topsoil moisture.
    now_soil = cur.get("soilMoisture")
    soil_eff = 0.5 * soil + 0.5 * now_soil if now_soil is not None else soil
    precip_part = _clamp(precip / 15.0 * 30, 0, 30)
    humidity_part = _clamp((humidity - 15) / 65 * 25, 0, 25)
    soil_part = _clamp((soil_eff - 0.02) / 0.33 * 25, 0, 25)
    et_part = _clamp((1 - (et0_daily - 1.5) / 6.0) * 20, 0, 20)
    water = _clamp(precip_part + humidity_part + soil_part + et_part)

    energy = 0.75 * max(solar, wind) + 0.25 * min(solar, wind)
    overall = _clamp(0.60 * energy + 0.40 * water)

    return {
        "solar": round(solar),
        "wind": round(wind),
        "waterShield": round(water),
        "overallSustainability": round(overall),
        "details": {
            "solarAnnualMj": round(annual, 2) if annual else None,
            "clearSkyMj": round(clear_sky, 2),
            "clearnessIndex": round(clearness, 2),
            "solarStructural": round(structural) if structural is not None else None,
            "thermalPenalty": round(thermal_penalty, 1),
            "dustAod": round(aod, 3) if aod is not None else None,
            "dustPenalty": round(dust_penalty, 1),
            "blendedWind100mKmh": round(blended_wind, 1),
            "et0DailyMm": round(et0_daily, 2),
        },
    }


def resource_fit(project: str, scores: dict[str, Any]) -> int:
    """0-100: how well a project type matches the site's live resources."""
    solar, wind, water = scores["solar"], scores["wind"], scores["waterShield"]
    fit = {
        "SOLAR_FARM": solar,
        "AGRIVOLTAICS": 0.7 * solar + 0.3 * water,
        "WIND_FARM": wind,
        "URBAN_ROOFTOP": solar,
        "SOLAR_DESALINATION": 0.6 * solar + 0.4 * (100 - water),
        "GREEN_DAM": 0.5 * solar + 0.5 * (100 - water),
    }[project]
    return round(_clamp(fit))


def compatible_projects(zone: str, wilaya: Wilaya, lat: float, scores: dict[str, Any], barrage_vert: bool) -> list[str]:
    """Project types the site's resources and setting actually support, best resource fit first."""
    solar, wind, water = scores["solar"], scores["wind"], scores["waterShield"]
    ok = []
    if solar >= 45 and zone != "coastal_tell":
        ok.append("SOLAR_FARM")
    if solar >= 40 and water >= 20:
        ok.append("AGRIVOLTAICS")
    if wind >= 50:
        ok.append("WIND_FARM")
    if wilaya.code in URBAN_WILAYAS and solar >= 25:
        ok.append("URBAN_ROOFTOP")
    if wilaya.code in SEA_COAST_WILAYAS and solar >= 30 and water < 50:  # desalination only where water is short
        ok.append("SOLAR_DESALINATION")
    if (barrage_vert or zone == "high_plateaus") and water < 50 and solar >= 35:
        ok.append("GREEN_DAM")
    rule = recommend_project(zone, wilaya, lat, scores)
    if rule not in ok:
        ok.append(rule)  # the rule-based choice is always allowed
    return sorted(ok, key=lambda t: -resource_fit(t, scores))


def recommend_project(zone: str, wilaya: Wilaya, lat: float, scores: dict[str, Any]) -> str:
    solar, wind, water = scores["solar"], scores["wind"], scores["waterShield"]
    if zone == "coastal_tell":
        if wilaya.code in URBAN_WILAYAS:
            return "URBAN_ROOFTOP"
        if wilaya.code in SEA_COAST_WILAYAS and water < 50:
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
    water = scores["waterShield"]
    km = layers["sonelgazGridDistanceKm"]
    items = [{"id": "sonelgaz", "tone": "info", "text": c[f"grid_{layers['gridNetwork'].lower()}"][lang].format(km=km)}]
    if layers["barrageVertZone"] or project == "GREEN_DAM":
        items.append({"id": "barrageVert", "tone": "good", "text": c["barrage_vert"][lang]})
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
        "capacity": f"{sim['capacityMw']:.1f}",
        "gas": _fmt_int(sim["annualNaturalGasSavedM3"], lang),
        "homes": _fmt_int(sim["homesPowered"], lang),
        "year": target_year,
    }
    overall = scores["overallSustainability"]
    level = "critical" if scores["waterShield"] < 15 else "high" if max(scores["solar"], scores["wind"]) >= 70 else "strategic"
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
# Similar areas (for the chat assistant's map circles)
# ---------------------------------------------------------------------------
SIMILAR_RADIUS_KM = 40


async def find_similar_areas(project: str, exclude_code: str | None, count: int, lang: str) -> list[dict[str, Any]]:
    """Wilaya seats where the same project fits the live resources best (one batched live request)."""
    seats = list(WILAYAS)
    sats = await satellite_service.get_climate_many([w.centroid for w in seats])
    found = []
    for w, sat in zip(seats, sats):
        if sat is None or w.code == exclude_code:
            continue
        lat, lon = w.centroid
        scores = compute_scores(sat, lat, w, w.zone)
        in_belt = _distance_to_polyline_km(lat, lon, BARRAGE_VERT_AXIS) <= 60
        if project not in compatible_projects(w.zone, w, lat, scores, in_belt):
            continue
        found.append({
            "lat": lat, "lon": lon, "radiusKm": SIMILAR_RADIUS_KM, "name": w.name(lang), "wilayaCode": w.code,
            "fit": resource_fit(project, scores),
            "scores": {"solar": scores["solar"], "wind": scores["wind"], "water": scores["waterShield"]},
        })
    found.sort(key=lambda a: -a["fit"])
    return found[:count]


# ---------------------------------------------------------------------------
# Inputs for the AI planner (compact, numbers rounded to keep the prompt small)
# ---------------------------------------------------------------------------
def _plan_facts(place: str, wilaya: Wilaya, zone: str, lang: str, scores: dict[str, Any], sat: dict[str, Any],
                layers: dict[str, Any], rules_project: str) -> dict[str, Any]:
    cur = sat.get("current") or {}
    nasa = sat.get("nasaClimatology") or {}
    r = lambda v, d=1: round(v, d) if isinstance(v, (int, float)) else None  # noqa: E731
    return {
        "place": place, "wilaya": f"{wilaya.code} {wilaya.name(lang)}", "zone": ZONE_LABELS[zone]["en"],
        "coastal": wilaya.code in SEA_COAST_WILAYAS, "forestWilaya": wilaya.code in FOREST_WILAYAS,
        "urbanWilaya": wilaya.code in URBAN_WILAYAS,
        "scores": {k: scores[k] for k in ("solar", "wind", "waterShield")},
        "live": {
            "radiationMjDay": r(sat["solarRadiationMj"]), "wind100mKmh": r(sat["windSpeed100mKmh"]),
            "tempMaxC": r(sat["tempMaxC"]), "humidityPct": r(sat["humidityPct"], 0), "rain5dMm": r(sat["precipitationMm"]),
            "soilMoisture": r(sat["soilMoisture"], 3), "nowTempC": r(cur.get("temperatureC")),
            "nowHumidityPct": r(cur.get("humidityPct"), 0), "dustAod": r((sat.get("dust") or {}).get("aodMean"), 2),
        },
        "longTerm": {"solarAnnualMjDay": r(nasa.get("solarAnnualMj")), "wind100mAnnualKmh": r(nasa.get("wind100mAnnualKmh"))},
        "grid": {"network": layers["gridNetwork"], "nearestSubstationKm": layers["sonelgazGridDistanceKm"]},
        "aquifer": {"system": layers["aquiferSystem"], "stress": layers["aquiferStressLevel"]},
        "barrageVertBelt": layers["barrageVertZone"],
        "ruleBasedSuggestion": rules_project,
    }


def _plan_catalog(sims: dict[str, dict[str, Any]], scores: dict[str, Any]) -> dict[str, dict[str, Any]]:
    return {
        t: {
            "label": i18n.TECH_LABELS[t]["en"],
            "resourceFit": resource_fit(t, scores),
            "capacityMw": round(s["capacityMw"], 2), "annualGwh": round(s["annualEnergyGwh"], 2), "jobs": s["jobsCreated"],
            "paybackYears": s["paybackYears"], "co2TonsPerYear": round(s["annualCo2SavedTons"]), "landHa": round(s["landHectares"], 1),
        }
        for t, s in sims.items()
    }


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
    rules_project = recommend_project(zone, wilaya, lat, scores)
    layers = ministry_layers(lat, lon, wilaya, zone, scores["waterShield"], lang)
    place = geo["place"] or wilaya.name(lang)

    # Every project type simulated for this budget; the AI may only choose among those the site's
    # resources support (best resource fit first).
    sims = {t: simulate_budget(budget_dzd, scores, t, sat["tempMaxMeanC"]) for t in PROJECT_ECONOMICS}
    allowed = compatible_projects(zone, wilaya, lat, scores, layers["barrageVertZone"])
    ai = await ai_planner.suggest_plan(
        satellite_service.client,
        facts=_plan_facts(place, wilaya, zone, lang, scores, sat, layers, rules_project),
        catalog=_plan_catalog({t: sims[t] for t in allowed}, scores),
        lang=lang,
        cache_key=(round(lat, 2), round(lon, 2), round(budget_dzd),
                   scores["solar"] // 5, scores["wind"] // 5, scores["waterShield"] // 5),
    )
    project = ai[0]["projectType"] if ai else rules_project
    sim = sims[project]
    projections = build_projections(sim, target_year)
    context = build_local_context(scores, sat, project, zone, layers, lang)
    plan = build_action_plan(project=project, lang=lang, place=place, wilaya=wilaya, scores=scores, sat=sat,
                             sim=sim, target_year=target_year, context=context)

    plan_source: dict[str, Any] = {"kind": "rules", "provider": None, "model": None}
    alternatives: list[dict[str, Any]] = []
    if ai:
        suggestion, provider, model = ai
        plan["title"], plan["summary"] = suggestion["title"], suggestion["summary"]
        # The AI writes the 3 phases; template-only extra phases are dropped so the roadmap is one voice.
        plan["steps"] = [
            {**step, "title": ai_step["title"], "description": ai_step["description"]}
            for step, ai_step in zip(plan["steps"], suggestion["steps"])
        ]
        plan["generator"] = f"{provider}-ai-plan"
        plan_source = {"kind": "llm", "provider": provider, "model": model}
        alternatives = [
            {"type": alt["projectType"], "title": i18n.TECH_LABELS[alt["projectType"]][lang], "reason": alt["reason"],
             "capacityMw": round(sims[alt["projectType"]]["capacityMw"], 2), "paybackYears": sims[alt["projectType"]]["paybackYears"]}
            for alt in suggestion["alternatives"]
        ]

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
            **{k: scores[k] for k in ("solar", "wind", "waterShield", "overallSustainability")},
            "water": scores["waterShield"],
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
            "fallbackFrom": None,
            "current": sat.get("current") or None,
            "dustAod": (sat.get("dust") or {}).get("aodMean"),
            "fetchedAt": sat["timestamp"],
        },
        "plan": {
            "type": project,
            "title": plan["title"],
            "rationale": plan["summary"],
            "planSource": plan_source,
            "alternatives": alternatives,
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
            # high = all live sources answered (forecast + long-term climatology + air quality)
            "confidence": "high" if sat.get("nasaClimatology") and sat.get("dust") else "medium",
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
    """Run reverse geocoding and live climate ingestion concurrently (raises LiveDataUnavailable)."""
    (geo, geo_hit), climate = await asyncio.gather(
        satellite_service.reverse_geocode(lat, lon, lang),
        satellite_service.get_climate(lat, lon),
    )
    geo = dict(geo)
    geo["_climate"] = climate
    return geo, geo_hit

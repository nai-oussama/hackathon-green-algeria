"""Physics- and climate-grounded Geo-AI scoring engine (Layer A).

Five integer scores (0–100) with a fully explainable ``scoreBreakdown``:

* ``solar``         — logistic PV-yield curve on GHI (12–28 MJ/m²/day), −0.42 %/°C thermal derating
                      above 25 °C (steeper above 42 °C) and an agrivoltaic synergy bonus (+8…+14).
* ``wind``          — Weibull(k) wind power density ½·ρ·EPF·v³ with temperature/altitude air density
                      and Algeria's proven wind-corridor weighting.
* ``waterShield``   — aridity & water-stress urgency (P/ET0 aridity index, humidity, soil moisture,
                      evaporative demand) plus automatic choice of the water-shield intervention.
* ``wildfireRisk``  — fire-weather index built on vapour-pressure deficit, heat, wind and dryness,
                      modulated by the forest/maquis fuel load of the wilaya.
* ``hydrogenScore`` — hybrid solar+wind electrolyser capacity factor × export logistics (Arzew,
                      Skikda, Béjaïa, SoutH2 corridor) × water availability × grid tier.

Everything here is pure, deterministic and allocation-light: a full scoring pass takes ~0.1 ms.
"""

from __future__ import annotations

import math
from functools import lru_cache
from typing import Any, Mapping

import numpy as np

from .schemas import Telemetry
from .wilaya_kb import (
    AGRIVOLTAIC_ZONES,
    WIND_CORRIDORS,
    WILAYAS_BY_CODE,
    Wilaya,
    barrage_vert_distance_km,
    coast_distance_km,
    nearest_export_hub,
    nearest_wilaya,
    representative_telemetry,
    south2_distance_km,
)

ENGINE_VERSION = "greenos-ai-engine-3.0"

# ---- solar
SOLAR_G_MIN, SOLAR_G_MAX = 12.0, 28.0      # MJ/m²/day range across Algeria
SOLAR_G_MID, SOLAR_K = 19.0, 0.32          # logistic inflection & steepness
PV_TEMP_COEFF = 0.42                       # %/°C above 25 °C
PV_TEMP_COEFF_EXTREME = 0.28               # additional %/°C above 42 °C (cell runaway, Deep Sahara)
PV_PERFORMANCE_RATIO = 0.80
PV_TRACKER_GAIN = 1.20                     # single-axis trackers
# ---- wind
# Weibull shape factor by climate zone (CDER atlas: steadier trade winds in the Sahara, gustier Tell).
WEIBULL_K = {"coastal_tell": 1.9, "high_plateaus": 2.2, "saharan_oasis": 2.4, "deep_sahara": 2.6}
RHO_STD = 1.225
PD_MIN, PD_MAX = 60.0, 900.0               # W/m² mapped to 0 … 100 on a log scale
TURBINE_CUT_IN, TURBINE_RATED, TURBINE_CUT_OUT = 3.0, 10.5, 25.0  # low-specific-power 4 MW class
WIND_AVAILABILITY_LOSSES = 0.90
# ---- hydrogen
ELECTROLYSER_KWH_PER_KG = 52.0
COASTAL_KM = 45.0

_ZONE_WATER_ADJ = {"coastal_tell": 3.0, "high_plateaus": 5.0, "saharan_oasis": 6.0, "deep_sahara": 6.0}
_GRID_H2_ADJ = {"rin_backbone": 4.0, "rin_regional": 2.0, "piat": 0.0, "sktm": -6.0}


def _clip(x: float, lo: float = 0.0, hi: float = 1.0) -> float:
    return lo if x < lo else hi if x > hi else x


def _logistic(g: float) -> float:
    return 1.0 / (1.0 + math.exp(-SOLAR_K * (g - SOLAR_G_MID)))


_L_MIN, _L_MAX = _logistic(SOLAR_G_MIN), _logistic(SOLAR_G_MAX)


def solar_yield_index(ghi_mj: float) -> float:
    """Smooth logistic PV-yield index, 0 at 12 MJ/m²/day and 100 at 28 MJ/m²/day."""
    return 100.0 * _clip((_logistic(ghi_mj) - _L_MIN) / (_L_MAX - _L_MIN))


def pv_thermal_derate_pct(t_ambient_c: float) -> float:
    """PV power loss (%) from ambient heat: −0.42 %/°C above 25 °C, steeper above 42 °C."""
    return PV_TEMP_COEFF * max(0.0, t_ambient_c - 25.0) + PV_TEMP_COEFF_EXTREME * max(0.0, t_ambient_c - 42.0)


def air_density(t_mean_c: float, elevation_m: float) -> float:
    """Ideal-gas air density (kg/m³) using the ISA barometric pressure at the site elevation."""
    pressure = 101_325.0 * (1.0 - 2.25577e-5 * max(0.0, elevation_m)) ** 5.25588
    return pressure / (287.05 * (t_mean_c + 273.15))


def energy_pattern_factor(k: float) -> float:
    """EPF = <v³>/<v>³ for a Weibull distribution of shape ``k`` (1.91 for Rayleigh, k = 2)."""
    return math.gamma(1 + 3 / k) / math.gamma(1 + 1 / k) ** 3


def wind_power_density(v_ms: float, rho: float, k: float = 2.0) -> float:
    """Mean wind power density (W/m²): P = ½·ρ·<v³> = ½·ρ·EPF(k)·v̄³ for a Weibull-distributed wind."""
    return 0.5 * rho * energy_pattern_factor(k) * v_ms**3


_V_GRID = np.linspace(0.0, 32.0, 257)
_CURVE = np.where(
    (_V_GRID >= TURBINE_CUT_IN) & (_V_GRID < TURBINE_RATED),
    (_V_GRID**3 - TURBINE_CUT_IN**3) / (TURBINE_RATED**3 - TURBINE_CUT_IN**3),
    np.where((_V_GRID >= TURBINE_RATED) & (_V_GRID <= TURBINE_CUT_OUT), 1.0, 0.0),
)


@lru_cache(maxsize=2048)
def _wind_cf_cached(v_mean_centi: int, rho_milli: int, k_centi: int) -> float:
    vm = max(0.05, v_mean_centi / 100.0)
    k = k_centi / 100.0
    c = vm / math.gamma(1 + 1 / k)
    x = _V_GRID / c
    pdf = (k / c) * x ** (k - 1) * np.exp(-(x**k))
    # Air density scales the power below rated speed (pitch control caps output at rated).
    curve = np.minimum(1.0, _CURVE * (rho_milli / 1000.0) / RHO_STD)
    return float(np.trapezoid(pdf * curve, _V_GRID)) * WIND_AVAILABILITY_LOSSES


def wind_capacity_factor(v_mean_ms: float, rho: float = RHO_STD, k: float = 2.0) -> float:
    """Annual capacity factor of a 4 MW-class turbine for a Weibull(k) wind regime of mean ``v``."""
    return _wind_cf_cached(round(v_mean_ms * 100), round(rho * 1000), round(k * 100))


def solar_capacity_factor(ghi_mj: float, derate_pct: float) -> float:
    """Single-axis tracking PV capacity factor from daily GHI (MJ/m²/day)."""
    kwh_m2_day = ghi_mj / 3.6
    return _clip(kwh_m2_day * PV_PERFORMANCE_RATIO * PV_TRACKER_GAIN / 24.0 * (1 - derate_pct / 100.0), 0.05, 0.35)


def saturation_vapour_pressure_kpa(t_c: float) -> float:
    """Tetens equation (FAO-56 eq. 11)."""
    return 0.6108 * math.exp(17.27 * t_c / (t_c + 237.3))


def _confidence(window_days: int, live: bool, has_prior: bool, in_range: bool, base: float = 0.62) -> float:
    c = base + 0.12 * min(window_days, 3) / 3 + (0.10 if has_prior else 0.0) + (0.08 if live else 0.0)
    if not in_range:
        c -= 0.20
    return round(_clip(c, 0.2, 0.97), 2)


def _factor(score: float, raw: float, name: str, unit: str, base: float, adj: float, reason: str,
            confidence: float, driver: str, sub: dict[str, Any]) -> dict[str, Any]:
    return {
        "score": int(round(_clip(score, 0, 100))),
        "rawMetric": round(raw, 3),
        "rawMetricName": name,
        "rawMetricUnit": unit,
        "baseScore": round(base, 1),
        "climateAdjustment": round(adj, 1),
        "adjustmentReason": reason,
        "confidence": confidence,
        "dominantDriver": driver,
        "subFactors": sub,
    }


# ---------------------------------------------------------------------------
# Wildfire core (shared by live scoring and the fire-season climatology)
# ---------------------------------------------------------------------------
def _fire_weather(t_max: float, humidity: float, wind_kmh: float, precip_daily: float, soil: float) -> dict[str, float]:
    vpd = saturation_vapour_pressure_kpa(t_max) * (1 - humidity / 100.0)
    comp = {
        "vpd": 0.30 * _clip(vpd / 4.5),
        "heat": 0.20 * _clip((t_max - 18.0) / 24.0),
        "wind": 0.15 * _clip((wind_kmh - 8.0) / 42.0),
        "dryness": 0.35 * (0.5 * (1 - _clip(precip_daily / 3.0)) + 0.5 * (1 - _clip((soil - 0.05) / 0.25))),
    }
    return {"vpdKpa": vpd, "fwi": sum(comp.values()), **{f"c_{k}": v for k, v in comp.items()}}


def _fire_score(fwi: float, fuel: float) -> float:
    return 100.0 * fwi * (0.18 + 0.82 * fuel)


def _water_stress(precip_daily: float, et0_daily: float, humidity: float, soil: float) -> dict[str, float]:
    """Weighted components (sum 0…1) of the aridity & water-stress index."""
    aridity_index = precip_daily / max(et0_daily, 0.1)  # UNEP aridity index P/PET (<0.05 hyper-arid, <0.2 arid, <0.5 semi-arid)
    return {
        "aridity": 0.40 * (1 - _clip(aridity_index / 0.65)),
        "humidityDeficit": 0.15 * _clip((85.0 - humidity) / 75.0),
        "soilDryness": 0.25 * (1 - _clip((soil - 0.03) / 0.32)),
        "evaporativeDemand": 0.20 * _clip((et0_daily - 1.5) / 7.5),
    }


@lru_cache(maxsize=64)
def structural_water_stress(code: str) -> int:
    """Climatological water stress of a wilaya (mean of the typical annual and summer day), 0–100."""
    vals = []
    for season in ("annual", "summer"):
        t = representative_telemetry(code, season)  # type: ignore[arg-type]
        vals.append(100.0 * sum(_water_stress(t["precipitationMm"], t["et0EvapotranspirationMm"], t["humidityPct"], t["soilMoisture"]).values()))
    return int(round(sum(vals) / len(vals)))


@lru_cache(maxsize=64)
def structural_wildfire_risk(code: str) -> int:
    """Fire-season (typical summer day) wildfire risk for a wilaya — used for infrastructure planning."""
    w = WILAYAS_BY_CODE[code]
    t = representative_telemetry(code, "summer")
    fw = _fire_weather(t["tempMaxC"], t["humidityPct"], t["windSpeed100mKmh"], t["precipitationMm"], t["soilMoisture"])
    return int(round(_clip(_fire_score(fw["fwi"], w.fuel_load), 0, 100)))


# ---------------------------------------------------------------------------
# Main entry point
# ---------------------------------------------------------------------------
def resolve_wilaya(lat: float, lon: float, wilaya_code: str | None = None) -> tuple[Wilaya, float]:
    if wilaya_code and wilaya_code in WILAYAS_BY_CODE:
        w = WILAYAS_BY_CODE[wilaya_code]
        from .wilaya_kb import haversine_km

        return w, haversine_km(lat, lon, *w.centroid)
    return nearest_wilaya(round(lat, 4), round(lon, 4))


def score_location(telemetry: Telemetry | Mapping[str, Any], wilaya_code: str | None = None) -> dict[str, Any]:
    """Score one location. Accepts a :class:`Telemetry` or any mapping with the telemetry fields.

    ``wilaya_code`` lets callers (e.g. the backend after Nominatim reverse-geocoding) force the wilaya;
    otherwise the nearest wilaya seat is used.
    """
    t = telemetry if isinstance(telemetry, Telemetry) else Telemetry.model_validate(telemetry)
    lat, lon = t.lat, t.lon
    w, seat_km = resolve_wilaya(lat, lon, wilaya_code)
    zone = w.climate_zone
    days = t.windowDays
    precip_daily = t.precipitationMm / days
    et0_daily = t.et0EvapotranspirationMm / days
    elevation = t.elevationM if t.elevationM is not None else w.elevation_m
    t_mean = (t.tempMaxC + t.tempMinC) / 2.0
    coast_km = coast_distance_km(round(lat, 3), round(lon, 3))
    hub_name, hub_km = nearest_export_hub(round(lat, 3), round(lon, 3))
    s2_km = south2_distance_km(round(lat, 3), round(lon, 3))
    bv_km = barrage_vert_distance_km(round(lat, 3), round(lon, 3))
    agri_zone = w.code in AGRIVOLTAIC_ZONES and seat_km < 150

    # ------------------------------------------------------------------ 1. solar & agrivoltaics
    ghi_prior = t.solarAnnualMj if t.solarAnnualMj else w.ghi_annual_mj
    ghi_eff = 0.55 * t.solarRadiationMj + 0.45 * ghi_prior  # live reading blended with the long-term normal
    yield_idx = solar_yield_index(ghi_eff)
    derate = pv_thermal_derate_pct(t.tempMaxC)
    solar_base = yield_idx * (1 - derate / 100.0)
    agri_bonus = 0.0
    et0_cut = 0.0
    if agri_zone:
        x = _clip((et0_daily - 3.0) / 5.0)
        agri_bonus = 8.0 + 6.0 * x
        et0_cut = 25.0 + 10.0 * x
    solar = _clip(solar_base + agri_bonus, 0, 100)
    thermal_pts = yield_idx - solar_base
    drivers = {"irradiance": abs(yield_idx - 50.0), "thermalDerating": thermal_pts * 2.0, "agrivoltaicSynergy": agri_bonus}
    solar_cf = solar_capacity_factor(0.25 * t.solarRadiationMj + 0.75 * ghi_prior, pv_thermal_derate_pct(t.tempMaxC - 4.0))
    solar_reason = f"PV thermal derating −{derate:.1f}% at {t.tempMaxC:.1f} °C"
    if agri_bonus:
        solar_reason += f"; agrivoltaic synergy +{agri_bonus:.1f} pts (canopy cuts crop ET0 by ~{et0_cut:.0f}%)"
    solar_f = _factor(
        solar, t.solarRadiationMj, "Daily global horizontal irradiance", "MJ/m²/day", yield_idx, solar - yield_idx, solar_reason,
        _confidence(days, t.liveTelemetry, bool(t.solarAnnualMj), 4.0 <= t.solarRadiationMj <= 34.0),
        max(drivers, key=drivers.get),
        {"effectiveGhiMj": round(ghi_eff, 2), "longTermGhiMj": round(ghi_prior, 2), "yieldIndex": round(yield_idx, 1),
         "ambientTempMaxC": round(t.tempMaxC, 1), "thermalDeratePct": round(derate, 2), "agrivoltaicBonus": round(agri_bonus, 1), "et0ReductionPct": round(et0_cut, 1),
         "annualCapacityFactor": round(solar_cf, 4)},
    )

    # ------------------------------------------------------------------ 2. wind
    wind_prior = t.windAnnualKmh if t.windAnnualKmh else w.wind100_annual_kmh
    v_kmh = 0.5 * t.windSpeed100mKmh + 0.5 * wind_prior
    v_ms = v_kmh / 3.6
    rho = air_density(t_mean, elevation)
    k_weibull = WEIBULL_K[zone]
    pd = wind_power_density(v_ms, rho, k_weibull)
    pd_std = wind_power_density(v_ms, RHO_STD, k_weibull)

    def _pd_score(p: float) -> float:
        return 100.0 * _clip(math.log(max(p, 1e-6) / PD_MIN) / math.log(PD_MAX / PD_MIN))

    wind_base_std = _pd_score(pd_std)
    wind_base = _pd_score(pd)
    corridor_w = WIND_CORRIDORS.get(w.code, 0.0) if seat_km < 250 else 0.0
    corridor_bonus = corridor_w * (0.4 + 0.6 * wind_base / 100.0)
    wind = _clip(wind_base + corridor_bonus, 0, 100)
    density_pts = wind_base - wind_base_std
    wind_cf = wind_capacity_factor((0.3 * t.windSpeed100mKmh + 0.7 * wind_prior) / 3.6, rho, k_weibull)
    drivers = {"powerDensity": abs(wind_base_std - 50.0), "windCorridor": corridor_bonus * 1.5, "airDensity": abs(density_pts) * 2.0}
    wind_reason = f"air density {rho:.3f} kg/m³ ({density_pts:+.1f} pts vs sea level)"
    if corridor_bonus:
        wind_reason += f"; proven wind corridor +{corridor_bonus:.1f} pts"
    wind_f = _factor(
        wind, t.windSpeed100mKmh, "Mean 100 m wind speed", "km/h", wind_base_std, wind - wind_base_std, wind_reason,
        _confidence(days, t.liveTelemetry, bool(t.windAnnualKmh), 2.0 <= t.windSpeed100mKmh <= 80.0, base=0.58),
        max(drivers, key=drivers.get),
        {"effectiveWindMs": round(v_ms, 2), "airDensityKgM3": round(rho, 4), "powerDensityWm2": round(pd, 1), "weibullK": k_weibull,
         "corridorBonus": round(corridor_bonus, 1), "annualCapacityFactor": round(wind_cf, 4)},
    )

    # ------------------------------------------------------------------ 3. water & drought shield
    aridity_index = precip_daily / max(et0_daily, 0.1)
    comp = _water_stress(precip_daily, et0_daily, t.humidityPct, t.soilMoisture)
    water_base = 100.0 * sum(comp.values())
    if coast_km < COASTAL_KM:
        intervention = "SOLAR_RO_DESALINATION"
        water_adj, water_reason = _ZONE_WATER_ADJ["coastal_tell"], "coastal demand hotspot (<45 km from the sea): solar reverse-osmosis desalination"
    elif zone in ("saharan_oasis", "deep_sahara"):
        intervention = "SOLAR_AQUIFER_DRIP"
        water_adj, water_reason = _ZONE_WATER_ADJ[zone], "non-renewable SASS/Albian fossil aquifer: solar pumping + AI-scheduled subsurface drip"
    else:
        intervention = "HILL_RESERVOIRS_REUSE"
        water_adj = _ZONE_WATER_ADJ["high_plateaus"] if (zone == "high_plateaus" or bv_km < 120) else 2.0
        water_reason = "steppe/inland Tell: stormwater hill reservoirs (retenues collinaires) + treated wastewater reuse"
    water_adj *= 0.5 + 0.5 * water_base / 100.0  # adjustments matter most where stress is already high
    water = _clip(water_base + water_adj, 0, 100)
    water_f = _factor(
        water, aridity_index, "Aridity index P/ET0", "ratio", water_base, water_adj, water_reason,
        _confidence(days, t.liveTelemetry, False, et0_daily <= 20.0, base=0.66),
        max(comp, key=comp.get),
        {"precipDailyMm": round(precip_daily, 2), "et0DailyMm": round(et0_daily, 2), **{k: round(v * 100, 1) for k, v in comp.items()},
         "intervention": intervention, "coastDistanceKm": round(coast_km, 1)},
    )

    # ------------------------------------------------------------------ 4. wildfire & heat stress
    fw = _fire_weather(t.tempMaxC, t.humidityPct, t.windSpeed100mKmh, precip_daily, t.soilMoisture)
    fwi = fw["fwi"]
    fuel = w.fuel_load
    fire = _clip(_fire_score(fwi, fuel), 0, 100)
    heat_stress = 100.0 * _clip((t.tempMaxC - 30.0) / 18.0)
    fire_comp = {k[2:]: v for k, v in fw.items() if k.startswith("c_")}
    fire_driver = "fuelLimited" if fuel < 0.2 else max(fire_comp, key=fire_comp.get)
    fire_f = _factor(
        fire, fw["vpdKpa"], "Vapour-pressure deficit", "kPa", 100.0 * fwi, fire - 100.0 * fwi,
        f"fuel load {fuel:.2f} ({'forest/maquis massif' if fuel >= 0.7 else 'steppe/agricultural mosaic' if fuel >= 0.25 else 'bare desert, near-zero fuel'})",
        _confidence(days, t.liveTelemetry, True, True, base=0.60),
        fire_driver,
        {"fireWeatherIndex": round(100 * fwi, 1), "fuelLoad": fuel, "heatStressIndex": round(heat_stress, 1),
         **{k: round(v * 100, 1) for k, v in fire_comp.items()}},
    )

    # ------------------------------------------------------------------ 5. green hydrogen & export readiness
    hybrid_cf = 1.0 - (1.0 - solar_cf) * (1.0 - wind_cf)  # electrolyser fed by 1 MW PV + 1 MW wind per MW
    resource = _clip((hybrid_cf - 0.25) / (0.60 - 0.25))
    logistics = max(math.exp(-hub_km / 450.0), 0.9 * math.exp(-s2_km / 300.0))
    water_avail = 1.0 if coast_km < COASTAL_KM else 0.8 if zone in ("saharan_oasis", "deep_sahara") else 0.6
    h2_base = 100.0 * (0.60 * resource + 0.30 * logistics + 0.10 * water_avail)
    h2_adj = _GRID_H2_ADJ[w.grid_tier]
    h2 = _clip(h2_base + h2_adj, 0, 100)
    h2_tonnes_per_mw = hybrid_cf * 8760 * 1000 / ELECTROLYSER_KWH_PER_KG / 1000
    h2_drivers = {"hybridResource": 0.60 * resource, "exportLogistics": 0.30 * logistics, "waterAvailability": 0.10 * water_avail}
    h2_f = _factor(
        h2, hybrid_cf, "Hybrid solar+wind capacity factor", "ratio", h2_base, h2_adj,
        f"grid tier {w.grid_tier}; nearest export hub {hub_name} {hub_km:.0f} km; SoutH2 corridor {s2_km:.0f} km",
        _confidence(days, t.liveTelemetry, True, True, base=0.62),
        max(h2_drivers, key=h2_drivers.get),
        {"solarCapacityFactor": round(solar_cf, 4), "windCapacityFactor": round(wind_cf, 4), "hybridCapacityFactor": round(hybrid_cf, 4),
         "exportHub": hub_name, "exportHubDistanceKm": round(hub_km, 1), "south2DistanceKm": round(s2_km, 1),
         "logisticsIndex": round(100 * logistics, 1), "h2TonnesPerMwYear": round(h2_tonnes_per_mw, 1)},
    )

    energy = 0.7 * max(solar, wind) + 0.3 * min(solar, wind)
    overall = _clip(0.35 * energy + 0.20 * h2 + 0.20 * water + 0.25 * (100.0 - fire), 0, 100)

    s = {k: f["score"] for k, f in (("solar", solar_f), ("wind", wind_f), ("waterShield", water_f), ("wildfireRisk", fire_f), ("hydrogenScore", h2_f))}
    return {
        **s,
        "overallSustainability": int(round(overall)),
        "water": s["waterShield"],
        "fire": s["wildfireRisk"],
        "waterIntervention": intervention,
        "structuralWildfireRisk": structural_wildfire_risk(w.code),
        "structuralWaterStress": structural_water_stress(w.code),
        "scoreBreakdown": {"solar": solar_f, "wind": wind_f, "waterShield": water_f, "wildfireRisk": fire_f, "hydrogenScore": h2_f},
        "geo": {
            "wilayaCode": w.code,
            "wilayaName": w.name_en,
            "wilayaNameFr": w.name_fr,
            "wilayaNameAr": w.name_ar,
            "ecoZone": zone,
            "gridTier": w.grid_tier,
            "distanceToSeatKm": round(seat_km, 1),
            "elevationM": round(elevation, 1),
            "coastDistanceKm": round(coast_km, 1),
            "nearestExportHub": hub_name,
            "exportHubDistanceKm": round(hub_km, 1),
            "south2DistanceKm": round(s2_km, 1),
            "barrageVertDistanceKm": round(bv_km, 1),
            "fuelLoad": fuel,
            "agrivoltaicZone": agri_zone,
            "windCorridorBonus": round(corridor_bonus, 1),
        },
    }

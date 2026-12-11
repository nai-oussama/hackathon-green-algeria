"""Algerian techno-economic simulator (DZD CAPEX/OPEX) and 2026–2035 S-curve impact trajectory.

Calibrated to Algeria's 2026 transition targets:

* the 15,000 MW renewable programme (3,200 MW solar tranche under Sonelgaz / SKTM rolling out
  2024–2027) — EPC CAPEX ≈ 110 M DZD/MW solar PV, 145 M DZD/MW wind, 135 M DZD/MW agrivoltaics;
* the 2026–2027 Barrage Vert expansion (+34,000 ha) led by the Direction Générale des Forêts;
* national gas balance: every MWh of renewable power frees ~235 m³ of natural gas otherwise burnt
  in Sonelgaz's CCGT/OCGT fleet, which can be exported instead.

The simulator auto-selects the highest *impact-ROI* package for a coordinate — monetised energy,
water, crop, avoided-wildfire and carbon benefits per dinar, weighted by geo-AI suitability — or
honours an explicit override.
"""

from __future__ import annotations

import math
import os
from typing import Any, Mapping

from .wilaya_kb import FOREST_MASSIF_WILAYAS, WILAYAS_BY_CODE

PROJECTION_START_YEAR = 2026
PROJECTION_END_YEAR = 2035

ASSUMPTIONS: dict[str, float] = {
    "dzdPerUsd": float(os.getenv("DZD_PER_USD", "134.0")),
    "gasM3PerMwh": 235.0,                 # gas burnt per MWh by the Sonelgaz CCGT/OCGT fleet
    "gasExportUsdPerM3": float(os.getenv("GAS_EXPORT_USD_PER_M3", "0.32")),  # ≈ 9 USD/MMBtu pipeline price
    "gridEmissionTPerMwh": 0.58,          # gas-dominated Algerian grid incl. losses
    "householdMwhPerYear": 4.2,
    "carbonShadowUsdPerT": 25.0,          # shadow carbon price used only for impact ranking
    "waterValueDzdPerM3": 130.0,          # economic value of potable/irrigation water in deficit areas
    "solarDegradationPerYear": 0.005,
    "windDegradationPerYear": 0.003,
    "swroKwhPerM3": 3.5,                  # seawater reverse osmosis specific energy
    "desalCapexDzdPerM3Day": 140_000.0,   # SWRO capex per m³/day of capacity
    "desalAvailability": 0.92,
    "desalAgriShare": 0.30,               # share of desalinated water reallocated to peri-urban farming
    "dripM3PerHaYear": 6_000.0,
    "forestCo2TPerHaYear": 4.5,           # mature semi-arid Aleppo pine / cork oak plantation
    "burnedForestCo2TPerHa": 40.0,
    "forestAssetDzdPerHa": 300_000.0,     # timber, cork, ecosystem services and suppression cost per burnt ha
    "fireTowerDzd": 4_000_000.0,          # AI camera tower + LoRa/solar sensor cluster
    "fireTowerCoverageHa": 2_500.0,
    "fireDetectionLossReduction": 0.30,   # burnt-area reduction from early detection (< 10 min alerts)
    "agroforestryDzdPerHaYear": 12_000.0,
    "steppeRestorationDzdPerHaYear": 8_000.0,
    "agriCanopyCropDzdPerHaYear": 450_000.0,   # incremental margin of shaded oasis horticulture
    "agriDripPerimeterHaPerMw": 6.0,
    "agriFloodM3PerHaYear": 12_000.0,
    "agriDripWaterSaving": 0.35,
    "agriCropUpliftDzdPerHaYear": 250_000.0,
    "hillReservoirM3PerIrrigatedHa": 500.0,  # retenues collinaires + reused wastewater per drip-established hectare (establishment watering)
}

PACKAGES: dict[str, dict[str, Any]] = {
    "SOLAR_FARM": {"name": "Utility Solar PV", "tech": "solar", "capexPerMw": 110e6, "opexPct": 0.015, "haPerMw": 2.0,
                   "constJobsPerMw": 10.0, "permJobsPerMw": 0.3},
    "AGRIVOLTAICS": {"name": "Agrivoltaic Oasis Grid", "tech": "solar", "capexPerMw": 135e6, "opexPct": 0.020, "haPerMw": 1.6,
                     "cfFactor": 0.95, "constJobsPerMw": 14.0, "permJobsPerMw": 1.6},
    "HYBRID_WIND_SOLAR": {"name": "Hybrid Wind-Solar", "tech": "wind", "windShare": 0.6, "opexPct": 0.022,
                          "constJobsPerMw": 9.0, "permJobsPerMw": 0.35},
    "SOLAR_DESALINATION": {"name": "Solar Desalination", "tech": "solar", "capexPerMw": 110e6, "opexPct": 0.015, "haPerMw": 2.0,
                           "desalOpexPct": 0.045, "constJobsPer1000M3": 12.0, "permJobsPer1000M3": 3.0, "constJobsPerMw": 10.0},
    "GREEN_DAM": {"name": "Barrage Vert AI Fire-Shield & Reforestation", "tech": "solar", "capexPerMw": 115e6, "opexPct": 0.03,
                  "sensorShare": 0.12, "pvShare": 0.10, "reforestDzdPerHa": 220_000.0, "steppe": True},
    "FOREST_SHIELD": {"name": "Barrage Vert AI Fire-Shield & Reforestation", "tech": "solar", "capexPerMw": 115e6, "opexPct": 0.03,
                      "sensorShare": 0.25, "pvShare": 0.10, "reforestDzdPerHa": 300_000.0, "steppe": False},
    "WIND_FARM": {"name": "Onshore Wind Farm", "tech": "wind", "capexPerMw": 145e6, "opexPct": 0.025, "haPerMw": 0.4,
                  "constJobsPerMw": 8.0, "permJobsPerMw": 0.4},
    "URBAN_ROOFTOP": {"name": "Urban Rooftop PV", "tech": "solar", "capexPerMw": 140e6, "opexPct": 0.015, "haPerMw": 0.0,
                      "cfFactor": 1 / 1.2, "constJobsPerMw": 16.0, "permJobsPerMw": 0.6},
}
AUTO_PACKAGES: tuple[str, ...] = ("SOLAR_FARM", "AGRIVOLTAICS", "HYBRID_WIND_SOLAR", "SOLAR_DESALINATION", "GREEN_DAM", "FOREST_SHIELD")
HYBRID_CAPEX_PER_MW = 0.6 * 145e6 + 0.4 * 110e6

TECH_LABELS: dict[str, dict[str, str]] = {
    "SOLAR_FARM": {"en": "Utility Solar PV (single-axis trackers)", "fr": "Centrale solaire PV au sol (trackers mono-axe)", "ar": "محطة طاقة شمسية كهروضوئية كبرى (متتبعات أحادية المحور)"},
    "AGRIVOLTAICS": {"en": "Agrivoltaic Oasis Grid (elevated PV + AI drip irrigation)", "fr": "Réseau agrivoltaïque oasien (PV surélevé + goutte-à-goutte piloté par IA)", "ar": "شبكة واحية للزراعة الكهروضوئية (ألواح مرتفعة + ري بالتقطير بالذكاء الاصطناعي)"},
    "HYBRID_WIND_SOLAR": {"en": "Hybrid Wind-Solar plant (60% wind / 40% PV)", "fr": "Centrale hybride éolien-solaire (60 % éolien / 40 % PV)", "ar": "محطة هجينة رياح-شمس (60% رياح / 40% كهروضوئية)"},
    "SOLAR_DESALINATION": {"en": "Solar-powered seawater desalination (SWRO)", "fr": "Dessalement d'eau de mer alimenté au solaire (OI)", "ar": "تحلية مياه البحر بالطاقة الشمسية (تناضح عكسي)"},
    "GREEN_DAM": {"en": "Barrage Vert AI Fire-Shield & Reforestation (steppe belt)", "fr": "Barrage Vert : bouclier anti-incendie IA et reboisement (ceinture steppique)", "ar": "السد الأخضر: درع ذكي ضد الحرائق وإعادة التشجير (الحزام السهبي)"},
    "FOREST_SHIELD": {"en": "Barrage Vert AI Fire-Shield & Reforestation (Tell forests)", "fr": "Barrage Vert : bouclier anti-incendie IA et reboisement (forêts du Tell)", "ar": "السد الأخضر: درع ذكي ضد الحرائق وإعادة التشجير (غابات التل)"},
    "WIND_FARM": {"en": "Onshore wind farm (4 MW class turbines)", "fr": "Parc éolien terrestre (turbines classe 4 MW)", "ar": "مزرعة رياح برية (توربينات من فئة 4 ميغاواط)"},
    "URBAN_ROOFTOP": {"en": "Urban rooftop PV + smart water metering", "fr": "PV en toiture urbaine + compteurs d'eau intelligents", "ar": "ألواح شمسية على الأسطح الحضرية + عدادات مياه ذكية"},
}


def _clip(x: float, lo: float = 0.0, hi: float = 1.0) -> float:
    return lo if x < lo else hi if x > hi else x


def commissioning_fraction(year: int) -> float:
    """S-curve share of nameplate online (mid-year): ~21 % in 2026, ~79 % in 2027, ~98 % in 2028."""
    return 1.0 / (1.0 + math.exp(-2.6 * (year + 0.5 - 2027.0)))


def forest_maturity(year: int) -> float:
    """Sapling-to-mature sequestration S-curve for plantations established 2026–2027."""
    return 1.0 / (1.0 + math.exp(-0.7 * (year - 2030.0)))


# ---------------------------------------------------------------------------
# Eligibility & suitability
# ---------------------------------------------------------------------------
def _eligibility(scores: Mapping[str, Any]) -> dict[str, tuple[bool, float]]:
    geo = scores["geo"]
    b = scores["scoreBreakdown"]
    zone = geo["ecoZone"]
    solar, wind, water = scores["solar"], scores["wind"], scores["waterShield"]
    struct_water = scores.get("structuralWaterStress", water)
    fire_struct = max(scores["wildfireRisk"], scores.get("structuralWildfireRisk", 0))
    solar_no_bonus = max(0.0, solar - b["solar"]["subFactors"]["agrivoltaicBonus"])
    water_need = 0.5 * water + 0.5 * struct_water
    forest = geo["fuelLoad"] >= 0.6 and (zone == "coastal_tell" or geo["wilayaCode"] in FOREST_MASSIF_WILAYAS)
    return {
        "SOLAR_FARM": (True, solar_no_bonus / 100),
        "AGRIVOLTAICS": (bool(geo["agrivoltaicZone"]) or zone == "saharan_oasis", min(1.2, solar / 100 * (0.7 + 0.5 * water_need / 100))),
        "HYBRID_WIND_SOLAR": (wind >= 45, (0.6 * wind + 0.4 * solar_no_bonus) / 100),
        # SWRO intake must be coastal and low-lying (pumping permeate uphill to Médéa-type sites is uneconomic).
        "SOLAR_DESALINATION": (geo["coastDistanceKm"] < 45.0 and geo.get("elevationM", 0.0) < 450.0, water_need / 100),
        "GREEN_DAM": (zone == "high_plateaus" or (zone == "coastal_tell" and geo["barrageVertDistanceKm"] < 150 and not forest),
                      max(fire_struct, 0.8 * water_need) / 100),
        "FOREST_SHIELD": (forest, max(fire_struct, 0.5 * water_need) / 100),
        "WIND_FARM": (wind >= 40, wind / 100),
        "URBAN_ROOFTOP": (zone == "coastal_tell", solar_no_bonus / 100 * 0.9),
    }


# ---------------------------------------------------------------------------
# Package economics
# ---------------------------------------------------------------------------
def _package_economics(project: str, budget: float, scores: Mapping[str, Any]) -> dict[str, Any]:
    a = ASSUMPTIONS
    p = PACKAGES[project]
    geo = scores["geo"]
    b = scores["scoreBreakdown"]
    w = WILAYAS_BY_CODE[geo["wilayaCode"]]
    cf_s = b["solar"]["subFactors"]["annualCapacityFactor"]
    cf_w = b["wind"]["subFactors"]["annualCapacityFactor"]
    energy_value_per_mwh = a["gasM3PerMwh"] * a["gasExportUsdPerM3"] * a["dzdPerUsd"]

    capex: dict[str, float] = {}
    mw = cf = 0.0
    irrigated = reforested = desal_q = land = 0.0
    water_m3 = crop_value = fire_avoided_dzd = 0.0
    mobilised_m3 = 0.0  # water mobilised but not monetised (hill reservoirs / treated wastewater for plantations)
    extra_co2 = 0.0
    opex = 0.0
    const_jobs = perm_jobs = 0.0
    fire_struct = max(scores["wildfireRisk"], scores.get("structuralWildfireRisk", 0)) / 100

    if project in ("SOLAR_FARM", "WIND_FARM", "URBAN_ROOFTOP"):
        mw = budget / p["capexPerMw"]
        cf = cf_w if p["tech"] == "wind" else cf_s * p.get("cfFactor", 1.0)
        capex["wind" if p["tech"] == "wind" else "pv"] = budget
        land = mw * p["haPerMw"]
        opex = budget * p["opexPct"]
        const_jobs, perm_jobs = mw * p["constJobsPerMw"], mw * p["permJobsPerMw"]
    elif project == "AGRIVOLTAICS":
        mw = budget / p["capexPerMw"]
        cf = cf_s * p["cfFactor"]
        capex["agrivoltaicPv"] = budget
        canopy_ha = mw * p["haPerMw"]
        drip_ha = mw * a["agriDripPerimeterHaPerMw"]
        irrigated = canopy_ha + drip_ha
        et0_cut = b["solar"]["subFactors"]["et0ReductionPct"] or 25.0
        water_m3 = canopy_ha * w.et0_annual_mm * 10 * et0_cut / 100 + drip_ha * a["agriFloodM3PerHaYear"] * a["agriDripWaterSaving"]
        crop_value = canopy_ha * a["agriCanopyCropDzdPerHaYear"] + drip_ha * a["agriCropUpliftDzdPerHaYear"]
        land = canopy_ha
        opex = budget * p["opexPct"]
        const_jobs, perm_jobs = mw * p["constJobsPerMw"], mw * p["permJobsPerMw"] + drip_ha / 15
    elif project == "HYBRID_WIND_SOLAR":
        mw = budget / HYBRID_CAPEX_PER_MW
        share = p["windShare"]
        cf = share * cf_w + (1 - share) * cf_s
        capex["wind"] = mw * share * 145e6
        capex["pv"] = mw * (1 - share) * 110e6
        land = mw * (share * 0.4 + (1 - share) * 2.0)
        opex = budget * p["opexPct"]
        const_jobs, perm_jobs = mw * p["constJobsPerMw"], mw * p["permJobsPerMw"]
    elif project == "SOLAR_DESALINATION":
        pv_mw_per_q = a["swroKwhPerM3"] / (24.0 * 1000.0 * cf_s)
        desal_q = budget / (a["desalCapexDzdPerM3Day"] + pv_mw_per_q * p["capexPerMw"])
        mw = desal_q * pv_mw_per_q
        cf = cf_s
        capex["desalination"] = desal_q * a["desalCapexDzdPerM3Day"]
        capex["pv"] = mw * p["capexPerMw"]
        water_m3 = desal_q * 365 * a["desalAvailability"]
        irrigated = water_m3 * a["desalAgriShare"] / a["dripM3PerHaYear"]
        land = mw * p["haPerMw"] + desal_q / 50_000
        opex = capex["desalination"] * p["desalOpexPct"] + capex["pv"] * p["opexPct"]
        const_jobs = desal_q / 1000 * p["constJobsPer1000M3"] + mw * p["constJobsPerMw"]
        perm_jobs = desal_q / 1000 * p["permJobsPer1000M3"] + mw * 0.3
    else:  # GREEN_DAM / FOREST_SHIELD — Barrage Vert AI fire-shield & reforestation
        fuel = geo["fuelLoad"]
        protectable_ha = 150_000.0 * max(fuel, 0.15)
        towers_needed = protectable_ha / a["fireTowerCoverageHa"]
        sensor_budget = min(budget * p["sensorShare"], towers_needed * a["fireTowerDzd"])
        pv_budget = budget * p["pvShare"]
        reforest_budget = budget - sensor_budget - pv_budget
        towers = sensor_budget / a["fireTowerDzd"]
        protected_ha = towers * a["fireTowerCoverageHa"]
        burn_prob = (0.002 + 0.025 * fire_struct**2) * fuel
        avoided_burn_ha = protected_ha * burn_prob * a["fireDetectionLossReduction"]
        fire_avoided_dzd = avoided_burn_ha * a["forestAssetDzdPerHa"]
        reforested = reforest_budget / p["reforestDzdPerHa"]
        mw = pv_budget / p["capexPerMw"]
        cf = cf_s
        crop_value = reforested * (a["agroforestryDzdPerHaYear"] + (a["steppeRestorationDzdPerHaYear"] if p["steppe"] else 0.0))
        extra_co2 = reforested * a["forestCo2TPerHaYear"] + avoided_burn_ha * a["burnedForestCo2TPerHa"]
        if p["steppe"]:
            irrigated = reforested * 0.25  # drip-established strips fed by solar pumping from hill reservoirs
            mobilised_m3 = irrigated * a["hillReservoirM3PerIrrigatedHa"]
        capex.update({"fireShieldSensors": sensor_budget, "pvMicrogrid": pv_budget, "reforestation": reforest_budget})
        land = reforested
        opex = budget * p["opexPct"]
        const_jobs = reforested / 6 + towers * 2 + mw * 10
        perm_jobs = reforested / 60 + towers * 0.5 + mw * 0.3

    annual_mwh = mw * 8760 * cf
    gas_m3 = annual_mwh * a["gasM3PerMwh"]
    gas_usd = gas_m3 * a["gasExportUsdPerM3"]
    co2 = annual_mwh * a["gridEmissionTPerMwh"] + extra_co2
    financial = annual_mwh * energy_value_per_mwh + water_m3 * a["waterValueDzdPerM3"] + crop_value + fire_avoided_dzd
    carbon_value = co2 * a["carbonShadowUsdPerT"] * a["dzdPerUsd"]
    net = financial - opex
    payback = budget / net if net > 0 else None
    return {
        "mw": mw, "cf": cf, "annualMwh": annual_mwh, "gasM3": gas_m3, "gasUsd": gas_usd, "co2": co2,
        "irrigated": irrigated, "reforested": reforested, "desalQ": desal_q, "land": land, "waterM3": water_m3,
        "financial": financial, "carbonValue": carbon_value, "opex": opex, "net": net, "payback": payback,
        "constJobs": const_jobs, "permJobs": perm_jobs, "capex": capex, "fireAvoided": fire_avoided_dzd,
        "forestCo2Mature": reforested * a["forestCo2TPerHaYear"], "extraCo2": extra_co2,
        "annualWaterM3": water_m3 + mobilised_m3,
    }


def rank_packages(scores: Mapping[str, Any], budget_dzd: float) -> list[dict[str, Any]]:
    """Impact-ROI ranking of every package for this location (eligible first)."""
    elig = _eligibility(scores)
    out = []
    for project in AUTO_PACKAGES:
        ok, suit = elig[project]
        e = _package_economics(project, budget_dzd, scores)
        fin_roi = e["net"] / budget_dzd
        impact_roi = (e["net"] + e["carbonValue"]) / budget_dzd * (0.5 + suit)
        out.append({
            "projectType": project, "packageName": PACKAGES[project]["name"], "eligible": ok,
            "suitability": round(suit, 3), "financialRoiPct": round(100 * fin_roi, 2), "impactRoiPct": round(100 * impact_roi, 2),
        })
    out.sort(key=lambda c: (not c["eligible"], -c["impactRoiPct"]))
    return out


def select_package(scores: Mapping[str, Any], budget_dzd: float) -> str:
    return rank_packages(scores, budget_dzd)[0]["projectType"]


# ---------------------------------------------------------------------------
# Trajectory
# ---------------------------------------------------------------------------
def build_projections(project: str, e: Mapping[str, Any], target_year: int) -> list[dict[str, Any]]:
    a = ASSUMPTIONS
    tech = PACKAGES[project]["tech"]
    degr = a["windDegradationPerYear"] if tech == "wind" and project != "HYBRID_WIND_SOLAR" else a["solarDegradationPerYear"]
    energy_value_per_mwh = a["gasM3PerMwh"] * a["gasExportUsdPerM3"] * a["dzdPerUsd"]
    non_energy_value = e["financial"] - e["annualMwh"] * energy_value_per_mwh  # water, crops, avoided wildfire losses
    rows: list[dict[str, Any]] = []
    co2 = energy = gas = savings = 0.0
    for year in range(PROJECTION_START_YEAR, PROJECTION_END_YEAR + 1):
        online = commissioning_fraction(year)
        aged = (1 - degr) ** max(0, year - 2027)
        mwh = e["annualMwh"] * online * aged
        forest_co2 = e["forestCo2Mature"] * forest_maturity(year)
        other_co2 = (e["extraCo2"] - e["forestCo2Mature"]) * online
        co2 += mwh * a["gridEmissionTPerMwh"] + forest_co2 + other_co2
        energy += mwh / 1000
        gas_m3 = mwh * a["gasM3PerMwh"]
        gas += gas_m3 / 1e6
        savings += (mwh * energy_value_per_mwh + non_energy_value * online - e["opex"] * online) / 1e9
        rows.append({
            "year": year,
            "annualEnergyGwh": round(mwh / 1000, 3),
            "cumulativeCo2Tons": int(round(co2)),
            "cumulativeEnergyGwh": round(energy, 3),
            "cumulativeGasSavedMillionM3": round(gas, 4),
            "cumulativeSavingsBillionDzd": round(savings, 4),
            "isTargetYear": year == target_year,
        })
    return rows


# ---------------------------------------------------------------------------
# Public entry point
# ---------------------------------------------------------------------------
def simulate(scores: Mapping[str, Any], budget_dzd: float, target_year: int = 2030, lang: str = "en",
             project_override: str | None = None) -> dict[str, Any]:
    """Run the DZD techno-economic simulation for one scored location.

    ``scores`` is the output of :func:`ai_engine.scoring.score_location`.
    """
    if not (PROJECTION_START_YEAR <= int(target_year) <= PROJECTION_END_YEAR):
        raise ValueError(f"targetYear must be within {PROJECTION_START_YEAR}–{PROJECTION_END_YEAR}")
    if not budget_dzd or budget_dzd <= 0 or not math.isfinite(budget_dzd):
        raise ValueError("budgetDzd must be a positive, finite amount of dinars")
    if project_override is not None and project_override not in PACKAGES:
        raise ValueError(f"Unknown project type {project_override!r}; expected one of {sorted(PACKAGES)}")
    lang = lang if lang in ("en", "fr", "ar") else "en"
    a = ASSUMPTIONS

    candidates = rank_packages(scores, budget_dzd)
    project = project_override or candidates[0]["projectType"]
    e = _package_economics(project, budget_dzd, scores)
    projections = build_projections(project, e, int(target_year))
    snapshot = next(r for r in projections if r["isTargetYear"])
    annual_mwh = e["annualMwh"]
    return {
        "budgetDzd": int(round(budget_dzd)),
        "budgetUsdEquivalent": int(round(budget_dzd / a["dzdPerUsd"])),
        "recommendedTech": TECH_LABELS[project][lang],
        "packageName": PACKAGES[project]["name"],
        "projectType": project,
        "tech": PACKAGES[project]["tech"],
        "autoSelected": project_override is None,
        "capacityMw": round(e["mw"], 3),
        "capacityFactor": round(e["cf"], 4),
        "annualEnergyGwh": round(annual_mwh / 1000, 3),
        "landHectares": round(e["land"], 1),
        "irrigatedHectares": round(e["irrigated"], 1),
        "reforestedHectares": round(e["reforested"], 1),
        "irrigatedOrReforestedHectares": round(e["irrigated"] + e["reforested"], 1),
        "desalinationM3PerDay": int(round(e["desalQ"])),
        "annualWaterM3": int(round(e["annualWaterM3"])),
        "homesPowered": int(round(annual_mwh / a["householdMwhPerYear"])),
        "jobsCreated": int(round(e["constJobs"] + e["permJobs"])),
        "constructionJobs": int(round(e["constJobs"])),
        "permanentJobs": int(round(e["permJobs"])),
        "annualCo2SavedTons": int(round(e["co2"])),
        "annualNaturalGasSavedM3": int(round(e["gasM3"])),
        "annualGasExportValueUsd": int(round(e["gasUsd"])),
        "annualOpexDzd": int(round(e["opex"])),
        "annualBenefitDzd": int(round(e["financial"])),
        "paybackYears": round(e["payback"], 1) if e["payback"] is not None else None,
        "capexBreakdownDzd": {k: int(round(v)) for k, v in e["capex"].items()},
        "candidates": candidates,
        "targetYearSnapshot": snapshot,
        "projections": projections,
    }

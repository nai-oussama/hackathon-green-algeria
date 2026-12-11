"""Multi-site comparison and 58-wilaya portfolio allocation."""

from __future__ import annotations

from functools import lru_cache
from typing import Any, Mapping

from . import advisor_texts as T
from .scoring import score_location
from .simulator import TECH_LABELS, _eligibility, rank_packages, simulate
from .wilaya_kb import WILAYAS, WILAYAS_BY_CODE, haversine_km, representative_telemetry

PRIORITIES: tuple[str, ...] = ("solar", "wind", "water", "reforestation", "balanced")
_SCORE_MARGIN = 2.0
_GAS_REL_MARGIN = 0.02


# ---------------------------------------------------------------------------
# compare_sites
# ---------------------------------------------------------------------------
def _winner(a: float, b: float, margin: float) -> str:
    if abs(a - b) < margin:
        return "tie"
    return "A" if a > b else "B"


def _site_view(analysis: Mapping[str, Any], lang: str) -> dict[str, Any]:
    """Normalise an ``analyze_site`` result or a backend ``AnalyzeResponse`` dict."""
    loc = analysis.get("location", {})
    scores = analysis["scores"]
    sim = analysis.get("simulation", {})
    lat = loc.get("lat", analysis.get("lat"))
    lon = loc.get("lon", analysis.get("lon"))
    code = loc.get("wilayaCode") or scores.get("geo", {}).get("wilayaCode")
    name = loc.get("name") or (WILAYAS_BY_CODE[code].name(lang) if code in WILAYAS_BY_CODE else f"{lat:.2f}, {lon:.2f}")
    project = sim.get("projectType")
    tech = TECH_LABELS[project][lang] if project in TECH_LABELS else sim.get("recommendedTech", "")
    return {
        "name": name, "lat": float(lat), "lon": float(lon), "tech": tech,
        "solar": scores["solar"], "wind": scores["wind"], "waterShield": scores["waterShield"],
        "wildfireSafety": 100 - scores["wildfireRisk"], "overall": scores["overallSustainability"],
        "gas": float(sim.get("annualNaturalGasSavedM3", 0)),
    }


def compare_sites(analysis_a: Mapping[str, Any], analysis_b: Mapping[str, Any], lang: str = "en") -> dict[str, Any]:
    """Compare two analysed locations across Solar, Wind, Water Shield, Wildfire Safety and Gas Savings.

    Water Shield is an urgency/impact score: the site where water-shield tech has more impact wins.
    """
    lang = lang if lang in T.COMPARE else "en"
    a, b = _site_view(analysis_a, lang), _site_view(analysis_b, lang)
    labels = T.COMPARE[lang]["labels"]
    gas_margin = max(1.0, _GAS_REL_MARGIN * max(a["gas"], b["gas"]))
    categories = []
    for key in ("solar", "wind", "waterShield", "wildfireSafety", "gasSavings"):
        va, vb = (a["gas"], b["gas"]) if key == "gasSavings" else (a[key], b[key])
        categories.append({"category": key, "label": labels[key], "valueA": va, "valueB": vb,
                           "winner": _winner(va, vb, gas_margin if key == "gasSavings" else _SCORE_MARGIN)})
    wins_a = sum(c["winner"] == "A" for c in categories)
    wins_b = sum(c["winner"] == "B" for c in categories)
    if wins_a != wins_b:
        overall = "A" if wins_a > wins_b else "B"
    else:
        overall = _winner(a["overall"], b["overall"], 1.0)

    tpl = T.COMPARE[lang]
    if overall == "tie":
        recommendation = tpl["tie"].format(nameA=a["name"], nameB=b["name"], scoreA=a["overall"], scoreB=b["overall"], techA=a["tech"], techB=b["tech"])
    else:
        w, l_ = (a, b) if overall == "A" else (b, a)
        recommendation = tpl["rec"].format(
            winnerName=w["name"], loserName=l_["name"], winnerScore=w["overall"], loserScore=l_["overall"],
            winnerTech=w["tech"], loserTech=l_["tech"], winsW=wins_a if overall == "A" else wins_b,
        )
    by_key = {c["category"]: c["winner"] for c in categories}
    return {
        "solarWinner": by_key["solar"],
        "windWinner": by_key["wind"],
        "waterWinner": by_key["waterShield"],
        "saferSite": by_key["wildfireSafety"],
        "gasWinner": by_key["gasSavings"],
        "overallWinner": overall,
        "distanceKm": round(haversine_km(a["lat"], a["lon"], b["lat"], b["lon"]), 1),
        "categories": categories,
        "winsA": wins_a,
        "winsB": wins_b,
        "recommendation": recommendation,
        "lang": lang,
    }


# ---------------------------------------------------------------------------
# rank_best_wilayas
# ---------------------------------------------------------------------------
@lru_cache(maxsize=64)
def _wilaya_scores(code: str) -> dict[str, Any]:
    t = representative_telemetry(code, "annual")
    t["liveTelemetry"] = False
    return score_location(t, code)


def _priority_package(priority: str, scores: Mapping[str, Any], budget: float) -> str | None:
    elig = _eligibility(scores)
    ranked = [c for c in rank_packages(scores, budget) if c["eligible"]]
    best = {c["projectType"]: c for c in ranked}
    if priority == "balanced":
        return ranked[0]["projectType"]
    if priority == "solar":
        options = [p for p in ("SOLAR_FARM", "AGRIVOLTAICS") if p in best]
        return max(options, key=lambda p: best[p]["impactRoiPct"])
    if priority == "wind":
        return "HYBRID_WIND_SOLAR" if elig["HYBRID_WIND_SOLAR"][0] else ("WIND_FARM" if elig["WIND_FARM"][0] else None)
    if priority == "water":
        options = [p for p in ("SOLAR_DESALINATION", "AGRIVOLTAICS", "GREEN_DAM") if p in best]
        return max(options, key=lambda p: best[p]["impactRoiPct"]) if options else None
    options = [p for p in ("FOREST_SHIELD", "GREEN_DAM") if p in best]  # reforestation
    return max(options, key=lambda p: best[p]["impactRoiPct"]) if options else None


def _normalise(values: list[float]) -> list[float]:
    lo, hi = min(values), max(values)
    return [0.5 if hi - lo < 1e-12 else (v - lo) / (hi - lo) for v in values]


def rank_best_wilayas(budget_dzd: float, priority: str = "balanced", top_k: int = 5, lang: str = "en") -> dict[str, Any]:
    """Evaluate representative climate profiles of all 58 wilayas and allocate ``budget_dzd`` across the top-k.

    The national budget is split across the selected wilayas in proportion to their priority score,
    and each allocation is re-simulated so the returned impacts add up to the portfolio totals.
    """
    if priority not in PRIORITIES:
        raise ValueError(f"priority must be one of {PRIORITIES}")
    if not budget_dzd or budget_dzd <= 0:
        raise ValueError("budget_dzd must be positive")
    top_k = max(1, min(int(top_k), len(WILAYAS)))
    lang = lang if lang in T.COMPARE else "en"

    rows: list[dict[str, Any]] = []
    for w in WILAYAS:
        scores = _wilaya_scores(w.code)
        project = _priority_package(priority, scores, budget_dzd)
        if project is None:
            continue
        sim = simulate(scores, budget_dzd, 2030, lang, project)
        if priority == "solar":
            primary, impact = scores["solar"], sim["annualEnergyGwh"]
        elif priority == "wind":
            primary, impact = scores["wind"], sim["annualEnergyGwh"]
        elif priority == "water":
            primary = scores["structuralWaterStress"]
            impact = sim["annualWaterM3"]
        elif priority == "reforestation":
            primary = 0.6 * scores["structuralWildfireRisk"] + 0.4 * scores["structuralWaterStress"]
            impact = sim["annualCo2SavedTons"] + sim["reforestedHectares"]
        else:
            primary = scores["overallSustainability"]
            impact = next(c["impactRoiPct"] for c in sim["candidates"] if c["projectType"] == project)
        rows.append({"w": w, "scores": scores, "project": project, "primary": float(primary), "impact": float(impact)})

    w_primary = 0.7 if priority == "water" else 0.6  # water: urgency first, deliverable m³ second
    for row, n in zip(rows, _normalise([r["impact"] for r in rows])):
        row["priorityScore"] = round(w_primary * row["primary"] + 100.0 * (1 - w_primary) * n, 2)
    rows.sort(key=lambda r: (-r["priorityScore"], r["w"].code))
    chosen = rows[:top_k]
    weight_sum = sum(r["priorityScore"] for r in chosen) or 1.0

    ranking: list[dict[str, Any]] = []
    totals = {"capacityMw": 0.0, "annualEnergyGwh": 0.0, "annualCo2SavedTons": 0.0, "annualNaturalGasSavedM3": 0.0,
              "jobsCreated": 0.0, "irrigatedOrReforestedHectares": 0.0, "desalinationM3PerDay": 0.0, "allocatedBudgetDzd": 0.0}
    allocated_total = 0
    for i, r in enumerate(chosen):
        w, s = r["w"], r["scores"]
        alloc = int(round(budget_dzd * r["priorityScore"] / weight_sum)) if i < len(chosen) - 1 else int(round(budget_dzd)) - allocated_total
        allocated_total += alloc
        sim = simulate(s, alloc, 2030, lang, r["project"])
        driver_val = {"solar": s["solar"], "wind": s["wind"], "water": s["structuralWaterStress"],
                      "reforestation": s["structuralWildfireRisk"], "balanced": s["overallSustainability"]}[priority]
        rationale = T.PORTFOLIO_RATIONALE[lang].format(
            name=w.name(lang), pkg=TECH_LABELS[r["project"]][lang], driver=T.PORTFOLIO_DRIVERS[priority][lang].format(v=driver_val))
        ranking.append({
            "rank": i + 1,
            "wilayaCode": w.code, "wilayaName": w.name_en, "wilayaNameFr": w.name_fr, "wilayaNameAr": w.name_ar,
            "ecoZone": w.climate_zone, "lat": w.lat, "lon": w.lon,
            "priorityScore": r["priorityScore"],
            "projectType": r["project"], "packageName": sim["packageName"],
            "allocatedBudgetDzd": alloc,
            "capacityMw": sim["capacityMw"], "annualEnergyGwh": sim["annualEnergyGwh"],
            "irrigatedOrReforestedHectares": sim["irrigatedOrReforestedHectares"], "desalinationM3PerDay": sim["desalinationM3PerDay"],
            "annualCo2SavedTons": sim["annualCo2SavedTons"], "annualNaturalGasSavedM3": sim["annualNaturalGasSavedM3"],
            "jobsCreated": sim["jobsCreated"], "paybackYears": sim["paybackYears"],
            "scores": {k: s[k] for k in ("solar", "wind", "waterShield", "wildfireRisk", "hydrogenScore", "overallSustainability",
                                         "structuralWildfireRisk", "structuralWaterStress")},
            "rationale": rationale,
        })
        for k in totals:
            totals[k] += alloc if k == "allocatedBudgetDzd" else sim[k]
    return {
        "budgetDzd": int(round(budget_dzd)),
        "priority": priority,
        "topK": top_k,
        "evaluatedWilayas": len(rows),
        "totals": {k: round(v, 3) for k, v in totals.items()},
        "ranking": ranking,
    }

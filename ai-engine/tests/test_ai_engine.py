"""Test-suite for the Algeria GreenOS AI engine (offline: no test touches the network)."""

from __future__ import annotations

import asyncio
import json
import re
import time

import httpx
import pytest
from pydantic import ValidationError

import ai_engine
from ai_engine import advisor, advisor_texts
from ai_engine.optimizer import compare_sites, rank_best_wilayas
from ai_engine.pipeline import analyze_site, analyze_site_async
from ai_engine.schemas import ActionPlan, Comparison, Portfolio, ScoreBreakdown, ScoreResult, Simulation, Telemetry
from ai_engine.scoring import (
    air_density,
    pv_thermal_derate_pct,
    score_location,
    solar_yield_index,
    wind_capacity_factor,
    wind_power_density,
)
from ai_engine.simulator import ASSUMPTIONS, PACKAGES, commissioning_fraction, simulate
from ai_engine.wilaya_kb import (
    AGRIVOLTAIC_ZONES,
    CLIMATE_ZONES,
    WILAYAS,
    coast_distance_km,
    get_wilaya,
    nearest_wilaya,
    representative_telemetry,
)

DEMO = {"Adrar": "01", "Algiers": "16", "Tizi Ouzou": "15", "Ghardaia": "47", "Biskra": "07"}
ARABIC = re.compile(r"[؀-ۿ]")


@pytest.fixture(autouse=True)
def _no_llm_keys(monkeypatch):
    """Keep every test offline and deterministic unless it opts in explicitly."""
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    advisor._CACHE.clear()
    yield
    advisor._CACHE.clear()


def tele(code: str, season: str = "annual", **overrides) -> dict:
    t = representative_telemetry(code, season)  # type: ignore[arg-type]
    t.update(overrides)
    return t


def scored(code: str, season: str = "annual", **overrides) -> dict:
    return score_location(tele(code, season, **overrides))


# ---------------------------------------------------------------------------
# Knowledge base
# ---------------------------------------------------------------------------
class TestKnowledgeBase:
    def test_58_wilayas_with_sequential_codes(self):
        assert len(WILAYAS) == 58
        assert [w.code for w in WILAYAS] == [f"{i:02d}" for i in range(1, 59)]

    def test_fields_are_complete_and_plausible(self):
        for w in WILAYAS:
            assert w.name_en and w.name_fr and ARABIC.search(w.name_ar)
            assert w.climate_zone in CLIMATE_ZONES
            assert w.grid_tier in ("rin_backbone", "rin_regional", "piat", "sktm")
            assert 18.8 <= w.lat <= 37.3 and -8.8 <= w.lon <= 12.1
            assert 0.0 <= w.fuel_load <= 1.0
            assert 12.0 <= w.ghi_annual_mj <= 28.0
            assert set(w.flagship) == {"en", "fr", "ar"} and ARABIC.search(w.flagship["ar"])
            assert w.infrastructure

    def test_lookup_by_code_and_multilingual_name(self):
        assert get_wilaya("1").name_en == "Adrar"
        assert get_wilaya("ghardaïa").code == "47"
        assert get_wilaya("Alger").code == "16"
        assert get_wilaya("تيزي وزو").code == "15"
        with pytest.raises(KeyError):
            get_wilaya("Atlantis")

    def test_nearest_wilaya_of_each_seat_is_itself(self):
        for w in WILAYAS:
            assert nearest_wilaya(*w.centroid)[0].code == w.code

    def test_coast_distance(self):
        assert coast_distance_km(36.7538, 3.0588) < 10      # Algiers
        assert coast_distance_km(27.8743, -0.2939) > 750     # Adrar (~820 km to the Ghazaouet coast)

    def test_key_zones(self):
        assert get_wilaya("Adrar").climate_zone == "deep_sahara"
        assert get_wilaya("Biskra").climate_zone == "saharan_oasis"
        assert get_wilaya("Djelfa").climate_zone == "high_plateaus"
        assert {"07", "39", "47", "30", "09"} <= AGRIVOLTAIC_ZONES


# ---------------------------------------------------------------------------
# Telemetry schema
# ---------------------------------------------------------------------------
class TestTelemetry:
    def test_backend_aliases_and_extra_keys(self):
        t = Telemetry.model_validate({
            "lat": 36.75, "lon": 3.05, "tempMaxC": 18, "tempMinC": 9, "solarRadiationMj": 10, "windSpeed100mKmh": 19,
            "humidityPct": 72, "precipitationMm": 18.6, "evapotranspirationMm": 5.4, "soilMoisture": 0.3, "forecastDays": 3,
            "source": "Open-Meteo Live", "nasaClimatology": None,
        })
        assert t.et0EvapotranspirationMm == 5.4 and t.windowDays == 3

    @pytest.mark.parametrize("bad", [
        {"lat": 45.0}, {"lon": 20.0}, {"humidityPct": 120}, {"precipitationMm": -1}, {"soilMoisture": 0.9},
        {"tempMinC": 40.0, "tempMaxC": 30.0},
    ])
    def test_invalid_inputs_rejected(self, bad):
        with pytest.raises(ValidationError):
            Telemetry.model_validate(tele("16", **bad))


# ---------------------------------------------------------------------------
# Physics building blocks
# ---------------------------------------------------------------------------
class TestPhysics:
    def test_solar_logistic_bounds_and_monotonic(self):
        assert solar_yield_index(12) == pytest.approx(0.0, abs=1e-9)
        assert solar_yield_index(28) == pytest.approx(100.0, abs=1e-9)
        values = [solar_yield_index(g) for g in range(12, 29)]
        assert all(b > a for a, b in zip(values, values[1:]))
        assert solar_yield_index(8) == 0 and solar_yield_index(35) == 100

    def test_pv_thermal_derating(self):
        assert pv_thermal_derate_pct(25) == 0
        assert pv_thermal_derate_pct(35) == pytest.approx(4.2)
        below = pv_thermal_derate_pct(42) - pv_thermal_derate_pct(41)
        above = pv_thermal_derate_pct(46) - pv_thermal_derate_pct(45)
        assert above > below  # steeper above 42 °C

    def test_air_density(self):
        assert air_density(15, 0) == pytest.approx(1.225, abs=0.005)
        assert air_density(40, 0) < air_density(15, 0)
        assert air_density(15, 1300) < air_density(15, 0)

    def test_wind_power_density_cube_law(self):
        assert wind_power_density(10, 1.2) / wind_power_density(5, 1.2) == pytest.approx(8.0)
        assert wind_power_density(5, 1.225, 2.0) == pytest.approx(0.5 * 1.225 * 1.91 * 125, rel=0.01)

    def test_wind_capacity_factor_monotonic_and_bounded(self):
        cfs = [wind_capacity_factor(v) for v in (3, 5, 7, 9)]
        assert all(b > a for a, b in zip(cfs, cfs[1:]))
        assert 0 < cfs[0] and cfs[-1] < 0.65


# ---------------------------------------------------------------------------
# Scoring engine
# ---------------------------------------------------------------------------
class TestScoring:
    @pytest.mark.parametrize("season", ["annual", "summer"])
    def test_all_wilayas_produce_valid_integer_scores(self, season):
        for w in WILAYAS:
            r = scored(w.code, season)
            ScoreResult.model_validate(r)
            for k in ("solar", "wind", "waterShield", "wildfireRisk", "hydrogenScore", "overallSustainability"):
                assert isinstance(r[k], int) and 0 <= r[k] <= 100
            assert r["water"] == r["waterShield"] and r["fire"] == r["wildfireRisk"]

    def test_breakdown_is_explainable(self):
        r = scored("07")
        ScoreBreakdown.model_validate(r["scoreBreakdown"])
        for f in r["scoreBreakdown"].values():
            assert 0 <= f["confidence"] <= 1
            assert f["dominantDriver"] and f["adjustmentReason"] and f["rawMetricUnit"]
            assert f["score"] == pytest.approx(min(100, max(0, f["baseScore"] + f["climateAdjustment"])), abs=1)

    def test_agrivoltaic_bonus_only_in_oasis_and_mitidja(self):
        biskra = scored("07")["scoreBreakdown"]["solar"]["subFactors"]
        assert 8 <= biskra["agrivoltaicBonus"] <= 14 and 25 <= biskra["et0ReductionPct"] <= 35
        assert scored("09")["scoreBreakdown"]["solar"]["subFactors"]["agrivoltaicBonus"] >= 8  # Mitidja (Blida)
        assert scored("01")["scoreBreakdown"]["solar"]["subFactors"]["agrivoltaicBonus"] == 0

    def test_heat_reduces_solar(self):
        cool = scored("01", tempMaxC=25, tempMinC=12)["solar"]
        hot = scored("01", tempMaxC=48, tempMinC=30)["solar"]
        assert hot < cool

    def test_wind_corridors_and_ordering(self):
        adrar, tizi = scored("01"), scored("15")
        assert adrar["wind"] > 70 > tizi["wind"]
        assert adrar["scoreBreakdown"]["wind"]["subFactors"]["corridorBonus"] > 0
        assert tizi["scoreBreakdown"]["wind"]["subFactors"]["corridorBonus"] == 0

    def test_water_shield_urgency_and_interventions(self):
        assert scored("01")["waterShield"] > scored("16")["waterShield"]
        assert scored("16")["waterIntervention"] == "SOLAR_RO_DESALINATION"
        assert scored("47")["waterIntervention"] == "SOLAR_AQUIFER_DRIP"
        assert scored("17")["waterIntervention"] == "HILL_RESERVOIRS_REUSE"
        wet = scored("16", precipitationMm=20, soilMoisture=0.4, humidityPct=90)["waterShield"]
        dry = scored("16", precipitationMm=0, soilMoisture=0.05, humidityPct=20)["waterShield"]
        assert dry > wet

    def test_wildfire_forest_vs_desert_under_identical_weather(self):
        weather = {"tempMaxC": 44, "tempMinC": 26, "humidityPct": 15, "windSpeed100mKmh": 45, "precipitationMm": 0, "soilMoisture": 0.04}
        forest = scored("15", "summer", **weather)
        desert = scored("01", "summer", **weather)
        assert forest["wildfireRisk"] >= 80
        assert desert["wildfireRisk"] < 30
        assert desert["scoreBreakdown"]["wildfireRisk"]["dominantDriver"] == "fuelLimited"
        assert desert["scoreBreakdown"]["wildfireRisk"]["subFactors"]["heatStressIndex"] > 70

    def test_hydrogen_combines_resource_and_logistics(self):
        b = scored("01")["scoreBreakdown"]["hydrogenScore"]["subFactors"]
        assert b["hybridCapacityFactor"] > b["solarCapacityFactor"] and b["hybridCapacityFactor"] > b["windCapacityFactor"]
        assert scored("21")["geo"]["nearestExportHub"] == "Skikda"
        assert scored("01")["hydrogenScore"] > scored("56")["hydrogenScore"]  # Djanet: weak wind, isolated, remote

    def test_forced_wilaya_code(self):
        r = score_location(tele("16"), wilaya_code="35")
        assert r["geo"]["wilayaCode"] == "35"


# ---------------------------------------------------------------------------
# Simulator
# ---------------------------------------------------------------------------
class TestSimulator:
    @pytest.mark.parametrize("project,capex", [("SOLAR_FARM", 110e6), ("WIND_FARM", 145e6), ("AGRIVOLTAICS", 135e6)])
    def test_capex_per_mw(self, project, capex):
        sim = simulate(scored("47"), 1e9, 2030, "en", project)
        assert sim["capacityMw"] == pytest.approx(1e9 / capex, rel=1e-3)

    def test_physical_conversions(self):
        sim = simulate(scored("01"), 1e9, 2030, "en", "SOLAR_FARM")
        mwh = sim["annualEnergyGwh"] * 1000
        assert sim["homesPowered"] == pytest.approx(mwh / 4.2, rel=1e-3)
        assert sim["annualCo2SavedTons"] == pytest.approx(mwh * 0.58, rel=1e-3)
        assert sim["annualNaturalGasSavedM3"] == pytest.approx(mwh * 235, rel=1e-3)
        assert sim["annualGasExportValueUsd"] == pytest.approx(sim["annualNaturalGasSavedM3"] * ASSUMPTIONS["gasExportUsdPerM3"], rel=1e-3)
        assert 3 < sim["paybackYears"] < 15
        assert 0.18 < sim["capacityFactor"] < 0.32

    def test_linear_budget_scaling_10m_to_5b(self):
        small = simulate(scored("47"), 10_000_000, 2030, "en", "SOLAR_FARM")
        large = simulate(scored("47"), 5_000_000_000, 2030, "en", "SOLAR_FARM")
        assert large["capacityMw"] / small["capacityMw"] == pytest.approx(500, rel=1e-3)
        assert small["paybackYears"] == large["paybackYears"]

    def test_projections_s_curve(self):
        sim = simulate(scored("01"), 5e8, 2031, "en", "SOLAR_FARM")
        rows = sim["projections"]
        assert [r["year"] for r in rows] == list(range(2026, 2036))
        assert sum(r["isTargetYear"] for r in rows) == 1 and sim["targetYearSnapshot"]["year"] == 2031
        annual = [r["annualEnergyGwh"] for r in rows]
        assert annual[0] < annual[1] < annual[2]          # 2026–2027 commissioning ramp
        assert annual[9] < annual[3]                      # 0.5 %/yr degradation after commissioning
        assert annual[5] / annual[4] == pytest.approx(0.995, abs=0.001)  # fully commissioned: pure degradation
        for key in ("cumulativeCo2Tons", "cumulativeEnergyGwh", "cumulativeGasSavedMillionM3", "cumulativeSavingsBillionDzd"):
            vals = [r[key] for r in rows]
            assert all(b >= a for a, b in zip(vals, vals[1:])), key
        assert commissioning_fraction(2026) < 0.3 and commissioning_fraction(2028) > 0.95

    def test_auto_selection_for_demo_sites(self):
        expected = {"01": "HYBRID_WIND_SOLAR", "16": "SOLAR_DESALINATION", "15": "FOREST_SHIELD", "47": "AGRIVOLTAICS", "07": "AGRIVOLTAICS"}
        for code, project in expected.items():
            sim = simulate(scored(code), 5e8)
            assert sim["projectType"] == project and sim["autoSelected"], code
            Simulation.model_validate(sim)

    def test_package_specific_outputs(self):
        desal = simulate(scored("16"), 5e8, 2030, "en", "SOLAR_DESALINATION")
        assert desal["desalinationM3PerDay"] > 0 and desal["irrigatedHectares"] > 0 and desal["annualWaterM3"] > 0
        forest = simulate(scored("15"), 5e8, 2030, "en", "FOREST_SHIELD")
        assert forest["reforestedHectares"] > 0 and forest["capexBreakdownDzd"]["fireShieldSensors"] > 0
        assert sum(forest["capexBreakdownDzd"].values()) == pytest.approx(5e8, rel=1e-6)
        agri = simulate(scored("07"), 5e8, 2030, "en", "AGRIVOLTAICS")
        assert agri["irrigatedOrReforestedHectares"] == pytest.approx(agri["irrigatedHectares"])

    def test_every_package_runs_everywhere(self):
        for code in ("01", "16", "17", "47"):
            s = scored(code)
            for project in PACKAGES:
                Simulation.model_validate(simulate(s, 2e8, 2035, "ar", project))

    @pytest.mark.parametrize("kwargs", [{"target_year": 2025}, {"target_year": 2036}, {"budget_dzd": 0}, {"budget_dzd": -5},
                                        {"project_override": "NUCLEAR"}])
    def test_invalid_simulation_inputs(self, kwargs):
        args = {"scores": scored("16"), "budget_dzd": 5e8, "target_year": 2030, "lang": "en"} | kwargs
        with pytest.raises(ValueError):
            simulate(**args)


# ---------------------------------------------------------------------------
# Advisor
# ---------------------------------------------------------------------------
INSTITUTIONS = ("Sonelgaz", "CEREFE", "Forêts", "Forests", "ANRH", "AEC", "Protection Civile", "APRUE", "DSA", "سونلغاز",
                "الغابات", "الموارد المائية", "الشركة الجزائرية للطاقة", "الحماية المدنية", "المصالح الفلاحية", "APRUE")


class TestAdvisor:
    @pytest.mark.parametrize("lang", ["en", "fr", "ar"])
    @pytest.mark.parametrize("project", list(PACKAGES))
    def test_deterministic_plans_every_package_and_language(self, project, lang):
        s = scored("16")
        sim = simulate(s, 5e8, 2030, lang, project)
        plan = advisor.build_deterministic_plan(s, sim, lang)
        ActionPlan.model_validate(plan)
        assert [st["stepNumber"] for st in plan["steps"]] == [1, 2, 3]
        text = json.dumps(plan, ensure_ascii=False)
        assert "{" not in plan["summary"] and "}" not in plan["title"]
        assert not re.search(r"\{[a-zA-Z]+\}", text)
        assert any(i in plan["primaryAgency"] for i in INSTITUTIONS)
        if lang == "ar":
            letters = [c for c in plan["summary"] if c.isalpha()]
            assert sum(bool(ARABIC.match(c)) for c in letters) / len(letters) > 0.85
        if lang == "fr":
            assert re.search(r"[éèàçê]", plan["summary"])

    def test_plans_are_context_aware(self):
        tizi = analyze_site(tele("15", "summer"), lang="en")["actionPlan"]
        adrar = analyze_site(tele("01"), lang="en")["actionPlan"]
        assert "Protection Civile" in tizi["primaryAgency"]
        assert any(c["id"] == "protectionCivile" and c["tone"] in ("warning", "alert") for c in tizi["localContext"])
        assert any(c["id"] == "hydrogen" for c in adrar["localContext"])
        assert tizi["title"] != adrar["title"]

    def test_deterministic_latency_under_2ms(self):
        s = scored("47")
        sim = simulate(s, 5e8)
        for lang in ("en", "fr", "ar"):
            advisor.build_deterministic_plan(s, sim, lang)
        started = time.perf_counter()
        for _ in range(100):
            advisor.build_deterministic_plan(s, sim, "ar")
        assert (time.perf_counter() - started) / 100 * 1000 < 2.0

    def test_no_key_means_deterministic(self):
        assert advisor.llm_provider() is None
        s = scored("07")
        plan = advisor.generate_action_plan(s, simulate(s, 5e8), "fr")
        assert plan["generator"] == "deterministic"

    def test_parse_llm_json(self):
        good = 'Sure! ```json\n{"summary": "A 3.7 MW agrivoltaic grid in Biskra frees 1,625,379 m3 of gas a year.", "executiveInsights": ["Payback 5.9 years at export parity."]}\n```'
        assert advisor.parse_llm_json(good)["executiveInsights"] == ["Payback 5.9 years at export parity."]
        for bad in ("no json", '{"summary": "too short", "executiveInsights": []}', '{"summary": 3}'):
            with pytest.raises((ValueError, json.JSONDecodeError)):
                advisor.parse_llm_json(bad)


def _llm_answer(provider: str) -> dict:
    body = json.dumps({
        "summary": "Biskra can host a 3.70 MW agrivoltaic oasis grid that frees 1,625,379 m³ of natural gas every year for export.",
        "executiveInsights": ["Payback 5.9 years.", "28 ha irrigated with AI drip.", "Sonelgaz grid export from day one."],
    })
    if provider == "anthropic":
        return {"content": [{"type": "text", "text": body}]}
    return {"candidates": [{"content": {"parts": [{"text": body}]}}]}


class TestLlmMode:
    def _inputs(self):
        s = scored("07")
        return s, simulate(s, 5e8)

    @pytest.mark.parametrize("provider,env", [("anthropic", "ANTHROPIC_API_KEY"), ("gemini", "GEMINI_API_KEY")])
    def test_successful_enrichment(self, monkeypatch, provider, env):
        monkeypatch.setenv(env, "test-key")
        seen = {}

        def handler(request: httpx.Request) -> httpx.Response:
            seen["url"] = str(request.url)
            seen["prompt"] = request.content.decode()
            return httpx.Response(200, json=_llm_answer(provider))

        s, sim = self._inputs()
        plan = advisor.generate_action_plan(s, sim, "en", transport=httpx.MockTransport(handler))
        assert plan["generator"] == f"{provider}-enriched"
        assert "3.70 MW" in plan["summary"] and len(plan["executiveInsights"]) == 3
        assert ("anthropic.com" if provider == "anthropic" else "googleapis.com") in seen["url"]
        assert str(sim["annualNaturalGasSavedM3"]) in seen["prompt"]  # exact numbers are passed to the model
        ActionPlan.model_validate(plan)

    @pytest.mark.parametrize("response", [
        httpx.Response(429, json={"error": "rate_limited"}),
        httpx.Response(500, text="boom"),
        httpx.Response(200, json={"content": [{"type": "text", "text": "not json at all"}]}),
    ])
    def test_errors_fall_back(self, monkeypatch, response):
        monkeypatch.setenv("ANTHROPIC_API_KEY", "test-key")
        s, sim = self._inputs()
        plan = advisor.generate_action_plan(s, sim, "ar", transport=httpx.MockTransport(lambda r: response))
        assert plan["generator"] == "deterministic" and ARABIC.search(plan["summary"])

    def test_network_exception_falls_back(self, monkeypatch):
        monkeypatch.setenv("GEMINI_API_KEY", "test-key")

        def boom(request):
            raise httpx.ConnectError("offline", request=request)

        s, sim = self._inputs()
        assert advisor.generate_action_plan(s, sim, "fr", transport=httpx.MockTransport(boom))["generator"] == "deterministic"

    def test_strict_timeout_sync(self, monkeypatch):
        monkeypatch.setenv("ANTHROPIC_API_KEY", "test-key")

        def slow(request):
            time.sleep(1.5)
            return httpx.Response(200, json=_llm_answer("anthropic"))

        s, sim = self._inputs()
        started = time.perf_counter()
        plan = advisor.generate_action_plan(s, sim, "en", timeout_s=0.3, transport=httpx.MockTransport(slow))
        assert time.perf_counter() - started < 0.8
        assert plan["generator"] == "deterministic"

    def test_async_success_and_timeout(self, monkeypatch):
        monkeypatch.setenv("ANTHROPIC_API_KEY", "test-key")

        async def fast(request):
            return httpx.Response(200, json=_llm_answer("anthropic"))

        async def slow(request):
            await asyncio.sleep(2)
            return httpx.Response(200, json=_llm_answer("anthropic"))

        async def run():
            async with httpx.AsyncClient(transport=httpx.MockTransport(fast)) as c:
                ok = await analyze_site_async(tele("07"), client=c)
            advisor._CACHE.clear()
            async with httpx.AsyncClient(transport=httpx.MockTransport(slow)) as c:
                started = time.perf_counter()
                plan = await advisor.generate_action_plan_async(*self._inputs(), "en", client=c, timeout_s=0.3)
                elapsed = time.perf_counter() - started
            return ok, plan, elapsed

        ok, plan, elapsed = asyncio.run(run())
        assert ok["actionPlan"]["generator"] == "anthropic-enriched"
        assert plan["generator"] == "deterministic" and elapsed < 0.8

    def test_cache_reuses_enrichment(self, monkeypatch):
        monkeypatch.setenv("ANTHROPIC_API_KEY", "test-key")
        calls = {"n": 0}

        def handler(request):
            calls["n"] += 1
            return httpx.Response(200, json=_llm_answer("anthropic"))

        s, sim = self._inputs()
        for _ in range(3):
            assert advisor.generate_action_plan(s, sim, "en", transport=httpx.MockTransport(handler))["generator"] == "anthropic-enriched"
        assert calls["n"] == 1


# ---------------------------------------------------------------------------
# Optimizer
# ---------------------------------------------------------------------------
class TestOptimizer:
    def test_compare_sites(self):
        a = analyze_site(tele("01"), lang="en")
        b = analyze_site(tele("15", "summer"), lang="en")
        c = compare_sites(a, b, "en")
        Comparison.model_validate(c)
        assert c["solarWinner"] == "A" and c["windWinner"] == "A" and c["saferSite"] == "A"
        assert c["overallWinner"] == "A" and "Adrar" in c["recommendation"]
        assert c["distanceKm"] > 900
        swapped = compare_sites(b, a, "en")
        assert swapped["overallWinner"] == "B" and swapped["winsB"] == c["winsA"]

    @pytest.mark.parametrize("lang", ["en", "fr", "ar"])
    def test_compare_localised_and_tie(self, lang):
        a = analyze_site(tele("47"), lang=lang)
        c = compare_sites(a, a, lang)
        assert c["overallWinner"] == "tie" and all(cat["winner"] == "tie" for cat in c["categories"])
        assert c["distanceKm"] == 0
        if lang == "ar":
            assert ARABIC.search(c["recommendation"])

    def test_compare_accepts_backend_shape(self):
        a = analyze_site(tele("16"))
        backend_like = {"lat": 36.75, "lon": 3.06, "location": {"name": "Alger", "lat": 36.75, "lon": 3.06, "wilayaCode": "16"},
                        "scores": {k: a["scores"][k] for k in ("solar", "wind", "waterShield", "wildfireRisk", "overallSustainability")},
                        "simulation": {"projectType": "SOLAR_DESALINATION", "annualNaturalGasSavedM3": 5}}
        assert compare_sites(backend_like, a, "fr")["lang"] == "fr"

    @pytest.mark.parametrize("priority", ["solar", "wind", "water", "reforestation", "balanced"])
    def test_rank_best_wilayas(self, priority):
        pf = rank_best_wilayas(5_000_000_000, priority, 5)
        Portfolio.model_validate(pf)
        assert len(pf["ranking"]) == 5 and pf["evaluatedWilayas"] <= 58
        assert sum(r["allocatedBudgetDzd"] for r in pf["ranking"]) == 5_000_000_000
        scores = [r["priorityScore"] for r in pf["ranking"]]
        assert scores == sorted(scores, reverse=True)
        assert len({r["wilayaCode"] for r in pf["ranking"]}) == 5

    def test_rank_expectations(self):
        assert rank_best_wilayas(5e9, "wind", 3)["ranking"][0]["wilayaCode"] == "01"
        assert all(r["ecoZone"] in ("deep_sahara", "saharan_oasis") for r in rank_best_wilayas(5e9, "solar", 5)["ranking"])
        assert all(r["projectType"] in ("FOREST_SHIELD", "GREEN_DAM") for r in rank_best_wilayas(5e9, "reforestation", 5)["ranking"])

    def test_rank_edge_cases(self):
        assert len(rank_best_wilayas(1e9, "balanced", 500)["ranking"]) == 58
        assert len(rank_best_wilayas(1e9, "balanced", 0)["ranking"]) == 1
        with pytest.raises(ValueError):
            rank_best_wilayas(1e9, "nuclear")
        with pytest.raises(ValueError):
            rank_best_wilayas(0)


# ---------------------------------------------------------------------------
# Pipeline & performance
# ---------------------------------------------------------------------------
class TestPipeline:
    def test_distinct_results_for_demo_sites(self):
        results = {n: analyze_site(tele(c), 5e8, 2030, "en") for n, c in DEMO.items()}
        assert len({r["actionPlan"]["title"] for r in results.values()}) == 5
        assert len({r["simulation"]["projectType"] for r in results.values()}) >= 4
        assert len({(r["scores"]["solar"], r["scores"]["wind"], r["scores"]["waterShield"]) for r in results.values()}) == 5

    def test_under_10ms_per_location(self):
        for code in DEMO.values():
            analyze_site(tele(code))  # warm caches
        for code in DEMO.values():
            started = time.perf_counter()
            for lang in ("en", "fr", "ar"):
                analyze_site(tele(code), lang=lang)
            assert (time.perf_counter() - started) / 3 * 1000 < 10

    def test_public_api(self):
        assert ai_engine.__version__ and callable(ai_engine.analyze_site) and len(ai_engine.WILAYAS) == 58
        r = ai_engine.analyze_site(tele("31"), lang="ar", place="أرزيو")
        assert r["location"]["name"] == "أرزيو" and r["location"]["wilayaCode"] == "31"

    def test_texts_have_all_languages(self):
        for project, by_lang in advisor_texts.PLANS.items():
            assert set(by_lang) == {"en", "fr", "ar"}, project
            for lang, tpl in by_lang.items():
                assert len(tpl["steps"]) == 3

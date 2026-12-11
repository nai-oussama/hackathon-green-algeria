"""Offline API contract tests: satellite & geocoding are stubbed, every response is validated by FastAPI's response models."""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

import main
from data.wilayas import nearest_wilaya
from schemas import AnalyzeResponse, CompareResponse, RankResponse
from services.satellite import SatelliteService, satellite_service

# Cached demo readings (early-winter conditions, identical to the frontend's PRESETS fallbacks).
READINGS = {
    "adrar": (27.87, -0.28, {"tempMax": 24.1, "radiation": 15.8, "wind100": 24.5, "humidity": 24, "rain": 0.0}),
    "algiers": (36.75, 3.05, {"tempMax": 17.4, "radiation": 9.4, "wind100": 19.2, "humidity": 72, "rain": 18.6}),
    "tizi": (36.71, 4.05, {"tempMax": 15.2, "radiation": 8.8, "wind100": 14.1, "humidity": 77, "rain": 31.5}),
    "ghardaia": (32.49, 3.67, {"tempMax": 18.3, "radiation": 13.4, "wind100": 20.3, "humidity": 40, "rain": 1.2}),
    "biskra": (34.85, 5.73, {"tempMax": 19.6, "radiation": 12.2, "wind100": 17.4, "humidity": 47, "rain": 2.4}),
}


def _om(lat: float, lon: float) -> dict:
    r = min(READINGS.values(), key=lambda v: (v[0] - lat) ** 2 + (v[1] - lon) ** 2)[2]
    return {
        "tempMaxC": r["tempMax"] + 1.5, "tempMaxMeanC": r["tempMax"], "tempMinC": r["tempMax"] - 10, "solarRadiationMj": r["radiation"],
        "windSpeed100mKmh": r["wind100"], "windPeak100mKmh": r["wind100"] * 1.7, "humidityPct": r["humidity"],
        "precipitationMm": r["rain"], "evapotranspirationMm": 6.0, "soilMoisture": 0.05 + r["humidity"] / 400, "elevationM": 200.0,
        "days": [{"date": "2026-12-11", "tempMax": r["tempMax"], "rain": r["rain"], "radiation": r["radiation"]}],
    }


@pytest.fixture(autouse=True)
def offline(monkeypatch):
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)

    async def climate(self, lat, lon, zone):
        return SatelliteService._merge(_om(lat, lon), {"solarAnnualMj": 20.0, "solarMonthMj": 12.0,
                                                       "wind100mAnnualKmh": 20.0, "wind100mMonthKmh": 18.0}, zone), False

    async def geocode(self, lat, lon, lang):
        w, d = nearest_wilaya(lat, lon)
        return {"wilaya": w, "wilayaMethod": "haversine", "distanceToSeatKm": d, "place": None, "displayName": None,
                "country": None, "source": "haversine"}, False

    monkeypatch.setattr(SatelliteService, "get_climate", climate)
    monkeypatch.setattr(SatelliteService, "reverse_geocode", geocode)
    with TestClient(main.app) as client:
        yield client


@pytest.mark.parametrize("site", list(READINGS))
@pytest.mark.parametrize("lang", ["en", "fr", "ar"])
def test_analyze_contract(offline, site, lang):
    lat, lon, _ = READINGS[site]
    resp = offline.post("/api/analyze", json={"lat": lat, "lon": lon, "budgetDzd": 500_000_000, "targetYear": 2030, "lang": lang})
    assert resp.status_code == 200, resp.text
    body = resp.json()
    AnalyzeResponse.model_validate(body)
    assert body["meta"]["engine"].startswith("greenos-ai-engine")
    assert body["scores"]["hydrogenScore"] is not None and body["scores"]["scoreBreakdown"]["solar"]["dominantDriver"]
    assert len(body["projections"]) == 10 and len(body["actionPlan"]["steps"]) == 3
    assert body["plan"]["type"] == body["simulation"]["projectType"]
    assert body["actionPlan"]["localContext"][0]["id"] == "sonelgaz"
    assert body["actionPlan"]["generator"] == "deterministic"


def test_distinct_packages_across_demo_sites(offline):
    types = set()
    for lat, lon, _ in READINGS.values():
        types.add(offline.post("/api/analyze", json={"lat": lat, "lon": lon}).json()["simulation"]["projectType"])
    assert len(types) >= 3


def test_compare_contract(offline):
    resp = offline.post("/api/compare", json={"pinA": {"lat": 27.87, "lon": -0.28}, "pinB": {"lat": 36.71, "lon": 4.05}, "lang": "fr"})
    assert resp.status_code == 200, resp.text
    body = resp.json()
    CompareResponse.model_validate(body)
    cmp_ = body["comparison"]
    assert cmp_["overallWinner"] in ("A", "B", "tie") and len(cmp_["categories"]) == 5 and cmp_["gasWinner"]
    assert cmp_["distanceKm"] > 900


@pytest.mark.parametrize("priority", ["solar", "wind", "water", "reforestation", "balanced"])
def test_rank_contract(offline, priority):
    resp = offline.get("/api/rank", params={"budgetDzd": 5_000_000_000, "priority": priority, "topK": 5, "lang": "ar"})
    assert resp.status_code == 200, resp.text
    body = RankResponse.model_validate(resp.json())
    assert len(body.ranking) == 5 and sum(r.allocatedBudgetDzd for r in body.ranking) == 5_000_000_000


def test_validation_errors(offline):
    assert offline.post("/api/analyze", json={"lat": 48.0, "lon": 3.0}).status_code == 422
    assert offline.get("/api/rank", params={"priority": "nuclear"}).status_code == 422


def test_health_and_presets(offline):
    health = offline.get("/health").json()
    assert health["status"] == "ok" and health["version"].startswith("greenos-ai-engine") and health["llm_provider"] is None
    assert len(offline.get("/api/presets", params={"lang": "ar"}).json()["presets"]) >= 5

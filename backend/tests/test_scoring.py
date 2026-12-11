"""Layer A scores and Layer B project rules (pure functions, no network)."""
import itertools
import random

import pytest

from data.wilayas import WILAYAS, WILAYAS_BY_CODE
from services.satellite import SatelliteService
from services.scoring import compute_scores, recommend_project

SCORE_KEYS = ("solar", "wind", "waterShield", "wildfireRisk", "overallSustainability")
ZONES = ("coastal_tell", "high_plateaus", "saharan_oasis", "deep_sahara")


def sat_for(zone: str, **overrides):
    sat = SatelliteService._merge(None, None, zone)  # offline climatology for the zone
    sat.update(overrides)
    return sat


def test_69_wilayas():
    assert len(WILAYAS) == 69
    assert sorted(WILAYAS_BY_CODE) == [f"{i:02d}" for i in range(1, 70)]


@pytest.mark.parametrize("zone", ZONES)
def test_scores_stay_within_0_100_for_extreme_inputs(zone):
    rng = random.Random(42)
    extremes = {
        "solarRadiationMj": (0.0, 40.0),
        "tempMaxC": (-10.0, 55.0),
        "humidityPct": (0.0, 100.0),
        "precipitationMm": (0.0, 500.0),
        "soilMoisture": (0.0, 0.6),
        "windSpeed100mKmh": (0.0, 120.0),
        "windPeak100mKmh": (0.0, 200.0),
        "evapotranspirationMm": (0.0, 40.0),
    }
    combos = list(itertools.product(*extremes.values()))
    samples = rng.sample(combos, 64) + [tuple(rng.uniform(lo, hi) for lo, hi in extremes.values()) for _ in range(200)]
    wilayas = [w for w in WILAYAS if w.zone == zone]
    for i, values in enumerate(samples):
        w = wilayas[i % len(wilayas)]
        scores = compute_scores(sat_for(zone, **dict(zip(extremes, values))), w.centroid[0], w, zone)
        for key in SCORE_KEYS:
            assert 0 <= scores[key] <= 100, (key, scores[key], values)


def test_same_input_gives_same_output():
    w = WILAYAS_BY_CODE["01"]
    sat = sat_for("deep_sahara", solarRadiationMj=21.3, windSpeed100mKmh=24.0)
    first = compute_scores(dict(sat), *w.centroid[:1], w, "deep_sahara")
    for _ in range(5):
        assert compute_scores(dict(sat), *w.centroid[:1], w, "deep_sahara") == first


def S(solar=50, wind=50, water=50):
    return {"solar": solar, "wind": wind, "waterShield": water, "wildfireRisk": 30}


@pytest.mark.parametrize(
    ("zone", "code", "lat", "scores", "expected"),
    [
        ("coastal_tell", "15", 36.7, S(), "FOREST_SHIELD"),          # forest wilaya (Tizi Ouzou)
        ("coastal_tell", "16", 36.75, S(), "URBAN_ROOFTOP"),          # urban wilaya (Algiers)
        ("coastal_tell", "02", 36.2, S(), "SOLAR_DESALINATION"),      # other sea-coast wilaya (Chlef)
        ("coastal_tell", "22", 35.2, S(), "AGRIVOLTAICS"),            # inland Tell (Sidi Bel Abbès)
        ("high_plateaus", "17", 34.7, S(solar=50, wind=80), "WIND_FARM"),
        ("high_plateaus", "17", 34.7, S(solar=60, wind=30, water=30), "GREEN_DAM"),
        ("high_plateaus", "17", 34.7, S(solar=60, wind=30, water=60), "AGRIVOLTAICS"),
        ("saharan_oasis", "47", 32.5, S(solar=50, wind=80), "WIND_FARM"),
        ("saharan_oasis", "47", 32.5, S(solar=75, wind=80), "AGRIVOLTAICS"),  # wind not > solar + 10
        ("deep_sahara", "01", 27.9, S(solar=60, wind=75), "WIND_FARM"),
        ("deep_sahara", "01", 27.9, S(solar=80, wind=75), "SOLAR_FARM"),
    ],
)
def test_project_type_rules(zone, code, lat, scores, expected):
    assert recommend_project(zone, WILAYAS_BY_CODE[code], lat, scores) == expected

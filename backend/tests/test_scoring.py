"""Layer A scores (from live inputs), project rules and resource compatibility: pure functions, no network."""
import random

import pytest

from conftest import nasa_payload, open_meteo_payload
from data.wilayas import WILAYAS, WILAYAS_BY_CODE
from services.satellite import SatelliteService
from services.scoring import compatible_projects, compute_scores, recommend_project, resource_fit

SCORE_KEYS = ("solar", "wind", "waterShield", "overallSustainability")
ZONES = ("coastal_tell", "high_plateaus", "saharan_oasis", "deep_sahara")


def live_sat(lat=27.9, current=None, aod=0.15, nasa=True, **over):
    om = SatelliteService._parse_open_meteo(open_meteo_payload(lat, current, **over))
    air = {"aodMean": aod, "aodNow": aod, "dustNowUgM3": 20.0} if aod is not None else None
    n = None
    if nasa:
        p = nasa_payload(lat)["properties"]["parameter"]
        n = {"solarAnnualMj": p["ALLSKY_SFC_SW_DWN"]["ANN"] * 3.6, "solarMonthMj": p["ALLSKY_SFC_SW_DWN"]["DEC"] * 3.6,
             "wind100mAnnualKmh": p["WS50M"]["ANN"] * 3.6 * 1.104, "wind100mMonthKmh": p["WS50M"]["DEC"] * 3.6 * 1.104}
    return SatelliteService._merge(om, n, air)


def test_69_wilayas():
    assert len(WILAYAS) == 69
    assert sorted(WILAYAS_BY_CODE) == [f"{i:02d}" for i in range(1, 70)]


def test_three_scores_no_fire():
    w = WILAYAS_BY_CODE["15"]
    scores = compute_scores(live_sat(36.7), 36.7, w, "coastal_tell")
    assert set(scores) == {"solar", "wind", "waterShield", "overallSustainability", "details"}
    assert not any("fire" in k.lower() or "fuel" in k.lower() for k in scores["details"])


@pytest.mark.parametrize("zone", ZONES)
def test_scores_stay_within_0_100_for_extreme_inputs(zone):
    rng = random.Random(42)
    wilayas = [w for w in WILAYAS if w.zone == zone]
    for i in range(60):
        w = wilayas[i % len(wilayas)]
        sat = live_sat(
            lat=w.centroid[0],
            current={"temperature_2m": rng.uniform(-10, 55), "relative_humidity_2m": rng.uniform(0, 100),
                     "wind_speed_100m": rng.uniform(0, 150), "soil_moisture_0_to_1cm": rng.uniform(0, 0.6)},
            aod=rng.choice([None, 0.0, 0.5, 3.0]),
            nasa=rng.random() > 0.3,
            tmax=rng.uniform(-5, 55), rad=rng.uniform(0, 40), rain=rng.uniform(0, 100), rh=rng.uniform(0, 100),
            soil=rng.uniform(0, 0.6), wind=rng.uniform(0, 120), et0=rng.uniform(0, 15),
        )
        scores = compute_scores(sat, w.centroid[0], w, zone)
        for key in SCORE_KEYS:
            assert 0 <= scores[key] <= 100, (key, scores[key])


def test_same_input_gives_same_output():
    w = WILAYAS_BY_CODE["01"]
    sat = live_sat(lat=27.9)
    first = compute_scores(dict(sat), 27.9, w, "deep_sahara")
    for _ in range(5):
        assert compute_scores(dict(sat), 27.9, w, "deep_sahara") == first


def test_scores_follow_current_conditions():
    """Real time: the current topsoil moisture moves the water score, the current wind moves the wind score."""
    w = WILAYAS_BY_CODE["15"]
    dry = compute_scores(live_sat(36.7, current={"soil_moisture_0_to_1cm": 0.02}), 36.7, w, "coastal_tell")
    wet = compute_scores(live_sat(36.7, current={"soil_moisture_0_to_1cm": 0.45}), 36.7, w, "coastal_tell")
    assert wet["waterShield"] > dry["waterShield"]
    calm = compute_scores(live_sat(36.7, current={"wind_speed_100m": 2}), 36.7, w, "coastal_tell")
    windy = compute_scores(live_sat(36.7, current={"wind_speed_100m": 60}), 36.7, w, "coastal_tell")
    assert windy["wind"] > calm["wind"]


def test_live_dust_lowers_solar():
    w = WILAYAS_BY_CODE["01"]
    clear = compute_scores(live_sat(27.9, aod=0.1), 27.9, w, "deep_sahara")
    dusty = compute_scores(live_sat(27.9, aod=1.2), 27.9, w, "deep_sahara")
    assert dusty["solar"] < clear["solar"]


def test_works_without_optional_sources():
    w = WILAYAS_BY_CODE["01"]
    scores = compute_scores(live_sat(27.9, aod=None, nasa=False), 27.9, w, "deep_sahara")
    assert scores["details"]["solarAnnualMj"] is None and scores["details"]["dustAod"] is None
    assert 0 <= scores["solar"] <= 100


def S(solar=50, wind=50, water=50):
    return {"solar": solar, "wind": wind, "waterShield": water}


@pytest.mark.parametrize(
    ("zone", "code", "lat", "scores", "expected"),
    [
        ("coastal_tell", "15", 36.7, S(), "AGRIVOLTAICS"),               # forested Tell: no fire project any more
        ("coastal_tell", "16", 36.75, S(water=30), "SOLAR_DESALINATION"),  # big coastal city: no building project
        ("coastal_tell", "16", 36.75, S(water=70), "AGRIVOLTAICS"),
        ("coastal_tell", "02", 36.2, S(water=30), "SOLAR_DESALINATION"),  # coast with water stress
        ("coastal_tell", "02", 36.2, S(water=70), "AGRIVOLTAICS"),        # coast without water stress
        ("coastal_tell", "22", 35.2, S(), "AGRIVOLTAICS"),
        ("high_plateaus", "17", 34.7, S(solar=50, wind=80), "WIND_FARM"),
        ("high_plateaus", "17", 34.7, S(solar=60, wind=30, water=30), "GREEN_DAM"),
        ("high_plateaus", "17", 34.7, S(solar=60, wind=30, water=60), "AGRIVOLTAICS"),
        ("saharan_oasis", "47", 32.5, S(solar=50, wind=80), "WIND_FARM"),
        ("saharan_oasis", "47", 32.5, S(solar=75, wind=80), "AGRIVOLTAICS"),
        ("deep_sahara", "01", 27.9, S(solar=60, wind=75), "WIND_FARM"),
        ("deep_sahara", "01", 27.9, S(solar=80, wind=75), "SOLAR_FARM"),
    ],
)
def test_rule_based_project_choice(zone, code, lat, scores, expected):
    assert recommend_project(zone, WILAYAS_BY_CODE[code], lat, scores) == expected


def test_compatibility_follows_resources():
    oran = WILAYAS_BY_CODE["31"]
    ok = compatible_projects("coastal_tell", oran, 35.7, S(solar=55, wind=30, water=70), False)
    assert "SOLAR_DESALINATION" not in ok  # water-secure: no desalination
    assert "WIND_FARM" not in ok           # weak wind
    assert "AGRIVOLTAICS" in ok             # sustainable land project, never a building one
    adrar = WILAYAS_BY_CODE["01"]
    ok = compatible_projects("deep_sahara", adrar, 27.9, S(solar=85, wind=60, water=10), False)
    assert ok[0] == "SOLAR_FARM" and "WIND_FARM" in ok  # sorted by resource fit
    assert resource_fit("SOLAR_FARM", S(solar=85)) == 85

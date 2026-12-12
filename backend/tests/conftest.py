"""Shared test setup: every outgoing HTTP call goes through a mock transport (no real network, no real keys)."""
import json
import pathlib
import sys

import httpx
import pytest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))

import main  # noqa: E402  (loads .env; the fixture below removes the keys again)
from services import ai_planner  # noqa: E402
from services.satellite import satellite_service  # noqa: E402

LLM_HOSTS = {"api.groq.com": "groq", "generativelanguage.googleapis.com": "gemini"}


def open_meteo_payload(lat: float, current: dict | None = None, **over) -> dict:
    """Realistic Open-Meteo forecast response (2 past days + 3 forecast days)."""
    sunny = max(0.0, 36.5 - lat)  # more sun further south
    days = ["2026-12-09", "2026-12-10", "2026-12-11", "2026-12-12", "2026-12-13"]
    hourly_n = 24 * len(days)
    v = {"tmax": 16 + sunny * 0.8, "tmin": 4 + sunny * 0.5, "rad": 9 + sunny * 0.9, "rain": 0.2 if sunny > 6 else 3.0,
         "et0": 2 + sunny * 0.25, "wind": 18.0, "rh": 70 - sunny * 4, "soil": 0.05 if sunny > 6 else 0.25}
    v.update(over)
    return {
        "elevation": 300.0,
        "current": {"time": "2026-12-11T14:00", "temperature_2m": v["tmax"] - 2, "relative_humidity_2m": v["rh"],
                    "wind_speed_100m": v["wind"], "wind_gusts_10m": 20.0, "shortwave_radiation": 450.0,
                    "cloud_cover": 10, "precipitation": 0.0, "soil_moisture_0_to_1cm": v["soil"], **(current or {})},
        "daily": {"time": days, "temperature_2m_max": [v["tmax"]] * 5, "temperature_2m_min": [v["tmin"]] * 5,
                  "precipitation_sum": [v["rain"]] * 5, "shortwave_radiation_sum": [v["rad"]] * 5,
                  "et0_fao_evapotranspiration": [v["et0"]] * 5},
        "hourly": {"wind_speed_100m": [v["wind"]] * hourly_n, "relative_humidity_2m": [v["rh"]] * hourly_n,
                   "soil_moisture_0_to_7cm": [v["soil"]] * hourly_n},
    }


def nasa_payload(lat: float) -> dict:
    sw = 4.5 + max(0.0, 36.5 - lat) * 0.12
    months = {m: round(sw, 2) for m in ("JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC", "ANN")}
    wind = {m: 5.2 for m in months}
    return {"properties": {"parameter": {"ALLSKY_SFC_SW_DWN": months, "WS50M": wind}}}


def air_payload(aod: float = 0.15) -> dict:
    return {"current": {"aerosol_optical_depth": aod, "dust": 20.0},
            "hourly": {"aerosol_optical_depth": [aod] * 120, "dust": [20.0] * 120}}


class MockNet:
    """Routes requests by host. Every live source answers by default; tests switch sources off or tweak them."""

    def __init__(self) -> None:
        self.calls: list[str] = []
        self.weather_ok = True
        self.nasa_ok = True
        self.air_ok = True
        self.weather_overrides: dict = {}
        self.current_overrides: dict = {}
        self.aod = 0.15
        self.groq = None  # callable(request) -> httpx.Response, or None = HTTP 500
        self.gemini = None

    def handler(self, request: httpx.Request) -> httpx.Response:
        host = request.url.host
        self.calls.append(host)
        lat_param = request.url.params.get("latitude", "30") or "30"
        lat = float(lat_param.split(",")[0])
        provider = LLM_HOSTS.get(host)
        if provider:
            responder = getattr(self, provider)
            return responder(request) if responder else httpx.Response(500, json={"error": "mock failure"})
        if host == "api.open-meteo.com":
            if not self.weather_ok:
                raise httpx.ConnectError("offline", request=request)
            if "," in lat_param:  # batched request (similar areas): one payload per location
                return httpx.Response(200, json=[open_meteo_payload(float(x)) for x in lat_param.split(",")])
            return httpx.Response(200, json=open_meteo_payload(lat, self.current_overrides, **self.weather_overrides))
        if host == "air-quality-api.open-meteo.com":
            return httpx.Response(200, json=air_payload(self.aod)) if self.air_ok else httpx.Response(503)
        if host == "power.larc.nasa.gov":
            lat = float(request.url.params.get("latitude", 30))
            return httpx.Response(200, json=nasa_payload(lat)) if self.nasa_ok else httpx.Response(503)
        return httpx.Response(503, json={"error": "offline in tests"})  # Nominatim -> nearest-wilaya lookup

    def llm_calls(self) -> list[str]:
        return [LLM_HOSTS[h] for h in self.calls if h in LLM_HOSTS]


@pytest.fixture
def net(monkeypatch):
    for key in ("GROQ_API_KEY", "GEMINI_API_KEY", "GROQ_MODEL", "GEMINI_MODEL"):
        monkeypatch.delenv(key, raising=False)
    mock = MockNet()
    satellite_service._client = httpx.AsyncClient(transport=httpx.MockTransport(mock.handler))
    satellite_service.climate_cache.clear()
    satellite_service.geo_cache.clear()
    ai_planner.clear_cache()
    ai_planner.budget.__init__()
    main._hits.clear()
    yield mock
    satellite_service._client = None


@pytest.fixture
def client(net):
    from fastapi.testclient import TestClient

    with TestClient(main.app) as c:
        yield c


def plan_json(project="SOLAR_FARM", alternatives=None) -> str:
    return json.dumps({
        "projectType": project,
        "title": "AI title",
        "summary": "The site has strong sun and a nearby grid, so this project uses its resources best.",
        "steps": [{"title": f"Phase {i}", "description": f"Description of phase {i}."} for i in (1, 2, 3)],
        "alternatives": alternatives if alternatives is not None else [{"projectType": "WIND_FARM", "reason": "Wind is a second option."}],
    })


def groq_reply(text: str, tokens: int = 1200):
    return lambda request: httpx.Response(
        200, json={"choices": [{"message": {"role": "assistant", "content": text}}], "usage": {"total_tokens": tokens}})


def gemini_reply(text: str, tokens: int = 1100):
    return lambda request: httpx.Response(
        200, json={"candidates": [{"content": {"parts": [{"text": text}]}}], "usageMetadata": {"totalTokenCount": tokens}})


@pytest.fixture(autouse=True)
def _no_real_signin_account(monkeypatch):
    """Tests never use the real account from backend/.env: sign-in is off unless a test turns it on."""
    for name in ("AUTH_EMAIL", "AUTH_PASSWORD_HASH", "AUTH_SECRET", "AUTH_TOKEN_HOURS"):
        monkeypatch.delenv(name, raising=False)
    monkeypatch.setenv("AUTH_DEMO", "0")  # the public demo account is tested on its own (test_auth.py)

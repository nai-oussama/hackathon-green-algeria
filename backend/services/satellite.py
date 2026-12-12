"""Async live climate & geospatial ingestion with short TTL caching.

Sources (fetched concurrently, all free and keyless):
  1. Open-Meteo forecast API     — current conditions (15-min) + last 2 days + 3-day forecast (required)
  2. Open-Meteo Air Quality API  — CAMS aerosol optical depth & dust (Saharan dust on PV), optional
  3. NASA POWER climatology      — long-term solar / 50 m wind normals, optional
  4. OSM Nominatim               — reverse geocoding (rate-limit friendly, optional)

No stored or invented values are ever used as data: if Open-Meteo cannot be reached,
:meth:`SatelliteService.get_climate` raises :class:`LiveDataUnavailable` and the API answers 503.
The wilaya is always resolved (Nominatim, else the nearest wilaya seat by distance).
"""

from __future__ import annotations

import asyncio
import logging
import math
import os
import time
from datetime import datetime, timezone
from statistics import fmean
from typing import Any

import httpx
from cachetools import TTLCache

from data.wilayas import Wilaya, match_wilaya_name, nearest_wilaya

log = logging.getLogger("mawred.satellite")

OPEN_METEO_URL = "https://api.open-meteo.com/v1/forecast"
AIR_QUALITY_URL = "https://air-quality-api.open-meteo.com/v1/air-quality"
NASA_POWER_URL = "https://power.larc.nasa.gov/api/temporal/climatology/point"
NOMINATIM_URL = "https://nominatim.openstreetmap.org/reverse"
USER_AGENT = "MAWRED-ESI-Hackathon/1.0"

OPEN_METEO_TIMEOUT_S = float(os.getenv("OPEN_METEO_TIMEOUT_S", "6.0"))
NASA_TIMEOUT_S = 3.0
NOMINATIM_TIMEOUT_S = 2.5
NOMINATIM_MIN_INTERVAL_S = 1.0  # Nominatim usage policy: max 1 request / second
FORECAST_DAYS = 3
PAST_DAYS = 2  # recent observed days (model analysis) included in the window
WINDOW_DAYS = PAST_DAYS + FORECAST_DAYS
CLIMATE_TTL_S = int(os.getenv("CLIMATE_CACHE_TTL_S", "600"))  # live data is re-read every 10 minutes
CURRENT_FIELDS = "temperature_2m,relative_humidity_2m,wind_speed_100m,wind_gusts_10m,shortwave_radiation,cloud_cover,precipitation,soil_moisture_0_to_1cm"

MONTHS = ("JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC")
KWH_TO_MJ = 3.6
MS_TO_KMH = 3.6
# Power-law wind shear 50 m -> 100 m (Hellmann exponent 1/7 for open desert / steppe terrain).
SHEAR_50_TO_100 = (100 / 50) ** (1 / 7)



class LiveDataUnavailable(Exception):
    """Raised when live climate data cannot be fetched (no internet or provider down)."""


def _finite(values: Any) -> list[float]:
    return [float(v) for v in (values or []) if isinstance(v, (int, float)) and math.isfinite(v)]


def _mean(values: Any) -> float | None:
    nums = _finite(values)
    return fmean(nums) if nums else None


def _at(values: list[Any] | None, i: int) -> float | None:
    if not values or i >= len(values):
        return None
    v = values[i]
    return float(v) if isinstance(v, (int, float)) and math.isfinite(v) else None


def _round(v: float | None, d: int = 1) -> float | None:
    return None if v is None else round(v, d)


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def cache_key(lat: float, lon: float) -> tuple[float, float]:
    return (round(lat, 2), round(lon, 2))


class SatelliteService:
    def __init__(self) -> None:
        self._client: httpx.AsyncClient | None = None
        self.climate_cache: TTLCache = TTLCache(maxsize=500, ttl=CLIMATE_TTL_S)
        self.geo_cache: TTLCache = TTLCache(maxsize=1500, ttl=1800)
        self._nominatim_lock = asyncio.Lock()
        self._nominatim_last = 0.0

    # ---------------------------------------------------------------- lifecycle
    async def start(self) -> None:
        if self._client is None:
            self._client = httpx.AsyncClient(
                timeout=httpx.Timeout(OPEN_METEO_TIMEOUT_S, connect=3.0),
                headers={"User-Agent": USER_AGENT, "Accept": "application/json"},
                limits=httpx.Limits(max_connections=40, max_keepalive_connections=20),
                follow_redirects=True,
            )

    async def close(self) -> None:
        if self._client is not None:
            await self._client.aclose()
            self._client = None

    @property
    def client(self) -> httpx.AsyncClient:
        if self._client is None:  # lazily created, e.g. when used outside the FastAPI lifespan
            self._client = httpx.AsyncClient(headers={"User-Agent": USER_AGENT})
        return self._client

    @property
    def cache_size(self) -> int:
        return len(self.climate_cache) + len(self.geo_cache)

    # ---------------------------------------------------------------- sources
    async def _fetch_open_meteo(self, lat: float, lon: float) -> dict[str, Any]:
        params = {
            "latitude": f"{lat:.4f}",
            "longitude": f"{lon:.4f}",
            "daily": "temperature_2m_max,temperature_2m_min,precipitation_sum,shortwave_radiation_sum,et0_fao_evapotranspiration",
            "hourly": "wind_speed_100m,relative_humidity_2m,soil_moisture_0_to_7cm",
            "current": CURRENT_FIELDS,
            "wind_speed_unit": "kmh",
            "timezone": "Africa/Algiers",
            "past_days": PAST_DAYS,
            "forecast_days": FORECAST_DAYS,
        }
        resp = await self.client.get(OPEN_METEO_URL, params=params, timeout=OPEN_METEO_TIMEOUT_S)
        resp.raise_for_status()
        return self._parse_open_meteo(resp.json())

    @staticmethod
    def _open_meteo_params(lats: str, lons: str) -> dict[str, Any]:
        return {
            "latitude": lats,
            "longitude": lons,
            "daily": "temperature_2m_max,temperature_2m_min,precipitation_sum,shortwave_radiation_sum,et0_fao_evapotranspiration",
            "hourly": "wind_speed_100m,relative_humidity_2m,soil_moisture_0_to_7cm",
            "current": CURRENT_FIELDS,
            "wind_speed_unit": "kmh",
            "timezone": "Africa/Algiers",
            "past_days": PAST_DAYS,
            "forecast_days": FORECAST_DAYS,
        }

    @staticmethod
    def _parse_open_meteo(data: dict[str, Any]) -> dict[str, Any]:
        daily, hourly = data.get("daily") or {}, data.get("hourly") or {}

        t_max = _finite(daily.get("temperature_2m_max"))
        t_min = _finite(daily.get("temperature_2m_min"))
        radiation = _mean(daily.get("shortwave_radiation_sum"))
        wind = _finite(hourly.get("wind_speed_100m"))
        humidity = _mean(hourly.get("relative_humidity_2m"))
        if not t_max or radiation is None or not wind or humidity is None:
            raise ValueError("Open-Meteo returned incomplete arrays")
        cur = data.get("current") or {}

        def num(key: str) -> float | None:
            v = cur.get(key)
            return float(v) if isinstance(v, (int, float)) else None

        current = {
            "time": cur.get("time"),
            "temperatureC": num("temperature_2m"),
            "humidityPct": num("relative_humidity_2m"),
            "windSpeed100mKmh": num("wind_speed_100m"),
            "windGusts10mKmh": num("wind_gusts_10m"),
            "radiationWm2": num("shortwave_radiation"),
            "cloudCoverPct": num("cloud_cover"),
            "precipitationMm": num("precipitation"),
            "soilMoisture": num("soil_moisture_0_to_1cm"),
        }

        return {
            "tempMaxC": max(t_max),
            "tempMaxMeanC": fmean(t_max),
            "tempMinC": min(t_min) if t_min else None,
            "solarRadiationMj": radiation,
            "windSpeed100mKmh": fmean(wind),
            "windPeak100mKmh": max(wind),
            "humidityPct": humidity,
            "precipitationMm": sum(_finite(daily.get("precipitation_sum"))),
            "evapotranspirationMm": sum(_finite(daily.get("et0_fao_evapotranspiration"))),
            "soilMoisture": _mean(hourly.get("soil_moisture_0_to_7cm")),
            "days": [
                {
                    "date": d,
                    "tempMax": _at(daily.get("temperature_2m_max"), i),
                    "rain": _at(daily.get("precipitation_sum"), i),
                    "radiation": _at(daily.get("shortwave_radiation_sum"), i),
                }
                for i, d in enumerate(daily.get("time") or [])
            ],
            "elevationM": data.get("elevation"),
            "current": current,
        }

    async def _fetch_air_quality(self, lat: float, lon: float) -> dict[str, Any]:
        """CAMS aerosol optical depth & dust (Saharan dust lowers PV output and soils panels)."""
        params = {
            "latitude": f"{lat:.4f}",
            "longitude": f"{lon:.4f}",
            "current": "aerosol_optical_depth,dust",
            "hourly": "aerosol_optical_depth,dust",
            "timezone": "Africa/Algiers",
            "past_days": PAST_DAYS,
            "forecast_days": FORECAST_DAYS,
        }
        resp = await self.client.get(AIR_QUALITY_URL, params=params, timeout=OPEN_METEO_TIMEOUT_S)
        resp.raise_for_status()
        data = resp.json()
        hourly, cur = data.get("hourly") or {}, data.get("current") or {}
        aod_mean = _mean(hourly.get("aerosol_optical_depth"))
        if aod_mean is None:
            raise ValueError("Air-quality API returned no aerosol data")
        now = cur.get("aerosol_optical_depth")
        dust = cur.get("dust")
        return {
            "aodMean": aod_mean,
            "aodNow": float(now) if isinstance(now, (int, float)) else None,
            "dustNowUgM3": float(dust) if isinstance(dust, (int, float)) else None,
        }

    async def _fetch_nasa_power(self, lat: float, lon: float) -> dict[str, Any]:
        params = {
            "parameters": "ALLSKY_SFC_SW_DWN,WS50M",
            "community": "RE",
            "longitude": f"{lon:.4f}",
            "latitude": f"{lat:.4f}",
            "format": "JSON",
        }
        resp = await self.client.get(NASA_POWER_URL, params=params, timeout=NASA_TIMEOUT_S)
        resp.raise_for_status()
        p = resp.json()["properties"]["parameter"]
        sw, ws = p["ALLSKY_SFC_SW_DWN"], p["WS50M"]
        month = MONTHS[datetime.now().month - 1]

        def valid(v: Any) -> float:
            if not isinstance(v, (int, float)) or v < 0:  # NASA uses -999 for missing
                raise ValueError("NASA POWER fill value")
            return float(v)

        return {
            "solarAnnualMj": round(valid(sw["ANN"]) * KWH_TO_MJ, 2),
            "solarMonthMj": round(valid(sw[month]) * KWH_TO_MJ, 2),
            "wind100mAnnualKmh": round(valid(ws["ANN"]) * MS_TO_KMH * SHEAR_50_TO_100, 2),
            "wind100mMonthKmh": round(valid(ws[month]) * MS_TO_KMH * SHEAR_50_TO_100, 2),
        }

    # ---------------------------------------------------------------- climate
    async def get_climate(self, lat: float, lon: float) -> tuple[dict[str, Any], bool]:
        """Return ``(satellite_payload, cache_hit)`` from live sources only.

        Raises :class:`LiveDataUnavailable` when Open-Meteo (the required source) fails.
        NASA POWER and the air-quality API are optional extras.
        """
        key = cache_key(lat, lon)
        cached = self.climate_cache.get(key)
        if cached is not None:
            return cached, True

        om, nasa, air = await asyncio.gather(
            self._fetch_open_meteo(lat, lon), self._fetch_nasa_power(lat, lon), self._fetch_air_quality(lat, lon),
            return_exceptions=True,
        )
        if isinstance(om, BaseException):
            log.warning("Open-Meteo failed for %s: %s", key, type(om).__name__)
            raise LiveDataUnavailable("Live climate data is unavailable") from om
        if isinstance(nasa, BaseException):
            log.warning("NASA POWER failed for %s: %s", key, type(nasa).__name__)
            nasa = None
        if isinstance(air, BaseException):
            log.warning("Air-quality API failed for %s: %s", key, type(air).__name__)
            air = None

        payload = self._merge(om, nasa, air)
        self.climate_cache[key] = payload
        return payload, False

    async def get_climate_many(self, points: list[tuple[float, float]]) -> list[dict[str, Any] | None]:
        """Live readings for many points in ONE Open-Meteo request (used to find similar areas).

        Long-term climatology and dust are not fetched here, so these scores use the live-only weighting.
        Raises :class:`LiveDataUnavailable` when Open-Meteo cannot be reached.
        """
        key = ("many", tuple((round(a, 2), round(b, 2)) for a, b in points))
        cached = self.climate_cache.get(key)
        if cached is not None:
            return cached
        params = self._open_meteo_params(",".join(f"{a:.4f}" for a, _ in points), ",".join(f"{b:.4f}" for _, b in points))
        try:
            resp = await self.client.get(OPEN_METEO_URL, params=params, timeout=OPEN_METEO_TIMEOUT_S * 2)
            resp.raise_for_status()
            data = resp.json()
        except Exception as exc:  # noqa: BLE001
            log.warning("Open-Meteo batch failed: %s", type(exc).__name__)
            raise LiveDataUnavailable("Live climate data is unavailable") from exc
        items = data if isinstance(data, list) else [data]
        result: list[dict[str, Any] | None] = []
        for item in items:
            try:
                result.append(self._merge(self._parse_open_meteo(item), None, None))
            except (ValueError, LiveDataUnavailable):
                result.append(None)
        self.climate_cache[key] = result
        return result

    @staticmethod
    def _merge(om: dict[str, Any], nasa: dict[str, Any] | None, air: dict[str, Any] | None) -> dict[str, Any]:
        cur = om.get("current") or {}
        sources = ["Open-Meteo"] + (["NASA POWER"] if nasa else []) + (["CAMS air quality"] if air else [])
        soil = om.get("soilMoisture")
        if soil is None:
            soil = cur.get("soilMoisture")
        if soil is None:
            raise LiveDataUnavailable("Open-Meteo returned no soil moisture")
        t_min = om.get("tempMinC")
        return {
            "source": " + ".join(sources) + " (live)",
            "timestamp": _now_iso(),
            "liveTelemetry": True,
            "dataSources": sources,
            "forecastDays": WINDOW_DAYS,
            "tempMaxC": _round(om["tempMaxC"]),
            "tempMaxMeanC": _round(om["tempMaxMeanC"]),
            "tempMinC": _round(t_min if t_min is not None else om["tempMaxMeanC"]),
            "solarRadiationMj": _round(om["solarRadiationMj"], 2),
            "windSpeed100mKmh": _round(om["windSpeed100mKmh"]),
            "windPeak100mKmh": _round(om["windPeak100mKmh"]),
            "humidityPct": _round(om["humidityPct"]),
            "precipitationMm": _round(om["precipitationMm"], 2),
            "evapotranspirationMm": _round(om["evapotranspirationMm"], 2),
            "soilMoisture": _round(soil, 3),
            "elevationM": om.get("elevationM"),
            "days": om.get("days", []),
            "current": cur,
            "dust": air,
            "nasaClimatology": nasa,
        }

    # ---------------------------------------------------------------- geocoding
    async def _nominatim(self, lat: float, lon: float, lang: str) -> dict[str, Any]:
        async with self._nominatim_lock:
            wait = NOMINATIM_MIN_INTERVAL_S - (time.monotonic() - self._nominatim_last)
            if wait > 0:
                await asyncio.sleep(wait)
            self._nominatim_last = time.monotonic()
        params = {"format": "jsonv2", "lat": f"{lat:.5f}", "lon": f"{lon:.5f}", "accept-language": lang, "zoom": 12, "addressdetails": 1}
        resp = await self.client.get(NOMINATIM_URL, params=params, timeout=NOMINATIM_TIMEOUT_S)
        resp.raise_for_status()
        data = resp.json()
        if not isinstance(data, dict) or data.get("error"):
            raise ValueError(data.get("error") if isinstance(data, dict) else "bad Nominatim payload")
        return data

    async def reverse_geocode(self, lat: float, lon: float, lang: str) -> tuple[dict[str, Any], bool]:
        """Resolve the place name and wilaya. Always returns a wilaya (Haversine fallback)."""
        key = (*cache_key(lat, lon), lang)
        cached = self.geo_cache.get(key)
        if cached is not None:
            return cached, True

        nearest, dist_km = nearest_wilaya(lat, lon)
        result: dict[str, Any] = {"wilaya": nearest, "wilayaMethod": "haversine", "distanceToSeatKm": round(dist_km, 1),
                                  "place": None, "displayName": None, "country": None, "source": "haversine"}
        try:
            data = await asyncio.wait_for(self._nominatim(lat, lon, lang), timeout=NOMINATIM_TIMEOUT_S + NOMINATIM_MIN_INTERVAL_S + 0.5)
            addr = data.get("address") or {}
            matched: Wilaya | None = match_wilaya_name(addr.get("state") or addr.get("province") or addr.get("region"))
            if addr.get("country_code") and addr["country_code"] != "dz":
                matched = None
            if matched is not None:
                result["wilaya"] = matched
                result["wilayaMethod"] = "nominatim"
            result["place"] = addr.get("city") or addr.get("town") or addr.get("village") or addr.get("municipality") or addr.get("county")
            result["displayName"] = data.get("display_name")
            result["country"] = addr.get("country")
            result["source"] = "nominatim"
            self.geo_cache[key] = result
        except Exception as exc:  # noqa: BLE001 - geocoding is optional by design
            log.info("Nominatim unavailable for %s (%r); using Haversine wilaya %s", key, exc, nearest.code)
        return result, False


satellite_service = SatelliteService()

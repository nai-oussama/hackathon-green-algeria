"""Async satellite & geospatial ingestion with TTL caching and graceful degradation.

Sources (fetched concurrently):
  1. Open-Meteo forecast API   — primary live telemetry (3-day window)
  2. NASA POWER climatology    — long-term solar / 50 m wind cross-check & fallback
  3. OSM Nominatim             — reverse geocoding (rate-limit friendly, optional)

Whatever fails, :meth:`SatelliteService.get_climate` and :meth:`reverse_geocode` never raise:
the worst case is an offline eco-zone climatology plus the offline 69-wilaya Haversine lookup.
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

from data.wilayas import ZONE_LABELS, Wilaya, match_wilaya_name, nearest_wilaya

log = logging.getLogger("greenvision.satellite")

OPEN_METEO_URL = "https://api.open-meteo.com/v1/forecast"
NASA_POWER_URL = "https://power.larc.nasa.gov/api/temporal/climatology/point"
NOMINATIM_URL = "https://nominatim.openstreetmap.org/reverse"
USER_AGENT = "GreenVision-ESI-Hackathon/1.0"

OPEN_METEO_TIMEOUT_S = float(os.getenv("OPEN_METEO_TIMEOUT_S", "6.0"))
NASA_TIMEOUT_S = 3.0
NOMINATIM_TIMEOUT_S = 2.5
NOMINATIM_MIN_INTERVAL_S = 1.0  # Nominatim usage policy: max 1 request / second
FORECAST_DAYS = 3

MONTHS = ("JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC")
KWH_TO_MJ = 3.6
MS_TO_KMH = 3.6
# Power-law wind shear 50 m -> 100 m (Hellmann exponent 1/7 for open desert / steppe terrain).
SHEAR_50_TO_100 = (100 / 50) ** (1 / 7)

# Offline 3-day climatology per eco-zone, used only if every live source fails.
ZONE_CLIMATOLOGY: dict[str, dict[str, float]] = {
    "coastal_tell": {"tempMaxC": 19.5, "tempMinC": 9.0, "solarRadiationMj": 13.5, "windSpeed100mKmh": 18.0, "humidityPct": 72.0,
                     "precipitationMm": 6.0, "evapotranspirationMm": 5.4, "soilMoisture": 0.27},
    "high_plateaus": {"tempMaxC": 16.5, "tempMinC": 3.0, "solarRadiationMj": 15.5, "windSpeed100mKmh": 22.0, "humidityPct": 58.0,
                      "precipitationMm": 2.5, "evapotranspirationMm": 6.6, "soilMoisture": 0.16},
    "saharan_oasis": {"tempMaxC": 22.5, "tempMinC": 7.5, "solarRadiationMj": 17.5, "windSpeed100mKmh": 20.0, "humidityPct": 38.0,
                      "precipitationMm": 0.4, "evapotranspirationMm": 9.0, "soilMoisture": 0.07},
    "deep_sahara": {"tempMaxC": 26.0, "tempMinC": 10.0, "solarRadiationMj": 20.0, "windSpeed100mKmh": 24.0, "humidityPct": 22.0,
                    "precipitationMm": 0.0, "evapotranspirationMm": 12.0, "soilMoisture": 0.03},
}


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
        self.climate_cache: TTLCache = TTLCache(maxsize=500, ttl=1800)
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
            "wind_speed_unit": "kmh",
            "timezone": "Africa/Algiers",
            "forecast_days": FORECAST_DAYS,
        }
        resp = await self.client.get(OPEN_METEO_URL, params=params, timeout=OPEN_METEO_TIMEOUT_S)
        resp.raise_for_status()
        data = resp.json()
        daily, hourly = data.get("daily") or {}, data.get("hourly") or {}

        t_max = _finite(daily.get("temperature_2m_max"))
        t_min = _finite(daily.get("temperature_2m_min"))
        radiation = _mean(daily.get("shortwave_radiation_sum"))
        wind = _finite(hourly.get("wind_speed_100m"))
        humidity = _mean(hourly.get("relative_humidity_2m"))
        if not t_max or radiation is None or not wind or humidity is None:
            raise ValueError("Open-Meteo returned incomplete arrays")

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
    async def get_climate(self, lat: float, lon: float, zone: str) -> tuple[dict[str, Any], bool]:
        """Return ``(satellite_payload, cache_hit)``. Never raises."""
        key = cache_key(lat, lon)
        cached = self.climate_cache.get(key)
        if cached is not None:
            return cached, True

        om, nasa = await asyncio.gather(
            self._fetch_open_meteo(lat, lon), self._fetch_nasa_power(lat, lon), return_exceptions=True
        )
        if isinstance(om, BaseException):
            log.warning("Open-Meteo failed for %s: %r", key, om)
            om = None
        if isinstance(nasa, BaseException):
            log.warning("NASA POWER failed for %s: %r", key, nasa)
            nasa = None

        payload = self._merge(om, nasa, zone)
        # Only cache results that contain live data, so a transient outage is retried on the next click.
        if om is not None or nasa is not None:
            self.climate_cache[key] = payload
        return payload, False

    @staticmethod
    def _merge(om: dict[str, Any] | None, nasa: dict[str, Any] | None, zone: str) -> dict[str, Any]:
        base = ZONE_CLIMATOLOGY.get(zone, ZONE_CLIMATOLOGY["saharan_oasis"])
        sources: list[str] = []

        if om is not None:
            sources.append("Open-Meteo")
            reading = dict(om)
            if reading.get("tempMinC") is None:
                reading["tempMinC"] = base["tempMinC"]
            if reading.get("soilMoisture") is None:
                reading["soilMoisture"] = base["soilMoisture"]
        else:
            reading = {k: v for k, v in base.items()}
            reading.update({"tempMaxMeanC": base["tempMaxC"] - 1.5, "windPeak100mKmh": base["windSpeed100mKmh"] * 1.8, "days": [], "elevationM": None})
            if nasa is not None:
                # Climatology fallback: use NASA's current-month normals for the energy variables.
                reading["solarRadiationMj"] = nasa["solarMonthMj"]
                reading["windSpeed100mKmh"] = nasa["wind100mMonthKmh"]
                reading["windPeak100mKmh"] = nasa["wind100mMonthKmh"] * 1.8

        if nasa is not None:
            sources.append("NASA POWER")

        if om is not None and nasa is not None:
            source = "Open-Meteo + NASA POWER Live"
        elif om is not None:
            source = "Open-Meteo Live"
        elif nasa is not None:
            source = "NASA POWER Climatology (Open-Meteo unavailable)"
        else:
            source = f"GREEN VISION offline climatology ({ZONE_LABELS[zone]['en']})"

        return {
            "source": source,
            "timestamp": _now_iso(),
            "liveTelemetry": om is not None,
            "dataSources": sources or ["GREEN VISION offline climatology"],
            "forecastDays": FORECAST_DAYS,
            "tempMaxC": _round(reading["tempMaxC"]),
            "tempMaxMeanC": _round(reading["tempMaxMeanC"]),
            "tempMinC": _round(reading["tempMinC"]),
            "solarRadiationMj": _round(reading["solarRadiationMj"], 2),
            "windSpeed100mKmh": _round(reading["windSpeed100mKmh"]),
            "windPeak100mKmh": _round(reading["windPeak100mKmh"]),
            "humidityPct": _round(reading["humidityPct"]),
            "precipitationMm": _round(reading["precipitationMm"], 2),
            "evapotranspirationMm": _round(reading["evapotranspirationMm"], 2),
            "soilMoisture": _round(reading["soilMoisture"], 3),
            "elevationM": reading.get("elevationM"),
            "days": reading.get("days", []),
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

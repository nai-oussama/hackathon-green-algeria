"""End-to-end orchestration: telemetry → scores → simulation → action plan (one call, < 10 ms offline)."""

from __future__ import annotations

import time
from typing import Any, Mapping

from .advisor import generate_action_plan, generate_action_plan_async
from .schemas import Telemetry
from .scoring import ENGINE_VERSION, score_location
from .simulator import ASSUMPTIONS, simulate
from .wilaya_kb import WILAYAS_BY_CODE, ZONE_LABELS

_COUNTRY = {"en": "Algeria", "fr": "Algérie", "ar": "الجزائر"}


def _location(scores: Mapping[str, Any], t: Telemetry, lang: str, place: str | None) -> dict[str, Any]:
    geo = scores["geo"]
    w = WILAYAS_BY_CODE[geo["wilayaCode"]]
    name = place or w.name(lang)
    return {
        "lat": t.lat,
        "lon": t.lon,
        "wilayaCode": w.code,
        "wilayaName": w.name(lang),
        "displayName": f"{name}, {w.name(lang)}, {_COUNTRY[lang]}" if place else f"{w.name(lang)}, {_COUNTRY[lang]}",
        "ecoZone": w.climate_zone,
        "ecoZoneLabel": ZONE_LABELS[w.climate_zone][lang],
        "name": name,
        "wilaya": w.name(lang),
        "country": _COUNTRY[lang],
    }


def _assemble(t: Telemetry, scores: dict[str, Any], sim: dict[str, Any], plan: dict[str, Any], lang: str, place: str | None,
              started: float) -> dict[str, Any]:
    return {
        "location": _location(scores, t, lang, place),
        "telemetry": t.model_dump(),
        "scores": scores,
        "simulation": sim,
        "projections": sim["projections"],
        "actionPlan": plan,
        "meta": {
            "engine": ENGINE_VERSION,
            "generator": plan["generator"],
            "lang": lang,
            "latencyMs": round((time.perf_counter() - started) * 1000, 3),
            "assumptions": dict(ASSUMPTIONS),
        },
    }


def _prepare(telemetry: Telemetry | Mapping[str, Any], budget_dzd: float, target_year: int, lang: str,
             project_override: str | None, wilaya_code: str | None) -> tuple[Telemetry, dict[str, Any], dict[str, Any], str]:
    t = telemetry if isinstance(telemetry, Telemetry) else Telemetry.model_validate(telemetry)
    lang = lang if lang in _COUNTRY else "en"
    scores = score_location(t, wilaya_code)
    sim = simulate(scores, budget_dzd, target_year, lang, project_override)
    return t, scores, sim, lang


def analyze_site(telemetry: Telemetry | Mapping[str, Any], budget_dzd: float = 500_000_000, target_year: int = 2030,
                 lang: str = "en", *, project_override: str | None = None, place: str | None = None,
                 wilaya_code: str | None = None, use_llm: bool = False) -> dict[str, Any]:
    """Full synchronous analysis of one location. ``use_llm=False`` keeps it deterministic and offline."""
    started = time.perf_counter()
    t, scores, sim, lang = _prepare(telemetry, budget_dzd, target_year, lang, project_override, wilaya_code)
    plan = generate_action_plan(scores, sim, lang, place=place, use_llm=use_llm)
    return _assemble(t, scores, sim, plan, lang, place, started)


async def analyze_site_async(telemetry: Telemetry | Mapping[str, Any], budget_dzd: float = 500_000_000, target_year: int = 2030,
                             lang: str = "en", *, project_override: str | None = None, place: str | None = None,
                             wilaya_code: str | None = None, use_llm: bool = True, client: Any = None) -> dict[str, Any]:
    """Async variant with optional live LLM enrichment (3.5 s budget, silent fallback)."""
    started = time.perf_counter()
    t, scores, sim, lang = _prepare(telemetry, budget_dzd, target_year, lang, project_override, wilaya_code)
    plan = await generate_action_plan_async(scores, sim, lang, place=place, use_llm=use_llm, client=client)
    return _assemble(t, scores, sim, plan, lang, place, started)

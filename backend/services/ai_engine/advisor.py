"""Hybrid multilingual AI Action-Plan generator (EN / FR / AR).

Mode 2 — deterministic policy engine (always available, < 2 ms): context-aware templates that
reference real Algerian institutions (Sonelgaz, CEREFE, DGF / Barrage Vert, ANRH, AEC, ADE,
Protection Civile) and are filled with the exact simulated numbers.

Mode 1 — optional live LLM enrichment: when ``ANTHROPIC_API_KEY`` or ``GEMINI_API_KEY`` is set
(environment or ``.env``), the deterministic plan is sent to the model as structured JSON facts and
the model rewrites the ``summary`` and ``executiveInsights``. The call has a strict 3.5 s budget;
any timeout, HTTP error, rate limit or malformed answer silently falls back to Mode 2.
"""

from __future__ import annotations

import asyncio
import json
import logging
import os
import re
import time
from collections import OrderedDict
from concurrent.futures import ThreadPoolExecutor
from concurrent.futures import TimeoutError as FutureTimeout
from typing import Any, Mapping

import httpx

from . import advisor_texts as T
from .simulator import PROJECTION_START_YEAR
from .wilaya_kb import GRID_TIER_LABELS, WILAYAS_BY_CODE

try:  # optional: python-dotenv is a declared dependency, but keep the engine importable without it
    from dotenv import find_dotenv, load_dotenv

    load_dotenv(find_dotenv(usecwd=True), override=False)
except ImportError:  # pragma: no cover
    pass

log = logging.getLogger("ai_engine.advisor")

LLM_TIMEOUT_S = 3.5
ANTHROPIC_URL = "https://api.anthropic.com/v1/messages"
GEMINI_URL = "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
_LANG_NAMES = {"en": "English", "fr": "French", "ar": "Modern Standard Arabic"}
_EXECUTOR = ThreadPoolExecutor(max_workers=4, thread_name_prefix="greenos-llm")
_CACHE: "OrderedDict[tuple, dict[str, Any]]" = OrderedDict()
_CACHE_MAX = 256


# ---------------------------------------------------------------------------
# Formatting helpers
# ---------------------------------------------------------------------------
def fmt_int(value: float, lang: str) -> str:
    s = f"{round(value):,}"
    return s.replace(",", " ") if lang == "fr" else s


def fmt_num(value: float, lang: str, digits: int = 1) -> str:
    s = f"{value:,.{digits}f}"
    if lang == "fr":
        s = s.replace(",", " ").replace(".", ",")
    return s


def _fmt_payback(payback: float | None, lang: str) -> str:
    if payback is None:
        return T.PAYBACK_NONE[lang]
    return T.YEARS_WORD[lang].format(v=fmt_num(payback, lang, 1))


def _priority(scores: Mapping[str, Any], project: str) -> str:
    fire = scores["wildfireRisk"]
    fire_season = scores.get("structuralWildfireRisk", fire)
    water = scores["waterShield"]
    if fire >= 70 or water >= 85 or (project == "FOREST_SHIELD" and fire_season >= 60):
        return "critical"
    if max(scores["solar"], scores["wind"], scores.get("hydrogenScore", 0)) >= 70 or fire >= 50 or water >= 65:
        return "high"
    return "strategic"


def _timelines(lang: str, target_year: int) -> list[str]:
    y0 = PROJECTION_START_YEAR
    y2 = min(y0 + 2, target_year)
    return [t.format(y0=y0, y1=y0 + 1, y2=y2, year=target_year) for t in T.TIMELINES[lang]]


def _variables(scores: Mapping[str, Any], sim: Mapping[str, Any], lang: str, place: str | None) -> dict[str, Any]:
    geo = scores["geo"]
    w = WILAYAS_BY_CODE[geo["wilayaCode"]]
    b = scores["scoreBreakdown"]
    snap = sim["targetYearSnapshot"]
    year = snap["year"]
    wilaya_name = w.name(lang)
    return {
        "place": place or wilaya_name,
        "wilaya": wilaya_name,
        "radiation": fmt_num(b["solar"]["rawMetric"], lang, 1),
        "windKmh": fmt_int(b["wind"]["rawMetric"], lang),
        "solar": scores["solar"],
        "windScore": scores["wind"],
        "water": scores["waterShield"],
        "fire": scores["wildfireRisk"],
        "fireSeason": scores.get("structuralWildfireRisk", scores["wildfireRisk"]),
        "h2": scores.get("hydrogenScore", 0),
        "capacity": fmt_num(sim["capacityMw"], lang, 2 if sim["capacityMw"] < 10 else 1),
        "gwh": fmt_num(sim["annualEnergyGwh"], lang, 2 if sim["annualEnergyGwh"] < 10 else 1),
        "gas": fmt_int(sim["annualNaturalGasSavedM3"], lang),
        "gasUsd": fmt_int(sim["annualGasExportValueUsd"], lang),
        "homes": fmt_int(sim["homesPowered"], lang),
        "jobs": fmt_int(sim["jobsCreated"], lang),
        "co2": fmt_int(sim["annualCo2SavedTons"], lang),
        "hectares": fmt_int(sim["irrigatedOrReforestedHectares"], lang),
        "desal": fmt_int(sim["desalinationM3PerDay"], lang),
        "payback": _fmt_payback(sim["paybackYears"], lang),
        "year": year,
        "hub": geo["nearestExportHub"],
        "hubKm": fmt_int(geo["exportHubDistanceKm"], lang),
        "s2Km": fmt_int(geo["south2DistanceKm"], lang),
        "bvKm": fmt_int(geo["barrageVertDistanceKm"], lang),
        "coastKm": fmt_int(geo["coastDistanceKm"], lang),
        "flagship": w.flagship[lang],
        "gridLabel": GRID_TIER_LABELS[w.grid_tier][lang],
        "budget": fmt_int(sim["budgetDzd"] / 1e6, lang),
        "benefit": fmt_int(sim["annualBenefitDzd"] / 1e6, lang),
        "cumCo2": fmt_int(snap["cumulativeCo2Tons"], lang),
        "cumGas": fmt_num(snap["cumulativeGasSavedMillionM3"], lang, 2),
        "temp": fmt_num(b["solar"]["subFactors"]["ambientTempMaxC"], lang, 1),
        "derate": fmt_num(b["solar"]["subFactors"]["thermalDeratePct"], lang, 1),
    }


def build_local_context(scores: Mapping[str, Any], sim: Mapping[str, Any], lang: str, v: Mapping[str, Any]) -> list[dict[str, str]]:
    c = T.CONTEXT
    geo = scores["geo"]
    tier = WILAYAS_BY_CODE[geo["wilayaCode"]].grid_tier
    fire = scores["wildfireRisk"]
    items: list[dict[str, str]] = [
        {"id": "sonelgaz", "tone": "info", "text": c["grid_isolated" if tier in ("piat", "sktm") else "grid"][lang].format(**v)},
    ]
    if fire >= 60:
        items.append({"id": "protectionCivile", "tone": "alert", "text": c["fire_alert"][lang].format(**v)})
    elif fire >= 35:
        items.append({"id": "protectionCivile", "tone": "warning", "text": c["fire_watch"][lang].format(**v)})
    else:
        items.append({"id": "protectionCivile", "tone": "good", "text": c["fire_low"][lang].format(**v)})
    water = scores["waterShield"]
    items.append({"id": "anrh", "tone": "warning" if water >= 60 else "info",
                  "text": c[f"water_{scores['waterIntervention']}"][lang].format(**v)})
    if scores["scoreBreakdown"]["solar"]["subFactors"]["thermalDeratePct"] >= 7.0:
        items.append({"id": "thermal", "tone": "warning", "text": c["heat"][lang].format(**v)})
    if scores.get("hydrogenScore", 0) >= 55:
        items.append({"id": "hydrogen", "tone": "good", "text": c["hydrogen"][lang].format(**v)})
    if geo["barrageVertDistanceKm"] <= 60 or sim["projectType"] == "GREEN_DAM":
        items.append({"id": "barrageVert", "tone": "good", "text": c["barrage_vert"][lang].format(**v)})
    items.append({"id": "anchor", "tone": "info", "text": c["anchor"][lang].format(**v)})
    return items


def build_deterministic_plan(scores: Mapping[str, Any], sim: Mapping[str, Any], lang: str = "en", place: str | None = None) -> dict[str, Any]:
    """Mode 2: instant deterministic trilingual action plan."""
    started = time.perf_counter()
    lang = lang if lang in T.TIMELINES else "en"
    project = sim["projectType"]
    tpl = T.PLANS[project][lang]
    v = _variables(scores, sim, lang, place)
    level = _priority(scores, project)
    timelines = _timelines(lang, v["year"])
    steps = [
        {"stepNumber": i + 1, "title": title.format(**v), "description": desc.format(**v), "timeline": timelines[i]}
        for i, (title, desc) in enumerate(tpl["steps"])
    ]
    return {
        "projectType": project,
        "lang": lang,
        "title": tpl["title"].format(**v),
        "summary": tpl["summary"].format(**v),
        "primaryAgency": tpl["agency"],
        "priorityTag": f"{T.PRIORITY_LEVELS[level][lang]} · {tpl['theme']}",
        "priorityLevel": level,
        "steps": steps,
        "localContext": build_local_context(scores, sim, lang, v),
        "executiveInsights": [s.format(**v) for s in T.INSIGHTS[lang]],
        "overallSustainability": scores["overallSustainability"],
        "generator": "deterministic",
        "latencyMs": round((time.perf_counter() - started) * 1000, 3),
    }


# ---------------------------------------------------------------------------
# Mode 1 — LLM enrichment
# ---------------------------------------------------------------------------
def llm_provider() -> str | None:
    if os.getenv("ANTHROPIC_API_KEY", "").strip():
        return "anthropic"
    if os.getenv("GEMINI_API_KEY", "").strip():
        return "gemini"
    return None


def _facts(scores: Mapping[str, Any], sim: Mapping[str, Any], plan: Mapping[str, Any]) -> dict[str, Any]:
    geo = scores["geo"]
    return {
        "wilaya": geo["wilayaName"], "wilayaCode": geo["wilayaCode"], "ecoZone": geo["ecoZone"],
        "scores": {k: scores[k] for k in ("solar", "wind", "waterShield", "wildfireRisk", "hydrogenScore", "overallSustainability")},
        "waterIntervention": scores["waterIntervention"],
        "package": sim["packageName"], "projectType": sim["projectType"],
        "budgetDzd": sim["budgetDzd"], "capacityMw": sim["capacityMw"], "annualEnergyGwh": sim["annualEnergyGwh"],
        "irrigatedOrReforestedHectares": sim["irrigatedOrReforestedHectares"], "desalinationM3PerDay": sim["desalinationM3PerDay"],
        "homesPowered": sim["homesPowered"], "jobsCreated": sim["jobsCreated"], "annualCo2SavedTons": sim["annualCo2SavedTons"],
        "annualNaturalGasSavedM3": sim["annualNaturalGasSavedM3"], "annualGasExportValueUsd": sim["annualGasExportValueUsd"],
        "paybackYears": sim["paybackYears"], "targetYear": sim["targetYearSnapshot"]["year"],
        "cumulativeCo2TonsAtTarget": sim["targetYearSnapshot"]["cumulativeCo2Tons"],
        "primaryAgency": plan["primaryAgency"], "deterministicSummary": plan["summary"],
    }


def _prompt(facts: Mapping[str, Any], lang: str) -> str:
    return (
        "You are a senior policy advisor to Algeria's Ministry of Energy Transition and Renewable Energies, writing for "
        f"wilaya decision-makers. Write in {_LANG_NAMES[lang]} only, fluent and natural (no machine-translation style).\n"
        "Use ONLY the facts below, keep every number exactly as given, and cite Algerian institutions (Sonelgaz, CEREFE, "
        "DGF/Barrage Vert, ANRH, AEC, ADE, Protection Civile) only where relevant.\n"
        'Return strictly one JSON object, no markdown: {"summary": "<3 sentences>", "executiveInsights": '
        '["<economics>", "<climate>", "<social or risk>"]}\n\n'
        f"FACTS = {json.dumps(facts, ensure_ascii=False)}"
    )


_JSON_RE = re.compile(r"\{.*\}", re.DOTALL)


def parse_llm_json(text: str) -> dict[str, Any]:
    """Extract and validate ``{"summary": str, "executiveInsights": [str, ...]}`` from a model answer."""
    match = _JSON_RE.search(text or "")
    if not match:
        raise ValueError("no JSON object in LLM answer")
    data = json.loads(match.group(0))
    summary = data.get("summary")
    insights = data.get("executiveInsights")
    if not isinstance(summary, str) or not (60 <= len(summary.strip()) <= 1500) or not re.search(r"\d", summary):
        raise ValueError("invalid summary")
    if not isinstance(insights, list) or not (1 <= len(insights) <= 4) or not all(isinstance(s, str) and 10 <= len(s) <= 600 for s in insights):
        raise ValueError("invalid executiveInsights")
    return {"summary": summary.strip(), "executiveInsights": [s.strip() for s in insights]}


def _request(provider: str, prompt: str) -> tuple[str, dict[str, str], dict[str, Any]]:
    if provider == "anthropic":
        return ANTHROPIC_URL, {
            "x-api-key": os.environ["ANTHROPIC_API_KEY"].strip(), "anthropic-version": "2023-06-01", "content-type": "application/json",
        }, {
            "model": os.getenv("ANTHROPIC_MODEL", "claude-haiku-5-5"), "max_tokens": 700, "temperature": 0.3,
            "messages": [{"role": "user", "content": prompt}],
        }
    model = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
    return GEMINI_URL.format(model=model), {
        "x-goog-api-key": os.environ["GEMINI_API_KEY"].strip(), "content-type": "application/json",
    }, {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {"maxOutputTokens": 700, "temperature": 0.3, "responseMimeType": "application/json"},
    }


def _extract_text(provider: str, payload: Mapping[str, Any]) -> str:
    if provider == "anthropic":
        return "".join(b.get("text", "") for b in payload.get("content", []) if b.get("type") == "text")
    return "".join(p.get("text", "") for p in payload["candidates"][0]["content"]["parts"])


def _cache_key(provider: str, scores: Mapping[str, Any], sim: Mapping[str, Any], lang: str) -> tuple:
    return (provider, scores["geo"]["wilayaCode"], sim["projectType"], lang, sim["budgetDzd"], sim["targetYearSnapshot"]["year"],
            scores["solar"], scores["wind"], scores["waterShield"], scores["wildfireRisk"])


def _cache_put(key: tuple, value: dict[str, Any]) -> None:
    _CACHE[key] = value
    _CACHE.move_to_end(key)
    while len(_CACHE) > _CACHE_MAX:
        _CACHE.popitem(last=False)


def _merge(plan: dict[str, Any], enriched: Mapping[str, Any], provider: str, started: float) -> dict[str, Any]:
    out = dict(plan)
    out["summary"] = enriched["summary"]
    out["executiveInsights"] = list(enriched["executiveInsights"])
    out["generator"] = f"{provider}-enriched"
    out["latencyMs"] = round((time.perf_counter() - started) * 1000, 3)
    return out


def _call_llm_sync(provider: str, prompt: str, timeout_s: float, transport: httpx.BaseTransport | None) -> dict[str, Any]:
    url, headers, body = _request(provider, prompt)
    with httpx.Client(timeout=httpx.Timeout(timeout_s), transport=transport) as client:
        resp = client.post(url, headers=headers, json=body)
        resp.raise_for_status()
        return parse_llm_json(_extract_text(provider, resp.json()))


def generate_action_plan(scores: Mapping[str, Any], sim: Mapping[str, Any], lang: str = "en", *, place: str | None = None,
                         use_llm: bool = True, timeout_s: float = LLM_TIMEOUT_S,
                         transport: httpx.BaseTransport | None = None) -> dict[str, Any]:
    """Synchronous hybrid generator. Never raises because of the LLM; worst case returns Mode 2 output."""
    started = time.perf_counter()
    plan = build_deterministic_plan(scores, sim, lang, place)
    provider = llm_provider() if use_llm else None
    if provider is None:
        return plan
    key = _cache_key(provider, scores, sim, plan["lang"])
    if key in _CACHE:
        return _merge(plan, _CACHE[key], provider, started)
    prompt = _prompt(_facts(scores, sim, plan), plan["lang"])
    future = _EXECUTOR.submit(_call_llm_sync, provider, prompt, timeout_s, transport)
    try:
        enriched = future.result(timeout=max(0.05, timeout_s - (time.perf_counter() - started)))
    except FutureTimeout:
        future.cancel()
        log.warning("LLM enrichment (%s) exceeded %.1fs — deterministic plan used", provider, timeout_s)
        return plan
    except Exception as exc:  # noqa: BLE001 - enrichment is strictly best-effort
        log.warning("LLM enrichment (%s) failed: %r — deterministic plan used", provider, exc)
        return plan
    _cache_put(key, enriched)
    return _merge(plan, enriched, provider, started)


async def generate_action_plan_async(scores: Mapping[str, Any], sim: Mapping[str, Any], lang: str = "en", *, place: str | None = None,
                                     use_llm: bool = True, timeout_s: float = LLM_TIMEOUT_S,
                                     client: httpx.AsyncClient | None = None) -> dict[str, Any]:
    """Async hybrid generator for FastAPI. Hard wall-clock budget of ``timeout_s`` via ``asyncio.wait_for``."""
    started = time.perf_counter()
    plan = build_deterministic_plan(scores, sim, lang, place)
    provider = llm_provider() if use_llm else None
    if provider is None:
        return plan
    key = _cache_key(provider, scores, sim, plan["lang"])
    if key in _CACHE:
        return _merge(plan, _CACHE[key], provider, started)
    url, headers, body = _request(provider, _prompt(_facts(scores, sim, plan), plan["lang"]))

    async def _call(c: httpx.AsyncClient) -> dict[str, Any]:
        resp = await c.post(url, headers=headers, json=body, timeout=timeout_s)
        resp.raise_for_status()
        return parse_llm_json(_extract_text(provider, resp.json()))

    try:
        if client is not None:
            enriched = await asyncio.wait_for(_call(client), timeout=timeout_s)
        else:
            async with httpx.AsyncClient() as own:
                enriched = await asyncio.wait_for(_call(own), timeout=timeout_s)
    except Exception as exc:  # noqa: BLE001 - includes asyncio.TimeoutError, HTTP 429/5xx, JSON errors
        log.warning("LLM enrichment (%s) failed: %r — deterministic plan used", provider, exc)
        return plan
    _cache_put(key, enriched)
    return _merge(plan, enriched, provider, started)

"""AI-suggested action plans: Groq first, then Gemini, then the rule-based plan.

The AI receives the site's live facts and the simulated results of every catalogued project for the
user's budget, chooses the project and writes the plan text. It never changes a score or a number:
the text is written without figures (the app shows the computed numbers next to it).

Token use is bounded on purpose:
  * one call per analysis, small output (LLM_MAX_OUTPUT_TOKENS), compact JSON prompt;
  * results cached for LLM_CACHE_TTL_S per site / language / budget / score band;
  * a daily token budget (LLM_DAILY_TOKEN_LIMIT) and a per-minute call cap (LLM_CALLS_PER_MINUTE);
    when exceeded, the rule-based plan is used until the window resets.
Keys are read from the environment only and are never logged.
"""

from __future__ import annotations

import json
import logging
import os
import re
import time
from collections import deque
from datetime import date
from typing import Any

import httpx
from cachetools import TTLCache

log = logging.getLogger("mawred.ai")

GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"
GEMINI_URL = "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
# Defaults checked against the live model lists (Groq GET /openai/v1/models, Gemini GET /v1beta/models).
DEFAULT_GROQ_MODEL = "openai/gpt-oss-120b"
DEFAULT_GEMINI_MODEL = "gemini-3.1-flash-lite"

LLM_TIMEOUT_S = float(os.getenv("LLM_TIMEOUT_S", "8.0"))
MAX_OUTPUT_TOKENS = int(os.getenv("LLM_MAX_OUTPUT_TOKENS", "900"))
DAILY_TOKEN_LIMIT = int(os.getenv("LLM_DAILY_TOKEN_LIMIT", "150000"))
CALLS_PER_MINUTE = int(os.getenv("LLM_CALLS_PER_MINUTE", "10"))
CACHE_TTL_S = int(os.getenv("LLM_CACHE_TTL_S", "21600"))
CHAT_MAX_OUTPUT_TOKENS = int(os.getenv("LLM_CHAT_MAX_OUTPUT_TOKENS", "500"))
CHAT_HISTORY = 6  # only the last messages are sent, to keep prompts small

# Fire-related projects are out of scope for MAWRED: such AI answers are rejected.
_FIRE_WORDS = re.compile(r"fire|incendi|حريق|حرائق", re.IGNORECASE)

LANG_NAMES = {"en": "English", "fr": "French", "ar": "Modern Standard Arabic"}

SYSTEM_PROMPT = (
    "You are a renewable-energy, water and land-use planning advisor for Algeria. You design one concrete, "
    "creative project for a site, using only the facts provided. Answer with JSON only."
)
CHAT_SYSTEM_PROMPT = (
    "You are MAWRED's assistant. You discuss one analysed site in Algeria, its live resource scores and the "
    "project suggested for it, and you can highlight on the map other places in Algeria where the same project "
    "fits. Use only the facts provided; never invent numbers, sources or claims, and never talk about fire. "
    "Answer with JSON only."
)


# ---------------------------------------------------------------------------
# Usage budget
# ---------------------------------------------------------------------------
class UsageBudget:
    def __init__(self) -> None:
        self.day = date.today()
        self.tokens = 0
        self.calls: deque[float] = deque()

    def _roll(self) -> None:
        today = date.today()
        if today != self.day:
            self.day, self.tokens = today, 0
        now = time.monotonic()
        while self.calls and now - self.calls[0] > 60:
            self.calls.popleft()

    def allow(self) -> bool:
        self._roll()
        return self.tokens < DAILY_TOKEN_LIMIT and len(self.calls) < CALLS_PER_MINUTE

    def record_call(self) -> None:
        self._roll()
        self.calls.append(time.monotonic())

    def record_tokens(self, n: int) -> None:
        self._roll()
        self.tokens += max(0, int(n))

    def snapshot(self) -> dict[str, int]:
        self._roll()
        return {"tokensToday": self.tokens, "dailyTokenLimit": DAILY_TOKEN_LIMIT,
                "callsLastMinute": len(self.calls), "callsPerMinuteLimit": CALLS_PER_MINUTE}


budget = UsageBudget()
_cache: TTLCache = TTLCache(maxsize=500, ttl=CACHE_TTL_S)


def providers() -> list[str]:
    """Configured providers, in the order they are tried."""
    return [name for name, env in (("groq", "GROQ_API_KEY"), ("gemini", "GEMINI_API_KEY")) if os.getenv(env)]


def model_for(provider: str) -> str:
    if provider == "groq":
        return os.getenv("GROQ_MODEL") or DEFAULT_GROQ_MODEL
    return os.getenv("GEMINI_MODEL") or DEFAULT_GEMINI_MODEL


def usage() -> dict[str, Any]:
    return {"providers": providers(), **budget.snapshot()}


def clear_cache() -> None:
    _cache.clear()


# ---------------------------------------------------------------------------
# Provider calls: return (text, total_tokens)
# ---------------------------------------------------------------------------
async def _call_groq(client: httpx.AsyncClient, prompt: str, system: str = SYSTEM_PROMPT,
                     max_tokens: int | None = None) -> tuple[str, int]:
    resp = await client.post(
        GROQ_URL,
        headers={"Authorization": f"Bearer {os.environ['GROQ_API_KEY']}", "content-type": "application/json"},
        json={
            "model": model_for("groq"),
            "messages": [{"role": "system", "content": system}, {"role": "user", "content": prompt}],
            "max_completion_tokens": max_tokens or MAX_OUTPUT_TOKENS,
            "temperature": 0.3,
            "reasoning_effort": "low",
            "response_format": {"type": "json_object"},
        },
        timeout=LLM_TIMEOUT_S,
    )
    resp.raise_for_status()
    body = resp.json()
    text = body["choices"][0]["message"].get("content") or ""
    return text, int((body.get("usage") or {}).get("total_tokens") or (len(prompt) + len(text)) // 4)


async def _call_gemini(client: httpx.AsyncClient, prompt: str, system: str = SYSTEM_PROMPT,
                       max_tokens: int | None = None) -> tuple[str, int]:
    resp = await client.post(
        GEMINI_URL.format(model=model_for("gemini")),
        headers={"x-goog-api-key": os.environ["GEMINI_API_KEY"], "content-type": "application/json"},
        json={
            "systemInstruction": {"parts": [{"text": system}]},
            "contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": {"maxOutputTokens": max_tokens or MAX_OUTPUT_TOKENS, "temperature": 0.3,
                                 "responseMimeType": "application/json"},
        },
        timeout=LLM_TIMEOUT_S,
    )
    resp.raise_for_status()
    body = resp.json()
    parts = body["candidates"][0]["content"].get("parts", [])
    text = "".join(p.get("text", "") for p in parts)
    return text, int((body.get("usageMetadata") or {}).get("totalTokenCount") or (len(prompt) + len(text)) // 4)


_CALLERS = {"groq": _call_groq, "gemini": _call_gemini}


# ---------------------------------------------------------------------------
# Prompt & validation
# ---------------------------------------------------------------------------
def build_prompt(facts: dict[str, Any], catalog: dict[str, dict[str, Any]], lang: str) -> str:
    compact = lambda o: json.dumps(o, ensure_ascii=False, separators=(",", ":"))  # noqa: E731
    return (
        f"Write every text field in {LANG_NAMES[lang]}.\n"
        f"Site facts (live data; scores are 0-100; waterShield higher = more water-secure):\n{compact(facts)}\n"
        "Project bases that THIS site's resources support, best resourceFit first, simulated for the user's budget "
        f"(capacityMw, annualGwh, jobs, paybackYears, co2TonsPerYear, landHa):\n{compact(catalog)}\n"
        "Design ONE concrete, creative project for this exact place. Choose its technical basis from the list "
        "above, preferring the highest resourceFit unless the site's constraints (water stress, grid distance, "
        "Barrage Vert belt, coast, city, farmland) clearly favour another. Then make it specific: what is built, "
        "where, who uses it and which local need it serves (for example farming, drinking water, cold storage, "
        "local industry, public services or transport). A generic technology label is not a project. Do not "
        "propose anything about fire, wildfire or firefighting. Prefer words to figures; if you use a figure, copy "
        "it exactly from the facts or the catalog. Do not add sources or claims that are not in the facts, and "
        "never attribute anything to an institution.\n"
        'Return JSON: {"projectType": basis key, "title": name of the project (max 80 characters), '
        '"summary": 2-3 sentences on what it is and why it fits this site\'s resources, '
        '"steps": exactly 3 items [{"title": short, "description": one sentence}] for months 0-6, 6-18 and 18-36, '
        '"alternatives": 0-2 items [{"projectType": other basis key, "reason": one sentence}]}'
    )


def _clip(value: Any, limit: int) -> str | None:
    if not isinstance(value, str):
        return None
    value = value.strip()
    return value[:limit] if value else None


def parse_plan(text: str, catalog_keys: set[str]) -> dict[str, Any] | None:
    """Validate the model's JSON. Returns a clean plan or None (then the rule-based plan is used)."""
    text = re.sub(r"^```(?:json)?\s*|\s*```$", "", (text or "").strip())
    try:
        data = json.loads(text)
    except (json.JSONDecodeError, TypeError):
        return None
    if not isinstance(data, dict) or data.get("projectType") not in catalog_keys:
        return None
    title, summary = _clip(data.get("title"), 120), _clip(data.get("summary"), 900)
    steps_in = data.get("steps")
    if not title or not summary or not isinstance(steps_in, list) or len(steps_in) != 3:
        return None
    steps = []
    for st in steps_in:
        if not isinstance(st, dict):
            return None
        st_title, st_desc = _clip(st.get("title"), 120), _clip(st.get("description"), 400)
        if not st_title or not st_desc:
            return None
        steps.append({"title": st_title, "description": st_desc})
    alternatives = []
    for alt in data.get("alternatives") or []:
        if (isinstance(alt, dict) and alt.get("projectType") in catalog_keys and alt["projectType"] != data["projectType"]
                and alt["projectType"] not in {a["projectType"] for a in alternatives}):
            reason = _clip(alt.get("reason"), 300)
            if reason:
                alternatives.append({"projectType": alt["projectType"], "reason": reason})
        if len(alternatives) == 2:
            break
    texts = [title, summary, *(f"{st['title']} {st['description']}" for st in steps), *(a["reason"] for a in alternatives)]
    if any(_FIRE_WORDS.search(t) for t in texts):
        return None  # fire-related projects are out of scope
    return {"projectType": data["projectType"], "title": title, "summary": summary, "steps": steps, "alternatives": alternatives}


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------
async def suggest_plan(client: httpx.AsyncClient, *, facts: dict[str, Any], catalog: dict[str, dict[str, Any]],
                       lang: str, cache_key: tuple) -> tuple[dict[str, Any], str, str] | None:
    """Return (plan, provider, model), or None when no AI answered within the limits."""
    names = providers()
    if not names:
        return None
    key = (lang, *cache_key)
    if key in _cache:
        return _cache[key]

    prompt = build_prompt(facts, catalog, lang)
    for provider in names:
        if not budget.allow():
            log.info("AI plan skipped: usage limit reached (%s)", budget.snapshot())
            return None
        budget.record_call()
        try:
            text, tokens = await _CALLERS[provider](client, prompt)
            budget.record_tokens(tokens)
            plan = parse_plan(text, set(catalog))
            if plan is None:
                raise ValueError("invalid plan JSON")
            result = (plan, provider, model_for(provider))
            _cache[key] = result
            return result
        except Exception as exc:  # noqa: BLE001 - AI is best-effort; the rule-based plan always works
            status = getattr(getattr(exc, "response", None), "status_code", None)
            log.warning("AI plan via %s failed (%s%s); trying the next option", provider, type(exc).__name__,
                        f", HTTP {status}" if status else "")
    return None


# ---------------------------------------------------------------------------
# Chat assistant (same providers, same daily budget, smaller answers)
# ---------------------------------------------------------------------------
_SIMILAR_WORDS = re.compile(
    r"where|other (place|area|site|wilaya)|similar|elsewhere|same project|où|ailleurs|autres? (lieux|zones|endroits|wilayas)"
    r"|أين|مناطق|أماكن|ولايات أخرى",
    re.IGNORECASE,
)


def wants_similar_areas(text: str) -> bool:
    """Rule-based intent check used when no AI is available."""
    return bool(_SIMILAR_WORDS.search(text or ""))


def build_chat_prompt(context: dict[str, Any], messages: list[dict[str, str]], lang: str) -> str:
    compact = lambda o: json.dumps(o, ensure_ascii=False, separators=(",", ":"))  # noqa: E731
    history = "\n".join(f"{m['role']}: {m['content'][:600]}" for m in messages[-CHAT_HISTORY:])
    from services.i18n import TECH_LABELS  # local import: i18n is only needed here
    ctx = dict(context)
    kind = ctx.pop("projectType", None)
    if kind in TECH_LABELS:
        ctx["projectKind"] = TECH_LABELS[kind][lang]
    return (
        f"Answer in {LANG_NAMES[lang]}, in at most 120 words, about the last user message.\n"
        f"Analysed site and suggested project (live data; scores 0-100):\n{compact(ctx)}\n"
        f"Conversation:\n{history}\n"
        "If the user wants to see where else in Algeria this project could be done (or similar places), set "
        "showSimilarAreas to true: the app will compute those places from live data, draw circles on the map and "
        "list them under your reply, so do not name places yourself in that case. Do not repeat coordinates and do "
        "not write numbers that are not in the facts. Call the project by its title or kind, never by an internal key "
        "written in capitals with underscores.\n"
        'Return JSON: {"reply": your answer, "showSimilarAreas": true or false, "count": 3 to 8}'
    )


def parse_chat(text: str) -> dict[str, Any] | None:
    text = re.sub(r"^```(?:json)?\s*|\s*```$", "", (text or "").strip())
    try:
        data = json.loads(text)
    except (json.JSONDecodeError, TypeError):
        return None
    if not isinstance(data, dict):
        return None
    reply = _clip(data.get("reply"), 1200)
    if not reply or _FIRE_WORDS.search(reply):
        return None
    count = data.get("count")
    count = min(8, max(3, int(count))) if isinstance(count, (int, float)) else 6
    return {"reply": reply, "showSimilarAreas": bool(data.get("showSimilarAreas")), "count": count}


async def chat(client: httpx.AsyncClient, *, context: dict[str, Any], messages: list[dict[str, str]],
               lang: str) -> dict[str, Any] | None:
    """Return {"reply", "showSimilarAreas", "count"} from the AI, or None (then the rule-based reply is used)."""
    prompt = build_chat_prompt(context, messages, lang)
    for provider in providers():
        if not budget.allow():
            return None
        budget.record_call()
        try:
            text, tokens = await _CALLERS[provider](client, prompt, CHAT_SYSTEM_PROMPT, CHAT_MAX_OUTPUT_TOKENS)
            budget.record_tokens(tokens)
            result = parse_chat(text)
            if result is None:
                raise ValueError("invalid chat JSON")
            return result
        except Exception as exc:  # noqa: BLE001 - the chat falls back to rule-based replies
            status = getattr(getattr(exc, "response", None), "status_code", None)
            log.warning("AI chat via %s failed (%s%s)", provider, type(exc).__name__, f", HTTP {status}" if status else "")
    return None

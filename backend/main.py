"""MAWRED — Geo-AI sustainability & clean-energy decision engine (FastAPI).

Run:  ./venv/bin/uvicorn main:app --reload --port 8000
Docs: http://localhost:8000/docs
"""

from __future__ import annotations

from dotenv import load_dotenv

load_dotenv()  # must run before the services read their env-based settings

import asyncio  # noqa: E402
import logging  # noqa: E402
import os  # noqa: E402
import time  # noqa: E402
from collections import defaultdict, deque  # noqa: E402
from contextlib import asynccontextmanager  # noqa: E402
from typing import Any  # noqa: E402

from fastapi import Depends, FastAPI, HTTPException, Query, Request  # noqa: E402
from fastapi.exceptions import RequestValidationError  # noqa: E402
from fastapi.middleware.cors import CORSMiddleware  # noqa: E402
from fastapi.middleware.gzip import GZipMiddleware  # noqa: E402
from fastapi.responses import JSONResponse  # noqa: E402
from starlette.exceptions import HTTPException as StarletteHTTPException  # noqa: E402

from data.wilayas import WILAYAS_BY_CODE, ZONE_LABELS, haversine_km  # noqa: E402
from schemas import (  # noqa: E402
    AnalyzeRequest,
    AnalyzeResponse,
    CompareRequest,
    CompareResponse,
    ChatRequest,
    ChatResponse,
    LoginRequest,
    LoginResponse,
    HealthResponse,
    Lang,
    PresetsResponse,
)
from services import i18n  # noqa: E402
from services.satellite import satellite_service  # noqa: E402
from services import ai_planner  # noqa: E402
from services import auth  # noqa: E402
from services.satellite import LiveDataUnavailable  # noqa: E402
from services.scoring import ENGINE_VERSION, analyze, find_similar_areas  # noqa: E402

logging.basicConfig(level=os.getenv("LOG_LEVEL", "INFO"), format="%(asctime)s %(levelname)s %(name)s: %(message)s")
log = logging.getLogger("mawred")

SERVICE_NAME = "MAWRED Geo-AI Engine"


@asynccontextmanager
async def lifespan(_: FastAPI):
    await satellite_service.start()
    log.info("%s started (engine %s, AI plans: %s)", SERVICE_NAME, ENGINE_VERSION, " > ".join(ai_planner.providers()) or "off, rule-based")
    try:
        yield
    finally:
        await satellite_service.close()
        log.info("%s stopped", SERVICE_NAME)


app = FastAPI(
    title=SERVICE_NAME,
    version="2.0.0",
    description="Geo-AI sustainability and clean-energy decision platform for Algeria's 69 wilayas.",
    lifespan=lifespan,
)

# CORS: only the frontend origins (Vite dev server and `vite preview`), plus any listed in CORS_ORIGINS.
DEFAULT_ORIGINS = ["http://localhost:5173", "http://127.0.0.1:5173", "http://localhost:4173", "http://127.0.0.1:4173"]
_extra_origins = [o.strip() for o in os.getenv("CORS_ORIGINS", "").split(",") if o.strip()]
app.add_middleware(
    CORSMiddleware,
    allow_origins=[*DEFAULT_ORIGINS, *_extra_origins],
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type", "Accept", "Authorization"],
)
app.add_middleware(GZipMiddleware, minimum_size=1024)

# Rate limiting: sliding one-minute window per client IP on the expensive endpoints.
RATE_LIMIT_PER_MIN = int(os.getenv("RATE_LIMIT_PER_MIN", "30"))
RATE_LIMITED_PATHS = {"/api/analyze", "/api/compare", "/api/chat", "/api/auth/login"}
_hits: dict[str, deque[float]] = defaultdict(deque)


@app.middleware("http")
async def rate_limit(request: Request, call_next):
    if request.method == "POST" and request.url.path in RATE_LIMITED_PATHS and RATE_LIMIT_PER_MIN > 0:
        ip = request.client.host if request.client else "unknown"
        now = time.monotonic()
        window = _hits[ip]
        while window and now - window[0] > 60:
            window.popleft()
        if len(window) >= RATE_LIMIT_PER_MIN:
            retry = max(1, int(60 - (now - window[0])) + 1)
            return JSONResponse(
                status_code=429,
                headers={"Retry-After": str(retry)},
                content={"error": "rate_limited", "message": f"Too many requests. Try again in {retry} s."},
            )
        window.append(now)
    return await call_next(request)


# ---------------------------------------------------------------- error handlers
@app.exception_handler(RequestValidationError)
async def validation_error_handler(_: Request, exc: RequestValidationError) -> JSONResponse:
    errors = [
        {"field": ".".join(str(p) for p in e["loc"] if p != "body"), "message": e["msg"]}
        for e in exc.errors()
    ]
    return JSONResponse(status_code=422, content={"error": "validation_error", "message": "Invalid request payload", "details": errors})


@app.exception_handler(StarletteHTTPException)
async def http_error_handler(_: Request, exc: StarletteHTTPException) -> JSONResponse:
    return JSONResponse(status_code=exc.status_code, content={"error": "http_error", "message": str(exc.detail)})


@app.exception_handler(LiveDataUnavailable)
async def live_data_unavailable_handler(_: Request, __: LiveDataUnavailable) -> JSONResponse:
    # No stored values are substituted: the client is told live data is unavailable right now.
    return JSONResponse(status_code=503, headers={"Retry-After": "30"},
                        content={"error": "live_data_unavailable", "message": "Live data is unavailable. Please try again."})


@app.exception_handler(Exception)
async def unhandled_error_handler(request: Request, exc: Exception) -> JSONResponse:
    log.exception("Unhandled error on %s %s", request.method, request.url.path)
    return JSONResponse(status_code=500, content={"error": "internal_error", "message": "The Geo-AI engine hit an unexpected error."})


# ---------------------------------------------------------------- endpoints
@app.get("/", include_in_schema=False)
async def root() -> dict[str, Any]:
    return {"service": SERVICE_NAME, "docs": "/docs", "health": "/health"}


@app.get("/health", response_model=HealthResponse)
async def health() -> dict[str, Any]:
    return {
        "status": "ok",
        "service": SERVICE_NAME,
        "cache_size": satellite_service.cache_size,
        "version": ENGINE_VERSION,
        "llm_providers": ai_planner.providers(),
        "ai_usage": ai_planner.budget.snapshot(),
        "auth": auth.enabled(),
    }


# ---------------------------------------------------------------- government sign-in
LOGIN_MAX_FAILURES, LOGIN_WINDOW_S = 5, 15 * 60
_login_failures: dict[str, deque[float]] = defaultdict(deque)


def require_session(request: Request) -> dict | None:
    """Protects the analysis services once a sign-in account is configured in backend/.env."""
    if not auth.enabled():
        return None
    header = request.headers.get("authorization", "")
    claims = auth.verify_token(header[7:] if header.lower().startswith("bearer ") else None)
    if claims is None:
        raise HTTPException(status_code=401, detail="Sign-in required.")
    return claims


@app.post("/api/auth/login", response_model=LoginResponse)
async def login_endpoint(req: LoginRequest, request: Request) -> dict[str, Any]:
    if not auth.enabled():
        raise HTTPException(status_code=503, detail="Sign-in is not configured on this server.")
    ip = request.client.host if request.client else "unknown"
    fails, now = _login_failures[ip], time.monotonic()
    while fails and now - fails[0] > LOGIN_WINDOW_S:
        fails.popleft()
    if len(fails) >= LOGIN_MAX_FAILURES:
        raise HTTPException(status_code=429, detail="Too many failed attempts. Try again in 15 minutes.")
    if not auth.check_credentials(req.email, req.password):
        fails.append(now)
        log.warning("Failed sign-in attempt from %s", ip)  # never the email or the password
        raise HTTPException(status_code=401, detail="Wrong email or password.")
    fails.clear()
    token, expires = auth.make_token(req.email)
    return {"token": token, "expiresAt": expires, "email": req.email.strip().lower()}


@app.get("/api/auth/me", response_model=LoginResponse)
async def me_endpoint(request: Request) -> dict[str, Any]:
    claims = require_session(request)
    if claims is None:
        raise HTTPException(status_code=404, detail="Sign-in is not configured on this server.")
    header = request.headers.get("authorization", "")
    return {"token": header[7:], "expiresAt": claims["exp"], "email": claims["sub"]}


@app.post("/api/analyze", response_model=AnalyzeResponse, dependencies=[Depends(require_session)])
async def analyze_endpoint(req: AnalyzeRequest) -> dict[str, Any]:
    return await analyze(req.lat, req.lon, req.budgetDzd, req.targetYear, req.lang)


def _winner(a: float, b: float, margin: float = 2.0) -> str:
    if abs(a - b) < margin:
        return "tie"
    return "A" if a > b else "B"


@app.post("/api/compare", response_model=CompareResponse, dependencies=[Depends(require_session)])
async def compare_endpoint(req: CompareRequest) -> dict[str, Any]:
    a, b = await asyncio.gather(
        analyze(req.pinA.lat, req.pinA.lon, req.budgetDzd, req.targetYear, req.lang),
        analyze(req.pinB.lat, req.pinB.lon, req.budgetDzd, req.targetYear, req.lang),
    )
    sa, sb = a["scores"], b["scores"]
    overall = _winner(sa["overallSustainability"], sb["overallSustainability"], margin=1.0)

    sites = {"A": a, "B": b}
    win_key = "A" if overall in ("A", "tie") else "B"
    lose_key = "B" if win_key == "A" else "A"
    w, lsite = sites[win_key], sites[lose_key]
    template = i18n.COMPARE[req.lang]["tie" if overall == "tie" else "rec"]
    recommendation = template.format(
        winner=win_key,
        winnerName=w["location"]["name"],
        winnerScore=w["scores"]["overallSustainability"],
        loserName=lsite["location"]["name"],
        loserScore=lsite["scores"]["overallSustainability"],
        winnerTech=w["simulation"]["recommendedTech"],
        loserTech=lsite["simulation"]["recommendedTech"],
    )
    return {
        "pinA": a,
        "pinB": b,
        "comparison": {
            "solarWinner": _winner(sa["solar"], sb["solar"]),
            "windWinner": _winner(sa["wind"], sb["wind"]),
            "waterWinner": _winner(sa["waterShield"], sb["waterShield"]),
            "overallWinner": overall,
            "distanceKm": round(haversine_km(req.pinA.lat, req.pinA.lon, req.pinB.lat, req.pinB.lon), 1),
            "recommendation": recommendation,
        },
    }


@app.post("/api/chat", response_model=ChatResponse, dependencies=[Depends(require_session)])
async def chat_endpoint(req: ChatRequest) -> dict[str, Any]:
    """Assistant about the suggested project; can circle on the map other places where it fits."""
    ctx = req.context.model_dump()
    messages = [m.model_dump() for m in req.messages]
    last = messages[-1]["content"]
    asks_where = ai_planner.wants_similar_areas(last)
    ai = await ai_planner.chat(satellite_service.client, context=ctx, messages=messages, lang=req.lang)
    if ai:
        # Circles only when the message really asks for other places (a greeting never triggers the map).
        reply, show, count, source = ai["reply"], ai["showSimilarAreas"] and asks_where, ai["count"], "llm"
    else:
        show, count, source = asks_where, 6, "rules"
        reply = i18n.chat_rule_reply(req.lang, last, ctx, show, greeting=ai_planner.is_greeting(last),
                                     day_limit=ai_planner.budget.day_spent())
    areas: list[dict[str, Any]] = []
    if show and ctx.get("projectType"):
        areas = await find_similar_areas(ctx["projectType"], ctx.get("wilayaCode"), count, req.lang)
        if not areas:
            reply = f"{reply} {i18n.CHAT['none'][req.lang]}" if source == "llm" else i18n.CHAT["none"][req.lang]
    return {"reply": reply, "areas": areas, "source": source}


@app.get("/api/presets", response_model=PresetsResponse)
async def presets_endpoint(lang: Lang = Query("en")) -> dict[str, Any]:
    presets = []
    for p in i18n.PRESETS:
        w = WILAYAS_BY_CODE[p["wilayaCode"]]
        presets.append({
            "id": p["id"],
            "name": w.name_en,
            "label": w.name(lang),
            "tag": p["tag"][lang],
            "wilayaCode": w.code,
            "wilayaName": w.name(lang),
            "ecoZone": w.zone,
            "ecoZoneLabel": ZONE_LABELS[w.zone][lang],
            "lat": p["lat"],
            "lon": p["lon"],
        })
    return {"lang": lang, "presets": presets}

"""Algeria GreenOS — Geo-AI sustainability & clean-energy decision engine (FastAPI).

Run:  ./venv/bin/uvicorn main:app --reload --port 8000
Docs: http://localhost:8000/docs
"""

from __future__ import annotations

from dotenv import load_dotenv

load_dotenv()  # must run before the services read their env-based settings

import asyncio  # noqa: E402
import logging  # noqa: E402
import os  # noqa: E402
from contextlib import asynccontextmanager  # noqa: E402
from typing import Any  # noqa: E402

from fastapi import FastAPI, Query, Request  # noqa: E402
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
    HealthResponse,
    Lang,
    PresetsResponse,
)
from services import i18n  # noqa: E402
from services.satellite import satellite_service  # noqa: E402
from services.scoring import ENGINE_VERSION, analyze, llm_provider  # noqa: E402

logging.basicConfig(level=os.getenv("LOG_LEVEL", "INFO"), format="%(asctime)s %(levelname)s %(name)s: %(message)s")
log = logging.getLogger("greenos")

SERVICE_NAME = "Algeria GreenOS Geo-AI Engine"


@asynccontextmanager
async def lifespan(_: FastAPI):
    await satellite_service.start()
    log.info("%s started (engine %s, LLM enrichment: %s)", SERVICE_NAME, ENGINE_VERSION, llm_provider() or "off")
    try:
        yield
    finally:
        await satellite_service.close()
        log.info("%s stopped", SERVICE_NAME)


app = FastAPI(
    title=SERVICE_NAME,
    version="2.0.0",
    description="Geo-AI sustainability and clean-energy decision platform for Algeria's 58 wilayas.",
    lifespan=lifespan,
)

_extra_origins = [o.strip() for o in os.getenv("CORS_ORIGINS", "").split(",") if o.strip()]
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173", "*", *_extra_origins],
    allow_credentials=False,  # required for the "*" wildcard to be honoured by browsers
    allow_methods=["*"],
    allow_headers=["*"],
)
app.add_middleware(GZipMiddleware, minimum_size=1024)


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
        "llm_provider": llm_provider(),
    }


@app.post("/api/analyze", response_model=AnalyzeResponse)
async def analyze_endpoint(req: AnalyzeRequest) -> dict[str, Any]:
    return await analyze(req.lat, req.lon, req.budgetDzd, req.targetYear, req.lang)


def _winner(a: float, b: float, margin: float = 2.0) -> str:
    if abs(a - b) < margin:
        return "tie"
    return "A" if a > b else "B"


@app.post("/api/compare", response_model=CompareResponse)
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
            "saferSite": _winner(sb["wildfireRisk"], sa["wildfireRisk"]),  # lower risk wins
            "overallWinner": overall,
            "distanceKm": round(haversine_km(req.pinA.lat, req.pinA.lon, req.pinB.lat, req.pinB.lon), 1),
            "recommendation": recommendation,
        },
    }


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

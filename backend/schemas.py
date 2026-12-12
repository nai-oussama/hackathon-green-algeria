"""Strict Pydantic v2 request / response models for the MAWRED API."""

from __future__ import annotations

from typing import Annotated, Any, Literal, Optional

from pydantic import BaseModel, ConfigDict, Field

Lang = Literal["en", "fr", "ar"]
EcoZone = Literal["coastal_tell", "high_plateaus", "saharan_oasis", "deep_sahara"]
ProjectType = Literal["SOLAR_FARM", "AGRIVOLTAICS", "WIND_FARM", "GREEN_DAM", "SOLAR_DESALINATION"]
Tone = Literal["info", "good", "warning", "alert"]

# Algeria bounding box (with a small margin for border clicks).
LAT_MIN, LAT_MAX = 18.8, 37.3
LON_MIN, LON_MAX = -8.8, 12.1
BUDGET_MIN, BUDGET_MAX = 50_000_000, 100_000_000_000


class _Strict(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)


# ---------------------------------------------------------------- requests
class Coordinates(_Strict):
    lat: float = Field(..., ge=LAT_MIN, le=LAT_MAX, description="Latitude inside Algeria (WGS84)")
    lon: float = Field(..., ge=LON_MIN, le=LON_MAX, description="Longitude inside Algeria (WGS84)")


class AnalyzeRequest(Coordinates):
    budgetDzd: float = Field(500_000_000, ge=BUDGET_MIN, le=BUDGET_MAX, description="Investment budget in Algerian dinars")
    targetYear: int = Field(2030, ge=2026, le=2035)
    lang: Lang = "en"

    model_config = ConfigDict(
        extra="forbid",
        json_schema_extra={"examples": [{"lat": 27.8742, "lon": -0.2939, "budgetDzd": 500000000, "targetYear": 2030, "lang": "en"}]},
    )


class CompareRequest(_Strict):
    pinA: Coordinates
    pinB: Coordinates
    budgetDzd: float = Field(500_000_000, ge=BUDGET_MIN, le=BUDGET_MAX)
    targetYear: int = Field(2030, ge=2026, le=2035)
    lang: Lang = "en"


# ---------------------------------------------------------------- response parts
class Location(BaseModel):
    lat: float
    lon: float
    wilayaCode: str = Field(..., pattern=r"^(0[1-9]|[1-5][0-9]|6[0-9])$")
    wilayaName: str
    displayName: str
    ecoZone: EcoZone
    ecoZoneLabel: str
    wilayaMethod: Literal["nominatim", "haversine"]
    name: str
    wilaya: str
    country: str
    source: Literal["nominatim", "haversine"]


class NasaClimatology(BaseModel):
    solarAnnualMj: float
    solarMonthMj: float
    wind100mAnnualKmh: float
    wind100mMonthKmh: float


class Satellite(BaseModel):
    source: str
    timestamp: str
    liveTelemetry: bool
    dataSources: list[str]
    forecastDays: int
    tempMaxC: float
    tempMaxMeanC: float
    tempMinC: float
    solarRadiationMj: float = Field(..., description="Mean daily shortwave radiation, MJ/m²/day")
    windSpeed100mKmh: float = Field(..., description="Mean hub-height (100 m) wind speed, km/h")
    windPeak100mKmh: float
    humidityPct: float
    precipitationMm: float = Field(..., description="Total precipitation over the forecast window, mm")
    evapotranspirationMm: float = Field(..., description="Total FAO-56 reference ET0 over the forecast window, mm")
    soilMoisture: float = Field(..., description="Mean volumetric soil moisture 0–7 cm, m³/m³")
    elevationM: Optional[float] = None
    current: Optional[dict[str, Any]] = None
    dust: Optional[dict[str, Any]] = None
    nasaClimatology: Optional[NasaClimatology] = None


class ScoreDetails(BaseModel):
    solarAnnualMj: Optional[float] = None
    clearSkyMj: float
    clearnessIndex: float
    solarStructural: Optional[int] = None
    thermalPenalty: float
    dustAod: Optional[float] = None
    dustPenalty: float
    blendedWind100mKmh: float
    et0DailyMm: float


class Scores(BaseModel):
    solar: int = Field(..., ge=0, le=100)
    wind: int = Field(..., ge=0, le=100)
    waterShield: int = Field(..., ge=0, le=100)
    overallSustainability: int = Field(..., ge=0, le=100)
    water: int = Field(..., ge=0, le=100, description="Alias of waterShield (frontend)")
    details: ScoreDetails


class ProjectionYear(BaseModel):
    year: int
    annualEnergyGwh: float
    cumulativeCo2Tons: int
    cumulativeEnergyGwh: float
    cumulativeGasSavedMillionM3: float
    cumulativeSavingsBillionDzd: float
    isTargetYear: bool


class Simulation(BaseModel):
    budgetDzd: int
    budgetUsdEquivalent: int
    recommendedTech: str
    projectType: ProjectType
    tech: Literal["solar", "wind"]
    capacityMw: float
    capacityFactor: float
    annualEnergyGwh: float
    landHectares: float
    irrigatedHectares: float
    reforestedHectares: float
    desalinationM3PerDay: int
    homesPowered: int
    jobsCreated: int
    annualCo2SavedTons: int
    annualNaturalGasSavedM3: int
    annualGasExportValueUsd: int
    paybackYears: Optional[float]
    targetYearSnapshot: ProjectionYear


class ContextItem(BaseModel):
    id: str
    tone: Tone
    text: str


class PlanStep(BaseModel):
    stepNumber: int
    title: str
    description: str
    timeline: str


class ActionPlan(BaseModel):
    projectType: ProjectType
    title: str
    summary: str
    primaryAgency: str
    priorityTag: str
    priorityLevel: Literal["critical", "high", "strategic"]
    steps: list[PlanStep]
    localContext: list[ContextItem]
    overallSustainability: int
    generator: str


class MinistryLayers(BaseModel):
    sonelgazGridDistanceKm: float
    gridReadiness: str
    gridReadinessLevel: Literal["high", "medium", "low"]
    gridNetwork: Literal["RIN", "PIAT", "SKTM"]
    nearestSubstation: str
    anrhAquiferStatus: str
    aquiferSystem: Literal["sass", "hoggar", "steppe", "coastal"]
    aquiferStressLevel: Literal["critical", "high", "moderate", "low"]
    barrageVertZone: bool
    barrageVertDistanceKm: float
    barrageVertStatus: str


# ---- frontend (api.js) compatibility blocks
class DayReading(BaseModel):
    date: str
    tempMax: Optional[float] = None
    rain: Optional[float] = None
    radiation: Optional[float] = None


class Metrics(BaseModel):
    tempMax: float
    tempPeak: float
    radiation: float
    wind100: float
    windPeak: float
    humidity: float
    rainTotal: float
    days: list[DayReading]
    source: Literal["live", "fallback"]
    fallbackFrom: Optional[str] = None
    current: Optional[dict[str, Any]] = None
    dustAod: Optional[float] = None
    fetchedAt: str


class PlanEstimate(BaseModel):
    budgetDzd: int
    tech: Literal["solar", "wind"]
    capacityMw: float
    hectares: float
    annualGwh: float
    homesPowered: int
    jobs: int
    gasSavedM3: int
    co2SavedTons: int


class RoadmapStep(BaseModel):
    step: int
    duration: str
    text: str


class PlanSource(BaseModel):
    """Who chose the project and wrote the plan text. Scores are always computed by the formulas."""
    kind: Literal["llm", "rules"]
    provider: Optional[Literal["groq", "gemini"]] = None
    model: Optional[str] = None


class Alternative(BaseModel):
    type: ProjectType
    title: str
    reason: str
    capacityMw: float
    paybackYears: Optional[float] = None


class LegacyPlan(BaseModel):
    type: ProjectType
    title: str
    rationale: str
    planSource: PlanSource
    alternatives: list[Alternative] = []
    estimate: PlanEstimate
    context: list[ContextItem]
    roadmap: list[RoadmapStep]
    confidence: Literal["high", "medium"]


class Meta(BaseModel):
    engine: str
    generator: str
    generatedAt: str
    targetYear: int
    lang: Lang
    cacheHit: bool
    latencyMs: float
    assumptions: dict[str, float]


class AnalyzeResponse(BaseModel):
    location: Location
    satellite: Satellite
    scores: Scores
    simulation: Simulation
    projections: list[ProjectionYear]
    actionPlan: ActionPlan
    ministryLayers: MinistryLayers
    # Frontend compatibility (src/services/api.js + DashboardPanel.jsx)
    id: str
    lat: float
    lon: float
    zone: Literal["tell", "tellForest", "steppe", "oasis", "sahara"]
    metrics: Metrics
    plan: LegacyPlan
    meta: Meta


class Comparison(BaseModel):
    solarWinner: Literal["A", "B", "tie"]
    windWinner: Literal["A", "B", "tie"]
    waterWinner: Literal["A", "B", "tie"]
    overallWinner: Literal["A", "B", "tie"]
    distanceKm: float
    recommendation: str


class CompareResponse(BaseModel):
    pinA: AnalyzeResponse
    pinB: AnalyzeResponse
    comparison: Comparison


class Preset(BaseModel):
    id: str
    name: str
    label: str
    tag: str
    wilayaCode: str
    wilayaName: str
    ecoZone: EcoZone
    ecoZoneLabel: str
    lat: float
    lon: float


class PresetsResponse(BaseModel):
    lang: Lang
    presets: list[Preset]


class ChatMessage(_Strict):
    role: Literal["user", "assistant"]
    content: str = Field(..., min_length=1, max_length=1000)


class ChatContext(_Strict):
    lat: float = Field(..., ge=-90, le=90)
    lon: float = Field(..., ge=-180, le=180)
    place: Optional[str] = Field(None, max_length=120)
    wilayaCode: Optional[str] = Field(None, max_length=2)
    projectType: Optional[ProjectType] = None
    projectTitle: Optional[str] = Field(None, max_length=200)
    scores: Optional[dict[str, int]] = None
    # What the analysis already shows, so detailed answers rest on its facts (never on invented ones).
    planSummary: Optional[str] = Field(None, max_length=800)
    planSteps: Optional[list[Annotated[str, Field(max_length=300)]]] = Field(None, max_length=4)
    localFacts: Optional[list[Annotated[str, Field(max_length=300)]]] = Field(None, max_length=8)
    estimate: Optional[dict[str, float]] = None


class ChatRequest(_Strict):
    lang: Lang = "en"
    messages: list[ChatMessage] = Field(..., min_length=1, max_length=12)
    context: ChatContext


class Area(BaseModel):
    lat: float
    lon: float
    radiusKm: float
    name: str
    wilayaCode: str
    fit: int
    scores: dict[str, int]


class ChatResponse(BaseModel):
    reply: str
    areas: list[Area]
    source: Literal["llm", "rules"]


class LoginRequest(_Strict):
    email: str = Field(..., min_length=3, max_length=200)
    password: str = Field(..., min_length=1, max_length=200)


class LoginResponse(BaseModel):
    token: str
    expiresAt: int
    email: str


class HealthResponse(BaseModel):
    status: Literal["ok"]
    service: str
    cache_size: int
    version: str
    llm_providers: list[str] = []
    ai_usage: dict[str, int] = {}
    auth: bool = False

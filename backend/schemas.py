"""Strict Pydantic v2 request / response models for the Algeria GreenOS API."""

from __future__ import annotations

from typing import Literal, Optional

from pydantic import BaseModel, ConfigDict, Field

Lang = Literal["en", "fr", "ar"]
EcoZone = Literal["coastal_tell", "high_plateaus", "saharan_oasis", "deep_sahara"]
ProjectType = Literal["SOLAR_FARM", "AGRIVOLTAICS", "WIND_FARM", "FOREST_SHIELD", "URBAN_ROOFTOP", "GREEN_DAM", "SOLAR_DESALINATION", "HYBRID_WIND_SOLAR"]
Priority = Literal["solar", "wind", "water", "reforestation", "balanced"]
Winner = Literal["A", "B", "tie"]
Tone = Literal["info", "good", "warning", "alert"]

# Algeria bounding box (with a small margin for border clicks).
LAT_MIN, LAT_MAX = 18.8, 37.3
LON_MIN, LON_MAX = -8.8, 12.1
BUDGET_MIN, BUDGET_MAX = 1_000_000, 100_000_000_000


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
    wilayaCode: str = Field(..., pattern=r"^(0[1-9]|[1-4][0-9]|5[0-8])$")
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
    nasaClimatology: Optional[NasaClimatology] = None


class ScoreDetails(BaseModel):
    solarAnnualMj: float
    clearSkyMj: float
    clearnessIndex: float
    solarStructural: int
    thermalPenalty: float
    blendedWind100mKmh: float
    windCorridorBonus: float
    et0DailyMm: float
    heatIndex: int
    drynessIndex: int
    fuelFactor: float


class ScoreFactor(BaseModel):
    """Explainable decomposition of one score (ai_engine)."""

    score: int = Field(..., ge=0, le=100)
    rawMetric: float
    rawMetricName: str
    rawMetricUnit: str
    baseScore: float
    climateAdjustment: float
    adjustmentReason: str
    confidence: float = Field(..., ge=0, le=1)
    dominantDriver: str
    subFactors: dict[str, float | str]


class ScoreBreakdown(BaseModel):
    solar: ScoreFactor
    wind: ScoreFactor
    waterShield: ScoreFactor
    wildfireRisk: ScoreFactor
    hydrogenScore: ScoreFactor


class Scores(BaseModel):
    solar: int = Field(..., ge=0, le=100)
    wind: int = Field(..., ge=0, le=100)
    waterShield: int = Field(..., ge=0, le=100, description="Water-stress urgency & impact potential of water-shield tech (higher = more urgent)")
    wildfireRisk: int = Field(..., ge=0, le=100)
    overallSustainability: int = Field(..., ge=0, le=100)
    water: int = Field(..., ge=0, le=100, description="Alias of waterShield (frontend)")
    fire: int = Field(..., ge=0, le=100, description="Alias of wildfireRisk (frontend)")
    details: ScoreDetails
    hydrogenScore: Optional[int] = Field(None, ge=0, le=100, description="Green-hydrogen & export readiness")
    waterIntervention: Optional[Literal["SOLAR_RO_DESALINATION", "SOLAR_AQUIFER_DRIP", "HILL_RESERVOIRS_REUSE"]] = None
    structuralWildfireRisk: Optional[int] = Field(None, ge=0, le=100, description="Fire-season climatological risk of the wilaya")
    structuralWaterStress: Optional[int] = Field(None, ge=0, le=100, description="Climatological water stress of the wilaya")
    scoreBreakdown: Optional[ScoreBreakdown] = None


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
    # ai_engine extensions (optional, additive)
    packageName: Optional[str] = None
    autoSelected: Optional[bool] = None
    irrigatedOrReforestedHectares: Optional[float] = None
    annualWaterM3: Optional[int] = None
    constructionJobs: Optional[int] = None
    permanentJobs: Optional[int] = None
    annualOpexDzd: Optional[int] = None
    annualBenefitDzd: Optional[int] = None
    capexBreakdownDzd: Optional[dict[str, int]] = None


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
    executiveInsights: list[str] = Field(default_factory=list)
    lang: Optional[Lang] = None
    latencyMs: Optional[float] = None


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


class LegacyPlan(BaseModel):
    type: ProjectType
    title: str
    rationale: str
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


class CategoryResult(BaseModel):
    category: Literal["solar", "wind", "waterShield", "wildfireSafety", "gasSavings"]
    label: str
    valueA: float
    valueB: float
    winner: Winner


class Comparison(BaseModel):
    solarWinner: Winner
    windWinner: Winner
    waterWinner: Winner
    saferSite: Winner
    overallWinner: Winner
    distanceKm: float
    recommendation: str
    gasWinner: Optional[Winner] = None
    categories: list[CategoryResult] = Field(default_factory=list)
    winsA: Optional[int] = None
    winsB: Optional[int] = None


class CompareResponse(BaseModel):
    pinA: AnalyzeResponse
    pinB: AnalyzeResponse
    comparison: Comparison


class RankedWilaya(BaseModel):
    rank: int
    wilayaCode: str = Field(..., pattern=r"^(0[1-9]|[1-4][0-9]|5[0-8])$")
    wilayaName: str
    wilayaNameFr: str
    wilayaNameAr: str
    ecoZone: EcoZone
    lat: float
    lon: float
    priorityScore: float
    projectType: ProjectType
    packageName: str
    allocatedBudgetDzd: int
    capacityMw: float
    annualEnergyGwh: float
    irrigatedOrReforestedHectares: float
    desalinationM3PerDay: int
    annualCo2SavedTons: int
    annualNaturalGasSavedM3: int
    jobsCreated: int
    paybackYears: Optional[float]
    scores: dict[str, int]
    rationale: str


class RankResponse(BaseModel):
    budgetDzd: int
    priority: Priority
    topK: int
    evaluatedWilayas: int
    totals: dict[str, float]
    ranking: list[RankedWilaya]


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


class HealthResponse(BaseModel):
    status: Literal["ok"]
    service: str
    cache_size: int
    version: str
    llm_provider: Optional[str] = None

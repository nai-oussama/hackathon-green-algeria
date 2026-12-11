"""Pydantic v2 models for the GreenOS AI engine.

Field names follow the Algeria GreenOS FastAPI backend (``schemas.py``) and the React frontend
(``src/services/api.js``) verbatim, so engine outputs can be returned by the API unchanged.
"""

from __future__ import annotations

from typing import Literal, Optional

from pydantic import AliasChoices, BaseModel, ConfigDict, Field, model_validator

Lang = Literal["en", "fr", "ar"]
LANGS: tuple[str, ...] = ("en", "fr", "ar")
EcoZone = Literal["coastal_tell", "high_plateaus", "saharan_oasis", "deep_sahara"]
ProjectType = Literal[
    "SOLAR_FARM", "AGRIVOLTAICS", "HYBRID_WIND_SOLAR", "SOLAR_DESALINATION", "GREEN_DAM", "FOREST_SHIELD",
    "WIND_FARM", "URBAN_ROOFTOP",
]
Tone = Literal["info", "good", "warning", "alert"]
Priority = Literal["solar", "wind", "water", "reforestation", "balanced"]
Winner = Literal["A", "B", "tie"]
WaterIntervention = Literal["SOLAR_RO_DESALINATION", "SOLAR_AQUIFER_DRIP", "HILL_RESERVOIRS_REUSE"]

# Algeria bounding box (with a small margin for border clicks) — identical to the backend.
LAT_MIN, LAT_MAX = 18.8, 37.3
LON_MIN, LON_MAX = -8.8, 12.1
BUDGET_MIN, BUDGET_MAX = 1_000_000, 100_000_000_000
YEAR_MIN, YEAR_MAX = 2026, 2035


class Telemetry(BaseModel):
    """Climate telemetry for one location.

    ``precipitationMm`` and ``et0EvapotranspirationMm`` are totals over ``windowDays`` days (the
    backend sends a 3-day Open-Meteo window; representative profiles use ``windowDays = 1``).
    ``evapotranspirationMm`` (backend name) and ``forecastDays`` are accepted as aliases.
    """

    model_config = ConfigDict(extra="ignore", populate_by_name=True)

    lat: float = Field(..., ge=LAT_MIN, le=LAT_MAX)
    lon: float = Field(..., ge=LON_MIN, le=LON_MAX)
    tempMaxC: float = Field(..., ge=-20, le=60)
    tempMinC: float = Field(..., ge=-30, le=50)
    solarRadiationMj: float = Field(..., ge=0, le=40, description="Mean daily shortwave radiation, MJ/m²/day")
    windSpeed100mKmh: float = Field(..., ge=0, le=200, description="Mean 100 m hub-height wind speed, km/h")
    humidityPct: float = Field(..., ge=0, le=100)
    precipitationMm: float = Field(..., ge=0, le=2000)
    et0EvapotranspirationMm: float = Field(
        ..., ge=0, le=500, validation_alias=AliasChoices("et0EvapotranspirationMm", "evapotranspirationMm")
    )
    soilMoisture: float = Field(..., ge=0, le=0.7, description="Volumetric soil moisture, m³/m³")
    windowDays: int = Field(1, ge=1, le=31, validation_alias=AliasChoices("windowDays", "forecastDays"))
    elevationM: Optional[float] = Field(None, ge=-100, le=3500)
    solarAnnualMj: Optional[float] = Field(None, ge=0, le=40, description="Long-term annual-mean GHI (e.g. NASA POWER)")
    windAnnualKmh: Optional[float] = Field(None, ge=0, le=200, description="Long-term annual-mean 100 m wind")
    liveTelemetry: bool = True

    @model_validator(mode="after")
    def _check_temperatures(self) -> "Telemetry":
        if self.tempMinC > self.tempMaxC:
            raise ValueError("tempMinC must not exceed tempMaxC")
        return self


class ScoreFactor(BaseModel):
    """Explainable decomposition of one 0–100 score."""

    score: int = Field(..., ge=0, le=100)
    rawMetric: float
    rawMetricName: str
    rawMetricUnit: str
    baseScore: float
    climateAdjustment: float = Field(..., description="Points added (+) or removed (−) by climate/geography rules")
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


class GeoContext(BaseModel):
    wilayaCode: str = Field(..., pattern=r"^(0[1-9]|[1-4][0-9]|5[0-8])$")
    wilayaName: str
    wilayaNameFr: str
    wilayaNameAr: str
    ecoZone: EcoZone
    gridTier: str
    distanceToSeatKm: float
    elevationM: float
    coastDistanceKm: float
    nearestExportHub: str
    exportHubDistanceKm: float
    south2DistanceKm: float
    barrageVertDistanceKm: float
    fuelLoad: float
    agrivoltaicZone: bool
    windCorridorBonus: float


class ScoreResult(BaseModel):
    solar: int = Field(..., ge=0, le=100)
    wind: int = Field(..., ge=0, le=100)
    waterShield: int = Field(..., ge=0, le=100, description="Water-stress urgency & impact potential of water-shield tech")
    wildfireRisk: int = Field(..., ge=0, le=100)
    hydrogenScore: int = Field(..., ge=0, le=100)
    overallSustainability: int = Field(..., ge=0, le=100)
    water: int = Field(..., ge=0, le=100, description="Alias of waterShield (frontend)")
    fire: int = Field(..., ge=0, le=100, description="Alias of wildfireRisk (frontend)")
    waterIntervention: WaterIntervention
    structuralWildfireRisk: int = Field(..., ge=0, le=100, description="Fire-season (summer) climatological risk")
    structuralWaterStress: int = Field(..., ge=0, le=100, description="Climatological water stress of the wilaya")
    scoreBreakdown: ScoreBreakdown
    geo: GeoContext


class ProjectionYear(BaseModel):
    year: int
    annualEnergyGwh: float
    cumulativeCo2Tons: int
    cumulativeEnergyGwh: float
    cumulativeGasSavedMillionM3: float
    cumulativeSavingsBillionDzd: float
    isTargetYear: bool


class PackageCandidate(BaseModel):
    projectType: ProjectType
    packageName: str
    eligible: bool
    suitability: float
    financialRoiPct: float
    impactRoiPct: float


class Simulation(BaseModel):
    budgetDzd: int
    budgetUsdEquivalent: int
    recommendedTech: str
    packageName: str
    projectType: ProjectType
    tech: Literal["solar", "wind"]
    autoSelected: bool
    capacityMw: float
    capacityFactor: float
    annualEnergyGwh: float
    landHectares: float
    irrigatedHectares: float
    reforestedHectares: float
    irrigatedOrReforestedHectares: float
    desalinationM3PerDay: int
    annualWaterM3: int = Field(..., description="Water supplied (desalination), saved (smart drip) or mobilised (hill reservoirs) per year")
    homesPowered: int
    jobsCreated: int
    constructionJobs: int
    permanentJobs: int
    annualCo2SavedTons: int
    annualNaturalGasSavedM3: int
    annualGasExportValueUsd: int
    annualOpexDzd: int
    annualBenefitDzd: int
    paybackYears: Optional[float]
    capexBreakdownDzd: dict[str, int]
    candidates: list[PackageCandidate]
    targetYearSnapshot: ProjectionYear
    projections: list[ProjectionYear]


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
    lang: Lang
    title: str
    summary: str
    primaryAgency: str
    priorityTag: str
    priorityLevel: Literal["critical", "high", "strategic"]
    steps: list[PlanStep] = Field(..., min_length=3, max_length=3)
    localContext: list[ContextItem]
    executiveInsights: list[str]
    overallSustainability: int
    generator: str
    latencyMs: float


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
    gasWinner: Winner
    overallWinner: Winner
    distanceKm: float
    categories: list[CategoryResult]
    winsA: int
    winsB: int
    recommendation: str
    lang: Lang


class RankedWilaya(BaseModel):
    rank: int
    wilayaCode: str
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


class Portfolio(BaseModel):
    budgetDzd: int
    priority: Priority
    topK: int
    evaluatedWilayas: int
    totals: dict[str, float]
    ranking: list[RankedWilaya]

"""Algeria GreenOS AI engine.

Geo-AI scoring (Layer A), DZD techno-economic simulation & 2026–2035 trajectories (Layer B),
hybrid trilingual action planning, multi-site comparison and 58-wilaya portfolio optimisation.

The package uses only relative imports, so it works both standalone (``import ai_engine``) and
vendored inside the FastAPI backend (``from services import ai_engine``).
"""

from .advisor import build_deterministic_plan, generate_action_plan, generate_action_plan_async, llm_provider
from .optimizer import compare_sites, rank_best_wilayas
from .pipeline import analyze_site, analyze_site_async
from .schemas import (
    ActionPlan,
    Comparison,
    Portfolio,
    ProjectionYear,
    ScoreBreakdown,
    ScoreResult,
    Simulation,
    Telemetry,
)
from .scoring import ENGINE_VERSION, score_location
from .simulator import ASSUMPTIONS, PACKAGES, TECH_LABELS, select_package, simulate
from .wilaya_kb import WILAYAS, WILAYAS_BY_CODE, get_wilaya, nearest_wilaya, representative_telemetry

__version__ = "3.0.0"

__all__ = [
    "ASSUMPTIONS", "ENGINE_VERSION", "PACKAGES", "TECH_LABELS", "WILAYAS", "WILAYAS_BY_CODE", "__version__",
    "ActionPlan", "Comparison", "Portfolio", "ProjectionYear", "ScoreBreakdown", "ScoreResult", "Simulation", "Telemetry",
    "analyze_site", "analyze_site_async", "build_deterministic_plan", "compare_sites", "generate_action_plan",
    "generate_action_plan_async", "get_wilaya", "llm_provider", "nearest_wilaya", "rank_best_wilayas",
    "representative_telemetry", "score_location", "select_package", "simulate",
]

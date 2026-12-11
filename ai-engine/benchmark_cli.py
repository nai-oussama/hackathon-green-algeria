#!/usr/bin/env python3
"""Algeria GreenOS AI engine — terminal demo & latency benchmark.

Runs the full pipeline (scoring → DZD simulation → trilingual action plan) for Adrar, Algiers,
Tizi Ouzou, Ghardaïa and Biskra on their representative climate profiles, prints a comparison table,
the EN / FR / AR plans, a head-to-head comparison, a 58-wilaya portfolio, and latency statistics.

Usage:  ./venv/bin/python benchmark_cli.py [--budget 500000000] [--year 2030] [--runs 200] [--season annual|summer]
Exit code 1 if any location exceeds the 10 ms engine budget.
"""

from __future__ import annotations

import argparse
import statistics
import sys
import time

from ai_engine import ENGINE_VERSION, analyze_site, compare_sites, llm_provider, rank_best_wilayas, representative_telemetry

SITES: tuple[tuple[str, str], ...] = (("Adrar", "01"), ("Algiers", "16"), ("Tizi Ouzou", "15"), ("Ghardaïa", "47"), ("Biskra", "07"))
LATENCY_BUDGET_MS = 10.0
BOLD, DIM, GREEN, RED, CYAN, RESET = "\033[1m", "\033[2m", "\033[32m", "\033[31m", "\033[36m", "\033[0m"


def _color() -> bool:
    return sys.stdout.isatty()


def c(text: str, code: str) -> str:
    return f"{code}{text}{RESET}" if _color() else text


def rule(char: str = "─", width: int = 150) -> str:
    return char * width


def measure(code: str, budget: float, year: int, season: str, runs: int) -> list[float]:
    t = representative_telemetry(code, season)  # type: ignore[arg-type]
    samples = []
    for i in range(runs):
        lang = ("en", "fr", "ar")[i % 3]
        started = time.perf_counter()
        analyze_site(t, budget, year, lang)
        samples.append((time.perf_counter() - started) * 1000)
    return samples


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--budget", type=float, default=500_000_000, help="budget per site in DZD (default 500 M)")
    ap.add_argument("--year", type=int, default=2030, help="target year 2026–2035 (default 2030)")
    ap.add_argument("--runs", type=int, default=200, help="timed runs per site (default 200)")
    ap.add_argument("--season", choices=("annual", "summer"), default="annual", help="representative climate profile")
    args = ap.parse_args()

    print(c(rule("═"), CYAN))
    print(c(f" ALGERIA GREENOS · Geo-AI engine {ENGINE_VERSION} · budget {args.budget / 1e6:,.0f} M DZD per site · "
            f"target {args.year} · {args.season} climate profile · LLM: {llm_provider() or 'off (deterministic)'}", BOLD))
    print(c(rule("═"), CYAN))

    results = {}
    first_call = {}
    for name, code in SITES:
        t = representative_telemetry(code, args.season)  # type: ignore[arg-type]
        started = time.perf_counter()
        results[name] = {lang: analyze_site(t, args.budget, args.year, lang) for lang in ("en", "fr", "ar")}
        first_call[name] = (time.perf_counter() - started) * 1000 / 3

    header = (f"{'Site':<11}{'Zone':<15}{'Solar':>6}{'Wind':>6}{'Water':>6}{'Fire':>6}{'Fire*':>6}{'H2':>5}{'Ovr':>5}  "
              f"{'Package':<44}{'MW':>7}{'GWh/y':>8}{'Gas m³/y':>12}{'CO2 t/y':>9}{'Ha':>7}{'Jobs':>6}{'Payback':>9}")
    print(c(header, BOLD))
    print(rule())
    for name, _ in SITES:
        r = results[name]["en"]
        s, sim = r["scores"], r["simulation"]
        payback = f"{sim['paybackYears']:.1f} y" if sim["paybackYears"] is not None else "n/a"
        print(f"{name:<11}{r['location']['ecoZone']:<15}{s['solar']:>6}{s['wind']:>6}{s['waterShield']:>6}{s['wildfireRisk']:>6}"
              f"{s['structuralWildfireRisk']:>6}{s['hydrogenScore']:>5}{s['overallSustainability']:>5}  {sim['packageName']:<44}"
              f"{sim['capacityMw']:>7.2f}{sim['annualEnergyGwh']:>8.2f}{sim['annualNaturalGasSavedM3']:>12,}{sim['annualCo2SavedTons']:>9,}"
              f"{sim['irrigatedOrReforestedHectares']:>7,.0f}{sim['jobsCreated']:>6}{payback:>9}")
    print(c("Fire* = fire-season (summer) structural risk · Water = water-stress urgency (higher = more impact for water-shield tech)", DIM))

    print()
    print(c(" Explainable drivers (dominant driver · confidence)", BOLD))
    print(rule())
    for name, _ in SITES:
        b = results[name]["en"]["scores"]["scoreBreakdown"]
        parts = [f"{k}: {v['dominantDriver']} ({v['confidence']:.2f})" for k, v in b.items()]
        print(f"{name:<11}" + " · ".join(parts))
        print(f"{'':<11}" + c(f"water shield → {results[name]['en']['scores']['waterIntervention']}; "
                              f"solar → {b['solar']['adjustmentReason']}", DIM))

    for lang, label in (("en", "ENGLISH"), ("fr", "FRANÇAIS"), ("ar", "العربية")):
        print()
        print(c(rule("═"), CYAN))
        print(c(f" AI ACTION PLANS · {label}", BOLD))
        print(c(rule("═"), CYAN))
        for name, _ in SITES:
            plan = results[name][lang]["actionPlan"]
            print(c(f"■ {plan['title']}", BOLD) + c(f"   [{plan['priorityTag']}]", DIM))
            print(f"  {plan['summary']}")
            print(c(f"  ↳ {plan['primaryAgency']}", DIM))
            for st in plan["steps"]:
                print(f"    {st['stepNumber']}. {st['title']} — {st['timeline']}")
            print()

    print(c(rule("═"), CYAN))
    print(c(" HEAD-TO-HEAD · Adrar vs Tizi Ouzou", BOLD))
    print(c(rule("═"), CYAN))
    for lang in ("en", "fr", "ar"):
        cmp_ = compare_sites(results["Adrar"][lang], results["Tizi Ouzou"][lang], lang)
        winners = " ".join(f"{cat['label']}={cat['winner']}" for cat in cmp_["categories"])
        print(f"[{lang}] {winners} → overall {cmp_['overallWinner']} ({cmp_['distanceKm']:,.0f} km)")
        print(f"     {cmp_['recommendation']}")

    print()
    print(c(rule("═"), CYAN))
    print(c(" NATIONAL PORTFOLIO · 5 billion DZD · top-5 wilayas per priority", BOLD))
    print(c(rule("═"), CYAN))
    for priority in ("balanced", "solar", "wind", "water", "reforestation"):
        started = time.perf_counter()
        pf = rank_best_wilayas(5_000_000_000, priority, 5)
        ms = (time.perf_counter() - started) * 1000
        picks = ", ".join(f"{r['wilayaName']} ({r['projectType']}, {r['allocatedBudgetDzd'] / 1e6:,.0f} M)" for r in pf["ranking"])
        tot = pf["totals"]
        print(f"{priority:<14}{picks}")
        print(c(f"{'':<14}totals: {tot['capacityMw']:,.1f} MW · {tot['annualCo2SavedTons']:,.0f} t CO₂/y · "
                f"{tot['annualNaturalGasSavedM3'] / 1e6:,.1f} M m³ gas/y · {tot['jobsCreated']:,.0f} jobs · {ms:.1f} ms", DIM))

    print()
    print(c(rule("═"), CYAN))
    print(c(f" LATENCY · full pipeline (score + simulate + trilingual plan), {args.runs} runs per site", BOLD))
    print(c(rule("═"), CYAN))
    print(c(f"{'Site':<12}{'first call':>12}{'mean':>10}{'p50':>10}{'p95':>10}{'max':>10}   verdict", BOLD))
    ok = True
    for name, code in SITES:
        samples = sorted(measure(code, args.budget, args.year, args.season, args.runs))
        p95 = samples[min(len(samples) - 1, int(0.95 * len(samples)))]
        mean = statistics.fmean(samples)
        good = mean < LATENCY_BUDGET_MS and first_call[name] < LATENCY_BUDGET_MS
        ok &= good
        verdict = c("PASS < 10 ms", GREEN) if good else c("FAIL ≥ 10 ms", RED)
        print(f"{name:<12}{first_call[name]:>10.3f}ms{mean:>8.3f}ms{samples[len(samples) // 2]:>8.3f}ms{p95:>8.3f}ms{samples[-1]:>8.3f}ms   {verdict}")
    print(rule())
    print(c("ALL LOCATIONS WITHIN THE 10 ms ENGINE BUDGET" if ok else "LATENCY BUDGET EXCEEDED", GREEN if ok else RED))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())

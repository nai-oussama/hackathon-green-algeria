import { useMemo } from "react";
import {
  Area,
  AreaChart,
  CartesianGrid,
  PolarAngleAxis,
  PolarGrid,
  PolarRadiusAxis,
  Radar,
  RadarChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import {
  AlertTriangle,
  Banknote,
  CalendarRange,
  CheckCircle2,
  CloudRain,
  Droplets,
  Factory,
  FileDown,
  Flame,
  Home,
  Info,
  Leaf,
  Loader2,
  MapPin,
  RefreshCw,
  Route,
  Satellite,
  ShieldAlert,
  Sparkles,
  Sun,
  Thermometer,
  Timer,
  Trees,
  Trophy,
  Users,
  Wind,
  X,
  Zap,
} from "lucide-react";
import {
  BUDGET_MAX_DZD,
  BUDGET_MIN_DZD,
  PRESETS,
  PROJECTION_END_YEAR,
  PROJECTION_START_YEAR,
  USE_FASTAPI_BACKEND,
  buildProjection,
  simulateBudget,
} from "../services/api";
import {
  LANGUAGES,
  formatCompact,
  formatDzd,
  formatNumber,
  interpolate,
  localeFor,
} from "../utils/translations";

/* ------------------------------------------------------------------ */
/* Constants & helpers                                                 */
/* ------------------------------------------------------------------ */

const SCORE_META = [
  { key: "solar", icon: Sun, color: "#f2b84b" },
  { key: "wind", icon: Wind, color: "#22d3ee" },
  { key: "water", icon: Droplets, color: "#38bdf8" },
  { key: "fire", icon: Flame, color: "#f87171", risk: true },
];

const PIN_COLORS = { A: "#34d399", B: "#f2b84b" };

const LOG_MIN = Math.log10(BUDGET_MIN_DZD);
const LOG_MAX = Math.log10(BUDGET_MAX_DZD);
const SLIDER_STEPS = 1000;

const budgetToSlider = (v) => Math.round(((Math.log10(v) - LOG_MIN) / (LOG_MAX - LOG_MIN)) * SLIDER_STEPS);
function sliderToBudget(s) {
  const raw = 10 ** (LOG_MIN + (s / SLIDER_STEPS) * (LOG_MAX - LOG_MIN));
  const step = 10 ** Math.floor(Math.log10(raw)) / 10;
  return Math.min(BUDGET_MAX_DZD, Math.max(BUDGET_MIN_DZD, Math.round(raw / step) * step));
}

function scoreRating(t, value, risk) {
  if (risk) {
    if (value >= 75) return t.riskSevere;
    if (value >= 50) return t.riskHigh;
    if (value >= 25) return t.riskModerate;
    return t.riskLow;
  }
  if (value >= 75) return t.ratingExcellent;
  if (value >= 55) return t.ratingGood;
  if (value >= 35) return t.ratingModerate;
  return t.ratingLow;
}

function formatCoords(lat, lon) {
  const ns = lat >= 0 ? "N" : "S";
  const ew = lon >= 0 ? "E" : "W";
  return `${Math.abs(lat).toFixed(4)}°${ns}, ${Math.abs(lon).toFixed(4)}°${ew}`;
}

const isSameSpot = (pin, data) =>
  Boolean(pin && data) && Math.abs(pin.lat - data.lat) < 1e-6 && Math.abs(pin.lon - data.lon) < 1e-6;

const CHART_TOOLTIP_STYLE = {
  contentStyle: {
    background: "#0b171d",
    border: "1px solid #284550",
    borderRadius: 8,
    fontSize: 12,
    color: "#e2e8f0",
  },
  labelStyle: { color: "#94a3b8", marginBottom: 4 },
  itemStyle: { padding: 0 },
};

/* ------------------------------------------------------------------ */
/* Small building blocks                                               */
/* ------------------------------------------------------------------ */

function Section({ icon: Icon, title, accent = "text-emerald-300", aside, children }) {
  return (
    <section className="border-t border-ink-700/70 px-5 py-5">
      <header className="mb-4 flex items-center justify-between gap-3">
        <h2 className="flex items-center gap-2 text-[13.5px] font-semibold text-slate-100">
          <Icon className={`h-4 w-4 ${accent}`} />
          {title}
        </h2>
        {aside}
      </header>
      {children}
    </section>
  );
}

function Stat({ icon: Icon, label, value, unit, accent = "text-emerald-300" }) {
  return (
    <div className="rounded-lg border border-ink-700 bg-ink-950/60 px-3 py-2.5">
      <div className="flex items-center gap-1.5 text-[11.5px] text-slate-400">
        <Icon className={`h-3.5 w-3.5 shrink-0 ${accent}`} />
        <span className="truncate">{label}</span>
      </div>
      <div className="mt-1 font-mono text-[17px] font-semibold leading-tight text-white" dir="ltr">
        {value}
        {unit && <span className="ms-1 text-[11px] font-normal text-slate-400">{unit}</span>}
      </div>
    </div>
  );
}

function LangSwitcher({ lang, onChange, label }) {
  return (
    <div role="group" aria-label={label} className="flex shrink-0 rounded-lg border border-ink-600 bg-ink-950/70 p-0.5" dir="ltr">
      {LANGUAGES.map((l) => (
        <button
          key={l.code}
          type="button"
          onClick={() => onChange(l.code)}
          aria-pressed={lang === l.code}
          className={`rounded-md px-2.5 py-1 text-xs font-semibold transition-colors focus-visible:outline-2 focus-visible:outline-emerald-400 ${
            lang === l.code ? "bg-emerald-400 text-ink-950" : "text-slate-400 hover:text-slate-100"
          }`}
        >
          {l.label}
        </button>
      ))}
    </div>
  );
}

function SiteSummary({ t, slot, label }) {
  const { pin, data, loading } = slot;
  if (!pin) return null;
  const ready = isSameSpot(pin, data);
  const name = ready ? data.location.name : t.analysing;
  const sub = ready ? [data.location.wilaya, t.zones[data.zone]].filter(Boolean).join(", ") : null;

  return (
    <div className="flex items-start gap-3">
      <span
        className="mt-0.5 grid h-7 w-7 shrink-0 place-items-center rounded-full font-mono text-xs font-bold text-ink-950"
        style={{ background: PIN_COLORS[label], boxShadow: `0 0 14px 2px ${PIN_COLORS[label]}66` }}
      >
        {label}
      </span>
      <div className="min-w-0 flex-1">
        <div className="flex items-center gap-2">
          <p className="truncate text-[17px] font-semibold leading-tight text-white">{name}</p>
          {loading && <Loader2 className="h-4 w-4 shrink-0 animate-spin text-emerald-300" aria-label={t.loading} />}
        </div>
        {sub && <p className="truncate text-xs text-slate-400">{sub}</p>}
        <p className="mt-0.5 font-mono text-[11.5px] text-slate-500" dir="ltr">
          {formatCoords(pin.lat, pin.lon)}
        </p>
      </div>
    </div>
  );
}

/* ------------------------------------------------------------------ */
/* Sections                                                            */
/* ------------------------------------------------------------------ */

function PanelHeader({ t, lang, onLangChange, siteA, siteB, compareMode, onExport }) {
  return (
    <header className="sticky top-0 z-20 border-b border-ink-700/80 bg-ink-900/95 px-5 pb-4 pt-5 backdrop-blur-md">
      <div className="flex items-center justify-between gap-3">
        <div className="flex min-w-0 items-center gap-3">
          <div className="grid h-9 w-9 shrink-0 place-items-center rounded-lg bg-emerald-400/10 ring-1 ring-emerald-400/40">
            <Leaf className="h-5 w-5 text-emerald-300" />
          </div>
          <div className="min-w-0">
            <h1 className="text-[15px] font-semibold leading-tight tracking-tight text-white">{t.appName}</h1>
            <p className="truncate text-[11.5px] text-slate-400">{t.tagline}</p>
          </div>
        </div>
        <LangSwitcher lang={lang} onChange={onLangChange} label={t.language} />
      </div>

      {(siteA.pin || siteB.pin) && (
        <div className="mt-4 space-y-3">
          <SiteSummary t={t} slot={siteA} label="A" />
          {compareMode && <SiteSummary t={t} slot={siteB} label="B" />}
        </div>
      )}

      <button
        type="button"
        onClick={onExport}
        disabled={!siteA.data}
        className="mt-4 flex w-full items-center justify-center gap-2 rounded-lg border border-emerald-400/40 bg-emerald-400/10 px-3 py-2 text-sm font-semibold text-emerald-200 transition-colors hover:bg-emerald-400/20 focus-visible:outline-2 focus-visible:outline-emerald-400 disabled:cursor-not-allowed disabled:border-ink-600 disabled:bg-transparent disabled:text-slate-500"
      >
        <FileDown className="h-4 w-4" />
        {t.exportPdf}
      </button>
    </header>
  );
}

function EmptyState({ t, onPreset }) {
  return (
    <div className="px-5 py-8">
      <div className="mb-5 grid h-12 w-12 place-items-center rounded-xl bg-ink-800 ring-1 ring-ink-600">
        <MapPin className="h-6 w-6 text-emerald-300" />
      </div>
      <h2 className="text-lg font-semibold text-white">{t.emptyTitle}</h2>
      <p className="mt-2 max-w-[38ch] text-sm leading-relaxed text-slate-400">{t.emptyText}</p>
      <div className="mt-6 grid grid-cols-1 gap-2">
        {PRESETS.map((p) => (
          <button
            key={p.id}
            type="button"
            onClick={() => onPreset(p)}
            className="flex items-center justify-between rounded-lg border border-ink-700 bg-ink-950/50 px-3.5 py-2.5 text-start transition-colors hover:border-emerald-400/50 hover:bg-ink-800 focus-visible:outline-2 focus-visible:outline-emerald-400"
          >
            <span>
              <span className="block text-sm font-semibold text-slate-100">{p.name}</span>
              <span className="block text-xs text-slate-400">{t.presetTags[p.id]}</span>
            </span>
            <span className="font-mono text-[11px] text-slate-500" dir="ltr">
              {p.lat.toFixed(2)}, {p.lon.toFixed(2)}
            </span>
          </button>
        ))}
      </div>
    </div>
  );
}

function LoadingState({ t }) {
  return (
    <div className="flex flex-col items-center px-5 py-16 text-center">
      <div className="relative grid h-14 w-14 place-items-center">
        <span className="absolute inset-0 animate-ping rounded-full bg-emerald-400/20" />
        <Satellite className="relative h-7 w-7 text-emerald-300" />
      </div>
      <p className="mt-5 text-sm font-medium text-slate-200">{t.loading}</p>
      <p className="mt-1 text-xs text-slate-500">Open-Meteo + OpenStreetMap</p>
    </div>
  );
}

function ErrorBanner({ t, message, onRetry }) {
  return (
    <div className="mx-5 my-4 rounded-lg border border-red-400/40 bg-red-400/10 p-3.5" role="alert">
      <div className="flex items-start gap-2.5">
        <ShieldAlert className="mt-0.5 h-4 w-4 shrink-0 text-red-300" />
        <div className="min-w-0 flex-1">
          <p className="text-sm font-semibold text-red-200">{t.errorTitle}</p>
          <p className="mt-0.5 break-words text-xs text-red-200/80">{message}</p>
        </div>
        <button
          type="button"
          onClick={onRetry}
          className="flex shrink-0 items-center gap-1.5 rounded-md border border-red-300/40 px-2.5 py-1 text-xs font-semibold text-red-100 hover:bg-red-400/20"
        >
          <RefreshCw className="h-3.5 w-3.5" />
          {t.retry}
        </button>
      </div>
    </div>
  );
}

function LiveStrip({ t, lang, data }) {
  const m = data.metrics;
  const live = m.source === "live";
  const time = new Date(m.fetchedAt).toLocaleTimeString(localeFor(lang), { hour: "2-digit", minute: "2-digit" });
  const items = [
    { icon: Thermometer, label: t.maxTemp, value: formatNumber(m.tempMax, lang, 1), unit: "°C", color: "text-orange-300" },
    { icon: Sun, label: t.solarRad, value: formatNumber(m.radiation, lang, 1), unit: "MJ/m²", color: "text-amber-300" },
    { icon: Wind, label: t.wind100, value: formatNumber(m.wind100, lang, 1), unit: "km/h", color: "text-cyan-300" },
    { icon: Droplets, label: t.humidity, value: formatNumber(m.humidity, lang, 0), unit: "%", color: "text-sky-300" },
    { icon: CloudRain, label: t.rain7, value: formatNumber(m.rainTotal, lang, 1), unit: "mm", color: "text-blue-300" },
  ];

  return (
    <Section
      icon={Satellite}
      title={t.liveStripTitle}
      accent={live ? "text-emerald-300" : "text-amber-300"}
      aside={
        live ? (
          <span className="inline-flex items-center gap-1.5 rounded-full bg-emerald-400/10 px-2 py-0.5 text-[10px] font-semibold tracking-wide text-emerald-300 ring-1 ring-emerald-400/40">
            <span className="relative flex h-1.5 w-1.5">
              <span className="absolute inline-flex h-full w-full animate-ping rounded-full bg-emerald-400 opacity-75" />
              <span className="relative inline-flex h-1.5 w-1.5 rounded-full bg-emerald-400" />
            </span>
            {t.liveBadge}
          </span>
        ) : (
          <span className="inline-flex items-center gap-1.5 rounded-full bg-amber-300/10 px-2 py-0.5 text-[10px] font-semibold tracking-wide text-amber-200 ring-1 ring-amber-300/40">
            <span className="h-1.5 w-1.5 rounded-full bg-amber-300" />
            {t.cachedBadge}
          </span>
        )
      }
    >
      <div className="grid grid-cols-5 gap-1.5">
        {items.map(({ icon: Icon, label, value, unit, color }) => (
          <div key={label} className="rounded-lg border border-ink-700 bg-ink-950/60 px-1.5 py-2.5 text-center">
            <Icon className={`mx-auto h-4 w-4 ${color}`} />
            <div className="mt-1.5 font-mono text-[15px] font-semibold leading-none text-white" dir="ltr">
              {value}
            </div>
            <div className="mt-1 font-mono text-[10px] text-slate-500" dir="ltr">
              {unit}
            </div>
            <div className="mt-1 truncate text-[10.5px] leading-tight text-slate-400" title={label}>
              {label}
            </div>
          </div>
        ))}
      </div>
      <p className="mt-2.5 text-[11px] text-slate-500">
        {live ? interpolate(t.liveStripNote, { time }) : interpolate(t.cachedStripNote, { place: m.fallbackFrom })}
      </p>
    </Section>
  );
}

function ScoreBar({ t, meta, label, value, valueB }) {
  const Icon = meta.icon;
  return (
    <div>
      <div className="mb-1.5 flex items-center justify-between gap-2 text-xs">
        <span className="flex min-w-0 items-center gap-1.5 text-slate-300">
          <Icon className="h-3.5 w-3.5 shrink-0" style={{ color: meta.color }} />
          <span className="truncate">{label}</span>
        </span>
        <span className="flex shrink-0 items-baseline gap-1.5">
          <span className="text-[11px] text-slate-500">{scoreRating(t, value, meta.risk)}</span>
          <span className="font-mono text-sm font-semibold text-white" dir="ltr">
            {value}%
          </span>
        </span>
      </div>
      <div className="h-2 overflow-hidden rounded-full bg-ink-700" role="meter" aria-valuenow={value} aria-valuemin={0} aria-valuemax={100} aria-label={label}>
        <div className="h-full rounded-full transition-[width] duration-700 ease-out" style={{ width: `${value}%`, background: meta.color }} />
      </div>
      {valueB !== undefined && valueB !== null && (
        <div className="mt-1 flex items-center gap-2">
          <div className="h-1 flex-1 overflow-hidden rounded-full bg-ink-700/70">
            <div
              className="h-full rounded-full transition-[width] duration-700 ease-out"
              style={{ width: `${valueB}%`, background: PIN_COLORS.B, opacity: 0.85 }}
            />
          </div>
          <span className="w-12 text-end font-mono text-[10.5px] text-amber-200/80" dir="ltr">
            B {valueB}%
          </span>
        </div>
      )}
    </div>
  );
}

function ScoresSection({ t, a, b }) {
  const radarData = SCORE_META.map((m) => {
    const short = { solar: t.solarShort, wind: t.windShort, water: t.waterShort, fire: t.safety }[m.key];
    const val = (site) => (m.key === "fire" ? 100 - site.scores.fire : site.scores[m.key]);
    return { metric: short, A: val(a), ...(b ? { B: val(b) } : {}) };
  });

  return (
    <Section icon={Sparkles} title={t.scoresTitle}>
      <div className="space-y-3.5">
        {SCORE_META.map((m) => (
          <ScoreBar key={m.key} t={t} meta={m} label={t[m.key]} value={a.scores[m.key]} valueB={b ? b.scores[m.key] : undefined} />
        ))}
      </div>
      <p className="mt-3 text-[11px] text-slate-500">{t.riskNote}</p>

      <div className="mt-4 h-60 rounded-lg border border-ink-700 bg-ink-950/40" dir="ltr">
        <ResponsiveContainer width="100%" height="100%">
          <RadarChart data={radarData} outerRadius="70%" margin={{ top: 10, right: 30, bottom: 10, left: 30 }}>
            <PolarGrid stroke="#284550" />
            <PolarAngleAxis dataKey="metric" tick={{ fill: "#a3b8bf", fontSize: 11 }} />
            <PolarRadiusAxis angle={90} domain={[0, 100]} tick={false} axisLine={false} />
            <Radar name="A" dataKey="A" stroke={PIN_COLORS.A} fill={PIN_COLORS.A} fillOpacity={0.28} strokeWidth={2} />
            {b && <Radar name="B" dataKey="B" stroke={PIN_COLORS.B} fill={PIN_COLORS.B} fillOpacity={0.18} strokeWidth={2} />}
            <Tooltip {...CHART_TOOLTIP_STYLE} formatter={(v, name) => [`${v}%`, name]} />
          </RadarChart>
        </ResponsiveContainer>
      </div>
    </Section>
  );
}

function BudgetSection({ t, lang, budgetDzd, onBudgetChange, sim }) {
  const sliderValue = budgetToSlider(budgetDzd);
  const pct = (sliderValue / SLIDER_STEPS) * 100;
  const techLabel = sim.tech === "wind" ? t.techWind : t.techSolar;

  return (
    <Section icon={Banknote} title={t.budgetTitle} accent="text-amber-300">
      <div className="flex items-end justify-between gap-3">
        <label htmlFor="budget-slider" className="text-xs text-slate-400">
          {t.budgetLabel}
        </label>
        <span className="font-mono text-2xl font-semibold leading-none text-amber-200" dir="ltr">
          {formatDzd(budgetDzd, lang)}
        </span>
      </div>
      <input
        id="budget-slider"
        type="range"
        min={0}
        max={SLIDER_STEPS}
        step={1}
        value={sliderValue}
        onChange={(e) => onBudgetChange(sliderToBudget(Number(e.target.value)))}
        className="gos-range mt-3"
        style={{ "--fill": `${pct}%`, "--range-color": "#f2b84b" }}
      />
      <div className="mt-1.5 flex justify-between font-mono text-[10.5px] text-slate-500">
        <span>{formatDzd(BUDGET_MIN_DZD, lang)}</span>
        <span>{formatDzd(BUDGET_MAX_DZD, lang)}</span>
      </div>

      <div className="mt-4 grid grid-cols-2 gap-2">
        <Stat icon={Zap} label={`${t.capacity} (${techLabel})`} value={formatNumber(sim.capacityMw, lang, sim.capacityMw < 10 ? 2 : 1)} unit={t.mw} accent="text-amber-300" />
        <Stat icon={Home} label={t.homes} value={formatCompact(sim.homesPowered, lang)} accent="text-emerald-300" />
        <Stat icon={Users} label={t.jobs} value={formatNumber(sim.jobs, lang)} accent="text-cyan-300" />
        <Stat icon={Factory} label={t.gasSaved} value={formatCompact(sim.gasSavedM3, lang)} unit={t.m3} accent="text-orange-300" />
        <Stat icon={Leaf} label={t.co2Saved} value={formatCompact(sim.co2SavedTons, lang)} unit={t.tons} accent="text-emerald-300" />
        <Stat
          icon={Timer}
          label={t.payback}
          value={sim.paybackYears ? formatNumber(sim.paybackYears, lang, 1) : "—"}
          unit={t.yearsShort}
          accent="text-sky-300"
        />
        <Stat icon={MapPin} label={t.land} value={formatNumber(sim.landHa, lang, sim.landHa < 10 ? 1 : 0)} unit={t.ha} accent="text-slate-300" />
        {sim.reforestedHa > 0 ? (
          <Stat icon={Trees} label={t.reforested} value={formatNumber(sim.reforestedHa, lang, 0)} unit={t.ha} accent="text-emerald-300" />
        ) : (
          <Stat icon={Zap} label={t.annualEnergy} value={formatNumber(sim.annualGwh, lang, sim.annualGwh < 10 ? 2 : 1)} unit={t.gwh} accent="text-cyan-300" />
        )}
      </div>
      <p className="mt-3 text-[11px] leading-relaxed text-slate-500">
        {interpolate(t.assumptions, { cf: formatNumber(sim.capacityFactor * 100, lang, 1) })}
      </p>
    </Section>
  );
}

function ProjectionSection({ t, lang, projection, targetYear, onTargetYearChange }) {
  const chartData = projection.map((p) => (p.year <= targetYear ? p : { year: p.year, co2Cum: null, energyGwh: null }));
  const atTarget = projection.find((p) => p.year === targetYear) ?? projection[projection.length - 1];
  const pct = ((targetYear - PROJECTION_START_YEAR) / (PROJECTION_END_YEAR - PROJECTION_START_YEAR)) * 100;

  return (
    <Section icon={CalendarRange} title={t.projectionTitle} accent="text-cyan-300">
      <div className="flex items-end justify-between">
        <label htmlFor="year-slider" className="text-xs text-slate-400">
          {t.targetYear}
        </label>
        <span className="font-mono text-2xl font-semibold leading-none text-cyan-200">{targetYear}</span>
      </div>
      <input
        id="year-slider"
        type="range"
        min={PROJECTION_START_YEAR}
        max={PROJECTION_END_YEAR}
        step={1}
        value={targetYear}
        onChange={(e) => onTargetYearChange(Number(e.target.value))}
        className="gos-range mt-3"
        style={{ "--fill": `${pct}%`, "--range-color": "#22d3ee" }}
      />
      <div className="mt-1.5 flex justify-between font-mono text-[10.5px] text-slate-500">
        <span>{PROJECTION_START_YEAR}</span>
        <span>{PROJECTION_END_YEAR}</span>
      </div>

      <div className="mt-4 grid grid-cols-2 gap-2">
        <div className="rounded-lg border border-emerald-400/25 bg-emerald-400/[0.06] px-3 py-2.5">
          <p className="text-[11.5px] text-slate-400">{t.cumulativeCo2}</p>
          <p className="mt-1 font-mono text-xl font-semibold text-emerald-200" dir="ltr">
            {formatCompact(atTarget?.co2Cum, lang)} <span className="text-xs font-normal text-slate-400">{t.tons}</span>
          </p>
          <p className="text-[11px] text-slate-500">{interpolate(t.byYear, { year: targetYear })}</p>
        </div>
        <div className="rounded-lg border border-cyan-300/25 bg-cyan-300/[0.06] px-3 py-2.5">
          <p className="text-[11.5px] text-slate-400">{t.cumulativeEnergy}</p>
          <p className="mt-1 font-mono text-xl font-semibold text-cyan-200" dir="ltr">
            {formatNumber(atTarget?.energyCumGwh, lang, 1)} <span className="text-xs font-normal text-slate-400">{t.gwh}</span>
          </p>
          <p className="text-[11px] text-slate-500">{interpolate(t.byYear, { year: targetYear })}</p>
        </div>
      </div>

      <div className="mt-4 h-56 rounded-lg border border-ink-700 bg-ink-950/40 pt-3" dir="ltr">
        <ResponsiveContainer width="100%" height="100%">
          <AreaChart data={chartData} margin={{ top: 4, right: 4, left: 4, bottom: 0 }}>
            <defs>
              <linearGradient id="gosCo2" x1="0" y1="0" x2="0" y2="1">
                <stop offset="0%" stopColor="#34d399" stopOpacity={0.45} />
                <stop offset="100%" stopColor="#34d399" stopOpacity={0} />
              </linearGradient>
              <linearGradient id="gosEnergy" x1="0" y1="0" x2="0" y2="1">
                <stop offset="0%" stopColor="#22d3ee" stopOpacity={0.35} />
                <stop offset="100%" stopColor="#22d3ee" stopOpacity={0} />
              </linearGradient>
            </defs>
            <CartesianGrid stroke="#1a3039" strokeDasharray="3 3" vertical={false} />
            <XAxis dataKey="year" tick={{ fill: "#7b939c", fontSize: 10.5 }} axisLine={{ stroke: "#284550" }} tickLine={false} interval={1} />
            <YAxis
              yAxisId="co2"
              tick={{ fill: "#6ee7b7", fontSize: 10 }}
              tickFormatter={(v) => formatCompact(v, lang)}
              axisLine={false}
              tickLine={false}
              width={44}
            />
            <YAxis
              yAxisId="energy"
              orientation="right"
              tick={{ fill: "#67e8f9", fontSize: 10 }}
              tickFormatter={(v) => formatCompact(v, lang)}
              axisLine={false}
              tickLine={false}
              width={40}
            />
            <Tooltip
              {...CHART_TOOLTIP_STYLE}
              formatter={(v, name, item) =>
                v === null || v === undefined
                  ? ["—", name]
                  : [`${formatNumber(v, lang, item.dataKey === "energyGwh" ? 2 : 0)} ${item.dataKey === "energyGwh" ? t.gwh : t.tons}`, name]
              }
            />
            <Area
              yAxisId="co2"
              type="monotone"
              dataKey="co2Cum"
              name={t.cumulativeCo2}
              stroke="#34d399"
              strokeWidth={2}
              fill="url(#gosCo2)"
              connectNulls={false}
              animationDuration={600}
            />
            <Area
              yAxisId="energy"
              type="monotone"
              dataKey="energyGwh"
              name={t.annualEnergy}
              stroke="#22d3ee"
              strokeWidth={2}
              fill="url(#gosEnergy)"
              connectNulls={false}
              animationDuration={600}
            />
          </AreaChart>
        </ResponsiveContainer>
      </div>
      <div className="mt-2 flex flex-wrap gap-4 text-[11px] text-slate-400">
        <span className="flex items-center gap-1.5">
          <span className="h-2 w-2 rounded-sm bg-emerald-400" />
          {t.cumulativeCo2} ({t.tons})
        </span>
        <span className="flex items-center gap-1.5">
          <span className="h-2 w-2 rounded-sm bg-cyan-400" />
          {t.annualEnergy} ({t.gwh})
        </span>
      </div>
    </Section>
  );
}

const TONE_STYLES = {
  info: { icon: Info, cls: "border-cyan-300/25 bg-cyan-300/[0.06] text-cyan-100", iconCls: "text-cyan-300" },
  good: { icon: CheckCircle2, cls: "border-emerald-400/25 bg-emerald-400/[0.06] text-emerald-100", iconCls: "text-emerald-300" },
  warning: { icon: AlertTriangle, cls: "border-amber-300/30 bg-amber-300/[0.07] text-amber-100", iconCls: "text-amber-300" },
  alert: { icon: ShieldAlert, cls: "border-red-400/40 bg-red-400/10 text-red-100", iconCls: "text-red-300" },
};

function PlanSection({ t, lang, plan, sim }) {
  const techLabel = sim.tech === "wind" ? t.techWind : t.techSolar;
  return (
    <Section
      icon={Sparkles}
      title={t.planTitle}
      aside={
        <span className="font-mono text-[10.5px] text-slate-500">{USE_FASTAPI_BACKEND ? t.engineBackend : t.engineLocal}</span>
      }
    >
      <div className="rounded-xl border border-emerald-400/30 bg-emerald-400/[0.05] p-4">
        <p className="text-[11.5px] font-medium text-emerald-300/90">{t.recommended}</p>
        <h3 className="mt-1 text-lg font-semibold leading-snug text-white">{plan.title}</h3>
        <p className="mt-2 text-[13px] leading-relaxed text-slate-300">{plan.rationale}</p>
        <div className="mt-3 flex flex-wrap gap-1.5">
          <span className="rounded-md bg-ink-950/70 px-2 py-1 font-mono text-[11px] text-amber-200 ring-1 ring-ink-600" dir="ltr">
            {formatNumber(sim.capacityMw, lang, 1)} {t.mw} {techLabel}
          </span>
          {sim.landHa > 0 && (
            <span className="rounded-md bg-ink-950/70 px-2 py-1 font-mono text-[11px] text-slate-200 ring-1 ring-ink-600" dir="ltr">
              {formatNumber(sim.landHa, lang, 0)} {t.ha}
            </span>
          )}
          <span className="rounded-md bg-ink-950/70 px-2 py-1 font-mono text-[11px] text-orange-200 ring-1 ring-ink-600" dir="ltr">
            {formatCompact(sim.gasSavedM3, lang)} {t.m3} gas
          </span>
          <span className="rounded-md bg-ink-950/70 px-2 py-1 font-mono text-[11px] text-emerald-200 ring-1 ring-ink-600" dir="ltr">
            −{formatCompact(sim.co2SavedTons, lang)} {t.tons} CO₂
          </span>
        </div>
        <p className="mt-3 text-[11px] text-slate-400">
          {t.confidence}: <span className="text-slate-200">{plan.confidence === "high" ? t.confidenceHigh : t.confidenceMedium}</span>
        </p>
      </div>

      <h4 className="mb-2 mt-5 text-xs font-semibold text-slate-300">{t.contextTitle}</h4>
      <ul className="space-y-1.5">
        {plan.context.map((c) => {
          const tone = TONE_STYLES[c.tone] ?? TONE_STYLES.info;
          const Icon = tone.icon;
          return (
            <li key={c.id} className={`flex items-start gap-2 rounded-lg border px-3 py-2 text-[12.5px] leading-snug ${tone.cls}`}>
              <Icon className={`mt-0.5 h-3.5 w-3.5 shrink-0 ${tone.iconCls}`} />
              <span>{c.text}</span>
            </li>
          );
        })}
      </ul>

      <h4 className="mb-3 mt-5 flex items-center gap-1.5 text-xs font-semibold text-slate-300">
        <Route className="h-3.5 w-3.5 text-cyan-300" />
        {t.roadmapTitle}
      </h4>
      <ol className="relative space-y-4 ps-9">
        <span className="absolute bottom-2 start-[13px] top-2 w-px bg-gradient-to-b from-emerald-400/60 via-cyan-300/40 to-amber-300/40" aria-hidden />
        {plan.roadmap.map((step) => (
          <li key={step.step} className="relative">
            <span className="absolute -start-9 top-0 grid h-7 w-7 place-items-center rounded-full bg-ink-900 font-mono text-xs font-bold text-emerald-200 ring-1 ring-emerald-400/50">
              {step.step}
            </span>
            <p className="text-[11px] font-medium text-cyan-300/90">{step.duration}</p>
            <p className="mt-0.5 text-[13px] leading-relaxed text-slate-200">{step.text}</p>
          </li>
        ))}
      </ol>
    </Section>
  );
}

function CompareSection({ t, lang, siteA, siteB, onClearB }) {
  const a = siteA.data;
  const b = siteB.data;

  if (!b) {
    return (
      <Section icon={Trophy} title={t.compareTitle} accent="text-amber-300">
        <div className="rounded-lg border border-dashed border-amber-300/40 bg-amber-300/[0.04] px-4 py-5 text-center text-sm text-amber-100/90">
          {siteB.loading ? (
            <span className="inline-flex items-center gap-2">
              <Loader2 className="h-4 w-4 animate-spin" />
              {t.analysing}
            </span>
          ) : (
            t.compareWaiting
          )}
        </div>
        {siteB.error && <p className="mt-2 text-xs text-red-300">{siteB.error}</p>}
      </Section>
    );
  }

  const rows = [
    { key: "solar", label: t.solar, a: a.scores.solar, b: b.scores.solar, icon: Sun, color: "#f2b84b" },
    { key: "wind", label: t.wind, a: a.scores.wind, b: b.scores.wind, icon: Wind, color: "#22d3ee" },
    { key: "water", label: t.water, a: a.scores.water, b: b.scores.water, icon: Droplets, color: "#38bdf8" },
    { key: "safety", label: t.safety, a: 100 - a.scores.fire, b: 100 - b.scores.fire, icon: Flame, color: "#f87171" },
  ].map((r) => ({ ...r, winner: r.a > r.b + 1 ? "A" : r.b > r.a + 1 ? "B" : "tie" }));

  const avgA = rows.reduce((s, r) => s + r.a, 0) / rows.length;
  const avgB = rows.reduce((s, r) => s + r.b, 0) / rows.length;
  const overall = avgA > avgB + 1 ? "A" : avgB > avgA + 1 ? "B" : "tie";
  const nameOf = (k) => (k === "A" ? a.location.name : b.location.name);

  const WinnerChip = ({ w }) =>
    w === "tie" ? (
      <span className="rounded-md bg-ink-700 px-2 py-0.5 text-[11px] font-semibold text-slate-300">{t.tie}</span>
    ) : (
      <span
        className="inline-flex items-center gap-1 rounded-md px-2 py-0.5 text-[11px] font-bold text-ink-950"
        style={{ background: PIN_COLORS[w] }}
      >
        <Trophy className="h-3 w-3" />
        {w}
      </span>
    );

  return (
    <Section
      icon={Trophy}
      title={t.compareTitle}
      accent="text-amber-300"
      aside={
        <button
          type="button"
          onClick={onClearB}
          className="flex items-center gap-1 rounded-md px-2 py-1 text-[11px] text-slate-400 hover:bg-ink-800 hover:text-slate-100"
        >
          <X className="h-3 w-3" />
          {t.clearB}
        </button>
      }
    >
      <div className="overflow-hidden rounded-lg border border-ink-700">
        <table className="w-full text-[12.5px]">
          <thead className="bg-ink-950/70 text-[11px] text-slate-400">
            <tr>
              <th className="px-3 py-2 text-start font-medium">{t.metric}</th>
              <th className="px-2 py-2 text-center font-semibold" style={{ color: PIN_COLORS.A }}>
                A
              </th>
              <th className="px-2 py-2 text-center font-semibold" style={{ color: PIN_COLORS.B }}>
                B
              </th>
              <th className="px-3 py-2 text-end font-medium">{t.winner}</th>
            </tr>
          </thead>
          <tbody>
            {rows.map((r) => {
              const Icon = r.icon;
              return (
                <tr key={r.key} className="border-t border-ink-700/70">
                  <td className="px-3 py-2.5 text-slate-200">
                    <span className="flex items-center gap-1.5">
                      <Icon className="h-3.5 w-3.5 shrink-0" style={{ color: r.color }} />
                      <span className="leading-tight">{r.label}</span>
                    </span>
                  </td>
                  <td className={`px-2 py-2.5 text-center font-mono ${r.winner === "A" ? "font-bold text-emerald-200" : "text-slate-400"}`} dir="ltr">
                    {r.a}%
                  </td>
                  <td className={`px-2 py-2.5 text-center font-mono ${r.winner === "B" ? "font-bold text-amber-200" : "text-slate-400"}`} dir="ltr">
                    {r.b}%
                  </td>
                  <td className="px-3 py-2.5 text-end">
                    <WinnerChip w={r.winner} />
                  </td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>

      <div className="mt-3 grid grid-cols-2 gap-2 text-[12px]">
        {[
          ["A", a],
          ["B", b],
        ].map(([k, site]) => (
          <div key={k} className="rounded-lg border border-ink-700 bg-ink-950/50 px-3 py-2">
            <p className="truncate font-semibold" style={{ color: PIN_COLORS[k] }}>
              {k}: {site.location.name}
            </p>
            <p className="mt-0.5 leading-snug text-slate-400">{site.plan.title}</p>
          </div>
        ))}
      </div>

      <div
        className="mt-3 flex items-center justify-between gap-3 rounded-lg px-3.5 py-3"
        style={{
          background: overall === "tie" ? "#1a3039" : `${PIN_COLORS[overall]}1f`,
          boxShadow: `inset 0 0 0 1px ${overall === "tie" ? "#284550" : `${PIN_COLORS[overall]}66`}`,
        }}
      >
        <span className="flex items-center gap-2 text-sm font-semibold text-white">
          <Trophy className="h-4 w-4" style={{ color: overall === "tie" ? "#94a3b8" : PIN_COLORS[overall] }} />
          {t.overall}
        </span>
        <span className="truncate text-sm font-semibold" style={{ color: overall === "tie" ? "#cbd5e1" : PIN_COLORS[overall] }}>
          {overall === "tie" ? t.tie : `${overall}: ${nameOf(overall)}`}
          <span className="ms-2 font-mono text-xs text-slate-400" dir="ltr">
            {formatNumber(avgA, lang, 0)} / {formatNumber(avgB, lang, 0)}
          </span>
        </span>
      </div>
    </Section>
  );
}

/* ------------------------------------------------------------------ */
/* Main panel                                                          */
/* ------------------------------------------------------------------ */

export default function DashboardPanel({
  t,
  lang,
  onLangChange,
  siteA,
  siteB,
  compareMode,
  budgetDzd,
  onBudgetChange,
  targetYear,
  onTargetYearChange,
  onRetry,
  onClearB,
  onExport,
  onPreset,
}) {
  const a = siteA.data;
  const b = compareMode ? siteB.data : null;

  const sim = useMemo(() => (a ? simulateBudget(budgetDzd, a.scores, a.plan.type) : null), [a, budgetDzd]);
  const projection = useMemo(() => (sim ? buildProjection(sim) : []), [sim]);

  return (
    <div className="flex min-h-full flex-col">
      <PanelHeader
        t={t}
        lang={lang}
        onLangChange={onLangChange}
        siteA={siteA}
        siteB={siteB}
        compareMode={compareMode}
        onExport={onExport}
      />

      {siteA.error && <ErrorBanner t={t} message={siteA.error} onRetry={() => onRetry("A")} />}
      {!a && !siteA.loading && !siteA.error && <EmptyState t={t} onPreset={onPreset} />}
      {!a && siteA.loading && <LoadingState t={t} />}

      {a && sim && (
        <div className={`transition-opacity duration-300 ${siteA.loading ? "opacity-50" : "opacity-100"}`} aria-busy={siteA.loading}>
          <LiveStrip t={t} lang={lang} data={a} />
          <ScoresSection t={t} a={a} b={b} />
          <BudgetSection t={t} lang={lang} budgetDzd={budgetDzd} onBudgetChange={onBudgetChange} sim={sim} />
          <ProjectionSection
            t={t}
            lang={lang}
            projection={projection}
            targetYear={targetYear}
            onTargetYearChange={onTargetYearChange}
          />
          <PlanSection t={t} lang={lang} plan={a.plan} sim={sim} />
          {compareMode && <CompareSection t={t} lang={lang} siteA={siteA} siteB={siteB} onClearB={onClearB} />}
        </div>
      )}

      <footer className="mt-auto border-t border-ink-700/70 px-5 py-4 text-[11px] text-slate-500">
        {t.dataCredits}
      </footer>
    </div>
  );
}

/* ------------------------------------------------------------------ */
/* Printable report (rendered outside the app shell, visible on print) */
/* ------------------------------------------------------------------ */

export function PrintReport({ t, lang, siteA, siteB, compareMode, budgetDzd, targetYear }) {
  const a = siteA.data;
  if (!a) return null;
  const b = compareMode ? siteB.data : null;
  const sim = simulateBudget(budgetDzd, a.scores, a.plan.type);
  const projection = buildProjection(sim);
  const atTarget = projection.find((p) => p.year === targetYear) ?? projection[projection.length - 1];
  const date = new Date().toLocaleString(localeFor(lang), { dateStyle: "long", timeStyle: "short" });
  const m = a.metrics;

  const scoreRows = SCORE_META.map((meta) => ({
    label: t[meta.key],
    a: a.scores[meta.key],
    b: b ? b.scores[meta.key] : null,
    rating: scoreRating(t, a.scores[meta.key], meta.risk),
  }));

  return (
    <div className="print-only print-report" dir={lang === "ar" ? "rtl" : "ltr"}>
      <div className="pr-head">
        <div>
          <p className="pr-brand">{t.appName}</p>
          <h1>{t.reportTitle}</h1>
          <p className="pr-muted">{interpolate(t.reportGenerated, { date })}</p>
        </div>
        <div className="pr-site">
          <p className="pr-site-name">{a.location.name}</p>
          {a.location.wilaya && <p>{a.location.wilaya}</p>}
          <p className="pr-mono" dir="ltr">
            {formatCoords(a.lat, a.lon)}
          </p>
          <p>
            {t.zone}: {t.zones[a.zone]}
          </p>
        </div>
      </div>

      <h2>
        {t.liveStripTitle} ({m.source === "live" ? t.liveBadge : t.cachedBadge})
      </h2>
      <table>
        <tbody>
          <tr>
            <th>{t.maxTemp}</th>
            <th>{t.solarRad}</th>
            <th>{t.wind100}</th>
            <th>{t.humidity}</th>
            <th>{t.rain7}</th>
          </tr>
          <tr className="pr-mono">
            <td>{formatNumber(m.tempMax, lang, 1)} °C</td>
            <td>{formatNumber(m.radiation, lang, 1)} MJ/m²</td>
            <td>{formatNumber(m.wind100, lang, 1)} km/h</td>
            <td>{formatNumber(m.humidity, lang, 0)} %</td>
            <td>{formatNumber(m.rainTotal, lang, 1)} mm</td>
          </tr>
        </tbody>
      </table>

      <h2>{t.scoresTitle}</h2>
      <table>
        <thead>
          <tr>
            <th>{t.metric}</th>
            <th>{t.siteA}</th>
            <th>{t.score}</th>
            {b && <th>{t.siteB}</th>}
          </tr>
        </thead>
        <tbody>
          {scoreRows.map((r) => (
            <tr key={r.label}>
              <td>{r.label}</td>
              <td className="pr-mono">{r.a}%</td>
              <td>{r.rating}</td>
              {b && <td className="pr-mono">{r.b}%</td>}
            </tr>
          ))}
        </tbody>
      </table>
      <p className="pr-muted">{t.riskNote}</p>

      <h2>{t.planTitle}</h2>
      <p className="pr-plan-title">{a.plan.title}</p>
      <p>{a.plan.rationale}</p>
      <ul>
        {a.plan.context.map((c) => (
          <li key={c.id}>{c.text}</li>
        ))}
      </ul>
      <h3>{t.roadmapTitle}</h3>
      <ol>
        {a.plan.roadmap.map((s) => (
          <li key={s.step}>
            <strong>{s.duration}:</strong> {s.text}
          </li>
        ))}
      </ol>

      <h2>
        {t.budgetTitle}: {formatDzd(budgetDzd, lang)}
      </h2>
      <table>
        <tbody>
          <tr>
            <th>{t.capacity}</th>
            <td className="pr-mono">
              {formatNumber(sim.capacityMw, lang, 2)} {t.mw}
            </td>
            <th>{t.homes}</th>
            <td className="pr-mono">{formatNumber(sim.homesPowered, lang)}</td>
          </tr>
          <tr>
            <th>{t.jobs}</th>
            <td className="pr-mono">{formatNumber(sim.jobs, lang)}</td>
            <th>{t.payback}</th>
            <td className="pr-mono">
              {sim.paybackYears ? formatNumber(sim.paybackYears, lang, 1) : "—"} {t.yearsShort}
            </td>
          </tr>
          <tr>
            <th>{t.gasSaved}</th>
            <td className="pr-mono">
              {formatNumber(sim.gasSavedM3, lang)} {t.m3}
            </td>
            <th>{t.co2Saved}</th>
            <td className="pr-mono">
              {formatNumber(sim.co2SavedTons, lang)} {t.tons}
            </td>
          </tr>
          <tr>
            <th>{t.land}</th>
            <td className="pr-mono">
              {formatNumber(sim.landHa, lang, 1)} {t.ha}
            </td>
            <th>
              {t.cumulativeCo2} ({targetYear})
            </th>
            <td className="pr-mono">
              {formatNumber(atTarget.co2Cum, lang)} {t.tons}
            </td>
          </tr>
        </tbody>
      </table>

      {b && (
        <>
          <h2>{t.compareTitle}</h2>
          <p>
            A: {a.location.name} ({a.plan.title}) / B: {b.location.name} ({b.plan.title})
          </p>
        </>
      )}

      <p className="pr-footer">{t.reportFooter}</p>
    </div>
  );
}

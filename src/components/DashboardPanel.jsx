import { Suspense, lazy, useMemo } from "react";
import {
  AlertTriangle,
  Banknote,
  CheckCircle2,
  CloudRain,
  Droplets,
  Factory,
  FileDown,
  MessageCircle,
  Maximize2,
  Minimize2,
  Link2,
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
import { BUDGET_MAX_DZD, BUDGET_MIN_DZD, PRESETS, simulateBudget } from "../services/api";
import { WILAYAS } from "../data/wilayas";
import Logo from "./Logo";
import { formatCompact, formatDzd, formatNumber, interpolate, localeFor } from "../utils/translations";

const ScoreRadar = lazy(() => import("./ScoreRadar"));

/* ------------------------------------------------------------------ */
/* Constants & helpers                                                 */
/* ------------------------------------------------------------------ */

/** Score bars use the option's resource colour (COLORS.md §3). */
const SCORE_META = [
  { key: "solar", icon: Sun, colorVar: "var(--color-sun)" },
  { key: "wind", icon: Wind, colorVar: "var(--color-secondary)" },
  { key: "water", icon: Droplets, colorVar: "var(--color-water)" },
];

/** Site pins: A = sun with primary stroke (selected-location marker), B = secondary. */
const PIN_CLASS = { A: "bg-sun text-on-sun", B: "bg-secondary text-on-dark" };

const LOG_MIN = Math.log10(BUDGET_MIN_DZD);
const LOG_MAX = Math.log10(BUDGET_MAX_DZD);
const SLIDER_STEPS = 1000;

const budgetToSlider = (v) => Math.round(((Math.log10(v) - LOG_MIN) / (LOG_MAX - LOG_MIN)) * SLIDER_STEPS);
function sliderToBudget(s) {
  const raw = 10 ** (LOG_MIN + (s / SLIDER_STEPS) * (LOG_MAX - LOG_MIN));
  const step = 10 ** Math.floor(Math.log10(raw)) / 10;
  return Math.min(BUDGET_MAX_DZD, Math.max(BUDGET_MIN_DZD, Math.round(raw / step) * step));
}

function scoreRating(t, value) {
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

/* ------------------------------------------------------------------ */
/* Small building blocks                                               */
/* ------------------------------------------------------------------ */

function Section({ icon: Icon, title, aside, children }) {
  return (
    <section className="rounded-xl border border-track bg-surface p-4">
      <header className="mb-4 flex items-center justify-between gap-3">
        <h2 className="flex items-center gap-2.5 text-[14px] font-bold text-primary">
          <span className="grid h-7 w-7 place-items-center rounded-lg border border-track text-secondary">
            <Icon className="h-3.5 w-3.5" />
          </span>
          {title}
        </h2>
        {aside}
      </header>
      {children}
    </section>
  );
}

function Stat({ icon: Icon, label, value, unit, colorVar = "var(--text-secondary)" }) {
  return (
    <div className="rounded-xl border border-line bg-sand px-3 py-2.5">
      <div className="flex items-center gap-1.5 text-[11.5px] font-medium text-ink-muted">
        <Icon className="h-3.5 w-3.5 shrink-0" style={{ color: colorVar }} />
        <span className="truncate">{label}</span>
      </div>
      <div className="mt-1 font-mono text-[17px] font-bold leading-tight text-ink" dir="ltr">
        {value}
        {unit && <span className="ms-1 text-[11px] font-semibold text-ink-muted">{unit}</span>}
      </div>
    </div>
  );
}

/** Confidence badge (COLORS.md): high → secondary, medium → sun. */
function ConfidenceBadge({ high, children }) {
  return (
    <span
      className={`inline-flex shrink-0 items-center rounded-md px-2 py-0.5 text-[10.5px] font-bold ${
        high ? "bg-secondary text-on-dark" : "bg-sun text-on-sun"
      }`}
    >
      {children}
    </span>
  );
}

function PinBadge({ label, size = "h-8 w-8 text-xs" }) {
  return (
    <span className={`grid shrink-0 place-items-center rounded-full border-2 border-primary font-extrabold ${PIN_CLASS[label]} ${size}`}>
      {label}
    </span>
  );
}

function SiteCard({ t, slot, label }) {
  const { pin, data, loading } = slot;
  if (!pin) return null;
  const ready = isSameSpot(pin, data);
  const name = ready ? data.location.name : t.analysing;
  const sub = ready ? [data.location.wilaya, t.zones[data.zone]].filter(Boolean).join(", ") : null;
  const high = ready && data.plan?.confidence === "high";

  return (
    <div className="rounded-xl border border-track bg-surface p-3.5">
      <div className="flex items-center gap-3">
        <PinBadge label={label} />
        <p className="min-w-0 flex-1 truncate text-[16px] font-bold leading-tight text-primary">{name}</p>
        {loading ? (
          <Loader2 className="h-4 w-4 shrink-0 animate-spin text-secondary" aria-label={t.loading} />
        ) : (
          ready && <ConfidenceBadge high={high}>{t.liveBadge}</ConfidenceBadge>
        )}
      </div>
      <div className="mt-2.5 flex items-start justify-between gap-3 text-[11.5px] leading-snug text-ink-muted">
        <span className="min-w-0 truncate font-medium">{sub ?? "…"}</span>
        <span className="shrink-0 font-mono font-semibold" dir="ltr">
          {formatCoords(pin.lat, pin.lon)}
        </span>
      </div>
    </div>
  );
}

/* ------------------------------------------------------------------ */
/* Sections                                                            */
/* ------------------------------------------------------------------ */

function PanelHeader({ t, siteA, siteB, compareMode, wide, onToggleWide }) {
  return (
    <header className="px-5 pb-3 pt-5">
      <div className="flex items-center justify-between gap-3">
        <h1 className="text-[20px] font-extrabold tracking-tight text-primary">{t.panelTitle}</h1>
        {siteA.pin && onToggleWide && (
          <button
            type="button"
            onClick={onToggleWide}
            aria-pressed={wide}
            className="hidden items-center gap-1.5 rounded-lg border border-secondary px-2.5 py-1.5 text-[12px] font-semibold text-secondary hover:bg-mist lg:flex"
          >
            {wide ? <Minimize2 className="h-3.5 w-3.5" aria-hidden /> : <Maximize2 className="h-3.5 w-3.5" aria-hidden />}
            {wide ? t.panelNarrower : t.panelWider}
          </button>
        )}
      </div>
      {(siteA.pin || siteB.pin) && (
        <div className="mt-4 space-y-2.5">
          <SiteCard t={t} slot={siteA} label="A" />
          {compareMode && <SiteCard t={t} slot={siteB} label="B" />}
        </div>
      )}
    </header>
  );
}

function EmptyState({ t, onPreset }) {
  return (
    <div className="px-5 pb-6 pt-2">
      <div className="rounded-xl border border-track bg-sand p-5">
        <div className="mb-4 grid h-11 w-11 place-items-center rounded-xl bg-secondary text-on-dark">
          <MapPin className="h-5 w-5" />
        </div>
        <h2 className="text-[17px] font-bold text-primary">{t.emptyTitle}</h2>
        <p className="mt-1.5 text-[13px] leading-relaxed text-ink-muted">{t.emptyText}</p>
      </div>
      <div className="mt-3 grid grid-cols-1 gap-2">
        {PRESETS.map((p) => (
          <button
            key={p.id}
            type="button"
            onClick={() => onPreset(p)}
            className="flex items-center gap-3 rounded-xl border border-track bg-surface px-3.5 py-3 text-start transition-colors hover:border-secondary"
          >
            <span className="grid h-9 w-9 shrink-0 place-items-center rounded-xl border border-track text-secondary">
              <MapPin className="h-4 w-4" />
            </span>
            <span className="min-w-0 flex-1">
              <span className="block text-sm font-bold text-ink">{p.name}</span>
              <span className="block text-xs font-medium text-ink-muted">{t.presetTags[p.id]}</span>
            </span>
            <span className="font-mono text-[11px] font-semibold text-ink-muted" dir="ltr">
              {p.lat.toFixed(2)}, {p.lon.toFixed(2)}
            </span>
          </button>
        ))}
      </div>
    </div>
  );
}

/** Skeleton shown while the first analysis loads (same shapes as the real cards). */
function LoadingState({ t }) {
  const bar = "animate-pulse rounded-md bg-track";
  return (
    <div className="space-y-3 px-5 pb-5" role="status" aria-live="polite">
      <p className="flex items-center gap-2 text-[12.5px] font-semibold text-secondary">
        <Loader2 className="h-4 w-4 animate-spin" aria-hidden />
        {t.loadingDetail}
      </p>
      {[5, 4, 3].map((rows, i) => (
        <div key={i} className="rounded-xl border border-track bg-surface p-4" aria-hidden>
          <div className={`h-4 w-40 ${bar}`} />
          <div className="mt-4 space-y-3">
            {Array.from({ length: rows }, (_, r) => (
              <div key={r} className={`h-3 ${bar}`} style={{ width: `${92 - r * 9}%` }} />
            ))}
          </div>
        </div>
      ))}
    </div>
  );
}

function ErrorBanner({ t, onRetry }) {
  return (
    <div className="mx-5 mb-3 rounded-xl bg-danger/10 p-3.5 text-danger" role="alert">
      <div className="flex items-start gap-2.5">
        <ShieldAlert className="mt-0.5 h-4 w-4 shrink-0" />
        <div className="min-w-0 flex-1">
          <p className="text-sm font-bold">{t.errorTitle}</p>
          <p className="mt-0.5 text-xs">{t.errorText}</p>
        </div>
        <button
          type="button"
          onClick={onRetry}
          className="flex shrink-0 items-center gap-1.5 rounded-lg bg-secondary px-2.5 py-1.5 text-xs font-bold text-on-dark hover:bg-primary"
        >
          <RefreshCw className="h-3.5 w-3.5" />
          {t.retry}
        </button>
      </div>
    </div>
  );
}

const climateItems = (t, lang, m) => [
  { icon: Thermometer, label: t.maxTemp, value: formatNumber(m.tempMax, lang, 1), unit: "°C", colorVar: "var(--color-earth)" },
  { icon: Sun, label: t.solarRad, value: formatNumber(m.radiation, lang, 1), unit: "MJ/m²", colorVar: "var(--color-sun)" },
  { icon: Wind, label: t.wind100, value: formatNumber(m.wind100, lang, 1), unit: "km/h", colorVar: "var(--color-secondary)" },
  { icon: Droplets, label: t.humidity, value: formatNumber(m.humidity, lang, 0), unit: "%", colorVar: "var(--color-water)" },
  { icon: CloudRain, label: t.rain7, value: formatNumber(m.rainTotal, lang, 1), unit: "mm", colorVar: "var(--color-water)" },
];

function LiveStrip({ t, lang, data }) {
  const m = data.metrics;
  const time = new Date(m.fetchedAt).toLocaleTimeString(localeFor(lang), { hour: "2-digit", minute: "2-digit" });
  const cur = m.current ?? {};
  const now = [
    cur.temperatureC != null && `${formatNumber(cur.temperatureC, lang, 1)} °C`,
    cur.humidityPct != null && `${formatNumber(cur.humidityPct, lang, 0)} %`,
    cur.windSpeed100mKmh != null && `${formatNumber(cur.windSpeed100mKmh, lang, 1)} km/h`,
    m.dustAod != null && `${t.dustLabel} ${formatNumber(m.dustAod, lang, 2)}`,
  ].filter(Boolean);

  return (
    <Section icon={Satellite} title={t.liveStripTitle}>
      <div className="grid grid-cols-5 gap-1.5">
        {climateItems(t, lang, m).map(({ icon: Icon, label, value, unit, colorVar }) => (
          <div key={label} className="rounded-xl border border-line bg-sand px-1 py-2.5 text-center">
            <Icon className="mx-auto h-4 w-4" style={{ color: colorVar }} />
            <div className="mt-1.5 font-mono text-[15px] font-bold leading-none text-ink" dir="ltr">
              {value}
            </div>
            <div className="mt-1 font-mono text-[10px] font-semibold text-ink-muted" dir="ltr">
              {unit}
            </div>
            <div className="mt-1 text-[10.5px] font-medium leading-tight text-ink-muted [overflow-wrap:normal]" title={label}>
              {label}
            </div>
          </div>
        ))}
      </div>
      {now.length > 0 && (
        <p className="mt-2.5 flex flex-wrap items-center gap-x-2 gap-y-1 rounded-xl border border-line bg-sand px-3 py-2 text-[12.5px] text-ink">
          <span className="relative flex h-2 w-2" aria-hidden>
            <span className="absolute inline-flex h-full w-full animate-ping rounded-full bg-secondary opacity-60" />
            <span className="relative inline-flex h-2 w-2 rounded-full bg-secondary" />
          </span>
          <span className="font-bold">{t.nowLabel}:</span>
          {now.map((v) => (
            <span key={v} className="font-mono" dir="ltr">
              {v}
            </span>
          ))}
        </p>
      )}
      <p className="mt-2 text-[12px] text-ink-muted">{interpolate(t.liveStripNote, { time })}</p>
    </Section>
  );
}

/** Compare-mode colours: A = gold (like the A pin), B = green (like the B pin). */
const AB_COLORS = { A: "var(--color-sun)", B: "var(--color-secondary)" };

function AbChip({ slot }) {
  return (
    <span
      className={`grid h-4 w-4 shrink-0 place-items-center rounded-full text-[9.5px] font-extrabold ${slot === "A" ? "bg-sun text-on-sun" : "bg-secondary text-on-dark"}`}
      aria-hidden
    >
      {slot}
    </span>
  );
}

function MeterRow({ label, value, color, slot }) {
  return (
    <div className="flex items-center gap-2">
      {slot && <AbChip slot={slot} />}
      <div className="h-2 flex-1 overflow-hidden rounded-full bg-track" role="meter" aria-valuenow={value} aria-valuemin={0} aria-valuemax={100} aria-label={label}>
        <div className="h-full rounded-full transition-[width] duration-700 ease-out" style={{ width: `${value}%`, background: color }} />
      </div>
      {slot && (
        <span className="w-11 shrink-0 text-end font-mono text-[12.5px] font-semibold text-ink" dir="ltr">
          {value}%
        </span>
      )}
    </div>
  );
}

function ScoreBar({ t, meta, label, value, valueB }) {
  const Icon = meta.icon;
  const compare = valueB !== undefined && valueB !== null;
  return (
    <div>
      <div className="mb-1.5 flex items-center justify-between gap-2 text-xs">
        <span className="flex min-w-0 items-center gap-1.5 font-semibold text-ink">
          <Icon className="h-3.5 w-3.5 shrink-0" style={{ color: meta.colorVar }} />
          <span className="truncate">{label}</span>
        </span>
        {!compare && (
          <span className="flex shrink-0 items-baseline gap-1.5">
            <span className="text-[11px] text-ink-muted">{scoreRating(t, value)}</span>
            <span className="font-mono text-sm font-medium text-ink" dir="ltr">
              {value}%
            </span>
          </span>
        )}
      </div>
      {compare ? (
        <div className="space-y-1.5">
          <MeterRow label={`${label} · A`} value={value} color={AB_COLORS.A} slot="A" />
          <MeterRow label={`${label} · B`} value={valueB} color={AB_COLORS.B} slot="B" />
        </div>
      ) : (
        <MeterRow label={label} value={value} color={meta.colorVar} />
      )}
    </div>
  );
}

function ScoresSection({ t, a, b }) {
  const radarData = SCORE_META.map((m) => {
    const short = { solar: t.solarShort, wind: t.windShort, water: t.waterShort }[m.key];
    const val = (site) => site.scores[m.key];
    return { metric: short, A: val(a), ...(b ? { B: val(b) } : {}) };
  });

  return (
    <Section icon={Sparkles} title={t.scoresTitle}>
      <div className="space-y-3.5">
        {SCORE_META.map((m) => (
          <ScoreBar key={m.key} t={t} meta={m} label={t[m.key]} value={a.scores[m.key]} valueB={b ? b.scores[m.key] : undefined} />
        ))}
      </div>

      <div
        className="mt-4 h-60 rounded-xl border border-line bg-sand"
        dir="ltr"
        role="img"
        aria-label={radarData.map((d) => `${d.metric}: A ${d.A}%${b ? `, B ${d.B}%` : ""}`).join("; ")}
      >
        <Suspense fallback={<div className="h-full animate-pulse rounded-xl bg-track" />}>
          <ScoreRadar data={radarData} showB={Boolean(b)} />
        </Suspense>
      </div>
      {b && (
        <ul className="mt-2.5 flex flex-wrap gap-x-4 gap-y-1.5 text-[12.5px] text-ink" aria-label={t.legendTitle}>
          {[
            ["A", a],
            ["B", b],
          ].map(([slot, site]) => (
            <li key={slot} className="flex min-w-0 items-center gap-1.5">
              <span className="h-3 w-3 shrink-0 rounded-sm" style={{ background: AB_COLORS[slot] }} aria-hidden />
              <span className="font-bold">{slot}</span>
              <span className="truncate">{site.location?.name}</span>
            </li>
          ))}
        </ul>
      )}
    </Section>
  );
}

/** Impact metric colours (COLORS.md): energy → sun, CO₂ → primary, hectares → secondary, jobs → earth. */
function BudgetSection({ t, lang, budgetDzd, onBudgetChange, sim }) {
  const sliderValue = budgetToSlider(budgetDzd);
  const pct = (sliderValue / SLIDER_STEPS) * 100;
  const techLabel = sim.tech === "wind" ? t.techWind : t.techSolar;

  return (
    <Section icon={Banknote} title={t.budgetTitle}>
      <div className="flex items-end justify-between gap-3">
        <label htmlFor="budget-slider" className="text-xs font-medium text-ink-muted">
          {t.budgetLabel}
        </label>
        <span className="font-mono text-2xl font-extrabold leading-none text-primary" dir="ltr">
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
        style={{ "--fill": `${pct}%` }}
      />
      <div className="mt-1.5 flex justify-between font-mono text-[10.5px] font-semibold text-ink-muted">
        <span>{formatDzd(BUDGET_MIN_DZD, lang)}</span>
        <span>{formatDzd(BUDGET_MAX_DZD, lang)}</span>
      </div>

      <div className="mt-4 grid grid-cols-2 gap-2">
        <Stat icon={Zap} label={`${t.capacity} (${techLabel})`} value={formatNumber(sim.capacityMw, lang, sim.capacityMw < 10 ? 2 : 1)} unit={t.mw} colorVar="var(--color-sun)" />
        <Stat icon={Home} label={t.homes} value={formatCompact(sim.homesPowered, lang)} colorVar="var(--color-sun)" />
        <Stat icon={Users} label={t.jobs} value={formatNumber(sim.jobs, lang)} colorVar="var(--color-earth)" />
        <Stat icon={Factory} label={t.gasSaved} value={formatCompact(sim.gasSavedM3, lang)} unit={t.m3} />
        <Stat icon={Leaf} label={t.co2Saved} value={formatCompact(sim.co2SavedTons, lang)} unit={t.tons} colorVar="var(--color-primary)" />
        <Stat icon={Timer} label={t.payback} value={sim.paybackYears ? formatNumber(sim.paybackYears, lang, 1) : "—"} unit={t.yearsShort} />
        <Stat icon={MapPin} label={t.land} value={formatNumber(sim.landHa, lang, sim.landHa < 10 ? 1 : 0)} unit={t.ha} colorVar="var(--color-secondary)" />
        {sim.reforestedHa > 0 ? (
          <Stat icon={Trees} label={t.reforested} value={formatNumber(sim.reforestedHa, lang, 0)} unit={t.ha} colorVar="var(--color-secondary)" />
        ) : (
          <Stat icon={Zap} label={t.annualEnergy} value={formatNumber(sim.annualGwh, lang, sim.annualGwh < 10 ? 2 : 1)} unit={t.gwh} colorVar="var(--color-sun)" />
        )}
      </div>
      <p className="mt-3 text-[12px] leading-relaxed text-ink-muted">
        {interpolate(t.assumptions, { cf: formatNumber(sim.capacityFactor * 100, lang, 1) })}
      </p>
    </Section>
  );
}

const TONE_STYLES = {
  info: { icon: Info, cls: "border border-line bg-sand text-ink", iconCls: "text-secondary" },
  good: { icon: CheckCircle2, cls: "bg-secondary/10 text-ink", iconCls: "text-secondary" },
  warning: { icon: AlertTriangle, cls: "bg-sun/20 text-ink", iconCls: "text-sun-text" },
  alert: { icon: ShieldAlert, cls: "bg-danger/10 text-danger", iconCls: "text-danger" },
};

function PlanSection({ t, lang, plan, sim, showEstimate, onOpenChat }) {
  const techLabel = sim.tech === "wind" ? t.techWind : t.techSolar;
  const chip = "rounded-lg border border-track bg-surface px-2 py-1 font-mono text-[11px] font-bold text-ink";
  return (
    <Section icon={Sparkles} title={t.planTitle}>
      {/* Recommended option: 4px sun border on the reading side (RTL-aware) */}
      <div className="rounded-xl border border-s-4 border-line border-s-sun bg-sand p-4">
        <div className="flex items-center justify-between gap-2">
          <p className="text-[11.5px] font-bold text-sun-text">{t.recommended}</p>
          <ConfidenceBadge high={plan.confidence === "high"}>
            {plan.confidence === "high" ? t.confidenceHigh : t.confidenceMedium}
          </ConfidenceBadge>
        </div>
        <h3 className="mt-1 text-lg font-extrabold leading-snug text-primary">{plan.title}</h3>
        <p className="mt-2 text-[13px] leading-relaxed text-ink">{plan.rationale}</p>
        <PlanSourceNote t={t} source={plan.planSource} />
        {showEstimate && (
          <div className="mt-3 flex flex-wrap gap-1.5">
            <span className={chip} dir="ltr">
              {formatNumber(sim.capacityMw, lang, 1)} {t.mw} {techLabel}
            </span>
            {sim.landHa > 0 && (
              <span className={chip} dir="ltr">
                {formatNumber(sim.landHa, lang, 0)} {t.ha}
              </span>
            )}
            <span className={chip} dir="ltr">
              {formatCompact(sim.gasSavedM3, lang)} {t.m3} gas
            </span>
            <span className={chip} dir="ltr">
              −{formatCompact(sim.co2SavedTons, lang)} {t.tons} CO₂
            </span>
          </div>
        )}
      </div>

      {onOpenChat && (
        <button
          type="button"
          onClick={onOpenChat}
          className="mt-3 flex w-full items-center justify-center gap-2 rounded-xl bg-secondary px-3 py-2.5 text-[13px] font-bold text-on-dark hover:bg-primary"
        >
          <MessageCircle className="h-4 w-4" aria-hidden />
          {t.chatOpen}
        </button>
      )}

      <Alternatives t={t} lang={lang} items={plan.alternatives} showEstimate={showEstimate} />

      <h4 className="mb-2 mt-5 text-xs font-bold text-primary">{t.contextTitle}</h4>
      <ul className="space-y-1.5">
        {plan.context.map((c) => {
          const tone = TONE_STYLES[c.tone] ?? TONE_STYLES.info;
          const Icon = tone.icon;
          return (
            <li key={c.id} className={`flex items-start gap-2 rounded-xl px-3 py-2.5 text-[12.5px] font-medium leading-snug ${tone.cls}`}>
              <Icon className={`mt-0.5 h-3.5 w-3.5 shrink-0 ${tone.iconCls}`} />
              <span>{c.text}</span>
            </li>
          );
        })}
      </ul>

      <h4 className="mb-3 mt-5 flex items-center gap-1.5 text-xs font-bold text-primary">
        <Route className="h-3.5 w-3.5 text-secondary" />
        {t.roadmapTitle}
      </h4>
      <ol className="relative space-y-4 ps-7">
        <span className="absolute bottom-3 start-[5px] top-2 border-s-2 border-dashed border-track" aria-hidden />
        {plan.roadmap.map((step, i) => (
          <li key={step.step} className="relative">
            <span
              className={`absolute -start-7 top-1 h-3 w-3 rounded-full ring-4 ring-surface ${
                i === plan.roadmap.length - 1 ? "bg-primary" : "bg-secondary"
              }`}
            />
            <p className="text-[13px] font-bold text-ink">
              <span className="me-1.5 font-mono text-ink-muted">{String(step.step).padStart(2, "0")}</span>
              {step.duration}
            </p>
            <p className="mt-0.5 text-[12.5px] leading-relaxed text-ink-muted">{step.text}</p>
          </li>
        ))}
      </ol>
    </Section>
  );
}

const PROVIDER_NAMES = { groq: "Groq", gemini: "Gemini" };

/** Honest label: whether an AI or the rules chose the project. Scores always come from the formulas. */
function planLabel(t, source) {
  return source?.kind === "llm"
    ? interpolate(t.planAi, { provider: PROVIDER_NAMES[source.provider] ?? source.provider })
    : t.planRules;
}

function PlanSourceNote({ t, source }) {
  const ai = source?.kind === "llm";
  return (
    <p className="mt-2 flex items-center gap-1.5 text-[12px] text-ink-muted">
      <span className={`inline-block h-1.5 w-1.5 shrink-0 rounded-full ${ai ? "bg-sun" : "bg-secondary"}`} aria-hidden />
      {planLabel(t, source)}
    </p>
  );
}

function Alternatives({ t, lang, items, showEstimate }) {
  if (!items?.length) return null;
  return (
    <>
      <h4 className="mb-2 mt-5 text-xs font-bold text-primary">{t.alternativesTitle}</h4>
      <ul className="space-y-1.5">
        {items.map((alt) => (
          <li key={alt.type} className="rounded-xl border border-track px-3 py-2.5">
            <p className="text-[13px] font-bold text-ink">{alt.title}</p>
            <p className="mt-0.5 text-[12.5px] leading-snug text-ink-muted">{alt.reason}</p>
            {showEstimate && (
              <p className="mt-1 font-mono text-[11px] font-semibold text-ink-muted" dir="ltr">
                {formatNumber(alt.capacityMw, lang, 1)} {t.mw}
                {alt.paybackYears ? ` · ${formatNumber(alt.paybackYears, lang, 1)} ${t.yearsShort}` : ""}
              </p>
            )}
          </li>
        ))}
      </ul>
    </>
  );
}

function compareRows(t, a, b) {
  return [
    { key: "solar", label: t.solar, a: a.scores.solar, b: b.scores.solar, icon: Sun, colorVar: "var(--color-sun)" },
    { key: "wind", label: t.wind, a: a.scores.wind, b: b.scores.wind, icon: Wind, colorVar: "var(--color-secondary)" },
    { key: "water", label: t.water, a: a.scores.water, b: b.scores.water, icon: Droplets, colorVar: "var(--color-water)" },
  ].map((r) => ({ ...r, winner: r.a > r.b + 1 ? "A" : r.b > r.a + 1 ? "B" : "tie" }));
}

function overallOf(rows) {
  const avgA = rows.reduce((s, r) => s + r.a, 0) / rows.length;
  const avgB = rows.reduce((s, r) => s + r.b, 0) / rows.length;
  return { avgA, avgB, overall: avgA > avgB + 1 ? "A" : avgB > avgA + 1 ? "B" : "tie" };
}

function WinnerChip({ t, w }) {
  return w === "tie" ? (
    <span className="rounded-md bg-track px-2 py-0.5 text-[11px] font-bold text-ink-muted">{t.tie}</span>
  ) : (
    <span className={`inline-flex items-center gap-1 rounded-md px-2 py-0.5 text-[11px] font-bold ${PIN_CLASS[w]}`}>
      <Trophy className="h-3 w-3" />
      {w}
    </span>
  );
}

function CompareSection({ t, lang, siteA, siteB, onClearB, onRetryB }) {
  const a = siteA.data;
  const b = siteB.data;

  if (!b) {
    return (
      <Section icon={Trophy} title={t.compareTitle}>
        <div className="rounded-xl border border-dashed border-secondary bg-sand px-4 py-5 text-center text-sm font-semibold text-secondary">
          {siteB.loading ? (
            <span className="inline-flex items-center gap-2">
              <Loader2 className="h-4 w-4 animate-spin" />
              {t.analysing}
            </span>
          ) : (
            t.compareWaiting
          )}
        </div>
        {siteB.error && (
          <div className="mt-2 flex items-center justify-between gap-3 rounded-xl bg-danger/10 px-3 py-2 text-xs font-medium text-danger" role="alert">
            <span className="min-w-0">{t.errorText}</span>
            <button type="button" onClick={onRetryB} className="flex shrink-0 items-center gap-1 rounded-lg bg-secondary px-2.5 py-1 font-bold text-on-dark hover:bg-primary">
              <RefreshCw className="h-3.5 w-3.5" aria-hidden />
              {t.retry}
            </button>
          </div>
        )}
      </Section>
    );
  }

  const rows = compareRows(t, a, b);
  const { avgA, avgB, overall } = overallOf(rows);
  const nameOf = (k) => (k === "A" ? a.location.name : b.location.name);

  return (
    <Section
      icon={Trophy}
      title={t.compareTitle}
      aside={
        <button
          type="button"
          onClick={onClearB}
          className="flex items-center gap-1 rounded-lg border border-secondary px-2 py-1 text-[11px] font-semibold text-secondary hover:bg-mist"
        >
          <X className="h-3 w-3" />
          {t.clearB}
        </button>
      }
    >
      <div className="overflow-hidden rounded-xl border border-track">
        <table className="w-full text-[12.5px]">
          <thead className="bg-mist text-[11px] text-ink-muted">
            <tr>
              <th className="px-3 py-2 text-start font-semibold">{t.metric}</th>
              <th className="px-2 py-2 text-center font-extrabold text-ink">A</th>
              <th className="px-2 py-2 text-center font-extrabold text-ink">B</th>
              <th className="px-3 py-2 text-end font-semibold">{t.winner}</th>
            </tr>
          </thead>
          <tbody>
            {rows.map((r) => {
              const Icon = r.icon;
              return (
                <tr key={r.key} className="border-t border-track">
                  <td className="px-3 py-2.5 font-medium text-ink">
                    <span className="flex items-center gap-1.5">
                      <Icon className="h-3.5 w-3.5 shrink-0" style={{ color: r.colorVar }} />
                      <span className="leading-tight">{r.label}</span>
                    </span>
                  </td>
                  <td className={`px-2 py-2.5 text-center font-mono ${r.winner === "A" ? "font-extrabold text-ink" : "text-ink-muted"}`} dir="ltr">
                    {r.a}%
                  </td>
                  <td className={`px-2 py-2.5 text-center font-mono ${r.winner === "B" ? "font-extrabold text-ink" : "text-ink-muted"}`} dir="ltr">
                    {r.b}%
                  </td>
                  <td className="px-3 py-2.5 text-end">
                    <WinnerChip t={t} w={r.winner} />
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
          <div key={k} className="rounded-xl border border-line bg-sand px-3 py-2">
            <p className="flex items-center gap-1.5 truncate font-bold text-primary">
              <PinBadge label={k} size="h-5 w-5 text-[10px]" />
              <span className="truncate">{site.location.name}</span>
            </p>
            <p className="mt-1 leading-snug text-ink-muted">{site.plan.title}</p>
          </div>
        ))}
      </div>

      <div
        className={`mt-3 flex items-center justify-between gap-3 rounded-xl px-3.5 py-3 ${
          overall === "tie" ? "border border-line bg-sand text-ink" : "bg-primary text-on-dark"
        }`}
      >
        <span className="flex items-center gap-2 text-sm font-bold">
          <Trophy className={`h-4 w-4 ${overall === "tie" ? "" : "text-sun"}`} />
          {t.overall}
        </span>
        <span className="truncate text-sm font-bold">
          {overall === "tie" ? t.tie : `${overall}: ${nameOf(overall)}`}
          <span className="ms-2 font-mono text-xs font-semibold opacity-75" dir="ltr">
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
  siteA,
  siteB,
  compareMode,
  budgetDzd,
  onBudgetChange,
  onRetry,
  onClearB,
  onExport,
  onCopyLink,
  onPreset,
  wide = false,
  onToggleWide,
  onOpenChat,
}) {
  const a = siteA.data;
  const b = compareMode ? siteB.data : null;
  const sim = useMemo(() => (a ? simulateBudget(budgetDzd, a.scores, a.plan.type) : null), [a, budgetDzd]);

  return (
    <div className="flex flex-col lg:h-full">
      <div className="gos-scroll flex-1 lg:min-h-0 lg:overflow-y-auto">
        <PanelHeader t={t} siteA={siteA} siteB={siteB} compareMode={compareMode} wide={wide} onToggleWide={onToggleWide} />

        {siteA.error && <ErrorBanner t={t} onRetry={() => onRetry("A")} />}
        {!a && !siteA.loading && !siteA.error && <EmptyState t={t} onPreset={onPreset} />}
        {!a && siteA.loading && <LoadingState t={t} />}

        {a && sim && (
          <div
            className={`grid items-start gap-3 px-5 pb-5 transition-opacity duration-300 ${wide ? "xl:grid-cols-2" : ""} ${
              siteA.loading ? "opacity-50" : "opacity-100"
            }`}
            aria-busy={siteA.loading}
          >
            <LiveStrip t={t} lang={lang} data={a} />
            <ScoresSection t={t} a={a} b={b} />
            {/* The budget estimate is for a single site: hidden while comparing two areas. */}
            {!compareMode && <BudgetSection t={t} lang={lang} budgetDzd={budgetDzd} onBudgetChange={onBudgetChange} sim={sim} />}
            <div className={compareMode && wide ? "xl:col-span-2" : ""}>
              <PlanSection t={t} lang={lang} plan={a.plan} sim={sim} showEstimate={!compareMode} onOpenChat={onOpenChat} />
            </div>
            {compareMode && (
              <div className={wide ? "xl:col-span-2" : ""}>
                <CompareSection t={t} lang={lang} siteA={siteA} siteB={siteB} onClearB={onClearB} onRetryB={() => onRetry("B")} />
              </div>
            )}
          </div>
        )}
      </div>

      <footer className="shrink-0 border-t border-track bg-surface px-5 pb-4 pt-3">
        <div className="flex gap-2">
          <button
            type="button"
            onClick={onCopyLink}
            disabled={!siteA.pin}
            className="flex shrink-0 items-center justify-center gap-2 rounded-xl border border-secondary px-3 py-3 text-sm font-bold text-secondary transition-colors hover:bg-mist disabled:cursor-not-allowed disabled:border-track disabled:text-ink-muted"
          >
            <Link2 className="h-4 w-4" aria-hidden />
            {t.copyLink}
          </button>
          {/* The one gold highlight button on screen (COLORS.md rule 5). */}
          <button
            type="button"
            onClick={onExport}
            disabled={!siteA.data}
            className="flex min-w-0 flex-1 items-center justify-center gap-2 rounded-xl bg-sun px-3 py-3 text-sm font-bold text-on-sun transition-opacity hover:opacity-90 disabled:cursor-not-allowed disabled:bg-track disabled:text-ink-muted"
          >
            <FileDown className="h-4 w-4 shrink-0" aria-hidden />
            <span className="truncate">{t.exportPdf}</span>
          </button>
        </div>
        <p className="mt-2.5 text-center text-[12px] text-ink-muted">{t.dataCredits}</p>
      </footer>
    </div>
  );
}

/* ------------------------------------------------------------------ */
/* PDF report: same layout language and colours as the platform        */
/* ------------------------------------------------------------------ */

const LON0 = -8.8;
const LAT1 = 37.2;
const KX = Math.cos((28 * Math.PI) / 180);
const MAP_SCALE = 24;
const project = ([lat, lon]) => [((lon - LON0) * KX * MAP_SCALE).toFixed(1), ((LAT1 - lat) * MAP_SCALE).toFixed(1)];
const MAP_W = Math.ceil(20.9 * KX * MAP_SCALE);
const MAP_H = Math.ceil(18.4 * MAP_SCALE);

/** SVG paths of the 69 wilayas, built once. */
const WILAYA_PATHS = WILAYAS.map((w) => ({
  code: w.code,
  polygons: w.polygons,
  d: w.polygons.map((p) => p.map((r) => `M${r.map(project).join("L")}Z`).join("")).join(""),
}));

function pointInWilaya(lat, lon) {
  const inRing = (ring) => {
    let ins = false;
    for (let i = 0, j = ring.length - 1; i < ring.length; j = i++) {
      const [yi, xi] = ring[i];
      const [yj, xj] = ring[j];
      if (yi > lat !== yj > lat && lon < ((xj - xi) * (lat - yi)) / (yj - yi) + xi) ins = !ins;
    }
    return ins;
  };
  return WILAYA_PATHS.find((w) => w.polygons.some((p) => inRing(p[0]) && !p.slice(1).some(inRing)))?.code ?? null;
}

function ReportMap({ sites }) {
  const highlighted = new Set(sites.map((s) => pointInWilaya(s.data.lat, s.data.lon)).filter(Boolean));
  return (
    <svg className="pr-map" viewBox={`0 0 ${MAP_W} ${MAP_H}`} role="img" aria-label="Algeria, 69 wilayas">
      {WILAYA_PATHS.map((w) => (
        <path
          key={w.code}
          d={w.d}
          fill={highlighted.has(w.code) ? "color-mix(in srgb, var(--color-sun) 35%, var(--color-surface))" : "var(--color-surface)"}
          stroke="var(--color-primary)"
          strokeOpacity={highlighted.has(w.code) ? 1 : 0.35}
          strokeWidth={highlighted.has(w.code) ? 1.2 : 0.5}
        />
      ))}
      {sites.map(({ key, data }) => {
        const [x, y] = project([data.lat, data.lon]);
        return (
          <g key={key}>
            <circle cx={x} cy={y} r="9" fill={key === "A" ? "var(--color-sun)" : "var(--color-secondary)"} stroke="var(--color-primary)" strokeWidth="2" />
            <text x={x} y={Number(y) + 3.5} textAnchor="middle" fontSize="10" fontWeight="800" fill={key === "A" ? "var(--text-on-sun)" : "var(--text-on-dark)"}>
              {key}
            </text>
          </g>
        );
      })}
    </svg>
  );
}

function ReportSite({ t, data, label }) {
  const high = data.plan?.confidence === "high";
  return (
    <div className="pr-site">
      <span className={`pr-pin pr-pin--${label}`}>{label}</span>
      <div>
        <div className="pr-site-name">{data.location.name}</div>
        <div className="pr-muted">
          {[data.location.wilaya, t.zones[data.zone]].filter(Boolean).join(" · ")} · <span dir="ltr">{formatCoords(data.lat, data.lon)}</span>
        </div>
        <span className={`pr-badge ${high ? "pr-badge--high" : "pr-badge--medium"}`}>{t.liveBadge}</span>
      </div>
    </div>
  );
}

export function PrintReport({ t, lang, siteA, siteB, compareMode, budgetDzd }) {
  const a = siteA.data;
  if (!a) return null;
  const b = compareMode ? siteB.data : null;
  const sim = simulateBudget(budgetDzd, a.scores, a.plan.type);
  const date = new Date().toLocaleString(localeFor(lang), { dateStyle: "long", timeStyle: "short" });
  const sites = [{ key: "A", data: a }, ...(b ? [{ key: "B", data: b }] : [])];
  const rows = b ? compareRows(t, a, b) : null;
  const overall = rows ? overallOf(rows) : null;

  return (
    <div className="print-only print-report" dir={lang === "ar" ? "rtl" : "ltr"}>
      <header className="pr-header">
        <div className="pr-brand">
          <Logo variant="full" tone="light" height={52} />
          <h1>{t.reportTitle}</h1>
        </div>
        <div className="pr-header-meta">{interpolate(t.reportGenerated, { date })}</div>
      </header>

      <div className="pr-body">
        <div className="pr-grid">
          <div>
            <div className="pr-card">
              <ReportSite t={t} data={a} label="A" />
              {b && (
                <div style={{ marginTop: "8pt" }}>
                  <ReportSite t={t} data={b} label="B" />
                </div>
              )}
            </div>
            <div className="pr-card">
              <h2>{t.scoresTitle}</h2>
              {SCORE_META.map((m) => (
                <div key={m.key} className="pr-bar">
                  <div className="pr-bar-head">
                    <span>{t[m.key]}</span>
                    {b ? (
                      <span>
                        A {a.scores[m.key]}% · B {b.scores[m.key]}%
                      </span>
                    ) : (
                      <span>
                        <span className="pr-muted">{scoreRating(t, a.scores[m.key])}</span> {a.scores[m.key]}%
                      </span>
                    )}
                  </div>
                  <div className="pr-bar-track">
                    <div className="pr-bar-fill" style={{ width: `${a.scores[m.key]}%`, background: b ? AB_COLORS.A : m.colorVar }} />
                  </div>
                  {b && (
                    <div className="pr-bar-track">
                      <div className="pr-bar-fill" style={{ width: `${b.scores[m.key]}%`, background: AB_COLORS.B }} />
                    </div>
                  )}
                </div>
              ))}
              {b && (
                <p className="pr-legend">
                  <span className="pr-swatch" style={{ background: AB_COLORS.A }} /> A · {a.location?.name}
                  <span className="pr-swatch" style={{ background: AB_COLORS.B }} /> B · {b.location?.name}
                </p>
              )}
            </div>
          </div>
          <div className="pr-card">
            <h2>
              {t.country} · {t.wilayasCount}
            </h2>
            <ReportMap sites={sites} />
          </div>
        </div>

        <div className="pr-card">
          <h2>{t.liveStripTitle}</h2>
          <div className="pr-tiles">
            {climateItems(t, lang, a.metrics).map((it) => (
              <div key={it.label} className="pr-tile">
                <span className="pr-muted">{it.label}</span>
                <b dir="ltr">
                  {it.value} <span className="pr-muted">{it.unit}</span>
                </b>
              </div>
            ))}
          </div>
        </div>

        <div className="pr-card">
          <h2>{t.planTitle}</h2>
          <div className="pr-recommended">
            <span className={`pr-badge ${a.plan.confidence === "high" ? "pr-badge--high" : "pr-badge--medium"}`}>
              {t.confidence}: {a.plan.confidence === "high" ? t.confidenceHigh : t.confidenceMedium}
            </span>
            <h3>{a.plan.title}</h3>
            <p style={{ margin: 0 }}>{a.plan.rationale}</p>
            <p className="pr-muted" style={{ margin: "4pt 0 0" }}>{planLabel(t, a.plan.planSource)}</p>
          </div>
          {a.plan.alternatives?.length > 0 && (
            <>
              <h2 style={{ marginTop: "9pt" }}>{t.alternativesTitle}</h2>
              <ul className="pr-list">
                {a.plan.alternatives.map((alt) => (
                  <li key={alt.type}>
                    <strong>{alt.title}</strong>: {alt.reason}
                  </li>
                ))}
              </ul>
            </>
          )}
          <ul className="pr-list">
            {a.plan.context.map((c) => (
              <li key={c.id} className={c.tone === "alert" ? "pr-alert" : ""}>
                {c.text}
              </li>
            ))}
          </ul>
          <h2 style={{ marginTop: "9pt" }}>{t.roadmapTitle}</h2>
          <ol className="pr-steps">
            {a.plan.roadmap.map((s) => (
              <li key={s.step}>
                <strong>{s.duration}:</strong> {s.text}
              </li>
            ))}
          </ol>
        </div>

        {!b && (
          <div className="pr-card">
            <h2>
              {t.budgetTitle}: <span dir="ltr">{formatDzd(budgetDzd, lang)}</span>
            </h2>
            <div className="pr-tiles pr-tiles--4">
              {[
                [t.capacity, `${formatNumber(sim.capacityMw, lang, 2)} ${t.mw}`],
                [t.homes, formatNumber(sim.homesPowered, lang)],
                [t.jobs, formatNumber(sim.jobs, lang)],
                [t.payback, `${sim.paybackYears ? formatNumber(sim.paybackYears, lang, 1) : "—"} ${t.yearsShort}`],
                [t.gasSaved, `${formatCompact(sim.gasSavedM3, lang)} ${t.m3}`],
                [t.co2Saved, `${formatCompact(sim.co2SavedTons, lang)} ${t.tons}`],
                [t.land, `${formatNumber(sim.landHa, lang, 1)} ${t.ha}`],
                [t.annualEnergy, `${formatNumber(sim.annualGwh, lang, 2)} ${t.gwh}`],
              ].map(([label, value]) => (
                <div key={label} className="pr-tile">
                  <span className="pr-muted">{label}</span>
                  <b dir="ltr">{value}</b>
                </div>
              ))}
            </div>
          </div>
        )}

        {b && rows && (
          <div className="pr-card">
            <h2>{t.compareTitle}</h2>
            <table className="pr-table">
              <thead>
                <tr>
                  <th>{t.metric}</th>
                  <th>A</th>
                  <th>B</th>
                  <th>{t.winner}</th>
                </tr>
              </thead>
              <tbody>
                {rows.map((r) => (
                  <tr key={r.key}>
                    <td>{r.label}</td>
                    <td>{r.a}%</td>
                    <td>{r.b}%</td>
                    <td>{r.winner === "tie" ? t.tie : r.winner}</td>
                  </tr>
                ))}
              </tbody>
            </table>
            <p style={{ margin: "6pt 0 0", fontWeight: 700 }}>
              {t.overall}: {overall.overall === "tie" ? t.tie : `${overall.overall} (${overall.overall === "A" ? a.location.name : b.location.name})`}
            </p>
          </div>
        )}
      </div>

      <p className="pr-footer">{t.reportFooter}</p>
    </div>
  );
}

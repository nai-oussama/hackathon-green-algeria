import { Link, useNavigate } from "react-router";
import { Languages, LogOut, MapPin } from "lucide-react";
import { getSession, signOut } from "../lib/auth";
import Logo from "./Logo";
import { PRESETS } from "../services/api";
import { WILAYAS } from "../data/wilayas";
import { LANGUAGES } from "../utils/translations";

const fold = (s) => s.normalize("NFKD").replace(/[^\p{L}]/gu, "").toLowerCase();

/** Wilaya record for each preset (matched on its English or French name): code + localized names. */
const PRESET_WILAYA = Object.fromEntries(
  PRESETS.map((p) => [p.id, WILAYAS.find((x) => fold(x.en) === fold(p.name) || fold(x.fr) === fold(p.name)) ?? null])
);
const presetName = (p, lang) => {
  const w = PRESET_WILAYA[p.id];
  if (!w) return p.name;
  return lang === "ar" ? w.ar : lang === "fr" ? w.fr : p.name;
};

function LangSwitcher({ lang, onChange, label }) {
  return (
    <div role="group" aria-label={label} className="flex rounded-xl border border-secondary p-1" dir="ltr">
      {LANGUAGES.map((l) => (
        <button
          key={l.code}
          type="button"
          onClick={() => onChange(l.code)}
          aria-pressed={lang === l.code}
          className={`flex-1 rounded-lg px-2.5 py-1.5 text-xs font-bold transition-colors ${
            lang === l.code ? "bg-secondary text-on-dark" : "text-on-dark/70 hover:text-on-dark"
          }`}
        >
          {l.label}
        </button>
      ))}
    </div>
  );
}

export default function Sidebar({ t, lang, onLangChange, onPreset, activePresetId, dir }) {
  return (
    <nav
      dir={dir}
      className="gos-scroll-dark flex shrink-0 flex-col gap-4 bg-primary px-3 pb-3 pt-4 text-on-dark lg:h-full lg:w-[232px] lg:gap-0 lg:overflow-y-auto"
      aria-label={t.appName}
    >
      {/* Logo (light version for the dark sidebar) */}
      <Link to="/" className="flex justify-center rounded-xl px-2 py-2 hover:bg-secondary/60" aria-label={`${t.appName}, ${t.home}`}>
        <Logo variant="full" tone="light" height={72} label={`${t.appName}, ${t.home}`} />
      </Link>

      {/* Quick jump (demo presets) */}
      <div className="lg:mt-6">
        <p className="mb-2 px-3 text-[10.5px] font-bold uppercase tracking-[0.08em] text-on-dark/60">{t.presets}</p>
        <ul className="scrollbar-none flex gap-1 overflow-x-auto lg:flex-col lg:overflow-visible">
          {PRESETS.map((p) => {
            const active = activePresetId === p.id;
            const code = PRESET_WILAYA[p.id]?.code ?? null;
            return (
              <li key={p.id} className="shrink-0">
                <button
                  type="button"
                  onClick={() => onPreset(p)}
                  aria-current={active ? "true" : undefined}
                  className={`flex w-full items-center gap-3 rounded-xl border-s-[3px] px-3 py-2 text-start transition-colors ${
                    active ? "border-sun bg-secondary" : "border-transparent hover:bg-secondary/60"
                  }`}
                >
                  <MapPin className={`h-4 w-4 shrink-0 ${active ? "text-sun" : "text-on-dark/70"}`} />
                  <span className="min-w-0 flex-1">
                    <span className="block truncate text-[13px] font-semibold leading-tight">{presetName(p, lang)}</span>
                    <span className="block truncate text-[11px] font-medium leading-tight text-on-dark/70">{t.presetTags[p.id]}</span>
                  </span>
                  {code && (
                    <span
                      className={`hidden rounded-md px-1.5 py-0.5 font-mono text-[10.5px] font-bold lg:inline ${
                        active ? "bg-sun text-on-sun" : "bg-secondary text-on-dark"
                      }`}
                    >
                      {code}
                    </span>
                  )}
                </button>
              </li>
            );
          })}
        </ul>
      </div>

      {/* Language */}
      <div className="rounded-xl border border-secondary p-3 lg:mt-auto">
        <p className="mb-2 flex items-center gap-2 text-[12px] font-semibold text-on-dark">
          <Languages className="h-4 w-4 text-sun" />
          {t.language}
        </p>
        <LangSwitcher lang={lang} onChange={onLangChange} label={t.language} />
      </div>
      <SignOutButton t={t} />
    </nav>
  );
}

/** Signed-in official: email and sign-out (hidden when the server does not use sign-in). */
function SignOutButton({ t }) {
  const navigate = useNavigate();
  const session = getSession();
  if (!session) return null;
  return (
    <div className="mt-2 flex items-center gap-2 rounded-xl border border-secondary px-3 py-2">
      <span className="min-w-0 flex-1 truncate text-[11.5px] text-on-dark/80" dir="ltr" title={session.email}>
        {session.email}
      </span>
      <button
        type="button"
        onClick={() => {
          signOut();
          navigate("/login", { replace: true });
        }}
        className="flex shrink-0 items-center gap-1.5 rounded-lg px-2 py-1 text-[12px] font-semibold text-on-dark hover:bg-secondary"
      >
        <LogOut className="h-3.5 w-3.5 rtl:-scale-x-100" aria-hidden />
        {t.signOut}
      </button>
    </div>
  );
}

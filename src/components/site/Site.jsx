/* eslint-disable react-refresh/only-export-components */
import { useEffect, useState } from "react";
import { Link, NavLink, Outlet, useLocation } from "react-router";
import { LogIn, LogOut, Map as MapIcon, Menu, X } from "lucide-react";
import { getSession, signOut } from "../../lib/auth";
import Logo from "../Logo";
import { SITE } from "../../content/site";
import { useLang } from "../../lib/lang";
import { usePageMeta } from "../../lib/meta";
import { LANGUAGES } from "../../utils/translations";

export const NAV = [
  ["/", "home"],
  ["/about", "about"],
  ["/data", "data"],
  ["/faq", "faq"],
];

/** Site text for the current language. */
export function useSite() {
  const { lang, setLang, t, dir } = useLang();
  return { lang, setLang, t, dir, s: SITE[lang] };
}

/** Sets the page's SEO tags from SITE[lang].meta[key]. */
export function usePage(key, path) {
  const { lang, s } = useSite();
  const [title, description] = s.meta[key];
  usePageMeta({ title, description, lang, path });
}

export const mapHref = (lang) => `/app${lang !== "en" ? `?lang=${lang}` : ""}`;

function LangSwitch({ lang, setLang, label, dark = true }) {
  return (
    <div role="group" aria-label={label} className={`flex rounded-xl border p-0.5 ${dark ? "border-secondary" : "border-track"}`} dir="ltr">
      {LANGUAGES.map((l) => (
        <button
          key={l.code}
          type="button"
          onClick={() => setLang(l.code)}
          aria-pressed={lang === l.code}
          className={`rounded-lg px-2.5 py-1 text-xs font-bold transition-colors ${
            lang === l.code ? "bg-secondary text-on-dark" : dark ? "text-on-dark/75 hover:text-on-dark" : "text-ink-muted hover:text-ink"
          }`}
        >
          {l.label}
        </button>
      ))}
    </div>
  );
}

/** "Sign in" for visitors, "Sign out" for a signed-in official. */
function SessionButton({ s }) {
  const [session, setSession] = useState(getSession);
  const { pathname } = useLocation();
  useEffect(() => setSession(getSession()), [pathname]);
  const cls = "hidden items-center gap-1.5 rounded-xl border border-secondary px-3 py-2 text-[13px] font-semibold text-on-dark hover:bg-secondary/60 sm:flex";
  if (session) {
    return (
      <button
        type="button"
        className={cls}
        title={session.email}
        onClick={() => {
          signOut();
          setSession(null);
        }}
      >
        <LogOut className="h-4 w-4 rtl:-scale-x-100" aria-hidden />
        {s.nav.signOut}
      </button>
    );
  }
  return (
    <Link to="/login" className={cls}>
      <LogIn className="h-4 w-4 rtl:-scale-x-100" aria-hidden />
      {s.nav.signIn}
    </Link>
  );
}

function SiteHeader() {
  const { lang, setLang, t, dir, s } = useSite();
  const [open, setOpen] = useState(false);
  const { pathname } = useLocation();
  useEffect(() => {
    setOpen(false);
  }, [pathname]);

  const linkCls = ({ isActive }) =>
    `rounded-lg px-2.5 py-1.5 text-[13px] font-semibold transition-colors ${
      isActive ? "bg-secondary text-on-dark" : "text-on-dark/80 hover:bg-secondary/60 hover:text-on-dark"
    }`;

  return (
    <header className="sticky top-0 z-50 bg-primary text-on-dark" dir={dir}>
      <a href="#main" className="sr-only focus:not-sr-only focus:absolute focus:start-3 focus:top-3 focus:rounded-lg focus:bg-sun focus:px-3 focus:py-2 focus:text-on-sun">
        {s.nav.skip}
      </a>
      <div className="mx-auto flex h-16 max-w-7xl items-center gap-3 px-4 sm:px-6">
        <Link to="/" className="flex items-center" aria-label={`${t.appName}, ${s.nav.home}`}>
          <Logo variant="full" tone="light" height={44} label={`${t.appName}, ${s.nav.home}`} />
        </Link>

        <nav aria-label={s.nav.menu} className="ms-4 hidden items-center gap-0.5 xl:flex">
          {NAV.slice(1).map(([to, key]) => (
            <NavLink key={to} to={to} className={linkCls}>
              {s.nav[key]}
            </NavLink>
          ))}
        </nav>

        <div className="ms-auto flex items-center gap-2">
          <div className="hidden sm:block">
            <LangSwitch lang={lang} setLang={setLang} label={t.language} />
          </div>
          <SessionButton s={s} />
          <Link
            to={mapHref(lang)}
            className="hidden items-center gap-2 rounded-xl bg-secondary px-3.5 py-2 text-[13px] font-bold text-on-dark hover:bg-secondary/80 md:flex"
          >
            <MapIcon className="h-4 w-4" />
            {s.nav.launch}
          </Link>
          <button
            type="button"
            onClick={() => setOpen((o) => !o)}
            aria-expanded={open}
            aria-controls="mobile-nav"
            aria-label={open ? s.nav.close : s.nav.menu}
            className="grid h-10 w-10 place-items-center rounded-xl border border-secondary xl:hidden"
          >
            {open ? <X className="h-5 w-5" /> : <Menu className="h-5 w-5" />}
          </button>
        </div>
      </div>

      {open && (
        <nav id="mobile-nav" aria-label={s.nav.menu} className="border-t border-secondary px-4 pb-4 pt-2 xl:hidden">
          <ul className="grid gap-1">
            {NAV.map(([to, key]) => (
              <li key={to}>
                <NavLink to={to} end className={({ isActive }) => `block ${linkCls({ isActive })}`}>
                  {s.nav[key]}
                </NavLink>
              </li>
            ))}
          </ul>
          <div className="mt-3 flex items-center justify-between gap-3">
            <LangSwitch lang={lang} setLang={setLang} label={t.language} />
            <Link to={mapHref(lang)} className="flex items-center gap-2 rounded-xl bg-secondary px-3.5 py-2 text-[13px] font-bold text-on-dark">
              <MapIcon className="h-4 w-4" />
              {s.nav.launch}
            </Link>
          </div>
        </nav>
      )}
    </header>
  );
}

function SiteFooter() {
  const { dir, s } = useSite();
  return (
    <footer className="bg-primary text-on-dark" dir={dir}>
      <div className="mx-auto grid max-w-7xl gap-8 px-4 py-10 sm:px-6 md:grid-cols-3">
        <div>
          <Logo variant="full" tone="light" height={64} />
          <p className="mt-3 text-[13px] leading-relaxed text-on-dark/80">{s.footer.tagline}</p>
        </div>
        <div>
          <h2 className="text-[13px] font-bold">{s.footer.sourcesTitle}</h2>
          <p className="mt-2 text-[13px] leading-relaxed text-on-dark/80">{s.footer.sources}</p>
        </div>
        <nav aria-label={s.nav.menu}>
          <ul className="grid grid-cols-2 gap-x-4 gap-y-1.5 text-[13px]">
            {NAV.map(([to, key]) => (
              <li key={to}>
                <Link to={to} className="text-on-dark/80 hover:text-on-dark hover:underline">
                  {s.nav[key]}
                </Link>
              </li>
            ))}
          </ul>
        </nav>
      </div>
      <p className="border-t border-secondary px-4 py-4 text-center text-[12px] leading-relaxed text-on-dark/75 sm:px-6">{s.footer.disclaimer}</p>
    </footer>
  );
}

/** Header + page + footer for every public page. */
export function SiteLayout() {
  const { pathname } = useLocation();
  useEffect(() => {
    window.scrollTo(0, 0);
  }, [pathname]);
  return (
    <div className="flex min-h-screen flex-col bg-sand">
      <SiteHeader />
      <main id="main" className="flex-1">
        <Outlet />
      </main>
      <SiteFooter />
    </div>
  );
}

/* ------------------------------------------------------------------ */
/* Building blocks                                                     */
/* ------------------------------------------------------------------ */

export function PageHero({ title, intro, children }) {
  const { dir } = useSite();
  return (
    <section className="border-b border-track bg-surface" dir={dir}>
      <div className="mx-auto max-w-5xl px-4 py-12 sm:px-6 sm:py-16">
        <h1 className="text-3xl font-extrabold tracking-tight text-primary sm:text-4xl">{title}</h1>
        {intro && <p className="mt-4 max-w-3xl text-[16px] leading-relaxed text-ink">{intro}</p>}
        {children}
      </div>
    </section>
  );
}

export function Container({ children, className = "" }) {
  const { dir } = useSite();
  return (
    <div className={`mx-auto max-w-5xl px-4 py-10 sm:px-6 ${className}`} dir={dir}>
      {children}
    </div>
  );
}

export function Card({ children, className = "", as: Tag = "div" }) {
  return <Tag className={`rounded-xl border border-track bg-surface p-5 ${className}`}>{children}</Tag>;
}

export function H2({ children, className = "" }) {
  return <h2 className={`text-xl font-extrabold text-primary ${className}`}>{children}</h2>;
}

/** Simple responsive table (scrolls sideways on phones). */
export function Table({ head, rows, caption }) {
  return (
    <div className="overflow-x-auto rounded-xl border border-track bg-surface">
      <table className="w-full min-w-[520px] text-[13.5px]">
        {caption && <caption className="sr-only">{caption}</caption>}
        <thead className="bg-mist text-ink-muted">
          <tr>
            {head.map((h) => (
              <th key={h} scope="col" className="px-4 py-2.5 text-start font-semibold">
                {h}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {rows.map((r) => (
            <tr key={r.join("|")} className="border-t border-track align-top">
              {r.map((c, i) => (
                <td key={i} className={`px-4 py-2.5 ${i === 0 ? "font-semibold text-ink" : "text-ink"}`}>
                  {c}
                </td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

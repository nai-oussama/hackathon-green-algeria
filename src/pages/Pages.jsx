import { useState } from "react";
import { Link, useNavigate, useSearchParams } from "react-router";
import { ArrowRight, Calculator, Eye, EyeOff, Loader2, LockKeyhole, MapPin, MousePointerClick, Satellite } from "lucide-react";
import { getSession, signIn, signOut } from "../lib/auth";
import { DEMO_SITES, appLink } from "../content/site";
import { Card, Container, H2, PageHero, Table, mapHref, usePage, useSite } from "../components/site/Site";
import Logo from "../components/Logo";

/* ------------------------------------------------------------------ */
/* Landing                                                             */
/* ------------------------------------------------------------------ */

export function Landing() {
  const { lang, t, dir, s } = useSite();
  usePage("home", "/");
  const h = s.home;
  const stepIcons = [MousePointerClick, Satellite, Calculator, ArrowRight];

  return (
    <div dir={dir}>
      <section className="border-b border-track bg-surface">
        <div className="mx-auto max-w-4xl px-4 py-14 sm:px-6 lg:py-20">
          <div>
            <Logo variant="full" tone="dark" height={96} className="mb-6" />
            <p className="text-[13px] font-bold uppercase tracking-[0.08em] text-sun-text">{h.eyebrow}</p>
            <h1 className="mt-3 text-4xl font-extrabold leading-tight tracking-tight text-primary sm:text-5xl">{h.title}</h1>
            <p className="mt-5 text-[17px] leading-relaxed text-ink">{h.tagline}</p>
            <div className="mt-7 flex flex-wrap gap-3">
              {/* The single gold highlight button of this page (COLORS.md rule 5). */}
              <Link to={mapHref(lang)} className="inline-flex items-center gap-2 rounded-xl bg-sun px-5 py-3 text-[15px] font-bold text-on-sun hover:opacity-90">
                {h.launch}
                <ArrowRight className="h-4 w-4 rtl:rotate-180" />
              </Link>
              <a href="#how" className="inline-flex items-center rounded-xl border border-secondary px-5 py-3 text-[15px] font-bold text-secondary hover:bg-mist">
                {h.secondary}
              </a>
            </div>
          </div>
        </div>
      </section>


      <section id="how" className="scroll-mt-20">
        <Container className="pt-2">
          <H2>{h.howTitle}</H2>
          <ol className="mt-5 grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
            {h.steps.map((st, i) => {
              const Icon = stepIcons[i];
              return (
                <li key={st.title} className="rounded-xl border border-track bg-surface p-5">
                  <div className="flex items-center gap-3">
                    <span className="grid h-9 w-9 place-items-center rounded-full bg-secondary text-[14px] font-extrabold text-on-dark">{i + 1}</span>
                    <Icon className="h-5 w-5 text-secondary rtl:-scale-x-100" aria-hidden />
                  </div>
                  <h3 className="mt-3 text-[15px] font-bold text-primary">{st.title}</h3>
                  <p className="mt-1.5 text-[13.5px] leading-relaxed text-ink">{st.text}</p>
                </li>
              );
            })}
          </ol>
        </Container>
      </section>

      <Container className="pt-2 pb-14">
        <H2>{h.demoTitle}</H2>
        <p className="mt-2 text-[14px] text-ink-muted">{h.demoText}</p>
        <ul className="mt-5 grid gap-3 sm:grid-cols-2 lg:grid-cols-5">
          {DEMO_SITES.map((site) => (
            <li key={site.id}>
              <Link
                to={appLink(site.lat, site.lon, lang)}
                className="flex h-full flex-col rounded-xl border border-track bg-surface p-4 transition-colors hover:border-secondary"
              >
                <span className="flex items-center justify-between gap-2">
                  <MapPin className="h-4 w-4 text-secondary" aria-hidden />
                  <span className="rounded-md bg-sun px-1.5 py-0.5 font-mono text-[11px] font-bold text-on-sun">{site.code}</span>
                </span>
                <span className="mt-3 text-[15px] font-bold text-primary">{site.name[lang]}</span>
                <span className="text-[13px] text-ink-muted">{t.presetTags[site.id]}</span>
                <span className="mt-3 inline-flex items-center gap-1 text-[13px] font-semibold text-secondary">
                  {h.openSite}
                  <ArrowRight className="h-3.5 w-3.5 rtl:rotate-180" aria-hidden />
                </span>
              </Link>
            </li>
          ))}
        </ul>
      </Container>

    </div>
  );
}

/* ------------------------------------------------------------------ */
/* About                                                               */
/* ------------------------------------------------------------------ */

export function About() {
  const { s } = useSite();
  usePage("about", "/about");
  const a = s.about;
  return (
    <>
      <PageHero title={a.title} intro={a.intro} />
      <Container className="grid gap-6 md:grid-cols-2">
        <Card>
          <H2>{a.problemTitle}</H2>
          {a.problem.map((p) => (
            <p key={p} className="mt-3 text-[14.5px] leading-relaxed text-ink">
              {p}
            </p>
          ))}
        </Card>
        <Card>
          <H2>{a.visionTitle}</H2>
          {a.vision.map((p) => (
            <p key={p} className="mt-3 text-[14.5px] leading-relaxed text-ink">
              {p}
            </p>
          ))}
        </Card>
      </Container>
      <Container className="pt-0 pb-14">
        <H2>{a.programmesTitle}</H2>
        <ul className="mt-5 grid gap-3 sm:grid-cols-2">
          {a.programmes.map((p) => (
            <li key={p.title} className="rounded-xl border-s-4 border-secondary bg-surface p-5">
              <h3 className="text-[15px] font-bold text-primary">{p.title}</h3>
              <p className="mt-1.5 text-[14px] leading-relaxed text-ink">{p.text}</p>
            </li>
          ))}
        </ul>
      </Container>
    </>
  );
}

/* ------------------------------------------------------------------ */
/* Data & sources                                                      */
/* ------------------------------------------------------------------ */

export function DataSources() {
  const { s } = useSite();
  usePage("data", "/data");
  const d = s.data;
  return (
    <>
      <PageHero title={d.title} intro={d.intro} />
      <Container>
        <Table head={d.head} rows={d.sources} caption={d.title} />
      </Container>
      <Container className="pt-0 pb-14">
        <H2>{d.limitsTitle}</H2>
        <ul className="mt-4 space-y-2.5">
          {d.limits.map((l) => (
            <li key={l} className="rounded-xl border-s-4 border-sun bg-surface p-4 text-[14px] leading-relaxed text-ink">
              {l}
            </li>
          ))}
        </ul>
      </Container>
    </>
  );
}

/* ------------------------------------------------------------------ */
/* Government sign-in                                                  */
/* ------------------------------------------------------------------ */

export function SignIn() {
  const { lang, s } = useSite();
  usePage("login", "/login");
  const l = s.login;
  const navigate = useNavigate();
  const [params] = useSearchParams();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [show, setShow] = useState(false);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState(null);
  const [session, setSession] = useState(getSession);
  // Only come back to a page of the map app (never to an outside address).
  const nextParam = params.get("next") || "";
  const next = nextParam.startsWith("/app") ? nextParam : mapHref(lang);

  const submit = async (e) => {
    e.preventDefault();
    if (busy) return;
    setBusy(true);
    setError(null);
    try {
      await signIn(email, password);
      navigate(next, { replace: true });
    } catch (err) {
      setError(err?.reason ?? "unavailable");
      setPassword("");
    } finally {
      setBusy(false);
    }
  };

  const field = "mt-1.5 h-11 w-full rounded-xl border border-track bg-surface px-3 text-[14px] text-ink focus:border-secondary";

  return (
    <Container className="grid min-h-[70vh] place-items-center py-14">
      <div className="w-full max-w-md rounded-xl border border-track bg-surface p-6 sm:p-8">
        <div className="flex items-center gap-3">
          <span className="grid h-11 w-11 shrink-0 place-items-center rounded-xl bg-primary text-on-dark">
            <LockKeyhole className="h-5 w-5" aria-hidden />
          </span>
          <h1 className="text-2xl font-extrabold text-primary">{l.title}</h1>
        </div>
        <p className="mt-3 text-[14px] leading-relaxed text-ink-muted">{l.intro}</p>

        {session ? (
          <div className="mt-6 space-y-3">
            <p className="rounded-xl border border-line bg-sand px-3 py-2.5 text-[14px] text-ink">{l.signedAs.replace("{email}", session.email)}</p>
            <div className="flex flex-wrap gap-2">
              <Link to={next} className="inline-flex items-center gap-2 rounded-xl bg-sun px-4 py-2.5 text-[14px] font-bold text-on-sun hover:opacity-90">
                {l.openMap}
                <ArrowRight className="h-4 w-4 rtl:rotate-180" aria-hidden />
              </Link>
              <button
                type="button"
                onClick={() => {
                  signOut();
                  setSession(null);
                }}
                className="rounded-xl border border-secondary px-4 py-2.5 text-[14px] font-bold text-secondary hover:bg-mist"
              >
                {s.nav.signOut}
              </button>
            </div>
          </div>
        ) : (
          <form className="mt-6 space-y-4" onSubmit={submit} noValidate>
            <label className="block text-[13px] font-semibold text-ink">
              {l.email}
              <input type="email" autoComplete="username" required dir="ltr" value={email} onChange={(e) => setEmail(e.target.value)} className={field} />
            </label>
            <label className="block text-[13px] font-semibold text-ink">
              {l.password}
              {/* The password (always typed left to right) and the eye button sit side by side: they never overlap. */}
              <span className="mt-1.5 flex h-11 items-center gap-1.5 rounded-xl border border-track bg-surface focus-within:border-secondary" dir="ltr">
                <input
                  type={show ? "text" : "password"}
                  autoComplete="current-password"
                  required
                  dir="ltr"
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  className="h-full min-w-0 flex-1 rounded-xl bg-transparent pl-3 pr-0 text-[14px] text-ink outline-none"
                  style={{ outline: "none" }}
                />
                <button
                  type="button"
                  onClick={() => setShow((v) => !v)}
                  aria-label={show ? l.hide : l.show}
                  title={show ? l.hide : l.show}
                  className="me-1.5 grid h-8 w-8 shrink-0 place-items-center rounded-lg text-ink-muted hover:bg-mist"
                >
                  {show ? <EyeOff className="h-4 w-4" /> : <Eye className="h-4 w-4" />}
                </button>
              </span>
            </label>
            {error && (
              <p role="alert" className="rounded-xl bg-danger/10 px-3 py-2 text-[13px] font-semibold text-danger">
                {l[error] ?? l.unavailable}
              </p>
            )}
            <button
              type="submit"
              disabled={busy || !email.trim() || !password}
              className="flex h-11 w-full items-center justify-center gap-2 rounded-xl bg-secondary text-[15px] font-bold text-on-dark hover:bg-primary disabled:opacity-50"
            >
              {busy && <Loader2 className="h-4 w-4 animate-spin" aria-hidden />}
              {busy ? l.busy : l.submit}
            </button>
          </form>
        )}
      </div>
    </Container>
  );
}

/* ------------------------------------------------------------------ */
/* FAQ                                                                 */
/* ------------------------------------------------------------------ */

export function Faq() {
  const { s } = useSite();
  usePage("faq", "/faq");
  return (
    <>
      <PageHero title={s.faq.title} />
      <Container className="pb-14">
        <div className="space-y-2.5">
          {s.faq.items.map(([q, a]) => (
            <details key={q} className="group rounded-xl border border-track bg-surface p-4 open:border-secondary">
              <summary className="cursor-pointer list-none text-[15px] font-bold text-primary marker:hidden">
                <span className="me-2 inline-block text-secondary transition-transform group-open:rotate-90 rtl:-scale-x-100" aria-hidden>
                  ›
                </span>
                {q}
              </summary>
              <p className="mt-2 text-[14px] leading-relaxed text-ink">{a}</p>
            </details>
          ))}
        </div>
      </Container>
    </>
  );
}

/* ------------------------------------------------------------------ */
/* 404                                                                 */
/* ------------------------------------------------------------------ */

export function NotFound() {
  const { lang, s } = useSite();
  usePage("notFound", window.location.pathname);
  const n = s.notFound;
  return (
    <Container className="py-24 text-center">
      <p className="text-6xl font-extrabold text-sun-text">404</p>
      <h1 className="mt-4 text-3xl font-extrabold text-primary">{n.title}</h1>
      <p className="mt-3 text-[15px] text-ink-muted">{n.text}</p>
      <div className="mt-8 flex flex-wrap justify-center gap-3">
        <Link to="/" className="rounded-xl bg-secondary px-5 py-2.5 text-[14px] font-bold text-on-dark hover:bg-primary">
          {n.home}
        </Link>
        <Link to={mapHref(lang)} className="rounded-xl border border-secondary px-5 py-2.5 text-[14px] font-bold text-secondary hover:bg-surface">
          {n.map}
        </Link>
      </div>
    </Container>
  );
}

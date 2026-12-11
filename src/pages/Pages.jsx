import { useState } from "react";
import { Link } from "react-router";
import {
  ArrowRight,
  Building2,
  Calculator,
  Droplets,
  Flame,
  GraduationCap,
  Landmark,
  Mail,
  MapPin,
  MousePointerClick,
  Satellite,
  Sun,
  Wind,
} from "lucide-react";
import { CONTACT_EMAIL, DEMO_SITES, appLink } from "../content/site";
import { Card, Container, H2, PageHero, Table, mapHref, usePage, useSite } from "../components/site/Site";

/* ------------------------------------------------------------------ */
/* Landing                                                             */
/* ------------------------------------------------------------------ */

export function Landing() {
  const { lang, t, dir, s } = useSite();
  usePage("home", "/");
  const h = s.home;
  const stepIcons = [MousePointerClick, Satellite, Calculator, ArrowRight];
  const whoIcons = [Landmark, Building2, Calculator, GraduationCap];

  return (
    <div dir={dir}>
      <section className="border-b border-track bg-surface">
        <div className="mx-auto grid max-w-7xl items-center gap-10 px-4 py-12 sm:px-6 lg:grid-cols-2 lg:py-16">
          <div>
            <p className="text-[13px] font-bold uppercase tracking-[0.08em] text-sun-text">{h.eyebrow}</p>
            <h1 className="mt-3 text-4xl font-extrabold leading-tight tracking-tight text-primary sm:text-5xl">{h.title}</h1>
            <p className="mt-5 text-[17px] leading-relaxed text-ink">{h.tagline}</p>
            <div className="mt-7 flex flex-wrap gap-3">
              {/* The single gold highlight button of this page (COLORS.md rule 5). */}
              <Link to={mapHref(lang)} className="inline-flex items-center gap-2 rounded-xl bg-sun px-5 py-3 text-[15px] font-bold text-on-sun hover:opacity-90">
                {h.launch}
                <ArrowRight className="h-4 w-4 rtl:rotate-180" />
              </Link>
              <a href="#how" className="inline-flex items-center rounded-xl border border-secondary px-5 py-3 text-[15px] font-bold text-secondary hover:bg-sand">
                {h.secondary}
              </a>
            </div>
          </div>
          <Link to={mapHref(lang)} className="block overflow-hidden rounded-xl border border-track" aria-label={h.launch}>
            <img src="/preview-map.png" alt={h.previewAlt} width="1440" height="900" className="h-auto w-full" />
          </Link>
        </div>
      </section>

      <Container>
        <ul className="grid grid-cols-2 gap-3 sm:grid-cols-3 lg:grid-cols-5">
          {h.numbers.map((n) => (
            <li key={n.label} className="rounded-xl border border-track bg-surface p-4">
              <p className="text-3xl font-extrabold text-primary">{n.value}</p>
              <p className="mt-1 text-[13px] text-ink-muted">{n.label}</p>
            </li>
          ))}
        </ul>
      </Container>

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

      <Container className="pt-2">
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

      <Container className="pt-2 pb-14">
        <H2>{h.whoTitle}</H2>
        <ul className="mt-5 grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
          {h.who.map((w, i) => {
            const Icon = whoIcons[i];
            return (
              <li key={w.title} className="rounded-xl border border-track bg-surface p-5">
                <Icon className="h-6 w-6 text-secondary" aria-hidden />
                <h3 className="mt-3 text-[15px] font-bold text-primary">{w.title}</h3>
                <p className="mt-1.5 text-[13.5px] leading-relaxed text-ink">{w.text}</p>
              </li>
            );
          })}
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
      <Container className="pt-0">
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
      <Container className="pt-0 pb-14">
        <H2>{a.teamTitle}</H2>
        <p className="mt-3 rounded-xl border border-dashed border-sun bg-surface p-5 text-[14px] text-sun-text">{a.teamNote}</p>
      </Container>
    </>
  );
}

/* ------------------------------------------------------------------ */
/* Methodology                                                         */
/* ------------------------------------------------------------------ */

/** Weights per score component, from the backend engine (services/scoring.py). */
const SCORE_WEIGHTS = {
  solar: { icon: Sun, colorVar: "var(--color-sun)", weights: [55, 30, 15] },
  wind: { icon: Wind, colorVar: "var(--color-secondary)", weights: [100] },
  water: { icon: Droplets, colorVar: "var(--color-water)", weights: [30, 25, 25, 20] },
  fire: { icon: Flame, colorVar: "var(--color-danger)", weights: [35, 25, 15, 15, 10] },
};

function WeightBar({ label, value, colorVar }) {
  return (
    <li>
      <div className="flex items-baseline justify-between gap-3 text-[13px]">
        <span className="text-ink">{label}</span>
        <span className="shrink-0 font-mono font-semibold text-ink">{value} %</span>
      </div>
      <div className="mt-1 h-2 rounded-full bg-track" role="meter" aria-valuenow={value} aria-valuemin={0} aria-valuemax={100} aria-label={`${label}: ${value} %`}>
        <div className="h-full rounded-full" style={{ width: `${value}%`, background: colorVar }} />
      </div>
    </li>
  );
}

export function Methodology() {
  const { s } = useSite();
  usePage("methodology", "/methodology");
  const m = s.methodology;
  return (
    <>
      <PageHero title={m.title} intro={m.intro} />
      <Container>
        <H2>{m.layerA}</H2>
        <div className="mt-5 grid gap-4 md:grid-cols-2">
          {Object.entries(SCORE_WEIGHTS).map(([key, def]) => {
            const sc = m.scores[key];
            const Icon = def.icon;
            return (
              <Card key={key}>
                <h3 className="flex items-center gap-2 text-[16px] font-bold text-primary">
                  <Icon className="h-5 w-5" style={{ color: def.colorVar }} aria-hidden />
                  {sc.title}
                </h3>
                <p className="mt-3 text-[12px] font-semibold uppercase tracking-wide text-ink-muted">{m.weights}</p>
                <ul className="mt-2 space-y-2.5">
                  {sc.parts.map((p, i) => (
                    <WeightBar key={p} label={p} value={def.weights[i]} colorVar={def.colorVar} />
                  ))}
                </ul>
                <p className="mt-3 text-[13px] text-ink-muted">{sc.extra}</p>
              </Card>
            );
          })}
        </div>
        <Card className="mt-4">
          <p className="text-[15px] font-bold text-primary">{m.overall}</p>
          <div className="mt-3 flex h-3 overflow-hidden rounded-full" aria-hidden>
            <span className="bg-sun" style={{ width: "45%" }} />
            <span className="bg-water" style={{ width: "30%" }} />
            <span className="bg-secondary" style={{ width: "25%" }} />
          </div>
          <p className="mt-4 text-[12px] font-semibold uppercase tracking-wide text-ink-muted">{m.scaleTitle}</p>
          <div className="mt-2 flex flex-wrap gap-2 text-[12.5px] font-semibold">
            <span className="rounded-md bg-track px-2 py-1 text-earth-text">{m.scale[0]}</span>
            <span className="rounded-md bg-sun px-2 py-1 text-on-sun">{m.scale[1]}</span>
            <span className="rounded-md bg-secondary px-2 py-1 text-on-dark">{m.scale[2]}</span>
          </div>
          <p className="mt-3 text-[13px] text-ink-muted">{m.riskNote}</p>
        </Card>
        <Card className="mt-4">
          <h3 className="text-[15px] font-bold text-primary">{m.fallbackTitle}</h3>
          <p className="mt-2 text-[14px] leading-relaxed text-ink">{m.fallback}</p>
        </Card>
      </Container>

      <Container className="pt-0 pb-14">
        <H2>{m.layerB}</H2>
        <h3 className="mt-5 text-[16px] font-bold text-primary">{m.rulesTitle}</h3>
        <ul className="mt-3 grid gap-2 sm:grid-cols-2">
          {m.rules.map(([project, where]) => (
            <li key={project} className="rounded-xl border border-track bg-surface p-4">
              <p className="text-[14px] font-bold text-ink">{project}</p>
              <p className="mt-0.5 text-[13px] text-ink-muted">{where}</p>
            </li>
          ))}
        </ul>
        <h3 className="mt-8 text-[16px] font-bold text-primary">{m.assumptionsTitle}</h3>
        <div className="mt-3">
          <Table head={[m.assumptionsTitle, ""]} rows={m.assumptions} />
        </div>
        <h3 className="mt-8 text-[16px] font-bold text-primary">{m.costsTitle}</h3>
        <div className="mt-3">
          <Table head={m.costsHead} rows={m.costs} />
        </div>
        <p className="mt-3 text-[13px] text-ink-muted">{m.costsNote}</p>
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
/* Use cases                                                           */
/* ------------------------------------------------------------------ */

export function UseCases() {
  const { lang, s } = useSite();
  usePage("useCases", "/use-cases");
  const u = s.useCases;
  const icons = { adrar: Sun, tizi: Flame, biskra: Droplets };
  return (
    <>
      <PageHero title={u.title} intro={u.intro} />
      <Container className="pb-14">
        <ul className="grid gap-4 md:grid-cols-3">
          {u.cases.map((c) => {
            const site = DEMO_SITES.find((x) => x.id === c.id);
            const Icon = icons[c.id];
            return (
              <li key={c.id}>
                <Card className="flex h-full flex-col">
                  <Icon className="h-6 w-6 text-secondary" aria-hidden />
                  <h2 className="mt-3 text-[17px] font-bold text-primary">{c.title}</h2>
                  <p className="text-[13px] font-semibold text-ink-muted">{c.place}</p>
                  <p className="mt-3 flex-1 text-[14px] leading-relaxed text-ink">{c.text}</p>
                  <Link
                    to={appLink(site.lat, site.lon, lang)}
                    className="mt-4 inline-flex items-center justify-center gap-2 rounded-xl bg-secondary px-4 py-2.5 text-[14px] font-bold text-on-dark hover:bg-primary"
                  >
                    {u.open}
                    <ArrowRight className="h-4 w-4 rtl:rotate-180" aria-hidden />
                  </Link>
                </Card>
              </li>
            );
          })}
        </ul>
      </Container>
    </>
  );
}

/* ------------------------------------------------------------------ */
/* For ministries / API                                                */
/* ------------------------------------------------------------------ */

const GEOJSON_EXAMPLE = `{
  "type": "FeatureCollection",
  "features": [
    {
      "type": "Feature",
      "properties": { "name": "Sonelgaz substation (example)", "agency": "Sonelgaz" },
      "geometry": { "type": "Point", "coordinates": [3.27, 32.93] }
    }
  ]
}`;

export function ApiDocs() {
  const { s } = useSite();
  usePage("api", "/api-docs");
  const a = s.api;
  return (
    <>
      <PageHero title={a.title} intro={a.intro} />
      <Container>
        <H2>{a.pluginTitle}</H2>
        <ol className="mt-4 space-y-2.5">
          {a.pluginSteps.map((step, i) => (
            <li key={step} className="flex gap-3 rounded-xl border border-track bg-surface p-4 text-[14px] leading-relaxed text-ink">
              <span className="grid h-7 w-7 shrink-0 place-items-center rounded-full bg-secondary text-[13px] font-bold text-on-dark">{i + 1}</span>
              <span>{step}</span>
            </li>
          ))}
        </ol>
        <h3 className="mt-6 text-[16px] font-bold text-primary">{a.geojsonTitle}</h3>
        <pre className="mt-3 overflow-x-auto rounded-xl bg-primary p-4 text-[12.5px] leading-relaxed text-on-dark" dir="ltr">
          <code>{GEOJSON_EXAMPLE}</code>
        </pre>
      </Container>
      <Container className="pt-0 pb-14">
        <H2>{a.endpointsTitle}</H2>
        <div className="mt-4" dir="ltr">
          <Table head={a.head} rows={a.endpoints} caption={a.endpointsTitle} />
        </div>
        <h3 className="mt-6 text-[16px] font-bold text-primary">{a.limitsTitle}</h3>
        <ul className="mt-3 list-disc space-y-1.5 ps-5 text-[14px] leading-relaxed text-ink">
          {a.limits.map((l) => (
            <li key={l}>{l}</li>
          ))}
        </ul>
      </Container>
    </>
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
/* Contact (mailto:, nothing is sent to a server)                      */
/* ------------------------------------------------------------------ */

export function Contact() {
  const { s } = useSite();
  usePage("contact", "/contact");
  const c = s.contact;
  const [form, setForm] = useState({ name: "", email: "", subject: "", message: "" });
  const set = (k) => (e) => setForm((f) => ({ ...f, [k]: e.target.value }));

  const submit = (e) => {
    e.preventDefault();
    const body = `${form.message}\n\n— ${form.name}${form.email ? ` <${form.email}>` : ""}`;
    window.location.href = `mailto:${CONTACT_EMAIL}?subject=${encodeURIComponent(form.subject)}&body=${encodeURIComponent(body)}`;
  };

  const field = "mt-1.5 w-full rounded-xl border border-track bg-surface px-3 py-2.5 text-[14px] text-ink focus:border-secondary";
  return (
    <>
      <PageHero title={c.title} intro={c.intro} />
      <Container className="pb-14">
        {!CONTACT_EMAIL && <p className="mb-5 rounded-xl border border-dashed border-sun bg-surface p-4 text-[14px] text-sun-text">{c.todo}</p>}
        <form onSubmit={submit} className="grid max-w-2xl gap-4 rounded-xl border border-track bg-surface p-5">
          <div className="grid gap-4 sm:grid-cols-2">
            <label className="text-[13px] font-semibold text-ink">
              {c.name}
              <input required value={form.name} onChange={set("name")} className={field} autoComplete="name" />
            </label>
            <label className="text-[13px] font-semibold text-ink">
              {c.email}
              <input type="email" value={form.email} onChange={set("email")} className={field} autoComplete="email" dir="ltr" />
            </label>
          </div>
          <label className="text-[13px] font-semibold text-ink">
            {c.subject}
            <input required value={form.subject} onChange={set("subject")} className={field} />
          </label>
          <label className="text-[13px] font-semibold text-ink">
            {c.message}
            <textarea required rows={6} value={form.message} onChange={set("message")} className={field} />
          </label>
          <button type="submit" className="inline-flex w-fit items-center gap-2 rounded-xl bg-secondary px-5 py-2.5 text-[14px] font-bold text-on-dark hover:bg-primary">
            <Mail className="h-4 w-4" aria-hidden />
            {c.send}
          </button>
        </form>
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

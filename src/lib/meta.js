import { useEffect } from "react";

const LANGS = ["en", "fr", "ar"];
const LOCALE = { en: "en_US", fr: "fr_FR", ar: "ar_DZ" };

function upsert(selector, create) {
  let el = document.head.querySelector(selector);
  if (!el) {
    el = create();
    document.head.appendChild(el);
  }
  return el;
}

const metaTag = (attr, key, content) => {
  upsert(`meta[${attr}="${key}"]`, () => {
    const m = document.createElement("meta");
    m.setAttribute(attr, key);
    return m;
  }).setAttribute("content", content);
};

/**
 * Per-page SEO: <title>, meta description, Open Graph and hreflang alternates
 * (languages are selected with ?lang=en|fr|ar on every route).
 */
export function usePageMeta({ title, description, lang, path }) {
  useEffect(() => {
    const origin = window.location.origin;
    const url = `${origin}${path}${lang !== "en" ? `?lang=${lang}` : ""}`;
    document.title = title;
    metaTag("name", "description", description);
    metaTag("property", "og:title", title);
    metaTag("property", "og:description", description);
    metaTag("property", "og:url", url);
    metaTag("property", "og:type", "website");
    metaTag("property", "og:locale", LOCALE[lang]);
    metaTag("property", "og:image", `${origin}/brand/og-image.png`);
    metaTag("name", "twitter:card", "summary_large_image");

    upsert('link[rel="canonical"]', () => {
      const l = document.createElement("link");
      l.rel = "canonical";
      return l;
    }).href = url;

    document.head.querySelectorAll('link[rel="alternate"][hreflang]').forEach((l) => l.remove());
    [...LANGS, "x-default"].forEach((code) => {
      const l = document.createElement("link");
      l.rel = "alternate";
      l.hreflang = code;
      l.href = `${origin}${path}${code !== "en" && code !== "x-default" ? `?lang=${code}` : ""}`;
      document.head.appendChild(l);
    });
  }, [title, description, lang, path]);
}

/**
 * Place search: 69 wilayas + 1,541 communes (offline), coordinates in any common format,
 * and an on-demand OpenStreetMap Nominatim lookup restricted to Algeria.
 */
import { COMMUNES } from "../data/communes";
import { WILAYAS } from "../data/wilayas";

const fold = (s) =>
  String(s ?? "")
    .normalize("NFKD")
    .replace(/[ً-ْـ]/g, "") // Arabic diacritics & tatweel
    .replace(/[̀-ͯ]/g, "") // Latin accents
    .replace(/[أإآ]/g, "ا")
    .replace(/ة/g, "ه")
    .replace(/ى/g, "ي")
    .toLowerCase()
    .replace(/['’`-]/g, " ")
    .replace(/\s+/g, " ")
    .trim();

function boundsOf(polygons) {
  let s = 90;
  let w = 180;
  let n = -90;
  let e = -180;
  polygons.forEach((p) =>
    p[0].forEach(([lat, lon]) => {
      s = Math.min(s, lat);
      n = Math.max(n, lat);
      w = Math.min(w, lon);
      e = Math.max(e, lon);
    })
  );
  return [
    [s, w],
    [n, e],
  ];
}

const WILAYA_BY_CODE = Object.fromEntries(WILAYAS.map((w) => [w.code, w]));

/** Wilaya seat: the commune of that wilaya bearing its name (falls back to the polygon's label point). */
function seatOf(w) {
  const names = new Set([fold(w.en), fold(w.fr), fold(w.ar)]);
  const c = COMMUNES.find((r) => r[2] === w.code && (names.has(fold(r[0])) || names.has(fold(r[1]))));
  return c ? [c[3], c[4]] : w.label;
}

const INDEX = [
  ...WILAYAS.map((w) => ({
    type: "wilaya",
    code: w.code,
    names: { en: w.en, fr: w.fr, ar: w.ar },
    keys: [w.en, w.fr, w.ar, w.code].map(fold),
    lat: seatOf(w)[0],
    lon: seatOf(w)[1],
    bounds: boundsOf(w.polygons),
  })),
  ...COMMUNES.map(([name, ar, code, lat, lon, alias]) => ({
    type: "commune",
    code,
    names: { en: name, fr: name, ar: ar || name },
    keys: [name, ar, alias].filter(Boolean).map(fold),
    lat,
    lon,
  })),
];

export const wilayaName = (code, lang) => {
  const w = WILAYA_BY_CODE[code];
  if (!w) return "";
  return lang === "ar" ? w.ar : lang === "fr" ? w.fr : w.en;
};

/* ------------------------------------------------------------------ */
/* Coordinates                                                         */
/* ------------------------------------------------------------------ */

const NUM = String.raw`(-?\d+(?:[.,]\d+)?)`;
const DMS = new RegExp(
  String.raw`^\s*(\d+(?:[.,]\d+)?)\s*°\s*(?:(\d+(?:[.,]\d+)?)\s*['′]\s*)?(?:(\d+(?:[.,]\d+)?)\s*(?:"|″|'')\s*)?([NSns])?\s*[,; ]\s*(\d+(?:[.,]\d+)?)\s*°\s*(?:(\d+(?:[.,]\d+)?)\s*['′]\s*)?(?:(\d+(?:[.,]\d+)?)\s*(?:"|″|'')\s*)?([EWOewo])?\s*$`
);
const DEC = new RegExp(String.raw`^\s*${NUM}\s*°?\s*([NSns])?\s*[,; ]\s*${NUM}\s*°?\s*([EWOewo])?\s*$`);

const num = (v) => (v === undefined ? 0 : Number(String(v).replace(",", ".")));

/** "36.75, 3.05" · "36.75 3.05" · "36.75N 3.05E" · "36°45'N 3°03'E" → {lat, lon} | null */
export function parseCoordinates(text) {
  let lat;
  let lon;
  let m = DMS.exec(text);
  if (m) {
    lat = num(m[1]) + num(m[2]) / 60 + num(m[3]) / 3600;
    lon = num(m[5]) + num(m[6]) / 60 + num(m[7]) / 3600;
    if (/[Ss]/.test(m[4] ?? "")) lat = -lat;
    if (/[Ww]/.test(m[8] ?? "")) lon = -lon;
  } else {
    // Decimal pair. French decimals ("36,75 3,05" or "36,75; 3,05") use a comma inside numbers.
    const french = /^\s*-?\d+,\d+\s*[;\s]\s*-?\d+,\d+/.test(text);
    m = DEC.exec(french ? text.replace(/(\d),(\d)/g, "$1.$2") : text);
    if (!m) return null;
    lat = num(m[1]);
    lon = num(m[3]);
    if (/[Ss]/.test(m[2] ?? "")) lat = -Math.abs(lat);
    if (/[Ww]/.test(m[4] ?? "")) lon = -Math.abs(lon);
  }
  if (!Number.isFinite(lat) || !Number.isFinite(lon) || Math.abs(lat) > 90 || Math.abs(lon) > 180) return null;
  return { lat, lon };
}

/* ------------------------------------------------------------------ */
/* Offline name search                                                 */
/* ------------------------------------------------------------------ */

function rank(keys, q) {
  let best = Infinity;
  for (const k of keys) {
    if (k === q) best = Math.min(best, 0);
    else if (k.startsWith(q)) best = Math.min(best, 1);
    else if (k.includes(` ${q}`)) best = Math.min(best, 2);
    else if (q.length >= 3 && k.includes(q)) best = Math.min(best, 3);
  }
  return best;
}

/** Up to `limit` results: wilayas first on equal rank, then communes. */
export function searchPlaces(text, limit = 8) {
  const q = fold(text);
  if (!q) return [];
  const coords = parseCoordinates(text);
  const out = [];
  if (coords) out.push({ type: "coords", ...coords, zoom: 10 });

  const hits = [];
  for (const item of INDEX) {
    const r = rank(item.keys, q);
    if (r < Infinity) hits.push([r + (item.type === "wilaya" ? 0 : 0.5), item]);
  }
  hits.sort((a, b) => a[0] - b[0] || a[1].names.en.localeCompare(b[1].names.en));
  for (const [, item] of hits.slice(0, limit - out.length)) {
    out.push(item.type === "wilaya" ? { ...item } : { ...item, zoom: 11 });
  }
  return out;
}

/* ------------------------------------------------------------------ */
/* Online lookup (OpenStreetMap Nominatim, Algeria only)               */
/* ------------------------------------------------------------------ */

const NOMINATIM_SEARCH = "https://nominatim.openstreetmap.org/search";

export async function searchOnline(text, lang = "en", timeoutMs = 6000) {
  const params = new URLSearchParams({
    format: "jsonv2",
    q: text,
    countrycodes: "dz",
    limit: "6",
    "accept-language": lang,
  });
  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), timeoutMs);
  try {
    const res = await fetch(`${NOMINATIM_SEARCH}?${params}`, { signal: controller.signal, headers: { Accept: "application/json" } });
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    const data = await res.json();
    return data.map((d) => ({
      type: "place",
      names: { en: d.name || d.display_name, fr: d.name || d.display_name, ar: d.name || d.display_name },
      detail: d.display_name,
      lat: Number(d.lat),
      lon: Number(d.lon),
      zoom: 12,
    }));
  } finally {
    clearTimeout(timer);
  }
}

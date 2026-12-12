import { useEffect, useRef, useState } from "react";
import L from "leaflet";
import "leaflet/dist/leaflet.css";
import { ChevronDown, ChevronUp, Crosshair, Droplets, GitCompareArrows, Layers, LocateFixed, MousePointerClick, PlugZap, Zap } from "lucide-react";
import { ALGERIA_OUTLINE, WILAYAS } from "../data/wilayas";
import { palette } from "../lib/colors";
import { formatNumber } from "../utils/translations";
import PlaceSearch from "./PlaceSearch";

/**
 * Basemap (keyless Esri services; CARTO serves "API KEY REQUIRED" tiles to keyless requests).
 * Up to zoom 8: label-free relief, so the 69 wilaya names drawn by the app are the only names.
 * From zoom 9: light-gray streets plus town & road names. Everything outside Algeria is masked.
 */
const ESRI = "https://server.arcgisonline.com/ArcGIS/rest/services";
const BASEMAP = {
  layers: [
    { url: `${ESRI}/Elevation/World_Hillshade/MapServer/tile/{z}/{y}/{x}`, options: { maxZoom: 8 } },
    { url: `${ESRI}/Canvas/World_Light_Gray_Base/MapServer/tile/{z}/{y}/{x}`, options: { minZoom: 9 } },
    { url: `${ESRI}/Canvas/World_Light_Gray_Reference/MapServer/tile/{z}/{y}/{x}`, options: { minZoom: 9 } },
  ],
  attribution: "Tiles &copy; Esri &mdash; Esri, HERE, Garmin, USGS, &copy; OpenStreetMap contributors",
};

/** Algeria's extent ([lat, lon]) and a slightly larger box the view may not leave. */
const ALGERIA_BOUNDS = L.latLngBounds([18.95, -8.7], [37.15, 12.0]);
const MAX_BOUNDS = L.latLngBounds([17, -11], [38.8, 14.5]);

/* ------------------------------------------------------------------ */
/* Layer definitions (colours per COLORS.md: solar → sun, wind →       */
/* secondary, water → water, infrastructure → primary)                 */
/* ------------------------------------------------------------------ */

const LAYER_DEFS = [
  {
    id: "energy",
    labelKey: "layerEnergy",
    icon: Zap,
    colorVar: "--color-sun",
    legend: [
      { kind: "area", colorVar: "--color-sun", tip: "solar" },
      { kind: "area", colorVar: "--color-secondary", tip: "wind" },
      { kind: "dashed", colorVar: "--color-secondary", tip: "agri" },
    ],
  },
  {
    id: "water",
    labelKey: "layerWater",
    icon: Droplets,
    colorVar: "--color-water",
    legend: [
      { kind: "dashed", colorVar: "--color-water", tip: "aquifer" },
      { kind: "line", colorVar: "--color-water", tip: "transfer" },
      { kind: "dot", colorVar: "--color-water", tip: "dam" },
      { kind: "ring", colorVar: "--color-water", tip: "desal" },
    ],
  },
  {
    id: "ministry",
    labelKey: "layerMinistry",
    icon: PlugZap,
    colorVar: "--color-primary",
    legend: [
      { kind: "dashedLine", colorVar: "--color-primary", tip: "grid" },
      { kind: "dot", colorVar: "--color-sun", tip: "plugin" },
    ],
  },
];

/* ------------------------------------------------------------------ */
/* Static thematic data                                                */
/* Public reference positions, entered by hand (not a live feed).      */
/* ------------------------------------------------------------------ */

const SOLAR_HOTSPOTS = [
  ["Adrar", 27.87, -0.28], ["Timimoun", 29.26, 0.24], ["In Salah", 27.2, 2.47],
  ["Tamanrasset", 22.79, 5.52], ["Illizi", 26.5, 8.48], ["Béchar", 31.62, -2.22],
  ["Ouargla", 31.95, 5.33], ["Djanet", 24.55, 9.48],
];
const WIND_CORRIDORS = [
  ["Kabertene (Adrar)", 28.45, -0.05], ["Tindouf", 27.67, -8.15], ["El Bayadh", 33.68, 1.02],
  ["Naâma", 33.27, -0.31], ["Tiaret", 35.37, 1.32], ["Hassi R'Mel", 32.93, 3.27],
];
const AGRI_ZONES = [
  ["Biskra", 34.85, 5.73], ["El Meniaa", 30.58, 2.88], ["Ghardaïa", 32.49, 3.67], ["El Oued", 33.37, 6.86],
];
/** North-Western Sahara Aquifer System (SASS): simplified outline of its Algerian part (~700,000 km²). */
const NWSAS_AQUIFER = [
  [34.4, -1.4], [34.6, 3.5], [34.4, 10.2], [31.5, 10.4], [29.0, 9.8], [27.2, 6.5],
  [26.6, 2.0], [27.6, -1.6], [29.6, -3.2], [31.8, -2.8],
];
/** Dam positions from their French Wikipedia coordinate boxes. */
const DAMS = [
  ["Beni Haroun", 36.5553, 6.2697], ["Taksebt", 36.6728, 4.1211], ["Koudiat Acerdoune", 36.4883, 3.5919],
  ["Gargar", 35.9311, 0.9875], ["Keddara", 36.6472, 3.4275],
];
/** Seawater desalination plants (approximate coastal positions). */
const DESAL_PLANTS = [
  ["El Magtaa (Oran)", 35.79, -0.04], ["El Hamma (Algiers)", 36.76, 3.07], ["Fouka (Tipaza)", 36.67, 2.73],
  ["Cap Djinet (Boumerdès)", 36.88, 3.72], ["Souk Tlata (Tlemcen)", 35.15, -1.9],
];
/** In Salah → Tamanrasset fossil-water transfer (~750 km, in service since 2011), schematic route. */
const WATER_TRANSFER = [[27.2, 2.47], [25.9, 3.6], [24.4, 4.6], [22.79, 5.52]];
const ILLUSTRATIVE_GRID = [
  [36.75, 3.05], [34.68, 3.25], [32.93, 3.27], [32.49, 3.67], [30.58, 2.88], [27.2, 2.47], [27.87, -0.28],
];
const SAMPLE_PLUGIN_GEOJSON = {
  type: "FeatureCollection",
  features: [
    { type: "Feature", properties: { name: "ANRH sample piezometer" }, geometry: { type: "Point", coordinates: [3.67, 32.49] } },
    { type: "Feature", properties: { name: "Sonelgaz sample substation" }, geometry: { type: "Point", coordinates: [3.27, 32.93] } },
  ],
};

/* ------------------------------------------------------------------ */
/* Leaflet builders                                                    */
/* ------------------------------------------------------------------ */

const escapeHtml = (s) =>
  String(s).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c]);

const tooltipHtml = (title, sub) => `<strong>${escapeHtml(title)}</strong><span>${escapeHtml(sub)}</span>`;
const TOOLTIP_OPTS = { className: "gos-tooltip", direction: "top", offset: [0, -4] };

function zoneCircle([name, lat, lon], radius, color, sub, dashed = false) {
  return L.circle([lat, lon], {
    radius,
    color,
    weight: 1.5,
    opacity: 0.9,
    fillColor: color,
    fillOpacity: 0.2,
    dashArray: dashed ? "4 4" : null,
  }).bindTooltip(tooltipHtml(name, sub), TOOLTIP_OPTS);
}

function pointMarker([name, lat, lon], fill, stroke, sub) {
  return L.circleMarker([lat, lon], { radius: 6, color: stroke, weight: 2, fillColor: fill, fillOpacity: 1 }).bindTooltip(
    tooltipHtml(name, sub),
    TOOLTIP_OPTS
  );
}

function buildEnergyLayer(t) {
  const g = L.layerGroup();
  SOLAR_HOTSPOTS.forEach((p) => zoneCircle(p, 90_000, palette.sun, t.tips.solar).addTo(g));
  WIND_CORRIDORS.forEach((p) => zoneCircle(p, 65_000, palette.secondary, t.tips.wind).addTo(g));
  AGRI_ZONES.forEach((p) => zoneCircle(p, 45_000, palette.secondary, t.tips.agri, true).addTo(g));
  return g;
}

function buildWaterLayer(t) {
  const g = L.layerGroup();
  L.polygon(NWSAS_AQUIFER, { color: palette.water, weight: 1.5, dashArray: "6 6", fillColor: palette.water, fillOpacity: 0.1 })
    .bindTooltip(tooltipHtml("NWSAS / SASS", t.tips.aquifer), { ...TOOLTIP_OPTS, sticky: true })
    .addTo(g);
  L.polyline(WATER_TRANSFER, { color: palette.water, weight: 3, opacity: 0.95 })
    .bindTooltip(tooltipHtml("750 km", t.tips.transfer), { ...TOOLTIP_OPTS, sticky: true })
    .addTo(g);
  DAMS.forEach((p) => pointMarker(p, palette.water, palette.surface, t.tips.dam).addTo(g));
  DESAL_PLANTS.forEach((p) => pointMarker(p, palette.surface, palette.water, t.tips.desal).addTo(g));
  return g;
}

function buildMinistryLayer(t) {
  const g = L.layerGroup();
  L.polyline(ILLUSTRATIVE_GRID, { color: palette.primary, weight: 2, dashArray: "2 7", lineCap: "round", opacity: 0.85 })
    .bindTooltip(tooltipHtml("400 kV", t.tips.grid), { ...TOOLTIP_OPTS, sticky: true })
    .addTo(g);
  L.geoJSON(SAMPLE_PLUGIN_GEOJSON, {
    pointToLayer: (feature, latlng) =>
      L.circleMarker(latlng, { radius: 7, color: palette.primary, weight: 2, fillColor: palette.sun, fillOpacity: 1 }),
    onEachFeature: (feature, layer) => layer.bindTooltip(tooltipHtml(feature.properties.name, t.tips.plugin), TOOLTIP_OPTS),
  }).addTo(g);
  return g;
}

const LAYER_BUILDERS = { energy: buildEnergyLayer, water: buildWaterLayer, ministry: buildMinistryLayer };

/* ------------------------------------------------------------------ */
/* Algeria: mask + 69 wilayas                                          */
/* ------------------------------------------------------------------ */

const WORLD_RING = [
  [-85, -180],
  [-85, 180],
  [85, 180],
  [85, -180],
];

const buildMask = () =>
  L.polygon([WORLD_RING, ...ALGERIA_OUTLINE], {
    pane: "gosMask",
    stroke: false,
    fillColor: palette.bg,
    fillOpacity: 1,
    interactive: false,
  });

const buildBorder = () =>
  L.polygon(ALGERIA_OUTLINE, { pane: "gosMask", color: palette.primary, weight: 1.6, opacity: 0.9, fill: false, interactive: false });

const wilayaName = (w, lang) => (lang === "ar" ? w.ar : lang === "fr" ? w.fr : w.en);

/** Label visibility tier: large Saharan wilayas show first, small northern ones when zoomed in. */
const labelTier = (areaKm2) => (areaKm2 >= 60_000 ? "z5" : areaKm2 >= 7_000 ? "z6" : areaKm2 >= 3_500 ? "z7" : "z8");

function buildWilayas(t, lang) {
  const shapes = L.layerGroup();
  const labels = L.layerGroup();
  // Boundaries in primary; hover = "drawn polygon" style (primary 2px, sun fill 20%).
  const base = { pane: "gosWilayas", color: palette.primary, weight: 0.8, opacity: 0.4, fillColor: palette.sun, fillOpacity: 0 };
  const hover = { color: palette.primary, weight: 2, opacity: 1, fillOpacity: 0.2 };

  WILAYAS.forEach((w) => {
    const name = wilayaName(w, lang);
    const other = lang === "ar" ? w.fr : w.ar;
    const tip =
      `<strong><span class="gos-tooltip__code">${w.code}</span>${escapeHtml(name)}</strong>` +
      `<span>${escapeHtml(other)}</span>` +
      `<span>${escapeHtml(t.wilaya)} ${w.code} · ${formatNumber(w.communes, lang)} ${escapeHtml(t.communesWord)} · ≈ ${formatNumber(w.areaKm2, lang)} km²</span>`;

    const shape = L.polygon(w.polygons, base).bindTooltip(tip, { ...TOOLTIP_OPTS, sticky: true });
    shape.on("mouseover", () => {
      shape.setStyle(hover);
      shape.bringToFront();
    });
    shape.on("mouseout", () => shape.setStyle(base));
    shape.addTo(shapes);

    L.marker(w.label, {
      pane: "gosWilayaLabels",
      interactive: false,
      keyboard: false,
      icon: L.divIcon({
        className: "gos-wlabel-anchor",
        iconSize: [0, 0],
        html: `<div class="gos-wlabel gos-wlabel--${labelTier(w.areaKm2)}" style="transform:translate(-50%,-50%)"><b>${w.code}</b>${escapeHtml(name)}</div>`,
      }),
    }).addTo(labels);
  });

  return [shapes, labels];
}

function makePinIcon(label, variant) {
  return L.divIcon({
    className: "gos-pin-wrapper",
    html: `<div class="gos-pin gos-pin--${variant}"><span class="gos-pin__pulse"></span><span class="gos-pin__core">${label}</span></div>`,
    iconSize: [40, 40],
    iconAnchor: [20, 20],
  });
}

/* ------------------------------------------------------------------ */
/* Legend swatch                                                       */
/* ------------------------------------------------------------------ */

function Swatch({ kind, colorVar }) {
  const c = `var(${colorVar})`;
  if (kind === "line" || kind === "dashedLine")
    return <span className="inline-block h-0 w-4" style={{ borderTop: `2px ${kind === "line" ? "solid" : "dashed"} ${c}` }} />;
  if (kind === "dot")
    return <span className="inline-block h-2.5 w-2.5 rounded-full" style={{ background: c, outline: "1.5px solid var(--color-primary)" }} />;
  if (kind === "ring") return <span className="inline-block h-2.5 w-2.5 rounded-full bg-surface" style={{ border: `2px solid ${c}` }} />;
  return (
    <span
      className="inline-block h-3 w-3 rounded-full"
      style={{ background: `color-mix(in srgb, ${c} 25%, transparent)`, border: `1.5px ${kind === "dashed" ? "dashed" : "solid"} ${c}` }}
    />
  );
}

/* ------------------------------------------------------------------ */
/* Component                                                           */
/* ------------------------------------------------------------------ */

const card = "rounded-xl border border-track bg-surface";
const toggleBtn = (on) =>
  `flex items-center gap-1.5 rounded-lg px-3 py-1.5 text-[13px] font-semibold transition-colors ${
    on ? "bg-secondary text-on-dark" : "text-secondary hover:bg-sand"
  }`;

export default function AlgeriaMap({
  t,
  lang,
  dir,
  pinA,
  pinB,
  compareMode,
  onToggleCompare,
  onMapClick,
  onSearchSelect,
  layers,
  onToggleLayer,
  focus,
  areas = [],
  onClearAreas,
}) {
  const containerRef = useRef(null);
  const mapRef = useRef(null);
  const markersRef = useRef({ A: null, B: null, link: null });
  const coordRef = useRef(null);
  const clickRef = useRef(onMapClick);
  const pinRef = useRef(pinA);
  pinRef.current = pinA;
  const [layersOpen, setLayersOpen] = useState(false);

  useEffect(() => {
    clickRef.current = onMapClick;
  }, [onMapClick]);

  // Create the map once (safe under React 18 StrictMode double-mount).
  useEffect(() => {
    const el = containerRef.current;
    if (!el || mapRef.current) return undefined;

    const map = L.map(el, {
      zoomControl: false,
      // Smooth zooming: fine zoom steps, gentle wheel response, eased animation (see index.css).
      zoomSnap: 0.25,
      zoomDelta: 0.5,
      wheelPxPerZoomLevel: 110,
      wheelDebounceTime: 20,
      zoomAnimationThreshold: 6,
      maxZoom: 13,
      worldCopyJump: false,
      maxBounds: MAX_BOUNDS,
      maxBoundsViscosity: 1,
    });

    // Panes: mask over the basemap, wilaya shapes under thematic layers, labels above them.
    Object.entries({ gosMask: 380, gosWilayas: 390, gosWilayaLabels: 420 }).forEach(([name, z]) => {
      map.createPane(name).style.zIndex = String(z);
    });
    map.getPane("gosMask").style.pointerEvents = "none";
    map.getPane("gosWilayaLabels").style.pointerEvents = "none";

    BASEMAP.layers.forEach(({ url, options }, i) =>
      L.tileLayer(url, {
        maxZoom: 16,
        keepBuffer: 6,
        updateWhenZooming: false,
        ...options,
        attribution: i === 0 ? BASEMAP.attribution : undefined,
      }).addTo(map)
    );
    buildMask().addTo(map);
    buildBorder().addTo(map);

    L.control.zoom({ position: "bottomright" }).addTo(map);

    const fit = () => {
      map.fitBounds(ALGERIA_BOUNDS, { padding: [16, 16], animate: false });
      map.setMinZoom(Math.max(3, map.getBoundsZoom(MAX_BOUNDS, true) - 0.5));
    };
    fit();

    const syncZoom = () => {
      el.dataset.zoom = String(Math.floor(map.getZoom()));
    };
    syncZoom();
    map.on("zoomend", syncZoom);

    map.on("click", (e) => clickRef.current?.(e.latlng.lat, e.latlng.lng));
    map.on("mousemove", (e) => {
      if (coordRef.current) coordRef.current.textContent = `${e.latlng.lat.toFixed(3)}°, ${e.latlng.lng.toFixed(3)}°`;
    });

    mapRef.current = map;

    const t1 = setTimeout(() => {
      map.invalidateSize();
      fit();
    }, 0);
    // When the panel widens or narrows, keep the analysed place in view.
    const ro = new ResizeObserver(() => {
      map.invalidateSize();
      if (pinRef.current) map.panTo([pinRef.current.lat, pinRef.current.lon], { animate: false });
    });
    ro.observe(el);

    return () => {
      clearTimeout(t1);
      ro.disconnect();
      map.remove();
      mapRef.current = null;
      markersRef.current = { A: null, B: null, link: null };
    };
  }, []);

  // Wilaya boundaries + names (rebuilt on language change).
  useEffect(() => {
    const map = mapRef.current;
    if (!map) return undefined;
    const groups = buildWilayas(t, lang);
    groups.forEach((g) => g.addTo(map));
    return () => groups.forEach((g) => g.remove());
  }, [t, lang]);

  // Pins A / B and the link line between them.
  useEffect(() => {
    const map = mapRef.current;
    if (!map) return;
    const m = markersRef.current;

    const sync = (key, pin, variant) => {
      if (!pin) {
        if (m[key]) {
          m[key].remove();
          m[key] = null;
        }
        return;
      }
      if (m[key]) m[key].setLatLng([pin.lat, pin.lon]);
      else m[key] = L.marker([pin.lat, pin.lon], { icon: makePinIcon(key, variant), keyboard: false }).addTo(map);
    };

    sync("A", pinA, "a");
    sync("B", pinB, "b");

    if (m.link) {
      m.link.remove();
      m.link = null;
    }
    if (pinA && pinB) {
      m.link = L.polyline(
        [
          [pinA.lat, pinA.lon],
          [pinB.lat, pinB.lon],
        ],
        { color: palette.primary, weight: 2, opacity: 0.8, dashArray: "5 7", interactive: false }
      ).addTo(map);
    }
  }, [pinA, pinB]);

  // Thematic layers (rebuilt on toggle or language change so tooltips are translated).
  useEffect(() => {
    const map = mapRef.current;
    if (!map) return undefined;
    const groups = Object.entries(layers)
      .filter(([, on]) => on)
      .map(([id]) => LAYER_BUILDERS[id]?.(t))
      .filter(Boolean);
    groups.forEach((g) => g.addTo(map));
    return () => groups.forEach((g) => g.remove());
  }, [layers, t]);

  // Fly to presets and search results.
  useEffect(() => {
    const map = mapRef.current;
    if (!map || !focus) return;
    if (focus.bounds) map.flyToBounds(focus.bounds, { padding: [60, 60], duration: 1.1, maxZoom: 8.5 });
    else map.flyTo([focus.lat, focus.lon], focus.zoom ?? Math.max(map.getZoom(), 7), { duration: 1.1 });
  }, [focus]);

  // Places suggested by the assistant: circles sized in km, fitted into view.
  useEffect(() => {
    const map = mapRef.current;
    if (!map || !areas.length) return undefined;
    const group = L.featureGroup();
    areas.forEach((a) => {
      L.circle([a.lat, a.lon], {
        radius: a.radiusKm * 1000,
        color: palette.primary,
        weight: 2,
        fillColor: palette.sun,
        fillOpacity: 0.25,
      })
        .bindTooltip(tooltipHtml(`${a.wilayaCode} · ${a.name}`, `${t.chatFit} ${a.fit}%`), { ...TOOLTIP_OPTS, permanent: true, direction: "top" })
        .addTo(group);
    });
    group.addTo(map);
    const bounds = group.getBounds();
    if (pinRef.current) bounds.extend([pinRef.current.lat, pinRef.current.lon]);
    map.flyToBounds(bounds, { padding: [60, 60], duration: 1, maxZoom: 7 });
    return () => group.remove();
  }, [areas, t]);

  const resetView = () => mapRef.current?.flyToBounds(ALGERIA_BOUNDS, { padding: [16, 16], duration: 0.9 });
  const activeLayers = LAYER_DEFS.filter((d) => layers[d.id]);

  return (
    <div className="relative h-full w-full overflow-hidden bg-sand" dir="ltr">
      <div ref={containerRef} className="gos-map absolute inset-0 h-full w-full" aria-label="Map of Algeria" />

      {/* Top bar: place search + compare / layers */}
      <div className="pointer-events-none absolute inset-x-3.5 top-3.5 z-[1100] flex flex-wrap items-start gap-2">
        <div className="pointer-events-auto min-w-[240px] flex-1 sm:max-w-[400px]">
          <PlaceSearch t={t} lang={lang} dir={dir} onSelect={onSearchSelect} />
        </div>

        <div className="pointer-events-auto ms-auto flex w-[min(300px,100%)] flex-col items-end gap-2">
          <div className={`flex items-center gap-1 p-1 ${card}`}>
            <button type="button" onClick={onToggleCompare} aria-pressed={compareMode} className={toggleBtn(compareMode)}>
              <GitCompareArrows className="h-4 w-4" />
              {t.compareMode}
            </button>
            <button type="button" onClick={() => setLayersOpen((o) => !o)} aria-expanded={layersOpen} className={toggleBtn(false)}>
              <Layers className="h-4 w-4" />
              {t.layersTitle}
              {layersOpen ? <ChevronUp className="h-3.5 w-3.5" /> : <ChevronDown className="h-3.5 w-3.5" />}
            </button>
          </div>

          {layersOpen && (
            <ul className={`w-full space-y-0.5 p-1.5 ${card}`} dir={dir}>
              {LAYER_DEFS.map(({ id, labelKey, icon: Icon, colorVar }, idx) => {
                const on = Boolean(layers[id]);
                return (
                  <li key={id}>
                    <label className="flex cursor-pointer items-center gap-2.5 rounded-lg px-2 py-2 hover:bg-sand">
                      <input type="checkbox" checked={on} onChange={() => onToggleLayer(id)} className="peer sr-only" />
                      <span
                        className="grid h-8 w-8 shrink-0 place-items-center rounded-lg border border-track"
                        style={{ color: `var(${colorVar})`, background: on ? `color-mix(in srgb, var(${colorVar}) 15%, transparent)` : undefined }}
                      >
                        <Icon className="h-4 w-4" />
                      </span>
                      <span className="min-w-0 flex-1">
                        <span className="block text-[10.5px] font-semibold text-ink-muted">L{idx + 1}</span>
                        <span className="block text-[12.5px] font-medium leading-snug text-ink">{t[labelKey]}</span>
                      </span>
                      <span
                        className={`relative h-5 w-9 shrink-0 rounded-full transition-colors peer-focus-visible:outline-2 peer-focus-visible:outline-sun ${
                          on ? "bg-secondary" : "bg-track"
                        }`}
                      >
                        <span className={`absolute top-0.5 h-4 w-4 rounded-full bg-surface transition-all ${on ? "left-[18px]" : "left-0.5"}`} />
                      </span>
                    </label>
                  </li>
                );
              })}
            </ul>
          )}
        </div>
      </div>

      {/* Legend for the active layers and the assistant's circles (COLORS.md rule 7) */}
      {(activeLayers.length > 0 || areas.length > 0) && (
        <div className={`absolute bottom-16 left-3.5 z-[1050] max-w-[300px] p-3 ${card}`} dir={dir}>
          <p className="mb-1.5 text-[11px] font-bold text-primary">{t.legendTitle}</p>
          <ul className="space-y-1">
            {activeLayers.flatMap((d) =>
              d.legend.map((item) => (
                <li key={`${d.id}-${item.tip}`} className="flex items-center gap-2 text-[11.5px] text-ink">
                  <span className="grid w-4 place-items-center">
                    <Swatch kind={item.kind} colorVar={item.colorVar} />
                  </span>
                  {t.tips[item.tip]}
                </li>
              ))
            )}
          </ul>
          {areas.length > 0 && (
            <div className="mt-1 flex items-center gap-2 text-[11.5px] text-ink">
              <span className="grid w-4 place-items-center">
                <Swatch kind="area" colorVar="--color-sun" />
              </span>
              <span className="min-w-0 flex-1">{t.chatAreasLegend}</span>
              {onClearAreas && (
                <button type="button" onClick={onClearAreas} className="shrink-0 font-semibold text-secondary underline underline-offset-2">
                  {t.chatClearAreas}
                </button>
              )}
            </div>
          )}
          {layers.ministry && (
            <p className="mt-2 border-t border-track pt-2 text-[11px] leading-relaxed text-ink-muted">{t.ministryText}</p>
          )}
        </div>
      )}

      {/* Bottom status pills */}
      <div className="pointer-events-none absolute bottom-3.5 left-3.5 z-[1100] flex items-center gap-2">
        <div
          className={`flex items-center gap-2 rounded-xl border px-3 py-2 text-xs font-semibold ${
            compareMode && pinA ? "border-secondary bg-secondary text-on-dark" : "border-track bg-surface text-ink"
          }`}
        >
          <MousePointerClick className="h-3.5 w-3.5" />
          {compareMode && pinA ? t.clickHintB : t.clickHint}
        </div>
        <div className={`hidden items-center gap-1.5 px-2.5 py-2 font-mono text-[11px] font-semibold text-ink-muted md:flex ${card}`}>
          <Crosshair className="h-3 w-3" />
          <span ref={coordRef}>28.034°, 1.660°</span>
        </div>
      </div>

      <button
        type="button"
        onClick={resetView}
        className={`absolute bottom-[96px] right-[14px] z-[1000] grid h-9 w-9 place-items-center text-primary hover:bg-sand ${card}`}
        aria-label="Reset view to Algeria"
        title={t.country}
      >
        <LocateFixed className="h-4 w-4" />
      </button>
    </div>
  );
}

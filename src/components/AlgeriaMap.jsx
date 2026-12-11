import { useEffect, useRef, useState } from "react";
import L from "leaflet";
import "leaflet/dist/leaflet.css";
import {
  ChevronDown,
  ChevronUp,
  Crosshair,
  Droplets,
  GitCompareArrows,
  Layers,
  MousePointerClick,
  PlugZap,
  Trees,
  Zap,
} from "lucide-react";
import { ALGERIA_CENTER, ALGERIA_ZOOM, PRESETS } from "../services/api";

/**
 * Basemaps. CARTO Dark Matter is the reference style, but CARTO now serves
 * "API KEY REQUIRED" watermark tiles to keyless requests. The default is therefore
 * Esri World Dark Gray (keyless, same dark look). Set BASEMAP = "carto" once you
 * have a CARTO key / allow-listed domain.
 */
const BASEMAP = "esri";
const BASEMAPS = {
  carto: {
    layers: [
      {
        url: "https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png",
        options: { subdomains: "abcd", maxZoom: 19 },
      },
    ],
    attribution:
      '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors &copy; <a href="https://carto.com/attributions">CARTO</a>',
  },
  esri: {
    layers: [
      {
        url: "https://server.arcgisonline.com/ArcGIS/rest/services/Canvas/World_Dark_Gray_Base/MapServer/tile/{z}/{y}/{x}",
        options: { maxZoom: 16 },
      },
      {
        url: "https://server.arcgisonline.com/ArcGIS/rest/services/Canvas/World_Dark_Gray_Reference/MapServer/tile/{z}/{y}/{x}",
        options: { maxZoom: 16, pane: "gosLabels", opacity: 0.85 },
      },
    ],
    attribution: "Tiles &copy; Esri &mdash; Esri, HERE, Garmin, &copy; OpenStreetMap contributors",
  },
};

const COLORS = {
  emerald: "#34d399",
  cyan: "#22d3ee",
  amber: "#f2b84b",
  sky: "#38bdf8",
  red: "#f87171",
};

export const LAYER_DEFS = [
  { id: "energy", labelKey: "layerEnergy", icon: Zap, color: COLORS.amber },
  { id: "water", labelKey: "layerWater", icon: Droplets, color: COLORS.sky },
  { id: "greenDam", labelKey: "layerGreenDam", icon: Trees, color: COLORS.emerald },
  { id: "ministry", labelKey: "layerMinistry", icon: PlugZap, color: COLORS.cyan },
];

/* ------------------------------------------------------------------ */
/* Static thematic data (public knowledge, simplified for display)     */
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
const NWSAS_AQUIFER = [
  [34.4, -1.4], [34.6, 3.5], [34.4, 10.2], [31.5, 10.4], [29.0, 9.8], [27.2, 6.5],
  [26.6, 2.0], [27.6, -1.6], [29.6, -3.2], [31.8, -2.8],
];
const DAMS = [
  ["Beni Haroun", 36.55, 6.27], ["Taksebt", 36.67, 4.13], ["Koudiat Acerdoune", 36.48, 3.62],
  ["Gargar", 35.94, 0.97], ["Keddara", 36.65, 3.42],
];
const DESAL_PLANTS = [
  ["El Magtaa (Oran)", 35.79, -0.04], ["El Hamma (Algiers)", 36.76, 3.07], ["Fouka (Tipaza)", 36.67, 2.73],
  ["Cap Djinet (Boumerdès)", 36.88, 3.72], ["Souk Tlata (Tlemcen)", 35.15, -1.9],
];
const WATER_TRANSFER = [[27.2, 2.47], [25.9, 3.6], [24.4, 4.6], [22.79, 5.52]];
const GREEN_DAM_BELT = [
  [35.2, -1.7], [35.45, 1.0], [35.6, 4.0], [35.5, 8.2], [34.35, 8.2], [34.0, 4.0], [33.6, 1.0], [33.0, -1.7],
];
const FIRE_HOTSPOTS = [
  ["Tizi Ouzou", 36.71, 4.05], ["Béjaïa", 36.75, 5.08], ["Jijel", 36.82, 5.77], ["Skikda", 36.87, 6.9],
  ["El Tarf", 36.77, 8.31], ["Blida", 36.47, 2.83], ["Tlemcen", 34.88, -1.32], ["Bouira", 36.38, 3.9],
];
const ILLUSTRATIVE_GRID = [
  [36.75, 3.05], [34.68, 3.25], [32.93, 3.27], [32.49, 3.67], [30.58, 2.88], [27.2, 2.47], [27.87, -0.28],
];
const SAMPLE_PLUGIN_GEOJSON = {
  type: "FeatureCollection",
  features: [
    {
      type: "Feature",
      properties: { name: "ANRH sample piezometer", agency: "ANRH" },
      geometry: { type: "Point", coordinates: [3.67, 32.49] },
    },
    {
      type: "Feature",
      properties: { name: "Sonelgaz sample substation", agency: "Sonelgaz" },
      geometry: { type: "Point", coordinates: [3.27, 32.93] },
    },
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
    weight: 1,
    opacity: 0.8,
    fillColor: color,
    fillOpacity: 0.16,
    dashArray: dashed ? "4 4" : null,
  }).bindTooltip(tooltipHtml(name, sub), TOOLTIP_OPTS);
}

function pointMarker([name, lat, lon], color, sub) {
  return L.circleMarker([lat, lon], {
    radius: 5,
    color: "#071014",
    weight: 1.5,
    fillColor: color,
    fillOpacity: 1,
  }).bindTooltip(tooltipHtml(name, sub), TOOLTIP_OPTS);
}

function buildEnergyLayer(t) {
  const g = L.layerGroup();
  SOLAR_HOTSPOTS.forEach((p) => zoneCircle(p, 90_000, COLORS.amber, t.tips.solar).addTo(g));
  WIND_CORRIDORS.forEach((p) => zoneCircle(p, 65_000, COLORS.cyan, t.tips.wind).addTo(g));
  AGRI_ZONES.forEach((p) => zoneCircle(p, 45_000, COLORS.emerald, t.tips.agri, true).addTo(g));
  return g;
}

function buildWaterLayer(t) {
  const g = L.layerGroup();
  L.polygon(NWSAS_AQUIFER, {
    color: COLORS.sky,
    weight: 1,
    dashArray: "6 6",
    fillColor: COLORS.sky,
    fillOpacity: 0.07,
  })
    .bindTooltip(tooltipHtml("NWSAS / SASS", t.tips.aquifer), { ...TOOLTIP_OPTS, sticky: true })
    .addTo(g);
  L.polyline(WATER_TRANSFER, { color: COLORS.sky, weight: 2.5, opacity: 0.9 })
    .bindTooltip(tooltipHtml("750 km", t.tips.transfer), { ...TOOLTIP_OPTS, sticky: true })
    .addTo(g);
  DAMS.forEach((p) => pointMarker(p, COLORS.cyan, t.tips.dam).addTo(g));
  DESAL_PLANTS.forEach((p) => pointMarker(p, COLORS.sky, t.tips.desal).addTo(g));
  return g;
}

function buildGreenDamLayer(t) {
  const g = L.layerGroup();
  L.polygon(GREEN_DAM_BELT, {
    color: COLORS.emerald,
    weight: 1,
    fillColor: COLORS.emerald,
    fillOpacity: 0.12,
  })
    .bindTooltip(tooltipHtml("Barrage Vert", t.tips.greenDam), { ...TOOLTIP_OPTS, sticky: true })
    .addTo(g);
  FIRE_HOTSPOTS.forEach((p) => zoneCircle(p, 28_000, COLORS.red, t.tips.fireHotspot).addTo(g));
  return g;
}

function buildMinistryLayer(t) {
  const g = L.layerGroup();
  L.polyline(ILLUSTRATIVE_GRID, { color: COLORS.cyan, weight: 2, dashArray: "2 8", lineCap: "round", opacity: 0.9 })
    .bindTooltip(tooltipHtml("400 kV", t.tips.grid), { ...TOOLTIP_OPTS, sticky: true })
    .addTo(g);
  L.geoJSON(SAMPLE_PLUGIN_GEOJSON, {
    pointToLayer: (feature, latlng) =>
      L.circleMarker(latlng, { radius: 7, color: COLORS.cyan, weight: 2, fillColor: "#071014", fillOpacity: 1 }),
    onEachFeature: (feature, layer) =>
      layer.bindTooltip(tooltipHtml(feature.properties.name, t.tips.plugin), TOOLTIP_OPTS),
  }).addTo(g);
  return g;
}

const LAYER_BUILDERS = {
  energy: buildEnergyLayer,
  water: buildWaterLayer,
  greenDam: buildGreenDamLayer,
  ministry: buildMinistryLayer,
};

function makePinIcon(label, variant) {
  return L.divIcon({
    className: "gos-pin-wrapper",
    html: `<div class="gos-pin gos-pin--${variant}"><span class="gos-pin__pulse"></span><span class="gos-pin__core">${label}</span></div>`,
    iconSize: [40, 40],
    iconAnchor: [20, 20],
  });
}

/* ------------------------------------------------------------------ */
/* Component                                                           */
/* ------------------------------------------------------------------ */

export default function AlgeriaMap({
  t,
  pinA,
  pinB,
  compareMode,
  onToggleCompare,
  onMapClick,
  onPreset,
  activePresetId,
  layers,
  onToggleLayer,
  focus,
}) {
  const containerRef = useRef(null);
  const mapRef = useRef(null);
  const markersRef = useRef({ A: null, B: null, link: null });
  const coordRef = useRef(null);
  const clickRef = useRef(onMapClick);
  const [layersOpen, setLayersOpen] = useState(true);

  // Keep the latest click handler without re-binding Leaflet events.
  useEffect(() => {
    clickRef.current = onMapClick;
  }, [onMapClick]);

  // Create the map once (safe under React 18 StrictMode double-mount).
  useEffect(() => {
    const el = containerRef.current;
    if (!el || mapRef.current) return undefined;

    const map = L.map(el, {
      center: ALGERIA_CENTER,
      zoom: ALGERIA_ZOOM,
      minZoom: 4,
      maxZoom: 13,
      zoomControl: false,
      worldCopyJump: false,
      maxBounds: [[5, -25], [48, 30]],
    });

    // Non-interactive pane for basemap labels: above thematic fills, below pins.
    const labelPane = map.createPane("gosLabels");
    labelPane.style.zIndex = "450";
    labelPane.style.pointerEvents = "none";

    const basemap = BASEMAPS[BASEMAP] ?? BASEMAPS.esri;
    basemap.layers.forEach(({ url, options }, i) =>
      L.tileLayer(url, { ...options, attribution: i === 0 ? basemap.attribution : undefined }).addTo(map)
    );

    L.control.zoom({ position: "bottomright" }).addTo(map);

    map.on("click", (e) => clickRef.current?.(e.latlng.lat, e.latlng.lng));
    map.on("mousemove", (e) => {
      if (coordRef.current) {
        coordRef.current.textContent = `${e.latlng.lat.toFixed(3)}°, ${e.latlng.lng.toFixed(3)}°`;
      }
    });

    mapRef.current = map;

    // Leaflet sizing fix: re-measure after layout settles and on any container resize.
    const t1 = setTimeout(() => map.invalidateSize(), 0);
    const t2 = setTimeout(() => map.invalidateSize(), 350);
    const ro = new ResizeObserver(() => map.invalidateSize());
    ro.observe(el);

    return () => {
      clearTimeout(t1);
      clearTimeout(t2);
      ro.disconnect();
      map.remove();
      mapRef.current = null;
      markersRef.current = { A: null, B: null, link: null };
    };
  }, []);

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
        { color: "#cbd5e1", weight: 1.5, opacity: 0.7, dashArray: "4 8", interactive: false }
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

  // Fly to presets.
  useEffect(() => {
    const map = mapRef.current;
    if (!map || !focus) return;
    map.flyTo([focus.lat, focus.lon], Math.max(map.getZoom(), 7), { duration: 1.1 });
  }, [focus]);

  const resetView = () => mapRef.current?.flyTo(ALGERIA_CENTER, ALGERIA_ZOOM, { duration: 0.9 });

  return (
    <div className="relative h-full w-full overflow-hidden bg-ink-950" dir="ltr">
      <div ref={containerRef} className="absolute inset-0 h-full w-full" aria-label="Map of Algeria" />

      {/* Quick-jump preset bar + compare toggle */}
      <div className="pointer-events-none absolute inset-x-3 top-3 z-[1100] flex items-start gap-2">
        <div className="pointer-events-auto flex min-w-0 flex-1 items-center gap-1.5 overflow-x-auto rounded-xl border border-ink-600/70 bg-ink-900/90 p-1.5 shadow-2xl shadow-black/40 backdrop-blur-md scrollbar-none">
          <span className="hidden shrink-0 px-2 text-xs font-medium text-slate-400 sm:inline">{t.presets}</span>
          {PRESETS.map((p) => {
            const active = activePresetId === p.id;
            return (
              <button
                key={p.id}
                type="button"
                onClick={() => onPreset(p)}
                className={`group shrink-0 rounded-lg px-3 py-1.5 text-start transition-colors focus-visible:outline-2 focus-visible:outline-emerald-400 ${
                  active ? "bg-emerald-400/15 ring-1 ring-emerald-400/50" : "hover:bg-ink-700/80"
                }`}
              >
                <span className={`block text-[13px] font-semibold leading-tight ${active ? "text-emerald-200" : "text-slate-100"}`}>
                  {p.name}
                </span>
                <span className="block text-[11px] leading-tight text-slate-400">{t.presetTags[p.id]}</span>
              </button>
            );
          })}
        </div>

        <button
          type="button"
          onClick={onToggleCompare}
          aria-pressed={compareMode}
          className={`pointer-events-auto flex shrink-0 items-center gap-2 self-stretch rounded-xl border px-3.5 text-sm font-semibold shadow-2xl shadow-black/40 backdrop-blur-md transition-colors focus-visible:outline-2 focus-visible:outline-amber-400 ${
            compareMode
              ? "border-amber-300/60 bg-amber-300/15 text-amber-200"
              : "border-ink-600/70 bg-ink-900/90 text-slate-200 hover:bg-ink-800"
          }`}
        >
          <GitCompareArrows className="h-4 w-4" />
          <span className="hidden sm:inline">{t.compareMode}</span>
          <span
            className={`h-2 w-2 rounded-full ${compareMode ? "bg-amber-300 shadow-[0_0_10px_2px_rgba(242,184,75,0.7)]" : "bg-slate-600"}`}
          />
        </button>
      </div>

      {/* Multi-layer toggle panel */}
      <div className="absolute right-3 top-[86px] z-[1100] w-[min(280px,calc(100%-24px))] rounded-xl border border-ink-600/70 bg-ink-900/90 shadow-2xl shadow-black/40 backdrop-blur-md">
        <button
          type="button"
          onClick={() => setLayersOpen((o) => !o)}
          className="flex w-full items-center justify-between gap-2 px-3.5 py-2.5 text-sm font-semibold text-slate-100"
          aria-expanded={layersOpen}
        >
          <span className="flex items-center gap-2">
            <Layers className="h-4 w-4 text-cyan-300" />
            {t.layersTitle}
          </span>
          {layersOpen ? <ChevronUp className="h-4 w-4 text-slate-400" /> : <ChevronDown className="h-4 w-4 text-slate-400" />}
        </button>
        {layersOpen && (
          <ul className="space-y-0.5 border-t border-ink-700/80 p-1.5">
            {LAYER_DEFS.map(({ id, labelKey, icon: Icon, color }, idx) => {
              const on = Boolean(layers[id]);
              return (
                <li key={id}>
                  <label className="flex cursor-pointer items-center gap-2.5 rounded-lg px-2 py-2 hover:bg-ink-800/80">
                    <input type="checkbox" checked={on} onChange={() => onToggleLayer(id)} className="peer sr-only" />
                    <span
                      className="grid h-7 w-7 shrink-0 place-items-center rounded-md ring-1 transition-colors"
                      style={{
                        background: on ? `${color}22` : "transparent",
                        color: on ? color : "#64808a",
                        boxShadow: `inset 0 0 0 1px ${on ? `${color}88` : "#284550"}`,
                      }}
                    >
                      <Icon className="h-3.5 w-3.5" />
                    </span>
                    <span className="min-w-0 flex-1">
                      <span className="block text-[10px] font-medium text-slate-500">L{idx + 1}</span>
                      <span className={`block text-[12.5px] leading-snug ${on ? "text-slate-100" : "text-slate-400"}`}>
                        {t[labelKey]}
                      </span>
                    </span>
                    <span
                      className={`relative h-4 w-7 shrink-0 rounded-full transition-colors peer-focus-visible:ring-2 peer-focus-visible:ring-emerald-400 ${
                        on ? "bg-emerald-400/80" : "bg-ink-600"
                      }`}
                    >
                      <span
                        className={`absolute top-0.5 h-3 w-3 rounded-full bg-white transition-all ${on ? "left-[14px]" : "left-0.5"}`}
                      />
                    </span>
                  </label>
                </li>
              );
            })}
          </ul>
        )}
      </div>

      {/* Ministry plug-in badge */}
      {layers.ministry && (
        <div className="absolute bottom-14 left-3 z-[1100] max-w-[340px] rounded-xl border border-cyan-300/40 bg-ink-900/95 p-3.5 shadow-2xl shadow-cyan-950/50 backdrop-blur-md">
          <div className="flex items-center gap-2">
            <span className="grid h-7 w-7 place-items-center rounded-md bg-cyan-300/15 text-cyan-200 ring-1 ring-cyan-300/50">
              <PlugZap className="h-4 w-4" />
            </span>
            <p className="text-sm font-semibold text-cyan-100">{t.ministryTitle}</p>
          </div>
          <p className="mt-2 text-xs leading-relaxed text-slate-300">{t.ministryText}</p>
          <div className="mt-2.5 flex flex-wrap gap-1.5">
            {["Sonelgaz HV grid", "ANRH wells", "ANBT dams", "DGF forests"].map((s) => (
              <span key={s} className="rounded-md border border-dashed border-cyan-300/40 px-2 py-0.5 font-mono text-[10.5px] text-cyan-200/90">
                {s}.geojson
              </span>
            ))}
          </div>
        </div>
      )}

      {/* Bottom status bar */}
      <div className="pointer-events-none absolute bottom-3 left-3 z-[1100] flex items-center gap-2">
        <div
          className={`flex items-center gap-2 rounded-lg border px-3 py-1.5 text-xs backdrop-blur-md ${
            compareMode && pinA
              ? "border-amber-300/50 bg-amber-300/10 text-amber-100"
              : "border-ink-600/70 bg-ink-900/85 text-slate-300"
          }`}
        >
          <MousePointerClick className="h-3.5 w-3.5" />
          {compareMode && pinA ? t.clickHintB : t.clickHint}
        </div>
        <div className="hidden items-center gap-1.5 rounded-lg border border-ink-600/70 bg-ink-900/85 px-2.5 py-1.5 font-mono text-[11px] text-slate-400 backdrop-blur-md md:flex">
          <Crosshair className="h-3 w-3" />
          <span ref={coordRef}>28.034°, 1.660°</span>
        </div>
      </div>

      <button
        type="button"
        onClick={resetView}
        className="absolute bottom-[104px] right-[10px] z-[1000] grid h-[34px] w-[34px] place-items-center rounded-md border border-ink-600 bg-ink-900 text-slate-300 hover:bg-ink-800"
        aria-label="Reset view to Algeria"
        title="Algeria"
      >
        <Crosshair className="h-4 w-4" />
      </button>
    </div>
  );
}

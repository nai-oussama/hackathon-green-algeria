import { useCallback, useEffect, useRef, useState } from "react";
import { useSearchParams } from "react-router";
import AlgeriaMap from "./components/AlgeriaMap";
import DashboardPanel, { PrintReport } from "./components/DashboardPanel";
import Sidebar from "./components/Sidebar";
import ChatPanel from "./components/ChatPanel";
import {
  DEFAULT_BUDGET_DZD,
  DEFAULT_TARGET_YEAR,
  USE_FASTAPI_BACKEND,
  analyzeLocation,
  isInsideAlgeria,
  localizeResult,
} from "./services/api";
import { translations } from "./utils/translations";
import { useLang } from "./lib/lang";
import { usePageMeta } from "./lib/meta";
import { OFFLINE_EVENT } from "./components/ConnectionGate";

/** The open analysis is re-read from the live sources every 10 minutes (only while the tab is visible). */
const REFRESH_MS = 10 * 60 * 1000;

const EMPTY_SLOT = { pin: null, data: null, loading: false, error: null };

/** Reads a coordinate pair from the URL (?lat=&lon= or ?b_lat=&b_lon=), if valid and inside Algeria. */
function pointFromParams(params, latKey, lonKey) {
  const lat = Number(params.get(latKey));
  const lon = Number(params.get(lonKey));
  if (!params.has(latKey) || !params.has(lonKey) || !Number.isFinite(lat) || !Number.isFinite(lon)) return null;
  return isInsideAlgeria(lat, lon) ? { lat, lon } : null;
}

const round5 = (v) => String(Math.round(v * 1e5) / 1e5);

export default function App() {
  const { lang, setLang } = useLang();
  const [searchParams, setSearchParams] = useSearchParams();
  const [sites, setSites] = useState({ A: EMPTY_SLOT, B: EMPTY_SLOT });
  const [compareMode, setCompareMode] = useState(false);
  const [layers, setLayers] = useState({ energy: true, water: false, ministry: false });
  const [budgetDzd, setBudgetDzd] = useState(DEFAULT_BUDGET_DZD);
  const targetYear = DEFAULT_TARGET_YEAR; // sent to the backend; the projection view was removed
  const [focus, setFocus] = useState(null);
  const [activePresetId, setActivePresetId] = useState(null);
  const [toast, setToast] = useState(null);
  const [panelWide, setPanelWide] = useState(true);
  const [chatOpen, setChatOpen] = useState(false);
  const [chatAreas, setChatAreas] = useState([]);

  const t = translations[lang];

  // Refs so async callbacks always read the latest values without re-creating handlers.
  const requestIds = useRef({ A: 0, B: 0 });
  const langRef = useRef(lang);
  const budgetRef = useRef(budgetDzd);
  const yearRef = useRef(targetYear);
  const sitesRef = useRef(sites);
  langRef.current = lang;
  budgetRef.current = budgetDzd;
  yearRef.current = targetYear;
  sitesRef.current = sites;

  const updateSlot = useCallback((key, patch) => {
    setSites((prev) => ({ ...prev, [key]: { ...prev[key], ...patch } }));
  }, []);

  const showToast = useCallback((message) => setToast({ message, id: Date.now() }), []);

  useEffect(() => {
    if (!toast) return undefined;
    const timer = setTimeout(() => setToast(null), 3200);
    return () => clearTimeout(timer);
  }, [toast]);

  const runAnalysis = useCallback(
    async (slot, lat, lon, { quiet = false } = {}) => {
      const reqId = ++requestIds.current[slot];
      if (!quiet) updateSlot(slot, { pin: { lat, lon }, loading: true, error: null });
      try {
        const data = await analyzeLocation(lat, lon, {
          budgetDzd: budgetRef.current,
          targetYear: yearRef.current,
          lang: langRef.current,
        });
        if (reqId !== requestIds.current[slot]) return; // a newer click superseded this one
        updateSlot(slot, { data, loading: false });
      } catch (err) {
        if (reqId !== requestIds.current[slot]) return;
        // No connection: the site-wide offline screen takes over. Otherwise a short "try again" message.
        if (err?.name === "OfflineError") window.dispatchEvent(new Event(OFFLINE_EVENT));
        if (quiet) return; // a failed background refresh keeps the last good analysis
        updateSlot(slot, { loading: false, error: err?.name === "OfflineError" ? "offline" : "unavailable" });
      }
    },
    [updateSlot]
  );

  const targetSlot = () => (compareMode && sitesRef.current.A.pin ? "B" : "A");

  const handleMapClick = (lat, lon) => {
    if (!isInsideAlgeria(lat, lon)) {
      showToast(translations[langRef.current].outsideAlgeria);
      return;
    }
    setActivePresetId(null);
    runAnalysis(targetSlot(), lat, lon);
  };

  const handlePreset = (preset) => {
    setActivePresetId(preset.id);
    setFocus({ lat: preset.lat, lon: preset.lon, key: Date.now() });
    runAnalysis(targetSlot(), preset.lat, preset.lon);
  };

  /** Place search: fly to the result and analyse it, like a map click. */
  /** Search fills the given slot (compare mode has one search box for A and one for B). */
  const handleSearchSelect = (place, slot = "A") => {
    if (!isInsideAlgeria(place.lat, place.lon)) {
      showToast(translations[langRef.current].searchOutside);
      return;
    }
    setActivePresetId(null);
    setFocus({ lat: place.lat, lon: place.lon, zoom: place.zoom, bounds: place.bounds, key: Date.now() });
    runAnalysis(compareMode ? slot : "A", place.lat, place.lon);
  };

  const handleRetry = (slot) => {
    const pin = sitesRef.current[slot].pin;
    if (pin) runAnalysis(slot, pin.lat, pin.lon);
  };

  const clearB = () => {
    requestIds.current.B += 1; // cancel any in-flight request for B
    setSites((prev) => ({ ...prev, B: EMPTY_SLOT }));
  };

  const toggleCompare = () => {
    setCompareMode((on) => {
      if (on) clearB();
      return !on;
    });
  };

  const toggleLayer = (id) => setLayers((prev) => ({ ...prev, [id]: !prev[id] }));

  const handleExport = () => {
    const site = sitesRef.current.A.data;
    if (!site) return;
    const previousTitle = document.title;
    const safeName = String(site.location.name).replace(/[^\p{L}\p{N}]+/gu, "-");
    document.title = `MAWRED-Report-${safeName}`;
    const restore = () => {
      document.title = previousTitle;
      window.removeEventListener("afterprint", restore);
    };
    window.addEventListener("afterprint", restore);
    window.print();
  };

  // Language: html lang/dir + re-localize plans (local engine) or refetch (backend).
  useEffect(() => {
    if (USE_FASTAPI_BACKEND) {
      ["A", "B"].forEach((k) => {
        const { pin, data } = sitesRef.current[k];
        if (pin && data) runAnalysis(k, pin.lat, pin.lon);
      });
    } else {
      setSites((prev) => ({
        A: prev.A.data ? { ...prev.A, data: localizeResult(prev.A.data, lang, budgetRef.current) } : prev.A,
        B: prev.B.data ? { ...prev.B, data: localizeResult(prev.B.data, lang, budgetRef.current) } : prev.B,
      }));
    }
  }, [lang, runAnalysis]);

  const dir = lang === "ar" ? "rtl" : "ltr";
  // Once a place is selected, the details panel gets bigger and the map smaller (user can switch back).
  // While the assistant is open the panel narrows again, so the map and its circles stay visible.
  const wide = panelWide && Boolean(sites.A.pin) && !chatOpen;

  // A new analysed place starts a new conversation and clears the assistant's circles.
  const pinKey = sites.A.pin ? `${sites.A.pin.lat},${sites.A.pin.lon}` : "";
  useEffect(() => {
    setChatOpen(false);
    setChatAreas([]);
  }, [pinKey]);

  usePageMeta({ title: `${t.appName} · ${t.panelTitle}`, description: t.tagline, lang, path: "/app" });

  // Real time: quietly refresh the open analysis (A, and B in compare mode) from the live sources.
  const compareRef = useRef(compareMode);
  compareRef.current = compareMode;
  useEffect(() => {
    const id = setInterval(() => {
      if (document.visibilityState !== "visible" || !navigator.onLine) return;
      const { A, B } = sitesRef.current;
      if (A.pin && !A.loading) runAnalysis("A", A.pin.lat, A.pin.lon, { quiet: true });
      if (compareRef.current && B.pin && !B.loading) runAnalysis("B", B.pin.lat, B.pin.lon, { quiet: true });
    }, REFRESH_MS);
    return () => clearInterval(id);
  }, [runAnalysis]);

  // Shareable URLs: restore the analysis from ?lat&lon (A) and ?b_lat&b_lon (B, compare mode) once.
  const restoredRef = useRef(false);
  useEffect(() => {
    if (restoredRef.current) return;
    restoredRef.current = true;
    const a = pointFromParams(searchParams, "lat", "lon");
    const b = pointFromParams(searchParams, "b_lat", "b_lon");
    if (!a) return;
    setFocus({ lat: a.lat, lon: a.lon, zoom: 8, key: Date.now() });
    runAnalysis("A", a.lat, a.lon);
    if (b) {
      setCompareMode(true);
      runAnalysis("B", b.lat, b.lon);
    }
  }, [searchParams, runAnalysis]);

  // Keep the address bar in sync so the current analysis can always be shared.
  useEffect(() => {
    if (!restoredRef.current) return;
    const next = new URLSearchParams();
    const { A, B } = sites;
    if (A.pin) {
      next.set("lat", round5(A.pin.lat));
      next.set("lon", round5(A.pin.lon));
    }
    if (lang !== "en") next.set("lang", lang);
    if (compareMode && A.pin && B.pin) {
      next.set("b_lat", round5(B.pin.lat));
      next.set("b_lon", round5(B.pin.lon));
    }
    if (next.toString() !== searchParams.toString()) setSearchParams(next, { replace: true });
  }, [sites, lang, compareMode, searchParams, setSearchParams]);

  const handleCopyLink = async () => {
    try {
      await navigator.clipboard.writeText(window.location.href);
      showToast(t.linkCopied);
    } catch {
      showToast(window.location.href);
    }
  };

  return (
    <>
      {/* Full-page layout: sidebar | analysis panel | map */}
      <div className="no-print flex min-h-screen flex-col bg-sand lg:h-screen lg:flex-row lg:overflow-hidden" dir="ltr">
        <Sidebar
          t={t}
          lang={lang}
          onLangChange={setLang}
          onPreset={handlePreset}
          activePresetId={activePresetId}
          dir={dir}
        />

        <main className="relative order-1 h-[62vh] min-h-[440px] w-full lg:order-3 lg:h-full lg:min-h-0 lg:flex-1">
          <AlgeriaMap
            t={t}
            lang={lang}
            dir={dir}
            pinA={sites.A.pin}
            pinB={compareMode ? sites.B.pin : null}
            compareMode={compareMode}
            onToggleCompare={toggleCompare}
            onMapClick={handleMapClick}
            onSearchSelect={handleSearchSelect}
            layers={layers}
            onToggleLayer={toggleLayer}
            focus={focus}
            areas={chatAreas}
            onClearAreas={() => setChatAreas([])}
          />
          {chatOpen && sites.A.data && (
            <ChatPanel
              key={`${pinKey}|${sites.A.data.plan?.type ?? ""}`}
              convKey={`${pinKey}|${sites.A.data.plan?.type ?? ""}`}
              t={t}
              lang={lang}
              dir={dir}
              site={sites.A.data}
              budgetDzd={budgetDzd}
              onAreas={setChatAreas}
              onClose={() => setChatOpen(false)}
            />
          )}
          {toast && (
            <div
              key={toast.id}
              role="status"
              dir={dir}
              className="gos-toast absolute bottom-20 left-1/2 z-[1200] -translate-x-1/2 rounded-xl bg-primary px-4 py-2.5 text-sm font-semibold text-on-dark"
            >
              <span className="me-2 inline-block h-2 w-2 rounded-full bg-sun align-middle" />
              {toast.message}
            </div>
          )}
        </main>

        <aside
          dir={dir}
          className={`order-2 w-full border-t border-track bg-surface transition-[width] duration-300 lg:h-full lg:shrink-0 lg:border-e lg:border-t-0 ${
            wide ? "lg:w-[min(780px,52vw)]" : "lg:w-[420px]"
          }`}
        >
          <DashboardPanel
            t={t}
            lang={lang}
            siteA={sites.A}
            siteB={sites.B}
            compareMode={compareMode}
            budgetDzd={budgetDzd}
            onBudgetChange={setBudgetDzd}
            onRetry={handleRetry}
            onClearB={clearB}
            onExport={handleExport}
            onCopyLink={handleCopyLink}
            onPreset={handlePreset}
            wide={wide}
            onToggleWide={() => setPanelWide((w) => !w)}
            onOpenChat={() => setChatOpen(true)}
          />
        </aside>
      </div>

      <PrintReport
        t={t}
        lang={lang}
        siteA={sites.A}
        siteB={sites.B}
        compareMode={compareMode}
        budgetDzd={budgetDzd}
      />
    </>
  );
}

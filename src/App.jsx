import { useCallback, useEffect, useRef, useState } from "react";
import AlgeriaMap from "./components/AlgeriaMap";
import DashboardPanel, { PrintReport } from "./components/DashboardPanel";
import {
  DEFAULT_BUDGET_DZD,
  DEFAULT_TARGET_YEAR,
  USE_FASTAPI_BACKEND,
  analyzeLocation,
  isInsideAlgeria,
  localizeResult,
} from "./services/api";
import { translations } from "./utils/translations";

const EMPTY_SLOT = { pin: null, data: null, loading: false, error: null };
const LANG_STORAGE_KEY = "greenos.lang";

function initialLang() {
  try {
    const saved = localStorage.getItem(LANG_STORAGE_KEY);
    return saved && translations[saved] ? saved : "en";
  } catch {
    return "en";
  }
}

export default function App() {
  const [lang, setLang] = useState(initialLang);
  const [sites, setSites] = useState({ A: EMPTY_SLOT, B: EMPTY_SLOT });
  const [compareMode, setCompareMode] = useState(false);
  const [layers, setLayers] = useState({ energy: true, water: false, greenDam: false, ministry: false });
  const [budgetDzd, setBudgetDzd] = useState(DEFAULT_BUDGET_DZD);
  const [targetYear, setTargetYear] = useState(DEFAULT_TARGET_YEAR);
  const [focus, setFocus] = useState(null);
  const [activePresetId, setActivePresetId] = useState(null);
  const [toast, setToast] = useState(null);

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
    async (slot, lat, lon) => {
      const reqId = ++requestIds.current[slot];
      updateSlot(slot, { pin: { lat, lon }, loading: true, error: null });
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
        updateSlot(slot, { loading: false, error: err?.message || "Unknown error" });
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
    document.title = `GreenOS-Report-${safeName}`;
    const restore = () => {
      document.title = previousTitle;
      window.removeEventListener("afterprint", restore);
    };
    window.addEventListener("afterprint", restore);
    window.print();
  };

  // Language: html lang/dir + re-localize plans (local engine) or refetch (backend).
  useEffect(() => {
    document.documentElement.lang = lang;
    document.documentElement.dir = lang === "ar" ? "rtl" : "ltr";
    try {
      localStorage.setItem(LANG_STORAGE_KEY, lang);
    } catch {
      /* storage unavailable (private mode): ignore */
    }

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

  return (
    <>
      <div
        className="no-print flex min-h-screen flex-col bg-ink-950 text-slate-200 lg:h-screen lg:flex-row lg:overflow-hidden"
        dir="ltr"
      >
        <main className="relative h-[62vh] min-h-[440px] w-full lg:h-full lg:min-h-0 lg:flex-1">
          <AlgeriaMap
            t={t}
            pinA={sites.A.pin}
            pinB={compareMode ? sites.B.pin : null}
            compareMode={compareMode}
            onToggleCompare={toggleCompare}
            onMapClick={handleMapClick}
            onPreset={handlePreset}
            activePresetId={activePresetId}
            layers={layers}
            onToggleLayer={toggleLayer}
            focus={focus}
          />
          {toast && (
            <div
              key={toast.id}
              role="status"
              dir={dir}
              className="gos-toast absolute bottom-16 left-1/2 z-[1200] -translate-x-1/2 rounded-lg border border-amber-300/50 bg-ink-900/95 px-4 py-2.5 text-sm text-amber-100 shadow-2xl backdrop-blur-md"
            >
              {toast.message}
            </div>
          )}
        </main>

        <aside
          dir={dir}
          className="gos-scroll w-full border-t border-ink-700 bg-ink-900 lg:h-full lg:w-[460px] lg:shrink-0 lg:overflow-y-auto lg:border-l lg:border-t-0"
        >
          <DashboardPanel
            t={t}
            lang={lang}
            onLangChange={setLang}
            siteA={sites.A}
            siteB={sites.B}
            compareMode={compareMode}
            budgetDzd={budgetDzd}
            onBudgetChange={setBudgetDzd}
            targetYear={targetYear}
            onTargetYearChange={setTargetYear}
            onRetry={handleRetry}
            onClearB={clearB}
            onExport={handleExport}
            onPreset={handlePreset}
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
        targetYear={targetYear}
      />
    </>
  );
}

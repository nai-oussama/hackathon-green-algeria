import { useCallback, useEffect, useState } from "react";
import { WifiOff } from "lucide-react";
import { useLang } from "../lib/lang";

/** Dispatched by the app when a request failed for lack of connection: the gate then checks the internet. */
export const OFFLINE_EVENT = "mawred:offline";

// A tiny keyless request to the live-data provider the app depends on.
const PROBE_URL = "https://api.open-meteo.com/v1/forecast?latitude=36.75&longitude=3.05&current=temperature_2m";
const RECHECK_MS = 15000;

async function hasInternet() {
  if (!navigator.onLine) return false;
  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), 5000);
  try {
    await fetch(PROBE_URL, { cache: "no-store", signal: controller.signal });
    return true;
  } catch {
    return false;
  } finally {
    clearTimeout(timer);
  }
}

/** Without internet, the whole site is replaced by one minimal message (no technical details). */
export default function ConnectionGate({ children }) {
  const { t, dir } = useLang();
  const [offline, setOffline] = useState(() => !navigator.onLine);
  const [checking, setChecking] = useState(false);

  const check = useCallback(async () => {
    const ok = await hasInternet();
    setOffline(!ok);
    return ok;
  }, []);

  useEffect(() => {
    const goOffline = () => setOffline(true);
    window.addEventListener("offline", goOffline);
    window.addEventListener("online", check);
    window.addEventListener(OFFLINE_EVENT, check);
    check();
    return () => {
      window.removeEventListener("offline", goOffline);
      window.removeEventListener("online", check);
      window.removeEventListener(OFFLINE_EVENT, check);
    };
  }, [check]);

  // While offline, quietly re-check so the site comes back by itself.
  useEffect(() => {
    if (!offline) return undefined;
    const id = setInterval(check, RECHECK_MS);
    return () => clearInterval(id);
  }, [offline, check]);

  const retry = async () => {
    setChecking(true);
    await check();
    setChecking(false);
  };

  if (!offline) return children;
  return (
    <main role="alert" dir={dir} className="grid min-h-screen place-items-center bg-sand px-6">
      <div className="max-w-sm text-center">
        <WifiOff className="mx-auto h-10 w-10 text-secondary" aria-hidden />
        <h1 className="mt-4 text-xl font-extrabold text-primary">{t.offlineTitle}</h1>
        <p className="mt-2 text-[14px] text-ink-muted">{t.offlineText}</p>
        <button
          type="button"
          onClick={retry}
          disabled={checking}
          className="mt-6 rounded-xl bg-secondary px-5 py-2.5 text-[14px] font-bold text-on-dark hover:bg-primary disabled:opacity-60"
        >
          {t.offlineRetry}
        </button>
      </div>
    </main>
  );
}

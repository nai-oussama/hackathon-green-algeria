import { useEffect, useMemo, useRef, useState } from "react";
import { Crosshair, Globe, Loader2, MapPin, Search, X } from "lucide-react";
import { searchOnline, searchPlaces, wilayaName } from "../lib/search";
import { OFFLINE_EVENT } from "./ConnectionGate";

/**
 * Google-Maps-style search: wilayas, communes (baladiyat), coordinates, then OpenStreetMap.
 * In compare mode two boxes are shown; `slot` ("A" / "B") labels the box and the place it fills.
 */
export default function PlaceSearch({ t, lang, dir, onSelect, slot, placeholder }) {
  const listId = `gos-search-list${slot ? `-${slot}` : ""}`;
  const hint = placeholder ?? t.searchPlaceholder;
  const [query, setQuery] = useState("");
  const [open, setOpen] = useState(false);
  const [active, setActive] = useState(0);
  const [online, setOnline] = useState({ q: "", loading: false, results: [], error: false });
  const boxRef = useRef(null);

  const local = useMemo(() => searchPlaces(query), [query]);
  const results = online.q === query && online.results.length ? [...local, ...online.results] : local;

  useEffect(() => {
    setActive(0);
  }, [query]);

  // Close when clicking outside.
  useEffect(() => {
    const onDown = (e) => {
      if (boxRef.current && !boxRef.current.contains(e.target)) setOpen(false);
    };
    document.addEventListener("pointerdown", onDown);
    return () => document.removeEventListener("pointerdown", onDown);
  }, []);

  const label = (r) => r.names?.[lang] ?? r.names?.en;

  const choose = (r) => {
    if (!r) return;
    setOpen(false);
    setQuery(r.type === "coords" ? `${r.lat.toFixed(5)}, ${r.lon.toFixed(5)}` : label(r));
    onSelect(r);
  };

  const runOnline = async () => {
    const q = query.trim();
    if (q.length < 2) return;
    setOnline({ q: query, loading: true, results: [], error: false });
    try {
      const res = await searchOnline(q, lang);
      setOnline({ q: query, loading: false, results: res, error: false });
    } catch {
      setOnline({ q: query, loading: false, results: [], error: true });
      if (!navigator.onLine) window.dispatchEvent(new Event(OFFLINE_EVENT));
    }
  };

  const onKeyDown = (e) => {
    if (e.key === "ArrowDown") {
      e.preventDefault();
      setOpen(true);
      setActive((i) => Math.min(i + 1, Math.max(results.length - 1, 0)));
    } else if (e.key === "ArrowUp") {
      e.preventDefault();
      setActive((i) => Math.max(i - 1, 0));
    } else if (e.key === "Enter") {
      e.preventDefault();
      if (results[active]) choose(results[active]);
      else runOnline();
    } else if (e.key === "Escape") {
      setOpen(false);
    }
  };

  const typeLabel = { wilaya: t.searchWilaya, commune: t.searchCommune, coords: t.searchCoords, place: t.searchPlace };
  const showPanel = open && query.trim().length > 0;

  return (
    <div ref={boxRef} className="relative w-full" dir={dir}>
      <div className="flex items-center gap-2 rounded-xl border border-track bg-surface px-3 focus-within:border-secondary">
        {slot ? (
          <span
            className={`grid h-5 w-5 shrink-0 place-items-center rounded-full text-[10.5px] font-extrabold ${slot === "A" ? "bg-sun text-on-sun" : "bg-secondary text-on-dark"}`}
            aria-hidden
          >
            {slot}
          </span>
        ) : (
          <Search className="h-4 w-4 shrink-0 text-ink-muted" />
        )}
        <input
          type="search"
          value={query}
          onChange={(e) => {
            setQuery(e.target.value);
            setOpen(true);
          }}
          onFocus={() => setOpen(true)}
          onKeyDown={onKeyDown}
          placeholder={hint}
          aria-label={hint}
          role="combobox"
          aria-expanded={showPanel}
          aria-controls={listId}
          className="h-10 min-w-0 flex-1 bg-transparent text-[13px] font-medium text-ink outline-none placeholder:text-ink-muted [&::-webkit-search-cancel-button]:hidden"
          style={{ outline: "none" }}
        />
        {query && (
          <button
            type="button"
            onClick={() => {
              setQuery("");
              setOpen(false);
            }}
            aria-label={t.searchClear}
            className="grid h-6 w-6 place-items-center rounded-md text-ink-muted hover:bg-sand"
          >
            <X className="h-3.5 w-3.5" />
          </button>
        )}
      </div>

      {showPanel && (
        <div className="mt-1.5 overflow-hidden rounded-xl border border-track bg-surface">
          {results.length > 0 ? (
            <ul id={listId} role="listbox" className="gos-scroll max-h-[320px] overflow-y-auto py-1">
              {results.map((r, i) => {
                const Icon = r.type === "coords" ? Crosshair : r.type === "place" ? Globe : MapPin;
                const sub =
                  r.type === "commune"
                    ? `${t.searchWilaya} ${r.code} · ${wilayaName(r.code, lang)}`
                    : r.type === "wilaya"
                      ? `${t.searchWilaya} ${r.code}`
                      : r.type === "place"
                        ? r.detail
                        : `${r.lat.toFixed(5)}, ${r.lon.toFixed(5)}`;
                return (
                  <li key={`${r.type}-${r.code ?? ""}-${r.lat}-${r.lon}`} role="option" aria-selected={i === active}>
                    <button
                      type="button"
                      onMouseEnter={() => setActive(i)}
                      onClick={() => choose(r)}
                      className={`flex w-full items-center gap-3 px-3 py-2 text-start ${i === active ? "bg-sand" : ""}`}
                    >
                      <span
                        className={`grid h-8 w-8 shrink-0 place-items-center rounded-lg font-mono text-[10.5px] font-extrabold ${
                          r.type === "wilaya" ? "bg-sun text-on-sun" : "border border-track text-secondary"
                        }`}
                      >
                        {r.type === "wilaya" ? r.code : <Icon className="h-4 w-4" />}
                      </span>
                      <span className="min-w-0 flex-1">
                        <span className="block truncate text-[13px] font-semibold text-ink">
                          {r.type === "coords" ? t.searchCoords : label(r)}
                        </span>
                        <span className="block truncate text-[11px] text-ink-muted" dir={r.type === "coords" ? "ltr" : undefined}>
                          {sub}
                        </span>
                      </span>
                      <span className="shrink-0 text-[10.5px] font-semibold text-ink-muted">{typeLabel[r.type]}</span>
                    </button>
                  </li>
                );
              })}
            </ul>
          ) : (
            <p className="px-3 py-3 text-[12px] text-ink-muted">{online.error ? t.searchOnlineError : t.searchNoResults}</p>
          )}
          <button
            type="button"
            onClick={runOnline}
            disabled={online.loading}
            className="flex w-full items-center gap-2 border-t border-track px-3 py-2.5 text-start text-[12px] font-semibold text-secondary hover:bg-sand"
          >
            {online.loading ? <Loader2 className="h-3.5 w-3.5 animate-spin" /> : <Globe className="h-3.5 w-3.5" />}
            {online.loading ? t.searchSearching : t.searchOnline}
          </button>
        </div>
      )}
    </div>
  );
}

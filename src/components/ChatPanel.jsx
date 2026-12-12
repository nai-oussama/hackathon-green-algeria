import { useCallback, useEffect, useRef, useState } from "react";
import { ArrowLeft, Bot, GripHorizontal, History, Loader2, MapPin, Send, Trash2, X } from "lucide-react";
import { askAssistant, simulateBudget } from "../services/api";
import { OFFLINE_EVENT } from "./ConnectionGate";

/* ------------------------------------------------------------------ */
/* Session history: kept in sessionStorage, so it is gone when the tab */
/* is closed. One conversation per analysed place + project.           */
/* ------------------------------------------------------------------ */

const STORE_KEY = "mawred.chat.v1";
const MAX_CONVERSATIONS = 20;

function readStore() {
  try {
    const data = JSON.parse(sessionStorage.getItem(STORE_KEY) || "{}");
    return data && typeof data === "object" ? data : {};
  } catch {
    return {};
  }
}

function writeStore(data) {
  try {
    const entries = Object.entries(data).sort((a, b) => b[1].updated - a[1].updated).slice(0, MAX_CONVERSATIONS);
    sessionStorage.setItem(STORE_KEY, JSON.stringify(Object.fromEntries(entries)));
  } catch {
    /* storage full or blocked: the chat still works, only without history */
  }
}

/* ------------------------------------------------------------------ */
/* Dragging anywhere inside the browser window                          */
/* ------------------------------------------------------------------ */

const MARGIN = 8;

/** Keeps the whole panel visible inside the window. */
function clampPos(pos, panel) {
  if (!pos || !panel) return pos;
  const maxX = Math.max(MARGIN, window.innerWidth - panel.offsetWidth - MARGIN);
  const maxY = Math.max(MARGIN, window.innerHeight - panel.offsetHeight - MARGIN);
  return { x: Math.min(Math.max(MARGIN, pos.x), maxX), y: Math.min(Math.max(MARGIN, pos.y), maxY) };
}

/** Budget simulator figures for the chosen budget (finite numbers only, as the API expects). */
function estimateFacts(budgetDzd, site) {
  if (!budgetDzd || !site.plan?.type) return undefined;
  const sim = simulateBudget(budgetDzd, site.scores, site.plan.type);
  const keys = ["budgetDzd", "capacityMw", "annualGwh", "homesPowered", "jobs", "gasSavedM3", "co2SavedTons", "paybackYears", "landHa", "reforestedHa"];
  return Object.fromEntries(keys.filter((k) => Number.isFinite(sim[k])).map((k) => [k, sim[k]]));
}

/**
 * Assistant about the suggested project. It chats about the analysed place and, when asked, circles on the map
 * other places in Algeria where the same project fits (computed by the backend from live data).
 */
export default function ChatPanel({ t, lang, dir, site, budgetDzd, convKey, onAreas, onClose }) {
  const [messages, setMessages] = useState(() => readStore()[convKey]?.messages ?? []); // {role, content, areas?, error?}
  const [input, setInput] = useState("");
  const [busy, setBusy] = useState(false);
  const [view, setView] = useState("chat"); // chat | history | <conversation key>
  const [store, setStore] = useState(readStore);
  const [pos, setPos] = useState(null); // null = default corner; else {x, y} in px inside the window
  const panelRef = useRef(null);
  const listRef = useRef(null);
  const inputRef = useRef(null);
  const drag = useRef(null);

  useEffect(() => {
    inputRef.current?.focus();
  }, []);

  useEffect(() => {
    listRef.current?.scrollTo({ top: listRef.current.scrollHeight, behavior: "smooth" });
  }, [messages, busy, view]);

  // Save the current conversation for this session.
  const place = String(site.location?.name ?? "");
  const title = String(site.plan?.title ?? "");
  useEffect(() => {
    if (!messages.length) return;
    const data = readStore();
    data[convKey] = {
      place,
      title,
      updated: Date.now(),
      messages: messages.map(({ role, content, areas, error }) => ({ role, content, areas, error })),
    };
    writeStore(data);
    setStore(readStore());
  }, [messages, convKey, place, title]);

  // Keep the panel fully visible when the window is resized.
  useEffect(() => {
    const onResize = () => setPos((p) => clampPos(p, panelRef.current));
    window.addEventListener("resize", onResize);
    return () => window.removeEventListener("resize", onResize);
  }, []);

  const onDragStart = useCallback((e) => {
    if ((e.pointerType === "mouse" && e.button !== 0) || e.target.closest("button")) return;
    const panel = panelRef.current;
    if (!panel) return;
    const r = panel.getBoundingClientRect();
    drag.current = { dx: e.clientX - r.left, dy: e.clientY - r.top };
    e.currentTarget.setPointerCapture(e.pointerId);
    e.preventDefault();
  }, []);

  const onDragMove = useCallback((e) => {
    const d = drag.current;
    if (!d) return;
    setPos(clampPos({ x: e.clientX - d.dx, y: e.clientY - d.dy }, panelRef.current));
  }, []);

  const onDragEnd = useCallback(() => {
    drag.current = null;
  }, []);

  // Arrow keys move the panel too (keyboard access to the drag handle).
  const onHandleKey = (e) => {
    const step = e.shiftKey ? 60 : 20;
    const delta = { ArrowLeft: [-step, 0], ArrowRight: [step, 0], ArrowUp: [0, -step], ArrowDown: [0, step] }[e.key];
    if (!delta) return;
    e.preventDefault();
    const panel = panelRef.current;
    if (!panel) return;
    const r = panel.getBoundingClientRect();
    const cur = pos ?? { x: r.left, y: r.top };
    setPos(clampPos({ x: cur.x + delta[0], y: cur.y + delta[1] }, panel));
  };

  const context = {
    lat: site.lat,
    lon: site.lon,
    place: place.slice(0, 120),
    wilayaCode: site.location?.wilayaCode ?? undefined,
    projectType: site.plan?.type,
    projectTitle: title.slice(0, 200),
    scores: { solar: site.scores.solar, wind: site.scores.wind, water: site.scores.water },
    // The facts already shown in the panel, so the assistant's detailed answers rest on them.
    planSummary: String(site.plan?.rationale ?? "").slice(0, 800) || undefined,
    planSteps: (site.plan?.roadmap ?? []).slice(0, 4).map((r) => `${r.duration ?? ""}: ${r.text}`.slice(0, 300)),
    localFacts: (site.plan?.context ?? []).slice(0, 8).map((c) => String(c.text).slice(0, 300)),
    estimate: estimateFacts(budgetDzd, site),
  };

  const send = async (text) => {
    const content = text.trim().slice(0, 1000);
    if (!content || busy) return;
    const history = [...messages, { role: "user", content }];
    setMessages(history);
    setInput("");
    setBusy(true);
    try {
      const res = await askAssistant({
        lang,
        context,
        // Error notes are local only; the assistant sees the real conversation.
        messages: history
          .filter((m) => !m.error)
          .slice(-12)
          .map(({ role, content: c }) => ({ role, content: c.slice(0, 1000) })),
      });
      setMessages((m) => [...m, { role: "assistant", content: res.reply, areas: res.areas }]);
      if (res.areas.length) onAreas(res.areas);
    } catch (err) {
      if (err?.name === "OfflineError") window.dispatchEvent(new Event(OFFLINE_EVENT));
      const note = err?.reason === "missing" ? t.chatMissing : err?.reason === "busy" ? t.chatBusy : t.chatError;
      setMessages((m) => [...m, { role: "assistant", content: note, error: true }]);
    } finally {
      setBusy(false);
    }
  };

  const clearHistory = () => {
    try {
      sessionStorage.removeItem(STORE_KEY);
    } catch {
      /* ignore */
    }
    setStore({});
    setMessages([]);
    setView("chat");
  };

  const past = Object.entries(store)
    .filter(([k]) => k !== convKey)
    .sort((a, b) => b[1].updated - a[1].updated);
  const readOnly = view !== "chat" && view !== "history";
  const shown = view === "chat" ? messages : (store[view]?.messages ?? []);
  const suggestions = [t.chatSuggestWhy, t.chatSuggestSteps, t.chatSuggestWhere];

  return (
    <section
      ref={panelRef}
      dir={dir}
      aria-label={t.chatTitle}
      style={pos ? { left: pos.x, top: pos.y } : undefined}
      className={`pointer-events-auto fixed z-[1300] flex h-[min(540px,calc(100dvh-24px))] w-[calc(100vw-24px)] flex-col overflow-hidden rounded-xl border-2 border-secondary bg-surface sm:w-[370px] ${
        pos ? "" : "bottom-3 end-3 sm:end-4"
      }`}
    >
      <header
        className="flex cursor-grab touch-none select-none items-center gap-2 border-b border-track bg-primary px-3 py-2.5 text-on-dark active:cursor-grabbing"
        onPointerDown={onDragStart}
        onPointerMove={onDragMove}
        onPointerUp={onDragEnd}
        onPointerCancel={onDragEnd}
      >
        <span
          tabIndex={0}
          role="button"
          aria-label={t.chatDrag}
          title={t.chatDrag}
          onKeyDown={onHandleKey}
          className="grid h-7 w-5 place-items-center rounded text-on-dark/70 focus-visible:outline focus-visible:outline-2 focus-visible:outline-sun"
        >
          <GripHorizontal className="h-4 w-4" aria-hidden />
        </span>
        <Bot className="h-4 w-4 text-sun" aria-hidden />
        <h2 className="min-w-0 flex-1 truncate text-[14px] font-bold">{view === "history" ? t.chatHistory : t.chatTitle}</h2>
        <button
          type="button"
          onClick={() => setView((v) => (v === "chat" ? "history" : "chat"))}
          aria-label={view === "chat" ? t.chatHistory : t.chatBack}
          title={view === "chat" ? t.chatHistory : t.chatBack}
          className="grid h-7 w-7 place-items-center rounded-md hover:bg-secondary"
        >
          {view === "chat" ? <History className="h-4 w-4" /> : <ArrowLeft className="h-4 w-4 rtl:rotate-180" />}
        </button>
        <button type="button" onClick={onClose} aria-label={t.chatClose} title={t.chatClose} className="grid h-7 w-7 place-items-center rounded-md hover:bg-secondary">
          <X className="h-4 w-4" />
        </button>
      </header>

      {view === "history" ? (
        <div className="gos-scroll flex-1 overflow-y-auto px-3.5 py-3">
          <p className="mb-2 text-[12px] text-ink-muted">{t.chatHistoryNote}</p>
          {past.length === 0 ? (
            <p className="rounded-xl border border-line bg-sand px-3 py-2 text-[13px] text-ink-muted">{t.chatHistoryEmpty}</p>
          ) : (
            <ul className="space-y-2">
              {past.map(([k, c]) => (
                <li key={k}>
                  <button
                    type="button"
                    onClick={() => setView(k)}
                    className="w-full rounded-xl border border-track bg-surface px-3 py-2 text-start hover:border-secondary"
                  >
                    <span className="block truncate text-[13px] font-bold text-primary">{c.place || "—"}</span>
                    <span className="block truncate text-[12px] text-ink-muted">{c.title}</span>
                    <span className="mt-0.5 block text-[11.5px] text-ink-muted">
                      {c.messages.filter((m) => m.role === "user").length} {t.chatQuestions}
                    </span>
                  </button>
                </li>
              ))}
            </ul>
          )}
          {Object.keys(store).length > 0 && (
            <button
              type="button"
              onClick={clearHistory}
              className="mt-3 inline-flex items-center gap-1.5 text-[12.5px] font-semibold text-danger hover:underline"
            >
              <Trash2 className="h-3.5 w-3.5" aria-hidden />
              {t.chatClearHistory}
            </button>
          )}
        </div>
      ) : (
        <>
          <p className="truncate border-b border-line bg-mist px-3.5 py-2 text-[12px] font-semibold text-primary">
            {readOnly ? `${t.chatEarlier} · ${store[view]?.place ?? ""}` : title}
          </p>
          <div ref={listRef} className="gos-scroll flex-1 space-y-2.5 overflow-y-auto px-3.5 py-3" aria-live="polite">
            {!readOnly && <p className="rounded-xl border border-line bg-sand px-3 py-2 text-[13px] leading-relaxed text-ink">{t.chatWelcome}</p>}
            {shown.map((m, i) => (
              <div key={i} className={m.role === "user" ? "flex justify-end" : ""}>
                <div
                  className={`max-w-[92%] rounded-xl px-3 py-2 text-[13px] leading-relaxed ${
                    m.role === "user" ? "bg-secondary text-on-dark" : m.error ? "bg-danger/10 text-danger" : "border border-track bg-surface text-ink"
                  }`}
                >
                  <p className="whitespace-pre-line">{m.content}</p>
                  {m.areas?.length > 0 && (
                    <>
                      <ul className="mt-2 space-y-1">
                        {m.areas.map((a) => (
                          <li key={a.wilayaCode} className="flex items-center gap-2 text-[12.5px]">
                            <MapPin className="h-3.5 w-3.5 shrink-0 text-sun-text" aria-hidden />
                            <span className="font-mono text-[11px] font-bold text-ink-muted">{a.wilayaCode}</span>
                            <span className="min-w-0 flex-1 truncate font-semibold">{a.name}</span>
                            <span className="shrink-0 text-[11.5px] text-ink-muted" dir="ltr">
                              {t.chatFit} {a.fit}%
                            </span>
                          </li>
                        ))}
                      </ul>
                      <button
                        type="button"
                        onClick={() => onAreas(m.areas)}
                        className="mt-2 inline-flex items-center gap-1 text-[12px] font-semibold text-secondary hover:underline"
                      >
                        <MapPin className="h-3.5 w-3.5" aria-hidden />
                        {t.chatShowOnMap}
                      </button>
                    </>
                  )}
                </div>
              </div>
            ))}
            {busy && !readOnly && (
              <p className="flex items-center gap-2 text-[12.5px] text-ink-muted" role="status">
                <Loader2 className="h-3.5 w-3.5 animate-spin" aria-hidden />
                {t.chatThinking}
              </p>
            )}
          </div>

          {readOnly ? (
            <div className="border-t border-track px-3 py-2.5">
              <button
                type="button"
                onClick={() => setView("chat")}
                className="inline-flex w-full items-center justify-center gap-2 rounded-xl border border-secondary px-3 py-2 text-[13px] font-bold text-secondary hover:bg-mist"
              >
                <ArrowLeft className="h-4 w-4 rtl:rotate-180" aria-hidden />
                {t.chatBack}
              </button>
            </div>
          ) : (
            <>
              {messages.length === 0 && (
                <div className="flex flex-wrap gap-1.5 border-t border-track px-3.5 py-2.5">
                  {suggestions.map((q) => (
                    <button
                      key={q}
                      type="button"
                      onClick={() => send(q)}
                      className="rounded-lg border border-secondary px-2.5 py-1 text-[12px] font-semibold text-secondary hover:bg-mist"
                    >
                      {q}
                    </button>
                  ))}
                </div>
              )}
              <form
                className="flex items-center gap-2 border-t border-track px-3 py-2.5"
                onSubmit={(e) => {
                  e.preventDefault();
                  send(input);
                }}
              >
                <input
                  ref={inputRef}
                  value={input}
                  onChange={(e) => setInput(e.target.value)}
                  maxLength={1000}
                  placeholder={t.chatPlaceholder}
                  aria-label={t.chatPlaceholder}
                  className="h-10 min-w-0 flex-1 rounded-xl border border-track bg-surface px-3 text-[13px] text-ink focus:border-secondary"
                />
                <button
                  type="submit"
                  disabled={busy || !input.trim()}
                  aria-label={t.chatSend}
                  className="grid h-10 w-10 shrink-0 place-items-center rounded-xl bg-secondary text-on-dark hover:bg-primary disabled:opacity-50"
                >
                  <Send className="h-4 w-4 rtl:-scale-x-100" aria-hidden />
                </button>
              </form>
            </>
          )}
        </>
      )}
    </section>
  );
}

import { useEffect, useRef, useState } from "react";
import { Bot, Loader2, MapPin, Send, X } from "lucide-react";
import { askAssistant } from "../services/api";
import { OFFLINE_EVENT } from "./ConnectionGate";

/**
 * Assistant about the suggested project. It can circle on the map other places in Algeria where the same
 * project fits (computed by the backend from live data). Conversation resets when the analysed site changes.
 */
export default function ChatPanel({ t, lang, dir, site, onAreas, onClose }) {
  const [messages, setMessages] = useState([]); // {role, content, areas?}
  const [input, setInput] = useState("");
  const [busy, setBusy] = useState(false);
  const listRef = useRef(null);
  const inputRef = useRef(null);

  useEffect(() => {
    inputRef.current?.focus();
  }, []);

  useEffect(() => {
    listRef.current?.scrollTo({ top: listRef.current.scrollHeight, behavior: "smooth" });
  }, [messages, busy]);

  const context = {
    lat: site.lat,
    lon: site.lon,
    place: String(site.location?.name ?? "").slice(0, 120),
    wilayaCode: site.location?.wilayaCode ?? undefined,
    projectType: site.plan?.type,
    projectTitle: String(site.plan?.title ?? "").slice(0, 200),
    scores: { solar: site.scores.solar, wind: site.scores.wind, water: site.scores.water },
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
        messages: history.slice(-12).map(({ role, content: c }) => ({ role, content: c.slice(0, 1000) })),
      });
      setMessages((m) => [...m, { role: "assistant", content: res.reply, areas: res.areas }]);
      if (res.areas.length) onAreas(res.areas);
    } catch (err) {
      if (err?.name === "OfflineError") window.dispatchEvent(new Event(OFFLINE_EVENT));
      setMessages((m) => [...m, { role: "assistant", content: t.chatError, error: true }]);
    } finally {
      setBusy(false);
    }
  };

  const suggestions = [t.chatSuggestWhere, t.chatSuggestWhy, t.chatSuggestSteps];

  return (
    <section
      dir={dir}
      aria-label={t.chatTitle}
      className="pointer-events-auto flex h-full w-full flex-col overflow-hidden rounded-xl border border-track bg-surface"
    >
      <header className="flex items-center gap-2 border-b border-track bg-primary px-3.5 py-2.5 text-on-dark">
        <Bot className="h-4 w-4 text-sun" aria-hidden />
        <h2 className="min-w-0 flex-1 truncate text-[14px] font-bold">{t.chatTitle}</h2>
        <button type="button" onClick={onClose} aria-label={t.chatClose} className="grid h-7 w-7 place-items-center rounded-md hover:bg-secondary">
          <X className="h-4 w-4" />
        </button>
      </header>
      <p className="truncate border-b border-track bg-sand px-3.5 py-2 text-[12px] font-semibold text-primary">{site.plan?.title}</p>

      <div ref={listRef} className="gos-scroll flex-1 space-y-2.5 overflow-y-auto px-3.5 py-3" aria-live="polite">
        <p className="rounded-xl bg-sand px-3 py-2 text-[13px] leading-relaxed text-ink">{t.chatWelcome}</p>
        {messages.map((m, i) => (
          <div key={i} className={m.role === "user" ? "flex justify-end" : ""}>
            <div
              className={`max-w-[92%] rounded-xl px-3 py-2 text-[13px] leading-relaxed ${
                m.role === "user" ? "bg-secondary text-on-dark" : m.error ? "bg-danger/10 text-danger" : "border border-track bg-surface text-ink"
              }`}
            >
              <p className="whitespace-pre-line">{m.content}</p>
              {m.areas?.length > 0 && (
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
              )}
            </div>
          </div>
        ))}
        {busy && (
          <p className="flex items-center gap-2 text-[12.5px] text-ink-muted" role="status">
            <Loader2 className="h-3.5 w-3.5 animate-spin" aria-hidden />
            {t.chatThinking}
          </p>
        )}
      </div>

      {messages.length === 0 && (
        <div className="flex flex-wrap gap-1.5 border-t border-track px-3.5 py-2.5">
          {suggestions.map((q) => (
            <button
              key={q}
              type="button"
              onClick={() => send(q)}
              className="rounded-lg border border-secondary px-2.5 py-1 text-[12px] font-semibold text-secondary hover:bg-sand"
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
    </section>
  );
}

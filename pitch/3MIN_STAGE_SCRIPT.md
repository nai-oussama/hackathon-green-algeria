# Algeria GreenOS — 3-Minute Live Pitch & Demo Choreography

**Speaker:** Product & Pitch Lead · **Demo driver:** Frontend Engineer · **Spoken length:** 421 words, about 2:50 at 150 wpm, leaving about 10 s for click latency.

### Pre-stage state (set 10 minutes before)
1. Backend running: `cd backend && ./venv/bin/uvicorn main:app --port 8000`. Check that `http://localhost:8000/health` returns `"status":"ok"`.
2. Frontend running: `npm run dev` → `http://localhost:5173`. Language **EN**, no site selected, Compare **off**, budget at the default **500,000,000 DZD**, target year **2030**.
3. Layers panel open. **Clean energy & agrivoltaics** is ON (default); the other three are OFF.
4. **Warm the cache:** click Adrar, Tizi Ouzou, Biskra and Algiers once, then reload the page. The backend caches each site for 30 minutes, so the live clicks on stage return in milliseconds.
5. Browser zoom 110%, full screen (F11), notifications off, laptop on mains power.

> The numbers below come from live runs on 11 Dec 2026. Scores move with the weather by a few points. **If the screen shows a different number, say the number on the screen.** The engine is live, and that is the point.

---

## 0:00–0:30 · Hook

**[SCREEN ACTION]** App open on the full Algeria map, empty dashboard ("Pick a site to analyse"). The driver does nothing. Let the map breathe.

> "Algeria will build fifteen thousand megawatts of solar by 2035. It will plant almost forty-eight thousand hectares of forest this season. And it is racing to supply hydrogen to Europe. Every one of those decisions starts with the same question: *what should we build, right here?* Today, answering it takes months and a consultant per site. We answer it in one second, for every point in our fifty-eight wilayas. This is Algeria GreenOS."

---

## 0:30–1:15 · Live Map Demo

**[SCREEN ACTION]** Click the **Adrar** quick-jump preset. Wait for the **LIVE SATELLITE DATA** badge. Hover over the **Solar & agrivoltaics** score bar.

> "One click on Adrar. We just pulled live telemetry from Open-Meteo, twenty-year climatology from NASA, and the place name from OpenStreetMap. Solar scores about eighty out of a hundred, one kilometre from Sonelgaz's grid node. The engine recommends a utility solar plant and writes the action plan for Sonelgaz and CEREFE."

**[SCREEN ACTION]** In the **Layers** panel, toggle ON **Green Dam & wildfire risk**. Then click the **Tizi Ouzou** preset.

> "Now the north. This green belt is the Barrage Vert; the red circles are wildfire hotspots. Tizi Ouzou gets a *Forest Shield*: part solar, mostly reforestation. Fire risk reads low today because it rained this week. Feed the same engine an August heatwave and it turns red and triggers a Protection Civile alert. It's live, not a static map."

---

## 1:15–2:05 · AI Scoring, Budget Simulator & Compare Mode

**[SCREEN ACTION]** Click the **Biskra** preset (becomes Site A). Click the **Compare** toggle (amber dot lights up). Click the **Algiers** preset (becomes Site B). Scroll the dashboard to **Site A vs site B**.

> "Compare mode. Biskra against Algiers, three hundred kilometres apart, side by side. Biskra wins solar and fire safety; Algiers wins water. The engine tells us the best use of each: agrivoltaics under the Biskra palms, rooftop solar in the capital."

**[SCREEN ACTION]** Scroll up to **What-if budget simulator**. Drag the **Investment budget** slider to **1,500,000,000 DZD** (fine-tune with the arrow keys). Then drag the **Target year** slider to **2035**.

> "Now money. One and a half billion dinars in Biskra: eleven megawatts, twenty hectares of shaded, irrigated crops, over a hundred and thirty jobs. And the number that matters most: about four point seven million cubic metres of gas a year we no longer burn. That's gas Algeria can export. By 2035: over a hundred and eighty gigawatt-hours and a hundred thousand tonnes of CO₂ avoided."

---

## 2:05–2:40 · 2026 National Impact & Business Model

**[SCREEN ACTION]** Click **AR** in the language switcher. Pause one beat on the right-to-left layout. Then click **Export PDF report** and show the print preview for two seconds. Press **Esc**.

> "In Arabic, right-to-left, for every wilaya directorate. One click exports the report. Scale our maths to the national programme: fifteen gigawatts frees seven billion cubic metres of gas a year, more than two billion dollars of exports. And every score is a published physics formula, not a black box: a ministry engineer can audit each weight. We sell to Sonelgaz, the forest directorate and ANRH through annual licences, and to exporters facing Europe's carbon border tax since January."

---

## 2:40–3:00 · Closing

**[SCREEN ACTION]** Click **EN** to switch back. Zoom the map out to the full country. Hands off the trackpad.

> "Energy, water and forests sit in separate ministries that never see each other's maps. Satellite data is free. Decisions are not. GreenOS turns one into the other, in one second, in three languages, for fifty-eight wilayas. Give us one wilaya to pilot, and in ninety days you'll have a sovereign decision engine. Thank you."

---

## Backup Recovery Line (Wi-Fi lags, about 30 seconds)

**Trigger:** the spinner runs for more than 3 seconds, or the **CACHED DEMO DATA** badge appears.

**[SCREEN ACTION]** The driver does nothing for 5 seconds, then clicks the same preset again. Pre-warmed sites come back from the 30-minute server cache. If the backend itself is down, the frontend silently switches to the in-browser engine and the demo still works.

> "Conference Wi-Fi: our favourite stress test. We built GreenOS for field conditions in Adrar, not for a lab. Every call has a hard timeout. If Open-Meteo is slow, we fall back to NASA climatology, then to an offline profile for each eco-zone. If our server is unreachable, the same engine runs inside the browser, and the badge says honestly which data you're seeing. A planner on a weak 3G link in the Sahara never gets a blank map."

**Then continue** with the next scripted block as if nothing happened. If the screen is fully frozen, switch to the pre-recorded 60-second screen capture on the second laptop and narrate over it with the same lines.

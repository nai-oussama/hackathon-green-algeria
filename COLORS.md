# Color System — Algeria Land-Use Decision Platform

> **For Claude Code:** This file is the single source of truth for colors in this project.
> Always use the CSS variables / Tailwind tokens below. **Never hardcode hex values in components.**
> If a color you need is not here, ask before adding one.

## 1. Concept

The platform analyzes **all** of a location's resources (sun, wind, water, soil, land), not just vegetation.
So the palette is **not all green**:

- A **deep pine / emerald green** base gives a serious, trustworthy, governmental identity.
- **Sun gold** represents energy, the Sahara, and highlights.
- **Water blue** and **earth terracotta** are reserved for their resources (map layers and data).
- A **sand** background, instead of pure white, evokes Algerian land and is easier on the eyes.

---

## 2. Core palette

| Token | Hex | Name (AR) | Role | Use it for |
|---|---|---|---|---|
| `--color-primary` | `#0b4939` | أساسي – الأخضر الصنوبري الداكن | Brand / identity | Top navbar, sidebar, page titles, logo, map popup header, main headings |
| `--color-secondary` | `#1d6d50` | ثانوي – الأخضر الزمردي | Actions | Primary buttons, active tabs, selected items, links, "high score" bars |
| `--color-sun` | `#D9A23B` | الشمس والطاقة | Accent / energy | Solar layer, solar option icons and bars, key highlight badges, logo accent, focus ring. **Background or fill only — never as text on light backgrounds.** |
| `--color-water` | `#2E7DA1` | الماء | Resource: water | Rainfall / aridity layer, water option, water-saved metrics. Fills, icons, chart series |
| `--color-earth` | `#B8643C` | التربة والأرض | Resource: soil and land | Soil layer, land-cover / desertification layer, "low score" bars |
| `--color-bg` | `#FFFFFF` | خلفية بيضاء | App background | Page background, main surfaces |
| `--color-surface` | `#FFFFFF` | سطح | Cards | Cards, panels, modals, inputs (on top of the sand background) |
| `--color-line` | `#E2E6E4` | خط رمادي فاتح | Box border | Thin border of the small boxes inside cards (readings, radar, notes, chat bubbles) |
| `--color-mist` | `#F3F5F4` | رمادي ضبابي | Highlight | Hover and selected states, table headers |
| `--color-track` | `#E6E0CF` | مسار | Neutral fill | Progress-bar tracks, dividers, disabled backgrounds, skeleton loaders |
| `--color-leaf` | `#627B3B` | ورقة | Logo leaf | The leaf of the MAWRED logo (logo only) |
| `--color-leaf-light` | `#6E854E` | ورقة فاتحة | Logo tagline | The tagline of the full logo (logo only) |

### Text colors

| Token | Hex | Use |
|---|---|---|
| `--text-primary` | `#2B2B26` | Body text on sand or white backgrounds |
| `--text-secondary` | `#6B6A5E` | Labels, captions, metadata, units, data-source notes |
| `--text-on-dark` | `#FFFFFF` | Any text on `--color-primary` or `--color-secondary` |
| `--text-on-sun` | `#0b4939` | Any text on `--color-sun` (never use white on gold) |

### Darker text variants (use when the resource color must be TEXT)

The base resource colors are too light for small text on sand. Use these instead:

| Token | Hex | Replaces | Contrast on sand |
|---|---|---|---|
| `--text-sun` | `#7A5A14` | `--color-sun` as text | 5.6 : 1 |
| `--text-water` | `#24617E` | `--color-water` as text | 6.0 : 1 |
| `--text-earth` | `#8F4A2A` | `--color-earth` as text | 5.9 : 1 |

### Status colors

| Token | Hex | Use |
|---|---|---|
| `--color-success` | `#1d6d50` | Same as secondary: "high confidence", approved, positive impact |
| `--color-warning` | `#D9A23B` | Same as sun: "medium confidence", "needs field verification" (with `--text-on-sun` text) |
| `--color-danger` | `#A63D2F` | Red lines and constraints: protected area, fossil water, forbidden option, errors |

---

## 3. Where to use each color in the platform

### Layout and navigation
- **Navbar / sidebar:** background `--color-primary`, text `--text-on-dark`, active item underlined or marked in `--color-sun`.
- **Page background:** `--color-bg`.
- **Cards and panels** (location card, report panel, filters): `--color-surface` with a 1px border in `--color-track`, radius 12px.

### Buttons
- **Primary button** (Analyze location, View full report): background `--color-secondary`, text `--text-on-dark`. Hover: `--color-primary`.
- **Highlight button** (at most one per screen, e.g. "Generate report"): background `--color-sun`, text `--text-on-sun`.
- **Secondary button:** transparent, 1px border `--color-secondary`, text `--color-secondary`.

### Map (Leaflet)
- **Base map:** use a light, muted tile style (e.g. CartoDB Positron) so the data layers stand out.
- **Resource layers:**
  - Solar irradiance → shades of `--color-sun`
  - Wind → `--color-primary` / `--color-secondary` with opacity
  - Rainfall / aridity → shades of `--color-water`
  - Soil / land cover / desertification → shades of `--color-earth`
- **Selected location marker:** fill `--color-sun`, 2px stroke `--color-primary`.
- **Drawn polygon:** stroke `--color-primary` 2px, fill `--color-sun` at 20% opacity.
- **Protected / forbidden zones:** `--color-danger` hatched or at 25% opacity, with a legend entry.

### Suitability heatmap and score scale
Use this **3-step scale from worst to best**. **Do not use red→green**: it can't be told apart by color-blind users.

| Score | Color | Hex |
|---|---|---|
| 0–40 (low) | Earth | `#B8643C` |
| 41–70 (medium) | Sun | `#D9A23B` |
| 71–100 (high) | Emerald green | `#1d6d50` |

For a continuous heatmap, interpolate between these three hex values. Always show a legend.

### Option score bars (location card)
- The bar **fill uses the option's resource color**: solar → sun, agrivoltaics / reforestation → secondary, irrigated agriculture → water, land / soil options → earth.
- **Track:** `--color-track`. **Score number:** `--text-primary`, weight 500.

### Confidence badge
- High → background `--color-secondary`, text `--text-on-dark`
- Medium → background `--color-sun`, text `--text-on-sun`
- Low → background `--color-track`, text `--text-earth`

### Charts and impact metrics (report and dashboard)
| Metric | Color |
|---|---|
| Energy produced (MW / MWh) | `--color-sun` |
| CO₂ avoided | `--color-primary` |
| Water saved | `--color-water` |
| Hectares protected / restored | `--color-secondary` |
| Jobs created | `--color-earth` |

Keep the same color for the same metric everywhere: map, cards, charts, and the AI report.

### AI report
- Report header: background `--color-primary`, text `--text-on-dark`.
- Recommended option: left/right border 4px `--color-sun` (on the reading side; RTL-aware).
- Red-line warnings: background `--color-danger` at 10% opacity, text `--color-danger`.
- Data-source footnotes: `--text-secondary`, 12px.

### Logo
- **Two colors only:** `--color-primary` + `--color-sun`.
- Must also work in single color (all `--color-primary`, or all `--color-bg` on a dark background).

---

## 4. Rules for Claude Code

1. **60 / 30 / 10:** about 60% sand background and white surfaces, 30% primary/secondary, 10% sun gold.
2. **Never put `--color-sun` text on a light background** (contrast is only about 2 : 1). Use `--text-sun` instead.
3. **Never put white text on `--color-sun`.** Use `--text-on-sun`.
4. **Water and earth are for data only** (map layers, charts, resource icons), never for general UI chrome.
5. **At most one gold "highlight" button per screen.**
6. **No red→green scales.** Use the earth → sun → green scale.
7. **Don't rely on color alone:** every score has a number, and every map layer has a legend and labels.
8. The UI is **RTL (Arabic)**: use logical CSS properties (`margin-inline-start`, `border-inline-start`) so accents sit on the correct side.
9. **No gradients, neon, or heavy shadows.** Flat colors, light 1px borders, 12px card radius.

---

## 5. Code

### CSS variables (`src/styles/colors.css`)
```css
:root {
  /* Core */
  --color-primary:   #0b4939;
  --color-secondary: #1d6d50;
  --color-sun:       #D9A23B;
  --color-water:     #2E7DA1;
  --color-earth:     #B8643C;
  --color-bg:        #FFFFFF;
  --color-surface:   #FFFFFF;
  --color-track:     #E6E0CF;
  --color-line:      #E2E6E4;
  --color-mist:      #F3F5F4;
  --color-leaf:      #627B3B;
  --color-leaf-light:#6E854E;

  /* Text */
  --text-primary:    #2B2B26;
  --text-secondary:  #6B6A5E;
  --text-on-dark:    #FFFFFF;
  --text-on-sun:     #0b4939;
  --text-sun:        #7A5A14;
  --text-water:      #24617E;
  --text-earth:      #8F4A2A;

  /* Status */
  --color-success:   #1d6d50;
  --color-warning:   #D9A23B;
  --color-danger:    #A63D2F;

  /* Score scale */
  --score-low:       #B8643C;
  --score-mid:       #D9A23B;
  --score-high:      #1d6d50;
}
```

### Tailwind (`tailwind.config.js`)
```js
module.exports = {
  theme: {
    extend: {
      colors: {
        primary:   '#0b4939',
        secondary: '#1d6d50',
        sun:       { DEFAULT: '#D9A23B', text: '#7A5A14' },
        water:     { DEFAULT: '#2E7DA1', text: '#24617E' },
        earth:     { DEFAULT: '#B8643C', text: '#8F4A2A' },
        sand:      '#FFFFFF',
        track:     '#E6E0CF',
        ink:       { DEFAULT: '#2B2B26', muted: '#6B6A5E' },
        danger:    '#A63D2F',
      },
    },
  },
};
```

### Score → color helper (`src/lib/scoreColor.ts`)
```ts
export function scoreColor(score: number): string {
  if (score <= 40) return '#B8643C'; // low  – earth
  if (score <= 70) return '#D9A23B'; // mid  – sun
  return '#1d6d50';                  // high – green
}
```

### Resource → color map (`src/lib/resourceColors.ts`)
```ts
export const RESOURCE_COLORS = {
  solar:        '#D9A23B',
  wind:         '#1d6d50',
  water:        '#2E7DA1',
  soil:         '#B8643C',
  landCover:    '#B8643C',
  vegetation:   '#1d6d50',
  protected:    '#A63D2F',
} as const;
```

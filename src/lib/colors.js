/**
 * Colours for code that cannot use CSS classes (Leaflet vectors, Recharts, inline SVG).
 * Values are read from the CSS variables in src/styles/colors.css (source: COLORS.md),
 * so no colour is defined here.
 */

const cache = new Map();

/** Resolved value of a CSS custom property, e.g. cssVar("--color-sun"). */
export function cssVar(name) {
  if (!cache.has(name)) {
    const value = getComputedStyle(document.documentElement).getPropertyValue(name).trim();
    if (value) cache.set(name, value);
    return value;
  }
  return cache.get(name);
}

/** Named palette (COLORS.md tokens), resolved lazily from CSS. */
export const palette = {
  get primary() { return cssVar("--color-primary"); },
  get secondary() { return cssVar("--color-secondary"); },
  get sun() { return cssVar("--color-sun"); },
  get water() { return cssVar("--color-water"); },
  get earth() { return cssVar("--color-earth"); },
  get bg() { return cssVar("--color-bg"); },
  get surface() { return cssVar("--color-surface"); },
  get track() { return cssVar("--color-track"); },
  get danger() { return cssVar("--color-danger"); },
  get textPrimary() { return cssVar("--text-primary"); },
  get textSecondary() { return cssVar("--text-secondary"); },
  get textOnDark() { return cssVar("--text-on-dark"); },
  get textOnSun() { return cssVar("--text-on-sun"); },
  get textSun() { return cssVar("--text-sun"); },
};

/** Resource → colour map (COLORS.md §5, resourceColors). */
export const RESOURCE_COLORS = {
  get solar() { return palette.sun; },
  get wind() { return palette.secondary; },
  get water() { return palette.water; },
  get soil() { return palette.earth; },
  get landCover() { return palette.earth; },
  get vegetation() { return palette.secondary; },
  get protected() { return palette.danger; },
};

/** Score → colour on the earth → sun → olive scale (COLORS.md §3, never red → green). */
export function scoreColor(score) {
  if (score <= 40) return cssVar("--score-low");
  if (score <= 70) return cssVar("--score-mid");
  return cssVar("--score-high");
}

/** CSS variable name for a score (for inline styles: `var(--score-…)`). */
export function scoreVar(score) {
  if (score <= 40) return "var(--score-low)";
  if (score <= 70) return "var(--score-mid)";
  return "var(--score-high)";
}

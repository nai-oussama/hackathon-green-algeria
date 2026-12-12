/**
 * The MAWRED / مورد logo, defined in one place. Vector files live in public/brand/:
 *  - variant "full": pin + "مورد" + tagline; "icon": the pin only.
 *  - tone "dark" for light backgrounds; "light" (sand outline and text) for dark backgrounds.
 * The image is never mirrored in right-to-left layouts.
 */
const FILES = {
  "full-dark": "/brand/logo-full.svg",
  "full-light": "/brand/logo-full-light.svg",
  "icon-dark": "/brand/logo-icon.svg",
  "icon-light": "/brand/logo-icon-light.svg",
};
const RATIO = { full: 1245 / 492, icon: 1 }; // width / height of each viewBox

export default function Logo({ variant = "icon", tone = "dark", height = 36, className = "", label = "مورد · MAWRED" }) {
  const width = Math.round(height * RATIO[variant]);
  return (
    <img
      src={FILES[`${variant}-${tone}`]}
      width={width}
      height={height}
      alt={label}
      className={`block shrink-0 ${className}`}
      style={{ direction: "ltr" }}
      draggable={false}
    />
  );
}

import { Leaf } from "lucide-react";

/** The MAWRED logo mark (unchanged graphic): leaf on a sun-gold rounded square. */
export default function Logo({ size = "h-9 w-9", icon = "h-5 w-5" }) {
  return (
    <span className={`grid shrink-0 place-items-center rounded-xl bg-sun text-on-sun ${size}`} aria-hidden>
      <Leaf className={icon} strokeWidth={2.4} />
    </span>
  );
}

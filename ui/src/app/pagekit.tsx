// Shared newsprint chrome for the content pages — masthead, section rules, mana
// pips, tier colours. Token-styled (Tale of the Tape); no component-library deps.
import type { ReactNode } from "react";
import s from "./pages.module.css";
import { tabHref } from "./router";

/** WUBRG mana-pip fills (earthy newsprint inks, not screen-bright). */
export const WUBRG: Record<string, string> = {
  W: "#b08a1a", U: "#0a6c87", B: "#6f5577", R: "#b8331f", G: "#5f7510", C: "#7c6f64",
};

/** Tier → accent colour (good / vermillion / faint), used for score bars + dots. */
export function tierColor(tier: string): string {
  if (tier === "elite") return "var(--good)";
  if (tier === "solid") return "var(--acc)";
  return "var(--faint)";
}

export function Pips({ letters, size = 14 }: { letters: string[]; size?: number }) {
  return (
    <span className={s.pips}>
      {letters.map((l, i) => (
        <i key={i} style={{ width: size, height: size, background: WUBRG[l] ?? WUBRG.C }} />
      ))}
    </span>
  );
}

/** Page header — mono kicker over an Oswald title, optional right-aligned slot. */
export function Masthead({ kicker, title, right }: { kicker: string; title: string; right?: ReactNode }) {
  return (
    <div className={s.masthead}>
      <div>
        <div className={s.kicker}>{kicker}</div>
        <h2 className={s.title}>{title}</h2>
      </div>
      {right && <div className={s.mastheadRight}>{right}</div>}
    </div>
  );
}

/** The 2px-ink underlined section heading shared across the templates. */
export function SectionRule({ title, right }: { title: string; right?: ReactNode }) {
  return (
    <div className={s.sectionRule}>
      <h3 className={s.sectionTitle}>{title}</h3>
      {right && <span className={s.sectionRight}>{right}</span>}
    </div>
  );
}

/** A page that could not load: says what failed and offers a way on (F20).
 *  `missing` is for an address that names nothing, such as a mistyped deck. */
export function LoadFailed({ what, error }: { what: string; error: string }) {
  const missing = /HTTP 404|Unexpected token|not valid JSON/i.test(error);
  return (
    <div className={s.failed} role="alert">
      <h2 className={s.failedTitle}>
        {missing ? `There's no ${what} at this address.` : `The ${what} didn't load.`}
      </h2>
      <p className={s.failedBody}>
        {missing
          ? "The link may be mistyped or out of date. Every deck is listed on the Decks page."
          : "Check your connection and try again."}
      </p>
      <p className={s.failedActions}>
        {!missing && (
          <button type="button" className={s.failedRetry} onClick={() => location.reload()}>
            Try again
          </button>
        )}
        <a href={tabHref("decks")}>← All decks</a>
      </p>
      {!missing && <p className={s.failedDetail}>{error}</p>}
    </div>
  );
}

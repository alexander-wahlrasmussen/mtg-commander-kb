// The Archive's shared pieces: the colour-tinted gold frame (the world's one
// signature form, used at three scales: deck head, Home row seal, the logo), the
// mana pips, and the deck's colour tint.
import type { CSSProperties, ReactNode } from "react";
import a from "./archive.module.css";

const COLOUR_WORD: Record<string, string> = { W: "white", U: "blue", B: "black", R: "red", G: "green", C: "colorless" };

/** The deck's colours as five CSS custom properties (--t1…--t5) the frame's tint
 *  reads, repeating to fill: a mono deck tints one colour, a five-colour deck all five. */
export function tintVars(pips: string[]): CSSProperties {
  const cols = (pips.length ? pips : ["C"]).map((p) => `var(--mana-${p in COLOUR_WORD ? p : "C"})`);
  const out: Record<string, string> = {};
  for (let i = 0; i < 5; i++) out[`--t${i + 1}`] = cols[Math.floor((i * cols.length) / 5)];
  return out as CSSProperties;
}

/** Four small gold corner marks, laid over any positioned frame. */
export function Corners() {
  const mark = (
    <svg viewBox="0 0 16 16" aria-hidden="true">
      <path d="M1 12V4.5Q1 1 4.5 1H12" />
      <path d="M4 9.5V6Q4 4 6 4h3.5" />
    </svg>
  );
  return (
    <>
      <span className={`${a.corner} ${a.cornerTL}`}>{mark}</span>
      <span className={`${a.corner} ${a.cornerTR}`}>{mark}</span>
      <span className={`${a.corner} ${a.cornerBL}`}>{mark}</span>
      <span className={`${a.corner} ${a.cornerBR}`}>{mark}</span>
    </>
  );
}

/** A gold double-rule frame whose field is tinted by the deck's colours. */
export function Frame({ pips, className, children, as: Tag = "div", id }: {
  pips?: string[]; className?: string; children: ReactNode; as?: "div" | "header" | "section"; id?: string;
}) {
  return (
    <Tag id={id} className={`${a.frame} ${pips ? a.tinted : ""} ${className ?? ""}`} style={pips ? tintVars(pips) : undefined}>
      <Corners />
      {children}
    </Tag>
  );
}

/** Colour-identity pips: the colours as players know them, each ringed in gold. */
export function ManaPips({ letters, large }: { letters: string[]; large?: boolean }) {
  return (
    <span className={`${a.pips} ${large ? a.pipsLarge : ""}`} role="img"
          aria-label={letters.map((l) => COLOUR_WORD[l] ?? l).join(", ")}>
      {letters.map((l, i) => <i key={i} data-c={l in COLOUR_WORD ? l : "C"} />)}
    </span>
  );
}

/** "T8" -> 8 (the figure), keeping any lead like ">" for ">T12". */
export function splitTurn(t: string | null | undefined): { lead: string; n: string } | null {
  const m = t?.match(/^(>?)T(\d+)/);
  return m ? { lead: m[1], n: m[2] } : null;
}

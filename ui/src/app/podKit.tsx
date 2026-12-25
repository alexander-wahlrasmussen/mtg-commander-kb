// Shared pieces of the shelf: each deck's dye, its commander's painting, the mana
// symbols, and the turn figures.
import { useState } from "react";
import type { CSSProperties, ReactNode } from "react";
import type { Art } from "./data";
import a from "./pod.module.css";

const COLOUR_WORD: Record<string, string> = { W: "white", U: "blue", B: "black", R: "red", G: "green", C: "colorless" };

/** Each deck's dye: OKLCH hue, strength, and where the face sits across and down the
 *  painting (%), for narrow crops. The colour comes from the commander itself (skin, armour,
 *  clothes, fire), not from the sky or room behind it; two decks may share a colour if their
 *  commanders do. The last number lifts the dye (0.37 to 0.43) for a gold commander, because
 *  gold any darker is brown. A deck that isn't here still works: it falls back to its colour identity. */
const DYE: Record<string, [h: number, c: number, faceX?: number, faceY?: number, l?: number]> = {
  afterlife_insurance: [145, 0.09, 43, 23],
  collateral_damage: [52, 0.075, 42],
  creative_destruction: [172, 0.075, 30],
  croak_and_dagger: [128, 0.065, 58],
  curse_of_the_scarab: [268, 0.055, 42],
  dark_lords_army: [40, 0.115, 50],
  eldrazi_stampede: [284, 0.065, 52],
  exiles_return: [26, 0.12, 42],
  forced_liquidation: [18, 0.115, 34],
  foreign_aid: [86, 0.1, 62, 20, 0.43],
  genome_project: [270, 0.095, 52],
  gold_standard: [74, 0.1, 42, 0, 0.43],
  grand_design: [300, 0.11, 48],
  lightning_war: [240, 0.11, 56],
  lorehold_spirits: [44, 0.07, 50],
  mass_production: [8, 0.085, 56],
  bumbleflower: [132, 0.065, 54],
  radiation_sickness: [338, 0.06, 46],
  replication_crisis: [230, 0.09, 62],
  zero_sum_game: [172, 0.05, 36],
};
const PIP_DYE: Record<string, [h: number, c: number]> = {
  W: [85, 0.06], U: [245, 0.1], B: [305, 0.05], R: [30, 0.12], G: [148, 0.08], C: [80, 0.02],
};

const dyeOf = (slug: string, pips: string[] = []): [number, number, number?, number?, number?] => DYE[slug] ?? PIP_DYE[pips[0]] ?? PIP_DYE.C;

/** Props that dye an element, and everything inside it, in a deck's colour. */
export function dyeProps(slug: string, pips?: string[]): { "data-dye": string; style: CSSProperties } {
  const [h, c, , , l = 0.37] = dyeOf(slug, pips);
  return { "data-dye": "", style: { "--h": h, "--c": c, "--l": l } as CSSProperties };
}

/** Dye the whole interface (header, page, scrollbar, the phone's browser bar) for as long
 *  as a deck page is open. Returns the undo. */
export function dyePage(slug: string, pips?: string[]) {
  const root = document.documentElement;
  const [h, c, , , l = 0.37] = dyeOf(slug, pips);
  const bar = document.querySelector<HTMLMetaElement>('meta[name="theme-color"]');
  const was = bar?.content;
  root.dataset.dye = "";
  root.style.setProperty("--h", String(h));
  root.style.setProperty("--c", String(c));
  root.style.setProperty("--l", String(l));
  if (bar) bar.content = `oklch(0.2 ${(c * 0.5).toFixed(3)} ${h})`;
  return () => {
    delete root.dataset.dye;
    root.style.removeProperty("--h");
    root.style.removeProperty("--c");
    root.style.removeProperty("--l");
    if (bar && was) bar.content = was;
  };
}

/** The commander's painting, filling its parent. Decorative: the commander is always named
 *  beside it. If it can't load, the box shows its dye. */
export function Painting({ slug, art, eager }: { slug: string; art?: Art | null; eager?: boolean }) {
  const [failed, setFailed] = useState(false);
  if (!art || failed) return null;
  return (
    <img className={a.painting} src={art.src} alt="" width={626} height={457}
         loading={eager ? "eager" : "lazy"} decoding="async" onError={() => setFailed(true)}
         style={{ objectPosition: `${DYE[slug]?.[2] ?? 50}% ${DYE[slug]?.[3] ?? 20}%`,
                  transformOrigin: DYE[slug]?.[3] === 0 ? "50% 0%" : undefined }} />
  );
}

/** Who painted what is on screen. */
export function ArtCredit({ arts }: { arts: (Art | null | undefined)[] }) {
  const names = [...new Set(arts.flatMap((x) => (x ? [x.artist] : [])))].sort((x, y) => x.localeCompare(y));
  if (!names.length) return null;
  return <p className={a.credit}>Commander art by {names.join(", ")}, via Scryfall. © Wizards of the Coast.</p>;
}

/** Colour identity as Magic's own mana symbols. */
export function ManaPips({ letters, large }: { letters: string[]; large?: boolean }) {
  return (
    <span className={`${a.pips} ${large ? a.pipsLarge : ""}`} role="img"
          aria-label={letters.map((l) => COLOUR_WORD[l] ?? l).join(", ")}>
      {letters.map((l, i) => (
        <img key={i} data-c={l} src={`https://svgs.scryfall.io/card-symbols/${l}.svg`} alt="" width={20} height={20} />
      ))}
    </span>
  );
}

const symbolName = (s: string) =>
  COLOUR_WORD[s] ? `${COLOUR_WORD[s]} mana` : s === "T" ? "tap" : s === "E" ? "energy" : /^\d+$/.test(s) ? `${s} mana` : s;

/** Rules text with its mana codes ("{2}{G}", "{T}") drawn as Magic's symbols. */
export function mana(text: string): ReactNode {
  if (!text.includes("{")) return text;
  return text.split(/\{([0-9]{1,2}|[WUBRGCXTES](?:\/[WUBRGP])?)\}/).map((part, i) => (i % 2
    ? <img key={i} className={a.sym} src={`https://svgs.scryfall.io/card-symbols/${part.replace("/", "")}.svg`}
           alt={symbolName(part)} width={18} height={18} />
    : part));
}

/** "T8" -> 8 (the figure), keeping any lead like ">" for ">T12". */
export function splitTurn(t: string | null | undefined): { lead: string; n: string } | null {
  const m = t?.match(/^(>?)T(\d+)/);
  return m ? { lead: m[1], n: m[2] } : null;
}

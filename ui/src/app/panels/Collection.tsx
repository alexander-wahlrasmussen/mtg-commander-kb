import { useMemo, useState } from "react";
import { getCollection } from "../data";
import type { CollectionCard, CollectionData } from "../data";
import { usePageData } from "../hooks";
import { LoadFailed, Masthead } from "../pagekit";
import { ManaPips } from "../podKit";
import s from "../pages.module.css";

const COLOR_LABELS: Record<string, string> = { W: "White", U: "Blue", B: "Black", R: "Red", G: "Green", C: "Colorless", M: "Multicolor" };
const COLOR_ORDER = ["W", "U", "B", "R", "G", "M", "C"];
const ROLES: Record<string, string> = {
  ramp: "Ramp", draw: "Draw", removal: "Removal", wipe: "Wipes", prot: "Protect", recur: "Recur", tutor: "Tutors", fin: "Finish",
};
const PAGE = 240;

/** A colour as its mana symbol; "multicolor" has none, so it gets all five. */
const ColourMark = ({ c }: { c: string }) => (c === "M" ? <i className={s.multi} /> : <ManaPips letters={[c]} />);
/** "{2}{W/U}" -> ["2", "WU"], the names of Scryfall's symbol files. */
const costOf = (cost: string) => (cost.match(/\{[^}]+\}/g) ?? []).map((x) => x.replace(/[{}/]/g, ""));

export function Collection() {
  const { data, error } = usePageData<CollectionData>(getCollection);
  const [color, setColor] = useState<string | null>(null);
  const [role, setRole] = useState<string | null>(null);
  const [rarity, setRarity] = useState<string | null>(null);
  const [limit, setLimit] = useState(PAGE);

  const shown = useMemo(() => {
    if (!data) return [];
    return data.cards.filter(
      (c) => (!color || c.color === color) && (!role || c.role === role) && (!rarity || c.rarity === rarity),
    );
  }, [data, color, role, rarity]);

  if (error) return <LoadFailed what="collection" error={error} />;
  if (!data) return <div className={s.loading}>Loading…</div>;

  const toggle = <T,>(cur: T | null, v: T, set: (x: T | null) => void) => {
    set(cur === v ? null : v);
    setLimit(PAGE);
  };
  const colorKeys = COLOR_ORDER.filter((k) => data.facets.color[k]);
  const roleKeys = Object.keys(ROLES).filter((k) => data.facets.role[k]);
  const rarityKeys = ["Common", "Uncommon", "Rare", "Mythic"].filter((k) => data.facets.rarity[k]);

  return (
    <div className={s.page}>
      <Masthead title="Collection" sub={`${data.count.toLocaleString()} different cards`} />
      <div className={s.colLayout}>
        <aside className={s.filters}>
          <div>
            <h2 className={s.subHead}>Color</h2>
            {colorKeys.map((k) => (
              <button key={k} type="button" className={s.filterRow} aria-pressed={color === k} onClick={() => toggle(color, k, setColor)}>
                <ColourMark c={k} />
                {COLOR_LABELS[k] ?? k}
                <span className={s.count}>{data.facets.color[k]}</span>
              </button>
            ))}
          </div>
          {roleKeys.length > 0 && (
            <div>
              <h2 className={s.subHead}>Role</h2>
              {roleKeys.map((k) => (
                <button key={k} type="button" className={s.filterRow} aria-pressed={role === k} onClick={() => toggle(role, k, setRole)}>
                  {ROLES[k]}
                  <span className={s.count}>{data.facets.role[k]}</span>
                </button>
              ))}
            </div>
          )}
          {rarityKeys.length > 0 && (
            <div>
              <h2 className={s.subHead}>Rarity</h2>
              {rarityKeys.map((k) => (
                <button key={k} type="button" className={s.filterRow} aria-pressed={rarity === k} onClick={() => toggle(rarity, k, setRarity)}>
                  {k}
                  <span className={s.count}>{data.facets.rarity[k]}</span>
                </button>
              ))}
            </div>
          )}
        </aside>

        <div>
          <div className={s.colToolbar}>
            <span>
              {[color && COLOR_LABELS[color], role && ROLES[role], rarity].filter(Boolean).join(", ") || "Every card"}
            </span>
            <span className={s.count}>{shown.length.toLocaleString()} of {data.count.toLocaleString()}</span>
          </div>
          <div className={s.cardGrid}>
            {shown.slice(0, limit).map((c: CollectionCard, i) => (
              <div key={i} className={s.card}>
                <ColourMark c={c.color} />
                <span>
                  <span className={s.cardName}>{c.name}</span>
                  {c.qty > 1 && <span className={s.cardQty}> ×{c.qty}</span>}
                </span>
                {c.cost ? <ManaPips letters={costOf(c.cost)} /> : <span />}
                <span className={s.cardMeta}>{[ROLES[c.role], c.set].filter(Boolean).join(" · ")}</span>
              </div>
            ))}
          </div>
          {shown.length > limit && (
            <div className={s.more}>
              <button type="button" className={s.linkBtn} onClick={() => setLimit(limit + PAGE)}>
                Show {Math.min(PAGE, shown.length - limit)} more of {shown.length - limit}
              </button>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}

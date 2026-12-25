import { useMemo, useState } from "react";
import { CATEGORICAL } from "../../components";
import { getAutobrew } from "../data";
import type { AutobrewData, AutobrewRow } from "../data";
import { usePageData } from "../hooks";
import { Bar, Caret, LoadFailed, Masthead } from "../pagekit";
import { ManaPips } from "../podKit";
import s from "../pages.module.css";

// Combo types keep one chart colour each. Keyed by auto_brewer's _combo_category labels;
// the fallback grey covers "Infinite loop" / "Combo engine".
const TYPES = ["Instant win", "Infinite damage", "Infinite drain", "Infinite mill", "Infinite tokens", "Infinite mana", "Infinite draw"];
const typeColor = (t: string | null) => CATEGORICAL[TYPES.indexOf(t ?? "")] ?? "var(--text-3)";

// Composite axis caps (auto_brewer.composite weights) — so each bar reads
// against the points it could have contributed, not the total.
const AXIS_META: Record<string, { label: string; max: number }> = {
  keepable: { label: "Keepable", max: 20 },
  flow: { label: "Flow", max: 15 },
  colors: { label: "Colors", max: 10 },
  ramp: { label: "Ramp", max: 10 },
  draw: { label: "Draw", max: 10 },
  assembly: { label: "Assembly", max: 25 },
  combo_depth: { label: "Combo depth", max: 10 },
};
const AXIS_ORDER = ["assembly", "combo_depth", "keepable", "flow", "colors", "ramp", "draw"];

const COLORS: [string, string][] = [["W", "White"], ["U", "Blue"], ["B", "Black"], ["R", "Red"], ["G", "Green"], ["C", "Colorless"]];
const PAGE = 40;
const num = (v: number | null, suffix = "") => (v == null ? "—" : `${v}${suffix}`);

export function AutoBrewer() {
  const { data, error } = usePageData<AutobrewData>(getAutobrew);
  const [query, setQuery] = useState("");
  const [color, setColor] = useState<string | null>(null);
  const [type, setType] = useState<string | null>(null);
  const [combosOnly, setCombosOnly] = useState(false);
  const [limit, setLimit] = useState(PAGE);
  const [open, setOpen] = useState<Set<number>>(new Set());

  const typeCounts = useMemo(() => {
    const c: Record<string, number> = {};
    data?.rows.forEach((r) => r.comboType && (c[r.comboType] = (c[r.comboType] ?? 0) + 1));
    return c;
  }, [data]);

  const shown = useMemo(() => {
    if (!data) return [];
    const q = query.trim().toLowerCase();
    return data.rows.filter(
      (r) =>
        (!q || r.commander.toLowerCase().includes(q) || r.playstyle.toLowerCase().includes(q)) &&
        (!color || r.colors.includes(color)) &&
        (!type || r.comboType === type) &&
        (!combosOnly || r.combosOwned > 0),
    );
  }, [data, query, color, type, combosOnly]);

  if (error) return <LoadFailed what="leaderboard" error={error} />;
  if (!data) return <div className={s.loading}>Loading…</div>;

  const reset = () => {
    setLimit(PAGE);
    setOpen(new Set());
  };
  const toggleColor = (c: string) => {
    setColor(color === c ? null : c);
    reset();
  };
  const toggleType = (t: string) => {
    setType(type === t ? null : t);
    reset();
  };
  const toggleOpen = (rank: number) => {
    const next = new Set(open);
    if (next.has(rank)) next.delete(rank);
    else next.add(rank);
    setOpen(next);
  };
  const typeKeys = TYPES.filter((t) => typeCounts[t]);

  return (
    <div className={s.page}>
      <Masthead
        title="Auto-brewer"
        sub={`${data.candidates} owned commanders, screened ${data.generated}`}
      />

      <p className={s.lede}>
        Every owned commander candidate, brewed a template 99 from the collection and screened by{" "}
        <code>auto_brewer.py</code>. The machine proposes; a human vets. <strong>These are screening
        numbers, not kill windows</strong>: <em>Assembly</em> is P(combo pieces <em>seen</em> by turn
        10), never a turn a game ends. A winner here still has to graduate through a hand-written
        proposal and a real clock lab. Combo <em>type</em> is Commander Spellbook's own produced-feature
        classification; <em>playstyle</em> is the brew's oracle-text themes.
      </p>

      <div className={s.abFilters}>
        <div className={s.abToolbar}>
          <input
            type="search"
            className={s.search}
            aria-label="Search by commander or playstyle"
            placeholder="Commander or playstyle"
            value={query}
            onChange={(e) => {
              setQuery(e.target.value);
              reset();
            }}
          />
          <span className={s.manaBtns}>
            {COLORS.map(([c, word]) => (
              <button key={c} type="button" className={s.manaBtn} aria-label={word} aria-pressed={color === c}
                      data-off={(color && color !== c) || undefined} onClick={() => toggleColor(c)}>
                <ManaPips letters={[c]} large />
              </button>
            ))}
          </span>
          <button
            type="button"
            className={s.pickBtn}
            aria-pressed={combosOnly}
            onClick={() => {
              setCombosOnly(!combosOnly);
              reset();
            }}
          >
            Owns a full combo
          </button>
          <span className={s.count}>{shown.length} of {data.candidates}</span>
        </div>

        {typeKeys.length > 0 && (
          <div className={s.pickRow}>
            {typeKeys.map((t) => (
              <button key={t} type="button" className={s.pickBtn} aria-pressed={type === t} onClick={() => toggleType(t)}>
                <i className={s.dot} style={{ background: typeColor(t) }} />
                {t} <small>{typeCounts[t]}</small>
              </button>
            ))}
          </div>
        )}
      </div>

      <div>
        {shown.slice(0, limit).map((r) => (
          <Row key={r.rank} r={r} open={open.has(r.rank)} onToggle={() => toggleOpen(r.rank)} />
        ))}
      </div>

      {shown.length > limit && (
        <div className={s.more}>
          <button className={s.linkBtn} onClick={() => setLimit(limit + PAGE)}>
            Show {Math.min(PAGE, shown.length - limit)} more of {shown.length - limit}
          </button>
        </div>
      )}

      <p className={s.foot}>
        SCREEN axes (points toward the 0–100 composite): Assembly 25 · Combo depth 10 · Keepable 20 ·
        Flow 15 · Colors 10 · Ramp 10 · Draw 10. The combo axis is deliberately heavy: this pod's bar
        is a proven kill package, not raw value. Reskins resolve automatically; proxies count as owned;
        cross-deck contention is not enforced here, so run <code>availability_check.py</code> before
        building anything.
      </p>
    </div>
  );
}

function Row({ r, open, onToggle }: { r: AutobrewRow; open: boolean; onToggle: () => void }) {
  const figs: [string, string][] = [
    ["Pool", `${r.pool}`],
    ["Keepable", num(r.keepable, "%")],
    ["Dead turns", num(r.deadTurns)],
    ["Colors by T4", num(r.colorsT4, "%")],
    ["Ramp / draw", `${r.ramp ?? "—"} / ${r.draw ?? "—"}`],
    ["Combos one card away", `${r.combosOneAway}`],
    ...(r.combosGated > 0 ? [["Template-gated", `${r.combosGated}`] as [string, string]] : []),
    ...(r.gc.length > 0 ? [["Game Changers", `${r.gc.length}`] as [string, string]] : []),
  ];
  return (
    <div className={s.abRow}>
      <button type="button" className={s.abHead} aria-expanded={open} onClick={onToggle}>
        <span className={s.abRank}>{r.rank}</span>
        <span className={s.meter}>
          <span className={s.comp}>{r.score ?? "—"}</span>
          <Bar value={r.score ?? 0} />
        </span>
        <span>
          <span className={s.deckName}>{r.commander}</span>
          <span className={s.deckSub}>{r.playstyle}</span>
        </span>
        <span className={s.abWide}><ManaPips letters={r.colors} /></span>
        <span className={`${s.tag} ${s.abType}`}>
          {r.comboType ? <><i style={{ background: typeColor(r.comboType) }} />{r.comboType}</> : "no 2-card combo"}
        </span>
        <span className={`${s.abQuick} ${s.abWide}`}><b>{num(r.assemblyT10, "%")}</b> seen by T10</span>
        <span className={`${s.abQuick} ${s.abWide}`}>
          <b>{r.combosOwned}</b> combo{r.combosOwned === 1 ? "" : "s"}
        </span>
        <Caret />
      </button>

      {open && (
        <div className={s.abDetail}>
          {r.playstyleGloss && <p>{r.playstyleGloss}.</p>}

          {r.combo ? (
            <div>
              <h2 className={s.subHead}>
                Headline combo{r.combo.popularity > 0 && `, in ${r.combo.popularity.toLocaleString()} Commander Spellbook decks`}
              </h2>
              <div className={s.combo}>
                {r.combo.pieces.join(" + ")} <span>makes {r.combo.produces.join(", ").toLowerCase()}</span>
              </div>
            </div>
          ) : (
            r.combosOwned > 0 && (
              <p>
                {r.combosOwned} owned combo{r.combosOwned === 1 ? "" : "s"} in Commander Spellbook, but
                the seeded package didn't reconstruct a headline (an off-colour or land piece). Inspect
                it with <code>auto_brewer.py brew "{r.commander}"</code>.
              </p>
            )
          )}

          <dl className={s.figs}>
            {figs.map(([label, value]) => (
              <div key={label}><dt>{label}</dt><dd>{value}</dd></div>
            ))}
          </dl>

          {Object.keys(r.axes).length > 0 && (
            <div>
              <h2 className={s.subHead}>Where the score comes from</h2>
              <div className={s.axes}>
                {AXIS_ORDER.filter((k) => k in r.axes).map((k) => (
                  <div key={k} className={s.axis}>
                    <span>{AXIS_META[k].label}</span>
                    <Bar value={(r.axes[k] / AXIS_META[k].max) * 100} />
                    <span><b>{r.axes[k]}</b>/{AXIS_META[k].max}</span>
                  </div>
                ))}
              </div>
            </div>
          )}

          {r.package.length > 0 && (
            <div>
              <h2 className={s.subHead}>Seeded combo package, {r.package.length} cards</h2>
              <p>{r.package.join(", ")}</p>
            </div>
          )}
        </div>
      )}
    </div>
  );
}

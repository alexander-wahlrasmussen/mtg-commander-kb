import { getTierList } from "../data";
import type { Art, TierListData, TierRow } from "../data";
import { usePageData } from "../hooks";
import { Bar, DeckThumb, LoadFailed, Masthead, useRosterDecks } from "../pagekit";
import { ArtCredit } from "../podKit";
import s from "../pages.module.css";

// The tiers are an order, so they step down one hue: [tile, letter on it].
const TIER: Record<string, [string, string]> = {
  S: ["oklch(0.88 0.09 168)", "var(--ground)"],
  A: ["oklch(0.75 0.10 168)", "var(--ground)"],
  B: ["oklch(0.62 0.09 168)", "var(--ground)"],
  C: ["oklch(0.46 0.06 168)", "var(--text)"],
  D: ["oklch(0.34 0.03 168)", "var(--text)"],
};

function Axis({ value }: { value: number | null }) {
  if (value == null) return <span className={s.quiet}>—</span>;
  return (
    <span className={s.meter}>
      <span>{value}%</span>
      <Bar value={value} color="var(--text-3)" />
    </span>
  );
}

export function TierList() {
  const { data, error } = usePageData<TierListData>(getTierList);
  const decks = useRosterDecks();
  if (error) return <LoadFailed what="tier list" error={error} />;
  if (!data) return <div className={s.loading}>Loading…</div>;

  const w = data.weights;
  const arts = Object.fromEntries((decks ?? []).map((d) => [d.slug, d.art]));
  const byTier = data.tiers
    .map((t) => ({ tier: t, rows: data.rows.filter((r) => r.tier === t) }))
    .filter((g) => g.rows.length);

  return (
    <div className={s.page}>
      <Masthead title="Tier list" sub={`Power ranking, ${data.version}`} />

      <p className={s.lede}>
        Ranked by the three convergent <strong>outcome</strong> oracles, not the build score.
        Composite ={" "}
        <strong>
          anti‑pod&nbsp;{w.antipod}, interaction&nbsp;{w.inter}, self‑meta&nbsp;{w.self}
        </strong>
        . The Conversion Check <code>(cc)</code> is shown for contrast only: note how the 19/20
        builds scatter down the board (<em>score ⊥ winning</em>).
      </p>

      <div className={s.tableWrap}>
      <table className={s.deckTable}>
        <thead>
          <tr>
            <th style={{ width: 150 }}>Comp</th>
            <th>Deck</th>
            <th style={{ width: 150 }}>Anti-pod</th>
            <th style={{ width: 150 }}>Interaction</th>
            <th style={{ width: 150 }}>Self-meta</th>
            <th className={s.mid}>cc</th>
            <th>Clock</th>
          </tr>
        </thead>
        <tbody>
          {byTier.map((g) => (
            <TierGroup key={g.tier} tier={g.tier} rows={g.rows} arts={arts} />
          ))}
        </tbody>
      </table>
      </div>

      <p className={s.foot}>
        Anti-pod = P(beat the T6-7 combo pod). Interaction / Self-meta = the same mirror bar at two
        fidelities (interaction adds the answer-trading tax). Read tiers and big gaps, not single
        Comp points: every axis is a goldfish ceiling with soft priors.
      </p>
      <ArtCredit arts={data.rows.map((r) => arts[r.slug])} />
    </div>
  );
}

function TierGroup({ tier, rows, arts }: { tier: string; rows: TierRow[]; arts: Record<string, Art | null> }) {
  const [tile, letter] = TIER[tier] ?? TIER.D;
  return (
    <>
      <tr className={s.tierBand}>
        <td colSpan={7}>
          <span className={s.tierLetter} style={{ background: tile, color: letter }}>{tier}</span>
          <span className={s.tierCount}>{rows.length} deck{rows.length === 1 ? "" : "s"}</span>
        </td>
      </tr>
      {rows.map((r) => (
        <tr key={r.slug}>
          <td className={s.axisCell}>
            <span className={s.meter}>
              <span className={s.comp}>{r.comp}</span>
              <Bar value={r.comp} color={tile} />
            </span>
          </td>
          <td>
            <span className={s.deckCell}>
              <DeckThumb slug={r.slug} art={arts[r.slug]} />
              <span className={s.deckName}>{r.name}</span>
            </span>
          </td>
          <td className={s.axisCell}><Axis value={r.anti} /></td>
          <td className={s.axisCell}><Axis value={r.inter} /></td>
          <td className={s.axisCell}><Axis value={r.self} /></td>
          <td className={s.mid}>{r.cc ?? "—"}</td>
          <td className={s.clockCell}>{r.decap} / {r.table}</td>
        </tr>
      ))}
    </>
  );
}

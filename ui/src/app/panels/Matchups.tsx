// Matchups — the deck × measured-opponent matrix (Backlog #13 Phase 3). Each cell
// races a roster deck against ONE deck of his measured stable via pg.simulate_vs
// (per-opponent attempt curves from the opponent labs), so the per-opponent SPREAD
// is visible — the headline the weighted blend hides: H&K is the stomp threat, and
// a deck's H&K column can sit 20-45pp below its Acererak column.
import { useState } from "react";
import { SegmentedControl, Slider, Badge, Card, Heatmap } from "../../components";
import { getMatchup, mode } from "../data";
import type { MatchupData } from "../data";
import { useDebouncedData, kfmt } from "../hooks";
import L from "../App.module.css";
import { LoadFailed } from "../pagekit";
import s from "../pages.module.css";

const strictOpts = [
  { value: "decap", label: "decap" },
  { value: "table", label: "table" },
];

export function Matchups() {
  const [strict, setStrict] = useState("decap");
  const [trials, setTrials] = useState(12000);

  const { data, status, error } = useDebouncedData<MatchupData>(
    () => getMatchup({ strict: strict === "table", trials }),
    [strict, trials],
    (d) => `${d.rows.length} decks × ${d.opponents.length} opponents · ${kfmt(d.params.trials)} trials`,
  );

  const cols = data ? [...data.opponents.map((o) => `${o.label} ${o.med}`), "Blend"] : [];
  const rows = data
    ? data.rows.map((r) => ({
        label: r.name,
        cells: [
          ...data.opponents.map((o) => ({ value: r.per[o.key] - 50, text: `${r.per[o.key]}` })),
          { value: r.blend - 50, text: `${r.blend}` },
        ],
      }))
    : [];

  return (
    <div>
      <div className={L.controls}>
        <SegmentedControl aria-label="win condition" options={strictOpts} value={strict} onChange={setStrict} />
        {!mode.static && <Slider label="Trials" value={trials} min={2000} max={40000} step={2000} display={kfmt(trials)} onChange={setTrials} />}
        <div className={L.statusRight}>
          <Badge variant={status.variant}>{status.text}</Badge>
        </div>
      </div>

      {!data &&
        (error ? <LoadFailed what="matchup table" error={error} /> : <div className={s.loading}>Running the matchups…</div>)}
      {data && (
        <div className={L.stack}>
          <Card
            title="Who beats whom"
            hint="win chance, %. Blue is favoured, red is not, grey is close to a coin flip"
          >
            <Heatmap rows={rows} cols={cols} rowHeight={32} />
          </Card>

          <Card title="The stable" hint="attempt curves measured per opponent (opp_*_lab); weights are how often he brings each">
            <div className={s.stable}>
              {data.opponents.map((o) => (
                <div key={o.key} className={s.stableRow}>
                  <strong>{o.name}</strong>
                  <span>weight {Math.round(o.weight * 100)}%</span>
                  <span>{o.med}</span>
                  <span>{o.note}</span>
                </div>
              ))}
            </div>
          </Card>

          <p className={s.foot}>
            <strong>Read the spread, not the blend</strong> — the rotation-weighted blend hides the
            stomp deck: pick your deck for the opponent he actually brings, and mind the H&K column.
            Opponent clocks are PROXY reconstructions (never citation-grade); the Ur-Dragon column is
            his <em>unblocked</em> goldfish ceiling — the defended, fair-game matchup inverts toward
            grind/wrath decks (vs_dragon_roster_lab owns that axis). Acererak's curve is a floor.
          </p>
        </div>
      )}
    </div>
  );
}

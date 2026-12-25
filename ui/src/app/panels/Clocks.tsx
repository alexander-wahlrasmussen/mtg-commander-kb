import { useEffect, useState } from "react";
import { SegmentedControl, Card, Chip, LineChart, useColourSlots } from "../../components";
import { getClocks } from "../data";
import type { ClocksData } from "../data";
import { track } from "../inflight";
import L from "../App.module.css";
import { LoadFailed } from "../pagekit";
import s from "../pages.module.css";

const whichOpts = [
  { value: "decap", label: "decap" },
  { value: "table", label: "table" },
];
const DEFAULT_SEL = ["radiation_sickness", "genome_project", "replication_crisis", "grand_design"];

export function Clocks() {
  const [data, setData] = useState<ClocksData | null>(null);
  const [which, setWhich] = useState<"decap" | "table">("decap");
  const [error, setError] = useState<string | null>(null);
  const { colourOf, toggle, full } = useColourSlots(DEFAULT_SEL);

  useEffect(() => {
    track(getClocks()).then(setData).catch((e) => setError((e as Error).message));
  }, []);

  if (error) return <LoadFailed what="kill clocks" error={error} />;
  if (!data) return <div className={s.loading}>Loading…</div>;

  const series = data.decks
    .filter((d) => colourOf(d.slug))
    .map((d) => ({
      name: d.name,
      color: colourOf(d.slug),
      points: d.grid.map((g, j) => ({ x: g, y: (which === "decap" ? d.decap : d.table)[j] })),
    }));

  return (
    <div>
      <div className={L.controls}>
        <SegmentedControl
          aria-label="curve"
          options={whichOpts}
          value={which}
          onChange={(v) => setWhich(v as "decap" | "table")}
        />
        <div className={L.chips}>
          {data.decks.map((d) => (
            <Chip
              key={d.slug}
              label={d.name}
              active={!!colourOf(d.slug)}
              color={colourOf(d.slug)}
              disabled={full && !colourOf(d.slug)}
              onClick={() => toggle(d.slug)}
            />
          ))}
        </div>
      </div>
      <Card title="Clock curves" hint={`chance of ${which === "decap" ? "killing one player" : "killing the table"} by each turn; up to 8 decks at once`}>
        <LineChart height={520} series={series} xLabel="turn" yLabel={`${which === "decap" ? "one player" : "table"} dead by then, %`} unit="%" refLineY={50} />
      </Card>
    </div>
  );
}

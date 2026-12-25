import { useState } from "react";
import type { PointerEvent } from "react";
import { useElementWidth } from "./useElementWidth";
import { CATEGORICAL, useColourSlots } from "./palette";
import styles from "./Chart.module.css";

export interface LinePoint {
  x: number;
  y: number;
}
export interface LineSeries {
  name: string;
  /** Defaults to the chart palette, in order. Ignored when there are more series than
   *  colours: then the lines are grey and the legend picks them out. */
  color?: string;
  points: LinePoint[];
}
export interface LineChartProps {
  series: LineSeries[];
  height?: number;
  xLabel?: string;
  yLabel?: string;
  yMax?: number;
  /** Explicit x tick positions; defaults to the union of series x's. */
  xTicks?: number[];
  /** Dotted horizontal reference line (e.g. the 50% mark). */
  refLineY?: number;
  unit?: string;
}

/** Multi-series line chart with a crosshair read-out and a legend (clock curves, sweeps). */
export function LineChart({
  series,
  height = 360,
  xLabel,
  yLabel,
  yMax = 100,
  xTicks,
  refLineY,
  unit = "",
}: LineChartProps) {
  const [ref, width] = useElementWidth<HTMLDivElement>();
  const many = series.length > CATEGORICAL.length;
  const picks = useColourSlots(series.slice(0, 3).map((s) => s.name));
  const [hot, setHot] = useState<string | null>(null);
  const [at, setAt] = useState<number | null>(null);

  const m = { left: 50, right: 16, top: 10, bottom: 44 };
  const pw = Math.max(10, width - m.left - m.right);
  const ph = height - m.top - m.bottom;

  const allX = series.flatMap((s) => s.points.map((p) => p.x));
  const xMin = allX.length ? Math.min(...allX) : 0;
  const xMax = allX.length ? Math.max(...allX) : 1;
  const everyX = Array.from(new Set(allX)).sort((a, b) => a - b);
  const xs = xTicks ?? everyX;
  const px = (v: number) => m.left + ((v - xMin) / (xMax - xMin || 1)) * pw;
  const py = (v: number) => m.top + ph - (v / yMax) * ph;
  const yTicks = [0, 0.25, 0.5, 0.75, 1].map((f) => f * yMax);

  const drawn = series.map((s, i) => ({
    ...s,
    colour: many ? picks.colourOf(s.name) : s.color ?? CATEGORICAL[i],
  }));
  // quiet lines first, so the picked ones sit on top
  const order = [...drawn].sort((a, b) =>
    Number(!!a.colour) - Number(!!b.colour) || Number(a.name === hot) - Number(b.name === hot));

  const onMove = (e: PointerEvent<SVGSVGElement>) => {
    const x = e.clientX - e.currentTarget.getBoundingClientRect().left;
    if (!everyX.length) return;
    setAt(everyX.reduce((best, v) => (Math.abs(px(v) - x) < Math.abs(px(best) - x) ? v : best)));
  };
  const readout = at == null ? [] : drawn
    .filter((s) => s.colour || s.name === hot)
    .flatMap((s) => {
      const p = s.points.find((q) => q.x === at);
      return p ? [{ name: s.name, colour: s.colour ?? "var(--text)", y: p.y }] : [];
    })
    .sort((a, b) => b.y - a.y);

  return (
    <div className={styles.chart} ref={ref}>
      <svg width={width} height={height} role="img" aria-label={[yLabel, xLabel].filter(Boolean).join(" by ")}
           onPointerMove={onMove} onPointerDown={onMove} onPointerLeave={() => setAt(null)}>
        {yTicks.map((t) => (
          <g key={t}>
            <line x1={m.left} x2={m.left + pw} y1={py(t)} y2={py(t)} className={styles.grid} />
            <text x={m.left - 9} y={py(t)} className={styles.tick} textAnchor="end" dominantBaseline="middle">
              {t}
            </text>
          </g>
        ))}
        {xs.map((t) => (
          <text key={t} x={px(t)} y={m.top + ph + 18} className={styles.tick} textAnchor="middle">
            {t}
          </text>
        ))}
        {refLineY != null && (
          <line x1={m.left} x2={m.left + pw} y1={py(refLineY)} y2={py(refLineY)} className={styles.refLine} />
        )}
        {yLabel && (
          <text transform={`translate(12 ${m.top + ph / 2}) rotate(-90)`} className={styles.axisLabel} textAnchor="middle">
            {yLabel}
          </text>
        )}
        {xLabel && (
          <text x={m.left + pw / 2} y={height - 5} className={styles.axisLabel} textAnchor="middle">
            {xLabel}
          </text>
        )}
        {at != null && <line x1={px(at)} x2={px(at)} y1={m.top} y2={m.top + ph} className={styles.cross} />}
        {order.map((s) => (
          <path
            key={s.name}
            d={s.points.map((p, i) => `${i === 0 ? "M" : "L"} ${px(p.x)} ${py(p.y)}`).join(" ")}
            className={`${styles.line} ${s.colour ? "" : styles.lineQuiet} ${s.name === hot ? styles.lineHot : ""}`}
            stroke={s.colour}
          />
        ))}
        {at != null && order.filter((s) => s.colour).map((s) => {
          const p = s.points.find((q) => q.x === at);
          return p && <circle key={s.name} cx={px(p.x)} cy={py(p.y)} r={5} fill={s.colour} className={styles.marker} />;
        })}
      </svg>
      {at != null && readout.length > 0 && (
        <div className={styles.tip}
             style={px(at) > width / 2 ? { right: width - px(at) + 14 } : { left: px(at) + 14 }}>
          <div className={styles.tipHead}>{xLabel ? `${xLabel} ${at}` : at}</div>
          {readout.map((r) => (
            <div key={r.name} className={styles.tipRow}>
              <span className={styles.swatch} style={{ background: r.colour }} />
              <span>{r.name}</span>
              <b>{Math.round(r.y)}{unit}</b>
            </div>
          ))}
        </div>
      )}
      {many ? (
        <>
          <p className={styles.picksHint}>Pick up to {CATEGORICAL.length} decks to pull their lines out of the pack.</p>
          <div className={styles.picks}>
            {drawn.map((s) => (
              <button key={s.name} type="button" className={styles.pick} aria-pressed={!!s.colour}
                      onClick={() => picks.toggle(s.name)}
                      onPointerEnter={() => setHot(s.name)} onPointerLeave={() => setHot(null)}
                      onFocus={() => setHot(s.name)} onBlur={() => setHot(null)}>
                <span className={styles.swatch} style={{ background: s.colour }} />
                {s.name}
              </button>
            ))}
          </div>
        </>
      ) : (
        <div className={styles.legend}>
          {drawn.map((s) => (
            <span key={s.name} className={styles.legendItem}>
              <span className={styles.swatch} style={{ background: s.colour }} />
              {s.name}
            </span>
          ))}
        </div>
      )}
    </div>
  );
}

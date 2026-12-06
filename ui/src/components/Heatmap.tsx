import { useElementWidth } from "./useElementWidth";
import styles from "./Chart.module.css";
import { fitLabel, labelGutter, textPx } from "./chartText";

const ROW_PX = 12;
const COL_PX = 11;
const COL_MAX = 120;

export interface HeatCell {
  value: number;
  text?: string;
  /** The deck already runs this piece — drawn as an additive inset ring, no layout shift. */
  owned?: boolean;
}
export interface HeatRow {
  label: string;
  cells: HeatCell[];
}
export interface HeatmapProps {
  rows: HeatRow[];
  cols: string[];
  rowHeight?: number;
}

// Newsprint diverging ramp: vermillion (negative) → paper (mid) → olive-good (positive).
const NEG = [183, 54, 25];    // --acc #b73619
const MID = [241, 236, 223];  // --paper2 #f1ecdf
const POS = [79, 107, 30];    // --good #4f6b1e
const RAMP_MAX = 0.65;
const lerp = (a: number[], b: number[], t: number) => a.map((x, i) => Math.round(x + (b[i] - x) * t));
function diverging(v: number, maxabs: number) {
  const t = Math.max(0, Math.min(1, (v + maxabs) / (2 * maxabs)));
  // Stops at a 65% tint of each end so ink cell numbers stay at 5.5:1 or better.
  const c = t < 0.5 ? lerp(MID, NEG, RAMP_MAX * (1 - t / 0.5)) : lerp(MID, POS, RAMP_MAX * (t - 0.5) / 0.5);
  return `rgb(${c[0]} ${c[1]} ${c[2]})`;
}

/** Diverging vermillion→paper→olive matrix — e.g. deck × lock win-probability lift. */
export function Heatmap({ rows, cols, rowHeight = 30 }: HeatmapProps) {
  const [ref, width] = useElementWidth<HTMLDivElement>();
  const left = labelGutter(rows.map((r) => r.label), width, ROW_PX, 96, 200, 0.4);
  const cw = Math.max(10, width - left - 14) / Math.max(1, cols.length);
  // Column headers that don't fit their column stand on end instead of overlapping.
  const upright = cols.some((c) => textPx(c, COL_PX) > cw - 6);
  const colH = Math.min(COL_MAX, Math.max(...cols.map((c) => textPx(c, COL_PX)), 0));
  const m = { left, right: 14, top: upright ? colH + 12 : 26, bottom: 6 };
  const height = m.top + m.bottom + rows.length * rowHeight;
  const maxabs = Math.max(3, ...rows.flatMap((r) => r.cells.map((c) => Math.abs(c.value))));

  return (
    <div className={styles.chart} ref={ref}>
      <svg width={width} height={height} role="img">
        {cols.map((c, ci) => {
          const cx = m.left + ci * cw + cw / 2;
          return upright ? (
            <text
              key={c}
              x={cx}
              y={m.top - 6}
              transform={`rotate(-90 ${cx} ${m.top - 6})`}
              className={styles.colLabel}
              textAnchor="start"
              dominantBaseline="middle"
            >
              <title>{c}</title>
              {fitLabel(c, COL_MAX, COL_PX)}
            </text>
          ) : (
            <text key={c} x={cx} y={16} className={styles.colLabel} textAnchor="middle">
              {c}
            </text>
          );
        })}
        {rows.map((r, ri) => {
          const y = m.top + ri * rowHeight;
          return (
            <g key={r.label}>
              <text x={m.left - 10} y={y + rowHeight / 2} className={styles.rowLabel} textAnchor="end" dominantBaseline="middle">
                <title>{r.label}</title>
                {fitLabel(r.label, m.left - 14, ROW_PX)}
              </text>
              {r.cells.map((cell, ci) => (
                <g key={ci}>
                  <rect
                    x={m.left + ci * cw + 1.5}
                    y={y + 1.5}
                    width={cw - 3}
                    height={rowHeight - 3}
                    rx={4}
                    fill={diverging(cell.value, maxabs)}
                  />
                  {cell.owned && (
                    // Additive "owned" marker: an inset ring drawn on top of the cell.
                    // Sits inside the painted area so cell size + text baseline are untouched.
                    <rect
                      x={m.left + ci * cw + 1.5 + 2}
                      y={y + 1.5 + 2}
                      width={cw - 3 - 4}
                      height={rowHeight - 3 - 4}
                      rx={3}
                      className={styles.heatOwned}
                    />
                  )}
                  <text
                    x={m.left + ci * cw + cw / 2}
                    y={y + rowHeight / 2}
                    className={styles.heatText}
                    textAnchor="middle"
                    dominantBaseline="middle"
                  >
                    {cell.text}
                  </text>
                </g>
              ))}
            </g>
          );
        })}
      </svg>
    </div>
  );
}

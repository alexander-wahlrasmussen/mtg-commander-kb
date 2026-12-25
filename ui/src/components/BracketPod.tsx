import styles from "./BracketPod.module.css";

export type Medal = "gold" | "silver" | "bronze";

export interface Seat {
  name: string;
  seed?: number;
  /** Win share 0..1 — drives the fill width and the percentage label. */
  share: number;
  advances?: boolean;
  medal?: Medal;
}

export interface BracketPodProps {
  title: string;
  hint?: string;
  seats: Seat[];
  /** The final pod: set on the dye. */
  final?: boolean;
}

const PLACE: Record<Medal, string> = { gold: "champion", silver: "runner-up", bronze: "third" };

/** One tournament pod: its seats, each with a win-share meter and who goes through. */
export function BracketPod({ title, hint, seats, final = false }: BracketPodProps) {
  const max = Math.max(1e-9, ...seats.map((s) => s.share));
  return (
    <div className={`${styles.pod} ${final ? styles.final : ""}`}>
      <h2 className={styles.head}>
        <span>{title}</span>
        {hint && <span className={styles.hint}>{hint}</span>}
      </h2>
      {seats.map((s, i) => (
        <div
          key={i}
          className={[styles.seat, s.advances ? styles.adv : "", s.medal === "gold" ? styles.gold : ""]
            .filter(Boolean)
            .join(" ")}
        >
          <span className={styles.fill} style={{ width: `${(s.share / max) * 100}%` }} />
          <span className={styles.nm}>
            {s.name}
            {s.medal && <span className={styles.place}>{PLACE[s.medal]}</span>}
          </span>
          <span className={styles.sd}>{s.seed != null ? `#${s.seed}` : ""}</span>
          <span className={styles.pct}>{(s.share * 100).toFixed(1)}%</span>
        </div>
      ))}
    </div>
  );
}

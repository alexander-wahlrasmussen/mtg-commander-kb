import type { ReactNode } from "react";
import styles from "./ChampionBanner.module.css";

export interface ChampionBannerProps {
  name: string;
  seed?: number;
  note?: ReactNode;
  /** The commander's painting; dye the banner by dyeing an element around it. */
  art?: ReactNode;
}

/** The tournament champion, as a deck box laid on its side. */
export function ChampionBanner({ name, seed, note, art }: ChampionBannerProps) {
  return (
    <div className={styles.banner}>
      {art && <div className={styles.art}>{art}</div>}
      <div className={styles.words}>
        <h2 className={styles.name}>{name}</h2>
        <p className={styles.sub}>Champion{seed != null ? `, seeded #${seed}` : ""}</p>
        {note && <p className={styles.note}>{note}</p>}
      </div>
    </div>
  );
}

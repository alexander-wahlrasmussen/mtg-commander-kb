import styles from "./Chip.module.css";

export interface ChipProps {
  label: string;
  active?: boolean;
  /** The colour of this item's mark in the chart; shown as a dot while active. */
  color?: string;
  disabled?: boolean;
  onClick?: () => void;
}

/** A toggleable filter chip, used to pick which series to overlay. */
export function Chip({ label, active = false, color, disabled, onClick }: ChipProps) {
  return (
    <button type="button" className={`${styles.chip} ${active ? styles.on : ""}`} aria-pressed={active}
            disabled={disabled} onClick={onClick}>
      {active && color && <span className={styles.dot} style={{ background: color }} />}
      {label}
    </button>
  );
}

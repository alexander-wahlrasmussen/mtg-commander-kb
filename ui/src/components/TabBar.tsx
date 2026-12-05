import styles from "./TabBar.module.css";

export interface TabItem {
  id: string;
  label: string;
}

export interface TabBarProps {
  tabs: TabItem[];
  active: string;
  /** Called with the tab id on click (button tabs). */
  onChange?: (id: string) => void;
  /** Give each tab an address; tabs then render as links (shareable, open-in-new-tab). */
  hrefFor?: (id: string) => string;
}

/** The top-level pill navigation between dashboard views. */
export function TabBar({ tabs, active, onChange, hrefFor }: TabBarProps) {
  return (
    <nav className={styles.tabs}>
      {tabs.map((t) => {
        const cls = `${styles.tab} ${active === t.id ? styles.active : ""}`;
        const current = active === t.id ? "page" : undefined;
        return hrefFor ? (
          <a key={t.id} className={cls} href={hrefFor(t.id)} aria-current={current}
             onClick={onChange ? () => onChange(t.id) : undefined}>
            {t.label}
          </a>
        ) : (
          <button key={t.id} type="button" className={cls} aria-current={current}
                  onClick={() => onChange?.(t.id)}>
            {t.label}
          </button>
        );
      })}
    </nav>
  );
}

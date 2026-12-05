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
  /** "primary" = the main section pills; "sub" = a lighter row of pages inside a section. */
  variant?: "primary" | "sub";
  /** Accessible name for the nav landmark when a page has more than one. */
  label?: string;
}

/** The top-level pill navigation between dashboard views. */
export function TabBar({ tabs, active, onChange, hrefFor, variant = "primary", label }: TabBarProps) {
  return (
    <nav className={`${styles.tabs} ${variant === "sub" ? styles.sub : ""}`} aria-label={label}>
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

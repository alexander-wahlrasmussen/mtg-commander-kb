import { useEffect, useRef } from "react";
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
  /** "sub" = the row of pages inside a section, set under the main header. */
  variant?: "primary" | "sub";
  /** Accessible name for the nav landmark when a page has more than one. */
  label?: string;
}

/** A row of tabs, as links or buttons. */
export function TabBar({ tabs, active, onChange, hrefFor, variant = "primary", label }: TabBarProps) {
  const row = useRef<HTMLElement>(null);
  // where the row scrolls (phones), keep the current tab in sight
  useEffect(() => {
    const nav = row.current;
    const cur = nav?.querySelector<HTMLElement>("[aria-current]");
    if (nav && cur) nav.scrollLeft = cur.offsetLeft - nav.offsetLeft - (nav.clientWidth - cur.offsetWidth) / 2;
  }, [active]);
  return (
    <nav ref={row} className={`${styles.tabs} ${variant === "sub" ? styles.sub : ""}`} aria-label={label}>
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

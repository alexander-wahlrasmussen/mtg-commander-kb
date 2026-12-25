import type { ReactNode } from "react";
import styles from "./Badge.module.css";

export type BadgeVariant = "default" | "busy" | "ok" | "err";

export interface BadgeProps {
  children: ReactNode;
  /** Which state the dot shows. */
  variant?: BadgeVariant;
}

/** A short status line with a coloured dot (ready / running / done / error). */
export function Badge({ children, variant = "default" }: BadgeProps) {
  return <span className={`${styles.badge} ${styles[variant]}`}>{children}</span>;
}

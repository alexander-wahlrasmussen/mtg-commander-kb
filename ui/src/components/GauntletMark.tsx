/** The Pod Gauntlet's mark: four deck boxes around a table, one of them dyed.
 *  public/favicon.svg is the same drawing. */
export function GauntletMark({ className }: { className?: string }) {
  return (
    <svg className={className} viewBox="0 0 32 32" aria-hidden="true" focusable="false">
      <rect x="2" y="2" width="16" height="10" rx="2" fill="var(--mark)" />
      <rect x="20" y="2" width="10" height="16" rx="2" fill="currentColor" />
      <rect x="14" y="20" width="16" height="10" rx="2" fill="currentColor" />
      <rect x="2" y="14" width="10" height="16" rx="2" fill="currentColor" />
    </svg>
  );
}


/** The Pod Gauntlet's mark: a boxing ring seen from above (two ropes, four
 *  corner posts, the red corner in the accent) with a card tilted in the middle.
 *  Drawn in ink so it sits in the newsprint world; public/favicon.svg is the same drawing. */
export function GauntletMark({ size = 34, className }: { size?: number; className?: string }) {
  return (
    <svg
      className={className}
      width={size}
      height={size}
      viewBox="0 0 32 32"
      aria-hidden="true"
      focusable="false"
    >
      <g fill="none" stroke="var(--ink, #16130f)" strokeWidth="1.6">
        <rect x="4" y="4" width="24" height="24" />
        <rect x="8" y="8" width="16" height="16" strokeWidth="1.1" />
        <rect x="12.6" y="10.4" width="7.2" height="10.4" rx="0.8" transform="rotate(12 16 16)" strokeWidth="1.5" />
      </g>
      <g fill="var(--ink, #16130f)">
        <rect x="25" y="1" width="6" height="6" />
        <rect x="1" y="25" width="6" height="6" />
        <rect x="25" y="25" width="6" height="6" />
      </g>
      <rect x="1" y="1" width="6" height="6" fill="var(--acc, #b73619)" />
    </svg>
  );
}

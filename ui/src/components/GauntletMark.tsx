/** The Pod Gauntlet's mark: the Archive's signature form at its smallest, a gold
 *  double-framed volume whose field glows in all five colours, a diamond at its heart.
 *  public/favicon.svg is the same drawing. */
export function GauntletMark({ className }: { className?: string }) {
  return (
    <svg className={className} viewBox="0 0 26 32" aria-hidden="true" focusable="false">
      <defs>
        <linearGradient id="gm-field" x1="0" y1="0" x2="1" y2="1">
          <stop offset="0" stopColor="#e8d9a6" stopOpacity=".45" />
          <stop offset=".3" stopColor="#4479bd" stopOpacity=".55" />
          <stop offset=".55" stopColor="#6a5184" stopOpacity=".6" />
          <stop offset=".78" stopColor="#c9563b" stopOpacity=".55" />
          <stop offset="1" stopColor="#57934f" stopOpacity=".55" />
        </linearGradient>
      </defs>
      <rect x="1" y="1" width="24" height="30" fill="url(#gm-field)" stroke="#d2ae66" strokeWidth="1.3" />
      <rect x="4" y="4" width="18" height="24" fill="none" stroke="#d2ae66" strokeWidth=".7" strokeOpacity=".7" />
      <path d="M13 10.5l4.2 5.5-4.2 5.5-4.2-5.5z" fill="#d2ae66" />
    </svg>
  );
}

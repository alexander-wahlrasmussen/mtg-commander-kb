// Label fitting for the SVG charts. Chart labels are set in the mono face,
// so a character's advance is a fixed fraction of the font size.
const MONO_ADVANCE = 0.6;

export const charPx = (fontPx: number) => fontPx * MONO_ADVANCE;

/** Width of `text` in px at `fontPx` in the mono face. */
export const textPx = (text: string, fontPx: number) => text.length * charPx(fontPx);

/** Shorten `text` with an end ellipsis so it fits `maxPx`. The full text
 *  belongs in a <title> beside the label, so nothing is lost. */
export function fitLabel(text: string, maxPx: number, fontPx: number) {
  const max = Math.floor(maxPx / charPx(fontPx));
  if (text.length <= max) return text;
  return text.slice(0, Math.max(1, max - 1)).trimEnd() + "…";
}

/** A row-label gutter that grows with the chart: wide enough for the longest
 *  label when there is room, never more than `share` of the width. */
export function labelGutter(labels: string[], width: number, fontPx: number, min = 96, max = 200, share = 0.34) {
  const want = Math.max(0, ...labels.map((l) => textPx(l, fontPx))) + 14;
  return Math.round(Math.max(min, Math.min(max, want, width * share)));
}

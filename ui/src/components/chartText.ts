// Label fitting for the SVG charts. The interface face is proportional, so this is an
// estimate on the wide side: a label is shortened a little early, never run over.
const ADVANCE = 0.56;

export const charPx = (fontPx: number) => fontPx * ADVANCE;

/** Approximate width of `text` in px at `fontPx`. */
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
export function labelGutter(labels: string[], width: number, fontPx: number, min = 96, max = 230, share = 0.36) {
  const want = Math.max(0, ...labels.map((l) => textPx(l, fontPx))) + 14;
  return Math.ceil(Math.max(min, Math.min(max, want, width * share)));
}

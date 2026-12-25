// The chart colours: eight hues, checked together for colour-blind separation and for
// contrast on --raised (the dataviz palette validator, dark mode). Give them out in this
// order and never cycle: a ninth series goes grey until someone picks it out.
import { useCallback, useState } from "react";

export const CATEGORICAL = [
  "#338ced", "#e76624", "#00a888", "#d28e05", "#e24d8b", "#0aac23", "#9887ef", "#eb6263",
];

/** Which series are picked out, and in which colour. A pick keeps its colour until it is
 *  dropped, whatever else is added or removed; a new pick takes the first free one. */
export function useColourSlots(initial: string[]) {
  const [slots, setSlots] = useState<Record<string, number>>(() =>
    Object.fromEntries(initial.slice(0, CATEGORICAL.length).map((id, i) => [id, i])));
  const toggle = useCallback((id: string) => setSlots((cur) => {
    if (id in cur) {
      const { [id]: _dropped, ...rest } = cur;
      return rest;
    }
    const used = new Set(Object.values(cur));
    const free = CATEGORICAL.findIndex((_, i) => !used.has(i));
    return free < 0 ? cur : { ...cur, [id]: free };
  }), []);
  const colourOf = (id: string): string | undefined => (id in slots ? CATEGORICAL[slots[id]] : undefined);
  return { colourOf, toggle, full: Object.keys(slots).length >= CATEGORICAL.length };
}

import { useEffect, useState } from "react";
import { track } from "./inflight";

export interface Status {
  text: string;
  variant: "default" | "busy" | "ok" | "err";
}

/** Run `fetcher` (debounced) whenever `deps` change; expose data + a status badge state. */
export function useDebouncedData<T>(
  fetcher: () => Promise<T>,
  deps: unknown[],
  okText: (d: T) => string,
  ms = 220,
) {
  const [data, setData] = useState<T | null>(null);
  // Starts busy: the first run is already queued, so "ready" over an empty page would lie (F22).
  const [status, setStatus] = useState<Status>({ text: "running…", variant: "busy" });
  const [error, setError] = useState<string | null>(null);
  useEffect(() => {
    let alive = true;
    const t = setTimeout(async () => {
      setStatus({ text: "running…", variant: "busy" });
      try {
        const d = await track(fetcher());
        if (!alive) return;
        setData(d);
        setError(null);
        setStatus({ text: okText(d), variant: "ok" });
      } catch (e) {
        if (!alive) return;
        setError((e as Error).message);
        setStatus({ text: "didn't run", variant: "err" });
      }
    }, ms);
    return () => {
      alive = false;
      clearTimeout(t);
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, deps);
  return { data, status, error };
}

/** One-shot page load: run `fetcher` on mount (and when `deps` change). */
export function usePageData<T>(fetcher: () => Promise<T>, deps: unknown[] = []) {
  const [data, setData] = useState<T | null>(null);
  const [error, setError] = useState<string | null>(null);
  useEffect(() => {
    let alive = true;
    setData(null);
    setError(null);
    track(fetcher())
      .then((d) => alive && setData(d))
      .catch((e) => alive && setError((e as Error).message));
    return () => {
      alive = false;
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, deps);
  return { data, error };
}

export const kfmt = (n: number) => (n >= 1000 ? n / 1000 + "k" : "" + n);

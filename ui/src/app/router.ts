// Hash routing: every page gets its own address, so a deck can be linked, and
// refresh / back / forward work. Hash (not path) routes because the static build
// is served from GitHub Pages, which cannot rewrite unknown paths to index.html.
//
//   #/                         Home
//   #/decks                    Decks index
//   #/decks/<slug>             one deck page
//   #/decks/<slug>/<section>   one deck page, scrolled to a section (e.g. decklist)
//   #/lab                      the lab overview (owner's results summary)
//   #/lab/<tab>                an owner lab view (gauntlet, matchups, doctor, ...);
//                              collection + wishlist exist only with the live server
import { useEffect, useState } from "react";

export interface Route {
  tab: string;            // the tab to highlight / render ("home", "decks", "gauntlet", ...)
  deck: string | null;    // a deck slug when on a deck page
  section: string | null; // a deck-page section id to scroll to
}

/** Tabs that live under the lab prefix ("lab" itself is the overview). */
export const LAB_TABS = new Set([
  "lab", "gauntlet", "clocks", "locks", "matchups", "championship", "tiers", "autobrew",
  "doctor", "collection", "wishlist",
]);
const TOP_TABS = new Set(["home", "decks"]);

const HOME: Route = { tab: "home", deck: null, section: null };

export function parseHash(hash: string): Route {
  const parts = hash.replace(/^#\/?/, "").replace(/\?.*$/, "").split("/").filter(Boolean).map(decodeURIComponent);
  const [head, a, b] = parts;
  if (!head) return HOME;
  if (head === "decks") {
    return a ? { tab: "decks", deck: a, section: b ?? null } : { tab: "decks", deck: null, section: null };
  }
  if (head === "lab") return { tab: a && LAB_TABS.has(a) ? a : "lab", deck: null, section: null };
  if (TOP_TABS.has(head)) return { tab: head, deck: null, section: null };
  return HOME; // unknown or legacy (e.g. a bare "#decklist") -> Home
}

export function tabHref(tab: string): string {
  if (tab === "home") return "#/";
  if (tab === "lab") return "#/lab";
  return LAB_TABS.has(tab) ? `#/lab/${tab}` : `#/${tab}`;
}

export function deckHref(slug: string, section?: string): string {
  const base = `#/decks/${encodeURIComponent(slug)}`;
  return section ? `${base}/${encodeURIComponent(section)}` : base;
}

/** Navigate in code (pushes a history entry, like clicking a link). */
export function go(href: string): void {
  if (window.location.hash !== href) window.location.hash = href;
}

/** Change the address without adding a history entry (moving within one page), and
 *  tell useRoute: replaceState fires no hashchange of its own. */
export function replaceHash(href: string): void {
  if (window.location.hash === href) return;
  history.replaceState(history.state, "", href);
  window.dispatchEvent(new HashChangeEvent("hashchange"));
}

/** A query parameter carried after "?" in the hash (e.g. #/decks?sort=table). */
export function hashParam(name: string): string | null {
  const q = window.location.hash.split("?")[1];
  return q ? new URLSearchParams(q).get(name) : null;
}

/** Set (or clear, with null) one hash query parameter without adding history. */
export function setHashParam(name: string, value: string | null): void {
  const [path, q] = window.location.hash.split("?");
  const params = new URLSearchParams(q ?? "");
  if (value == null) params.delete(name);
  else params.set(name, value);
  const qs = params.toString();
  replaceHash(qs ? `${path}?${qs}` : path || "#/");
}

/** The current route, kept in step with the address bar. */
export function useRoute(): Route {
  const [route, setRoute] = useState(() => parseHash(window.location.hash));
  useEffect(() => {
    const onChange = () => setRoute(parseHash(window.location.hash));
    window.addEventListener("hashchange", onChange);
    return () => window.removeEventListener("hashchange", onChange);
  }, []);
  return route;
}

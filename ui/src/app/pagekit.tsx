// Shared pieces of the Lab's pages: headings, deck thumbnails, meters, and the
// "didn't load" message the pod pages use too.
import type { ReactNode } from "react";
import { getRoster } from "./data";
import type { Art, RosterDeck } from "./data";
import { usePageData } from "./hooks";
import { dyeProps, Painting } from "./podKit";
import s from "./pages.module.css";
import { tabHref } from "./router";

/** Page heading: the title, a plain line under it, and an optional slot on the right. */
export function Masthead({ title, sub, right }: { title: string; sub?: ReactNode; right?: ReactNode }) {
  return (
    <div className={s.masthead}>
      <div>
        <h1 className={s.title}>{title}</h1>
        {sub && <p className={s.titleSub}>{sub}</p>}
      </div>
      {right}
    </div>
  );
}

/** A section heading with an optional aside. */
export function SectionRule({ title, right }: { title: string; right?: ReactNode }) {
  return (
    <div className={s.sectionRule}>
      <h2 className={s.sectionTitle}>{title}</h2>
      {right && <span className={s.sectionRight}>{right}</span>}
    </div>
  );
}

/** The roster (small, cached), so a Lab page can show a deck's painting beside its name.
 *  Null until it arrives, and if it never does the page just goes without. */
export function useRosterDecks(): RosterDeck[] | null {
  return usePageData(getRoster).data?.decks ?? null;
}

/** A deck's painting, small, on its dye. */
export function DeckThumb({ slug, art }: { slug: string; art?: Art | null }) {
  return <span className={s.thumb} {...dyeProps(slug)}><Painting slug={slug} art={art} /></span>;
}

/** A thin meter, `value` out of 100. */
export function Bar({ value, color }: { value: number; color?: string }) {
  return (
    <span className={s.bar}>
      <span className={s.barFill} style={{ width: `${Math.max(0, Math.min(100, value))}%`, background: color }} />
    </span>
  );
}

/** The mark on anything that opens: points right, turns down when its button is expanded. */
export function Caret() {
  return <svg className={s.caret} viewBox="0 0 10 10" aria-hidden="true"><path d="M3 1l4 4-4 4" /></svg>;
}

/** A page that could not load: says what failed and offers a way on (F20).
 *  `missing` is for an address that names nothing, such as a mistyped deck. */
export function LoadFailed({ what, error }: { what: string; error: string }) {
  const missing = /HTTP 404|Unexpected token|not valid JSON/i.test(error);
  return (
    <div className={s.failed} role="alert">
      <h2 className={s.failedTitle}>
        {missing ? `There's no ${what} at this address.` : `The ${what} didn't load.`}
      </h2>
      <p className={s.failedBody}>
        {missing
          ? "The link may be mistyped or out of date. Every deck is listed on the Decks page."
          : "Check your connection and try again."}
      </p>
      <p className={s.failedActions}>
        {!missing && (
          <button type="button" className={s.failedRetry} onClick={() => location.reload()}>
            Try again
          </button>
        )}
        <a href={tabHref("home")}>← All decks</a>
      </p>
      {!missing && <p className={s.failedDetail}>{error}</p>}
    </div>
  );
}

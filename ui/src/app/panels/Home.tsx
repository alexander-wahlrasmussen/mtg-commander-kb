// Home — the pod's front door: every active deck, what it is, and how it plays,
// one click from its deck page. The owner's results summary lives in the Lab.
import { getRoster } from "../data";
import type { RosterData } from "../data";
import { usePageData } from "../hooks";
import { LoadFailed, Pips } from "../pagekit";
import { deckHref, tabHref } from "../router";
import s from "../pages.module.css";

/** Sort key: alphabetical, ignoring a leading "The". */
const byName = (n: string) => n.replace(/^the\s+/i, "").toLowerCase();

export function Home() {
  const { data, error } = usePageData<RosterData>(getRoster);
  if (error) return <LoadFailed what="deck list" error={error} />;
  if (!data) return <div className={s.loading}>loading decks…</div>;

  const decks = [...data.decks].sort((a, b) => byName(a.name).localeCompare(byName(b.name)));

  return (
    <div className={s.chooserPage}>
      <header className={s.chooserIntro}>
        <h1 className={s.chooserTitle}>{decks.length} decks. Pick one.</h1>
        <p className={s.chooserLede}>
          Each deck page has the full list, how it wins, how to beat it, and the rulings
          worth knowing before you play it or play against it. To see kill turns side by
          side, use <a href={tabHref("decks")}>Compare</a>.
        </p>
      </header>

      <ul className={s.chooser}>
        {decks.map((d) => (
          <li key={d.slug}>
            <a className={s.entry} href={deckHref(d.slug)}>
              <span className={s.entryHead}>
                <span className={s.entryName}>{d.name}</span>
                <Pips letters={d.pips} size={12} />
              </span>
              <span className={s.entryMeta}>
                {d.commander}
                {d.archetype && <> · {d.archetype}</>}
              </span>
              {d.idea && <span className={s.entryIdea}>{d.idea}</span>}
            </a>
          </li>
        ))}
      </ul>

      <p className={s.chooserFoot}>
        Simulation results, matchups and the tier list are in the <a href={tabHref("lab")}>Lab</a>.
      </p>
    </div>
  );
}

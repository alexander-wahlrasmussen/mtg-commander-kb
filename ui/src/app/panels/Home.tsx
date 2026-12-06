// Home: the pod's front door. Every active deck as a volume in the archive, its
// colours glowing in a small framed seal, one tap from its deck page.
import { getRoster } from "../data";
import type { RosterData } from "../data";
import { usePageData } from "../hooks";
import { LoadFailed } from "../pagekit";
import { deckHref, tabHref } from "../router";
import a from "../archive.module.css";
import { Frame, ManaPips, splitTurn } from "../archiveKit";

/** Sort key: alphabetical, ignoring a leading "The". */
const byName = (n: string) => n.replace(/^the\s+/i, "").toLowerCase();

/** "T8 / T9": the two kill turns, figures in gold. */
function Turns({ decap, table }: { decap: string | null; table: string | null }) {
  const d = splitTurn(decap), t = splitTurn(table);
  if (!d && !t) return null;
  return (
    <span className={a.entryClock} aria-label={`kills one player ${decap ?? "unknown"}, kills the table ${table ?? "unknown"}`}>
      {d && <>{d.lead}T<b>{d.n}</b></>}{d && t && " / "}{t && <>{t.lead}T<b>{t.n}</b></>}
    </span>
  );
}

export function Home() {
  const { data, error } = usePageData<RosterData>(getRoster);
  if (error) return <LoadFailed what="deck list" error={error} />;
  if (!data) return <div className={a.loading}>Opening the archive…</div>;

  const decks = [...data.decks].sort((x, y) => byName(x.name).localeCompare(byName(y.name)));

  return (
    <div>
      <header className={a.intro}>
        <h1 className={a.pageTitle}>{decks.length} decks. Pick one.</h1>
        <p className={a.lede}>
          Each deck page has how it wins, how to beat it, the full list and the rulings worth
          knowing. The two figures are the turns it kills one player and the whole table in
          simulated games; <a href={tabHref("decks")}>Compare</a> sorts them side by side.
        </p>
      </header>

      <ul className={a.roster}>
        {decks.map((d) => (
          <li key={d.slug}>
            <a className={a.entry} href={deckHref(d.slug)}>
              <Frame pips={d.pips} className={a.seal}><ManaPips letters={d.pips} /></Frame>
              <span className={a.entryBody}>
                <span className={a.entryTop}>
                  <span className={a.entryName}>{d.name}</span>
                  <Turns decap={d.decap} table={d.table} />
                </span>
                <span className={a.entryMeta}>
                  {d.commander}{d.archetype && <> · {d.archetype}</>}
                </span>
                {d.idea && <span className={a.entryIdea}>{d.idea}</span>}
              </span>
            </a>
          </li>
        ))}
      </ul>
    </div>
  );
}

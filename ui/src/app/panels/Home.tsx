// Home: the shelf. Every active deck as a box wrapped in its commander's painting, its
// label dyed to match, one tap from its deck page.
import { getRoster } from "../data";
import type { RosterData } from "../data";
import { usePageData } from "../hooks";
import { LoadFailed } from "../pagekit";
import { deckHref, tabHref } from "../router";
import a from "../pod.module.css";
import { ArtCredit, dyeProps, ManaPips, Painting, splitTurn } from "../podKit";

/** Sort key: alphabetical, ignoring a leading "The". */
const byName = (n: string) => n.replace(/^the\s+/i, "").toLowerCase();

/** The two kill turns, each with what it means. */
function Turns({ decap, table }: { decap: string | null; table: string | null }) {
  if (!splitTurn(decap) && !splitTurn(table)) return null;
  return (
    <span className={a.boxTurns} role="img"
          aria-label={`kills one player ${decap ?? "unknown"}, kills the table ${table ?? "unknown"}`}>
      {splitTurn(decap) && <span><b>{decap}</b> player</span>}
      {splitTurn(table) && <span><b>{table}</b> table</span>}
    </span>
  );
}

export function Home() {
  const { data, error } = usePageData<RosterData>(getRoster);
  if (error) return <LoadFailed what="deck list" error={error} />;
  if (!data) return <div className={a.loading}>Loading the decks…</div>;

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

      <ul className={a.shelf}>
        {decks.map((d, i) => (
          <li key={d.slug}>
            <a className={a.box} href={deckHref(d.slug)} {...dyeProps(d.slug, d.pips)}>
              <span className={a.boxArt}><Painting slug={d.slug} art={d.art} eager={i < 8} /></span>
              <span className={a.boxLabel}>
                <span className={a.boxName}>{d.name}</span>
                <span className={a.boxCmdr}>{d.commander}</span>
                {d.archetype && <span className={a.boxPlays}>{d.archetype}</span>}
                <span className={a.boxFoot}>
                  <Turns decap={d.decap} table={d.table} />
                  <ManaPips letters={d.pips} />
                </span>
              </span>
            </a>
          </li>
        ))}
      </ul>
      <ArtCredit arts={decks.map((d) => d.art)} />
    </div>
  );
}

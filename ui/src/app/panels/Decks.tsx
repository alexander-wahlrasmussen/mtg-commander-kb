// Decks — the whole roster side by side, for comparing: who's in each deck's
// command zone, its colours, how it plays, and how fast it kills. Scores and tiers
// live in the Lab (Tier List); this page answers the pod's questions.
import { getRoster } from "../data";
import type { RosterData } from "../data";
import { usePageData } from "../hooks";
import { LoadFailed, Pips } from "../pagekit";
import { deckHref, go, tabHref } from "../router";
import s from "../pages.module.css";

/** Sort key: alphabetical, ignoring a leading "The". */
const byName = (n: string) => n.replace(/^the\s+/i, "").toLowerCase();

export function Decks() {
  const { data, error } = usePageData<RosterData>(getRoster);
  if (error) return <LoadFailed what="deck list" error={error} />;
  if (!data) return <div className={s.loading}>loading decks…</div>;

  const decks = [...data.decks].sort((a, b) => byName(a.name).localeCompare(byName(b.name)));

  return (
    <div className={s.chooserPage}>
      <header className={s.chooserIntro}>
        <h2 className={s.chooserTitle}>All decks, side by side</h2>
        <p className={s.chooserLede}>
          Kill turns are the median turn each deck wins in its simulations, with no one
          interfering: real games run slower.
        </p>
      </header>

      <table className={s.indexTable}>
        <thead>
          <tr>
            <th scope="col">Deck</th>
            <th scope="col">Colours</th>
            <th scope="col">Plays as</th>
            <th scope="col" className={s.num}>Kills one player</th>
            <th scope="col" className={s.num}>Kills the table</th>
            <th scope="col" className={s.num}>Game Changers</th>
          </tr>
        </thead>
        <tbody>
          {decks.map((d) => (
            <tr key={d.slug} className={s.indexRow}
                onClick={(e) => { if (!(e.target as HTMLElement).closest("a")) go(deckHref(d.slug)); }}>
              <td data-label="Deck">
                <a className={s.indexName} href={deckHref(d.slug)}>{d.name}</a>
                <span className={s.indexCmdr}>{d.commander}</span>
              </td>
              <td data-label="Colours">
                <span className={s.indexColours}>
                  <Pips letters={d.pips} size={12} />
                  {d.colors}
                </span>
              </td>
              <td data-label="Plays as">{d.archetype || "—"}</td>
              <td data-label="Kills one player" className={s.num}>{d.decap ?? "—"}</td>
              <td data-label="Kills the table" className={s.num}>{d.table ?? "—"}</td>
              <td data-label="Game Changers" className={s.num}>{d.gc == null ? "—" : `${d.gc} of 3`}</td>
            </tr>
          ))}
        </tbody>
      </table>

      <p className={s.chooserFoot}>
        Power scores and tiers are in the Lab's <a href={tabHref("tiers")}>Tier List</a>.
      </p>
    </div>
  );
}

// Decks — the whole roster side by side, for comparing: who's in each deck's
// command zone, its colours, how it plays, and how fast it kills. Scores and tiers
// live in the Lab (Tier List); this page answers the pod's questions.
import { getRoster } from "../data";
import type { RosterData } from "../data";
import { usePageData } from "../hooks";
import { LoadFailed } from "../pagekit";
import { ArtCredit, dyeProps, ManaPips, Painting } from "../podKit";
import { deckHref, go, hashParam, setHashParam, useRoute } from "../router";
import s from "../pod.module.css";

type Deck = RosterData["decks"][number];

/** Sort key: alphabetical, ignoring a leading "The". */
const byName = (n: string) => n.replace(/^the\s+/i, "").toLowerCase();
/** "T7" -> 7, ">T12" -> 12.5 (slower than T12), no figure -> last. */
const byTurn = (t: string | null | undefined) => {
  const m = t?.match(/(>)?T(\d+)/);
  return m ? Number(m[2]) + (m[1] ? 0.5 : 0) : 99;
};

/** The columns the table sorts by, in header order. Ties fall back to name. */
const SORTS: { key: string; label: string; num?: boolean; cmp: (a: Deck, b: Deck) => number }[] = [
  { key: "name", label: "Deck", cmp: (a, b) => byName(a.name).localeCompare(byName(b.name)) },
  { key: "colours", label: "Colours", cmp: (a, b) => a.pips.length - b.pips.length || a.colors.localeCompare(b.colors) },
  { key: "plays", label: "Plays as", cmp: (a, b) => (a.archetype || "~").localeCompare(b.archetype || "~") },
  { key: "decap", label: "Kills one player", num: true, cmp: (a, b) => byTurn(a.decap) - byTurn(b.decap) },
  { key: "table", label: "Kills the table", num: true, cmp: (a, b) => byTurn(a.table) - byTurn(b.table) },
  { key: "bracket", label: "Bracket", num: true, cmp: (a, b) => (a.bracket ?? 9) - (b.bracket ?? 9) },
  { key: "gc", label: "Game Changers", num: true, cmp: (a, b) => (b.gc ?? -1) - (a.gc ?? -1) },
];

export function Decks() {
  useRoute(); // re-render when the sort in the address changes
  const { data, error } = usePageData<RosterData>(getRoster);
  if (error) return <LoadFailed what="deck list" error={error} />;
  if (!data) return <div className={s.loading}>Loading the decks…</div>;

  // The sort lives in the address (#/decks?sort=table, "-table" reverses it),
  // so a sorted view can be shared and survives a refresh.
  const raw = hashParam("sort") ?? "name";
  const desc = raw.startsWith("-");
  const sort = SORTS.find((c) => c.key === raw.replace(/^-/, "")) ?? SORTS[0];
  const decks = [...data.decks].sort(
    (a, b) => (desc ? -1 : 1) * sort.cmp(a, b) || SORTS[0].cmp(a, b),
  );
  const sortBy = (key: string) => {
    const next = key === sort.key && !desc ? `-${key}` : key;
    setHashParam("sort", next === "name" ? null : next);
  };

  return (
    <div>
      <header className={s.intro}>
        <h1 className={s.pageTitle}>All decks, side by side</h1>
        <p className={s.lede}>
          Kill turns are the median turn each deck wins in its simulations, with no one
          interfering: real games run slower.
        </p>
      </header>

      <label className={s.sortPhone}>
        Sort by
        <select
          value={sort.key + (desc ? "-desc" : "")}
          onChange={(e) => {
            const [key, dir] = e.target.value.split("-");
            setHashParam("sort", key === "name" && !dir ? null : (dir ? "-" : "") + key);
          }}
        >
          {SORTS.map((c) => (
            <option key={c.key} value={c.key}>{c.label}</option>
          ))}
          {desc && <option value={sort.key + "-desc"}>{sort.label}, reversed</option>}
        </select>
      </label>

      <table className={s.table}>
        <thead>
          <tr>
            {SORTS.map((c) => {
              const on = c.key === sort.key;
              return (
                <th
                  key={c.key}
                  scope="col"
                  className={c.num ? s.num : undefined}
                  aria-sort={on ? (desc ? "descending" : "ascending") : undefined}
                >
                  <button type="button" className={s.sortBtn} data-on={on || undefined} onClick={() => sortBy(c.key)}>
                    {c.label}
                    <svg className={s.sortMark} viewBox="0 0 8 10" aria-hidden="true">
                      <path d={on && desc ? "M1 3.5 4 7.5 7 3.5" : "M1 6.5 4 2.5 7 6.5"} />
                    </svg>
                  </button>
                </th>
              );
            })}
          </tr>
        </thead>
        <tbody>
          {decks.map((d) => (
            <tr key={d.slug} className={s.row}
                onClick={(e) => { if (!(e.target as HTMLElement).closest("a")) go(deckHref(d.slug)); }}>
              <td data-label="Deck">
                <span className={s.rowDeck} {...dyeProps(d.slug, d.pips)}>
                  <span className={s.rowArt}><Painting slug={d.slug} art={d.art} /></span>
                  <span>
                    <a className={s.rowName} href={deckHref(d.slug)}>{d.name}</a>
                    <span className={s.rowCmdr}>{d.commander}</span>
                  </span>
                </span>
              </td>
              <td data-label="Colours">
                <span className={s.colours}>
                  <ManaPips letters={d.pips} />
                  {d.colors}
                </span>
              </td>
              <td data-label="Plays as">{d.archetype || "—"}</td>
              <td data-label="Kills one player" className={`${s.num} ${s.turn}`}>{d.decap ?? "—"}</td>
              <td data-label="Kills the table" className={`${s.num} ${s.turn}`}>{d.table ?? "—"}</td>
              <td data-label="Bracket" className={s.num}>{d.bracket ?? "—"}</td>
              <td data-label="Game Changers" className={s.num}>{d.gc == null ? "—" : `${d.gc} of ${d.gcMax}`}</td>
            </tr>
          ))}
        </tbody>
      </table>
      <ArtCredit arts={decks.map((d) => d.art)} />
    </div>
  );
}

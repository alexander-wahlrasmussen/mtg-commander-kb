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

/** The columns the table sorts by, in header order. Ties fall back to name. A column with
 *  `value` is left out on phones, which show it under the deck's name while sorting by it. */
const SORTS: { key: string; label: string; short?: string; num?: boolean; value?: (d: Deck) => string; cmp: (a: Deck, b: Deck) => number }[] = [
  { key: "name", label: "Deck", cmp: (a, b) => byName(a.name).localeCompare(byName(b.name)) },
  { key: "colours", label: "Colours", value: (d) => d.colors, cmp: (a, b) => a.pips.length - b.pips.length || a.colors.localeCompare(b.colors) },
  { key: "plays", label: "Plays as", value: (d) => d.archetype || "—", cmp: (a, b) => (a.archetype || "~").localeCompare(b.archetype || "~") },
  { key: "decap", label: "Kills one player", short: "Kills one", num: true, cmp: (a, b) => byTurn(a.decap) - byTurn(b.decap) },
  { key: "table", label: "Kills the table", short: "Kills all", num: true, cmp: (a, b) => byTurn(a.table) - byTurn(b.table) },
  { key: "bracket", label: "Bracket", num: true, value: (d) => `Bracket ${d.bracket ?? "—"}`, cmp: (a, b) => (a.bracket ?? 9) - (b.bracket ?? 9) },
  { key: "gc", label: "Game Changers", num: true, value: (d) => (d.gc == null ? "—" : `${d.gc} of ${d.gcMax} Game Changers`), cmp: (a, b) => (b.gc ?? -1) - (a.gc ?? -1) },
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
        <h1 className={s.pageTitle}>Compare decks</h1>
        <p className={s.lede}>
          Median kill turns in simulated games, with nobody interfering. Real games run slower.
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
                  className={`${c.num ? s.num : ""} ${c.value ? s.wide : ""}`}
                  data-last={c.key === "table" || undefined}
                  aria-sort={on ? (desc ? "descending" : "ascending") : undefined}
                >
                  <button type="button" className={s.sortBtn} data-on={on || undefined} onClick={() => sortBy(c.key)}>
                    {c.short ? <><span className={s.long}>{c.label}</span><span className={s.short}>{c.short}</span></> : c.label}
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
            <tr key={d.slug} className={s.row} {...dyeProps(d.slug, d.pips)}
                onClick={(e) => { if (!(e.target as HTMLElement).closest("a")) go(deckHref(d.slug)); }}>
              <td className={s.deck}>
                <span className={s.rowDeck} data-alt={sort.value ? "" : undefined}>
                  <span className={s.rowArt}><Painting slug={d.slug} art={d.art} /></span>
                  <span>
                    <a className={s.rowName} href={deckHref(d.slug)}>{d.name}</a>
                    <span className={s.rowCmdr}>{d.commander}</span>
                    {sort.value && <span className={s.rowAlt}>{sort.value(d)}</span>}
                  </span>
                </span>
              </td>
              <td className={s.wide}>
                <span className={s.colours}>
                  <ManaPips letters={d.pips} />
                  {d.colors}
                </span>
              </td>
              <td className={`${s.wide} ${s.playsAs}`}>{d.archetype || "—"}</td>
              <td className={`${s.num} ${s.turn}`}>{d.decap ?? "—"}</td>
              <td data-last className={`${s.num} ${s.turn}`}>{d.table ?? "—"}</td>
              <td className={`${s.num} ${s.wide}`}>{d.bracket ?? "—"}</td>
              <td className={`${s.num} ${s.wide}`}>{d.gc == null ? "—" : `${d.gc} of ${d.gcMax}`}</td>
            </tr>
          ))}
        </tbody>
      </table>
      <ArtCredit arts={decks.map((d) => d.art)} />
    </div>
  );
}

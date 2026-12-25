import { ChampionBanner, LineChart } from "../../components";
import { getHome } from "../data";
import type { HomeData } from "../data";
import { usePageData } from "../hooks";
import { Bar, DeckThumb, LoadFailed, SectionRule, useRosterDecks } from "../pagekit";
import { ArtCredit, dyeProps, Painting } from "../podKit";
import s from "../pages.module.css";
import { deckHref, tabHref } from "../router";

/** The owner's results summary: champion, kill clocks, top decks, pod odds. Each result is
 *  said once: the awards that only repeat the champion, the pod list or the top score are left out. */
export function LabOverview() {
  const { data, error } = usePageData<HomeData>(getHome);
  const decks = useRosterDecks();
  if (error) return <LoadFailed what="lab summary" error={error} />;
  if (!data) return <div className={s.loading}>Loading…</div>;

  const artOf = (slug: string) => decks?.find((d) => d.slug === slug)?.art;
  const champion = decks?.find((d) => d.name === data.champion.name);
  const upgrade = data.awards.find((x) => x.label === "Open upgrade path");

  return (
    <div className={s.page}>
      {data.champion.name && (
        <a className={s.plainLink} href={tabHref("championship")} {...(champion ? dyeProps(champion.slug, champion.pips) : {})}>
          <ChampionBanner name={data.champion.name} seed={data.champion.seed} note={data.champion.note}
                          art={champion?.art && <Painting slug={champion.slug} art={champion.art} />} />
        </a>
      )}

      <div className={s.homeGrid}>
        <div className={s.col}>
          <div>
            <SectionRule title="Kill clocks" right={<a className={s.linkBtn} href={tabHref("gauntlet")}>Gauntlet</a>} />
            <LineChart
              height={248}
              xLabel="turn"
              yLabel="killed one player by then, %"
              refLineY={50}
              series={data.clockSeries.map((c) => ({
                name: c.name,
                points: c.grid.map((x, j) => ({ x, y: c.decap[j] })),
              }))}
            />
          </div>
        </div>

        <div className={s.col}>
          <div>
            <SectionRule title="Bring vs the pod" right={<a className={s.linkBtn} href={tabHref("gauntlet")}>Gauntlet</a>} />
            <div className={s.podList}>
              {data.pod.map((p, i) => (
                <div key={i} className={s.podRow}>
                  <span>{p.name}</span>
                  <span className={s.pct}>{p.pct}%</span>
                  <Bar value={p.pct} />
                </div>
              ))}
            </div>
          </div>
          {upgrade && (
            <div>
              <SectionRule title={upgrade.label} />
              <div className={s.awardWinner}>{upgrade.winner}</div>
              <div className={s.awardNote}>{upgrade.note}</div>
            </div>
          )}
        </div>
      </div>
      <div>
        <SectionRule title="Highest scores" right={<a className={s.linkBtn} href={tabHref("decks")}>All decks</a>} />
        <div className={s.scores}>
        {data.roster.map((d) => (
          <a key={d.slug} className={s.rosterRow} href={deckHref(d.slug)}>
            <DeckThumb slug={d.slug} art={artOf(d.slug)} />
            <span>
              <span className={s.deckName}>{d.name}</span>
              <span className={s.deckSub}>{d.commander}</span>
            </span>
            <span className={s.clockCell}>{d.decap ?? "—"} / {d.table ?? "—"}</span>
            <span className={s.scoreCell}>{d.score == null ? "—" : `${d.score}/20`}</span>
          </a>
        ))}
        </div>
      </div>
      <ArtCredit arts={[champion?.art, ...data.roster.map((d) => artOf(d.slug))]} />
    </div>
  );
}

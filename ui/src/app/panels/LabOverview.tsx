import { ChampionBanner, LineChart } from "../../components";
import { getHome } from "../data";
import type { HomeData } from "../data";
import { usePageData } from "../hooks";
import { Bar, DeckThumb, LoadFailed, SectionRule, useRosterDecks } from "../pagekit";
import { ArtCredit, dyeProps, Painting } from "../podKit";
import s from "../pages.module.css";
import { deckHref, tabHref } from "../router";

/** The owner's results summary: KPIs, champion, kill clocks, top decks, awards. */
export function LabOverview() {
  const { data, error } = usePageData<HomeData>(getHome);
  const decks = useRosterDecks();
  if (error) return <LoadFailed what="lab summary" error={error} />;
  if (!data) return <div className={s.loading}>Loading…</div>;

  const artOf = (slug: string) => decks?.find((d) => d.slug === slug)?.art;
  const champion = decks?.find((d) => d.name === data.champion.name);
  const maxPct = Math.max(75, ...data.pod.map((p) => p.pct));

  return (
    <div className={s.page}>
      <div className={s.kpiStrip}>
        {data.kpis.map((k, i) => (
          <div key={i}>
            <div className={s.kpiLabel}>{k.label}</div>
            <div className={s.kpiValue}>{k.value}</div>
            <div className={s.kpiSub}>{k.sub}</div>
          </div>
        ))}
      </div>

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
          <div>
            <SectionRule title="Top decks" right={<a className={s.linkBtn} href={tabHref("decks")}>All decks</a>} />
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

        <div className={s.col}>
          <div>
            <SectionRule title="Bring vs the pod" right={<a className={s.linkBtn} href={tabHref("gauntlet")}>Gauntlet</a>} />
            <div className={s.podList}>
              {data.pod.map((p, i) => (
                <div key={i} className={s.podRow}>
                  <span>{p.name}</span>
                  <span className={s.pct}>{p.pct}%</span>
                  <Bar value={(p.pct / maxPct) * 100} />
                </div>
              ))}
            </div>
          </div>
          <div>
            <SectionRule title="Season awards" />
            {data.awards.map((a, i) => (
              <div key={i} className={s.award}>
                <div className={s.awardLabel}>{a.label}</div>
                <div className={s.awardWinner}>{a.winner}</div>
                <div className={s.awardNote}>{a.note}</div>
              </div>
            ))}
          </div>
        </div>
      </div>
      <ArtCredit arts={[champion?.art, ...data.roster.map((d) => artOf(d.slug))]} />
    </div>
  );
}

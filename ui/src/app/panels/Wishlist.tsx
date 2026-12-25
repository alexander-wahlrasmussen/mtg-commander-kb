import { getWishlist } from "../data";
import type { WishlistData } from "../data";
import { usePageData } from "../hooks";
import { LoadFailed, Masthead, SectionRule } from "../pagekit";
import s from "../pages.module.css";

const COST: Record<string, { color: string; label: string }> = {
  free: { color: "var(--good)", label: "Free, already owned" },
  small: { color: "var(--warn)", label: "Small buy" },
  major: { color: "var(--bad)", label: "Major buy" },
};

function Tag({ color, label }: { color: string; label: string }) {
  return <span className={s.tag}><i style={{ background: color }} />{label}</span>;
}

function Tags({ cost, gate, applied }: { cost: string; gate: boolean; applied?: boolean }) {
  const c = COST[cost] ?? COST.free;
  return (
    <span className={s.tagRow}>
      {applied ? <Tag color="var(--good)" label="Applied" /> : <Tag {...c} />}
      {gate && <Tag color="var(--text-3)" label="Needs approval" />}
    </span>
  );
}

export function Wishlist() {
  const { data, error } = usePageData<WishlistData>(getWishlist);
  if (error) return <LoadFailed what="tracker" error={error} />;
  if (!data) return <div className={s.loading}>Loading…</div>;
  const c = data.counts;

  return (
    <div className={s.page}>
      <Masthead title="Build and swap tracker" />

      <div className={s.kpiStrip}>
        {([["Free swaps", c.free], ["Small buys", c.small], ["Builds", c.builds], ["Waiting on approval", c.gates]] as const).map(([label, n]) => (
          <div key={label}><div className={s.kpiLabel}>{label}</div><div className={s.kpiValue}>{n}</div></div>
        ))}
      </div>

      <div>
        <SectionRule title="Recommended swaps" right="Cut a surplus, shore up a thin role." />
        {data.swaps.map((sw, i) => (
          <div key={i} className={s.swapRow}>
            <span className={s.swapDeck}>{sw.deck.replace("✅", "").trim()}</span>
            <div>
              {sw.out ? (
                <>
                  <span className={s.swapOut}>{sw.out}</span>
                  <span className={s.swapArrow}>→</span>
                  <span className={s.swapInto}>{sw.into}</span>
                </>
              ) : (
                <span>{sw.change}</span>
              )}
            </div>
            <Tags cost={sw.cost} gate={sw.gate} applied={sw.applied} />
          </div>
        ))}
      </div>

      <div>
        <SectionRule title="New brews to build" right="In build order." />
        <div className={s.builds}>
          {data.builds.map((b, i) => (
            <div key={i} className={s.buildCard}>
              <div className={s.buildHead}>
                <span className={s.buildName}>{b.name}</span>
                <Tags cost={b.cost} gate={b.gate} />
              </div>
              <div className={s.buildTheme}>{b.theme}</div>
              <dl className={s.figs}>
                <div><dt>Clock</dt><dd>{b.clock || "—"}</dd></div>
                <div><dt>Game Changers</dt><dd>{b.gc || "—"}</dd></div>
                <div><dt>To acquire</dt><dd>{b.acquire != null ? `${b.acquire} cards` : "—"}</dd></div>
              </dl>
            </div>
          ))}
        </div>
      </div>

      {data.buys.length > 0 && (
        <div>
          <SectionRule title="Cheap unlocks" right="Small buys that free up a swap." />
          <div className={s.buys}>
            {data.buys.map((b, i) => (
              <div key={i} className={s.buyRow}>
                <span className={s.buyCard}>{b.card}</span>
                <span className={s.buyUnlocks}>for {b.unlocks}</span>
                <span className={s.buyQty}>{b.qty}</span>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}

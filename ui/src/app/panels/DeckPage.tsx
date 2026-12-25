// A deck's page: the box taken off the shelf. Its commander's painting leads and its dye
// colours the whole interface. Ordered for the pod (people learning to play the deck, or
// play against it):
//   head (name, commander, colours, kill turns) → How it wins → How to beat it →
//   Rulings → Decklist → Mulligan (+ trainer) → Lab notes (folded, for the owner).
// Every section has its own address. All deck content comes from the data layer.
import { Fragment, useEffect, useLayoutEffect, useMemo, useRef, useState } from "react";
import { getDeck } from "../data";
import type { DeckPage as DeckPageData, KillTree, MullHand } from "../data";
import { usePageData } from "../hooks";
import { LoadFailed } from "../pagekit";
import { deckHref, replaceHash } from "../router";
import a from "../pod.module.css";
import { ArtCredit, dyePage, mana, ManaPips, Painting, splitTurn } from "../podKit";

/** Trusted KB strings carry `<br/>` line breaks: render them as real breaks. */
function brk(text: string) {
  return text.split(/<br\s*\/?>/i).map((part, i, arr) => (
    <span key={i}>{mana(part)}{i < arr.length - 1 && <br />}</span>
  ));
}

/* ---------- card preview: hover (mouse), tap (touch), focus + Enter (keyboard) ---------- */
type PreviewState = { src: string; name: string; x: number; y: number } | null;
type Bind = (name: string) => React.HTMLAttributes<HTMLElement>;

function useCardPreview(images: Record<string, string> | null | undefined): { bind: Bind; preview: PreviewState } {
  const [preview, setPreview] = useState<PreviewState>(null);
  // the preview is pinned to the screen, so it closes when the page moves under it
  useEffect(() => {
    if (!preview) return;
    const close = () => setPreview(null);
    const outside = (e: PointerEvent) => { if (!(e.target as Element).closest?.("[data-card]")) close(); };
    window.addEventListener("scroll", close, { passive: true, once: true });
    window.addEventListener("pointerdown", outside);
    return () => {
      window.removeEventListener("scroll", close);
      window.removeEventListener("pointerdown", outside);
    };
  }, [preview]);
  const bind: Bind = (name) => {
    const src = images?.[name];
    if (!src) return {};
    const atEl = (el: Element) => {
      const r = el.getBoundingClientRect();
      return { src, name, x: r.right, y: r.top + r.height / 2 };
    };
    return {
      "data-card": "",
      tabIndex: 0,
      "aria-label": `${name} (show card)`,
      onPointerEnter: (e) => { if (e.pointerType === "mouse") setPreview({ src, name, x: e.clientX, y: e.clientY }); },
      onPointerMove: (e) => { if (e.pointerType === "mouse") setPreview({ src, name, x: e.clientX, y: e.clientY }); },
      // a finger "leaves" the moment it lifts, so only a mouse closes the card by leaving
      onPointerLeave: (e) => { if (e.pointerType === "mouse") setPreview(null); },
      // on lift, not on touch: a finger that starts a scroll never gets here
      onPointerUp: (e) => {
        if (e.pointerType !== "mouse") setPreview((p) => (p?.src === src ? null : { src, name, x: e.clientX, y: e.clientY }));
      },
      onFocus: (e) => { if (e.currentTarget.matches(":focus-visible")) setPreview(atEl(e.currentTarget)); },
      // tapping another card blurs this one after that card has opened: close only our own
      onBlur: () => setPreview((p) => (p?.src === src ? null : p)),
      onKeyDown: (e) => {
        if (e.key === "Escape") setPreview(null);
        else if (e.key === "Enter" || e.key === " ") {
          e.preventDefault();
          const el = e.currentTarget;
          setPreview((p) => (p?.src === src ? null : atEl(el)));
        }
      },
    } as React.HTMLAttributes<HTMLElement>;
  };
  return { bind, preview };
}

function CardPreview({ p }: { p: PreviewState }) {
  if (!p) return null;
  const W = Math.min(260, window.innerWidth - 40), H = Math.round(W * 1.395), pad = 10, off = 18; // Scryfall 'normal' is 488×680
  const right = p.x + off + W <= window.innerWidth - pad;
  const x = right ? p.x + off : Math.max(pad, p.x - off - W);
  const y = Math.min(Math.max(pad, p.y - H / 2), Math.max(pad, window.innerHeight - H - pad));
  return <img className={a.preview} src={p.src} alt={p.name} width={W} height={H} style={{ left: x, top: y }} />;
}

// Kill-line kinds in the pod's words (the registry tags are lab shorthand: "decap" = the
// line kills one player in combat, "enabler" = it sets up another line).
const TAG_LABEL: Record<string, string> = { decap: "Combat", table: "Whole table", combo: "Combo", enabler: "Setup" };
const tagLabel = (t: string) => TAG_LABEL[t] ?? (t ? t[0].toUpperCase() + t.slice(1) : "");

function Section({ id, title, aside, tone, children }: {
  id: string; title: string; aside?: string; tone?: "wins" | "beat"; children: React.ReactNode;
}) {
  return (
    <section id={id} className={`${a.section} ${tone ? a[tone] : ""}`} aria-labelledby={`${id}-h`}>
      <h2 id={`${id}-h`} className={a.h2}>{title}</h2>
      {aside && <p className={a.h2Aside}>{aside}</p>}
      {children}
    </section>
  );
}

/* ---------- the head: name, commander, colours, kill turns ---------- */
function Head({ d }: { d: DeckPageData }) {
  const figs = d.clock.headline.filter((c) => splitTurn(c.value));
  return (
    <header className={a.head}>
      <div className={a.headArt}><Painting slug={d.slug} art={d.art} eager /></div>
      <div className={a.headText}>
        <h1 className={a.title}>{d.name}</h1>
        <p className={a.commander}>Commander <b>{d.commander}</b></p>
        {d.archetype && <p className={a.plays}>{d.archetype}</p>}
        <ul className={a.facts}>
          <li><ManaPips letters={d.pips} large /><b className={a.colourName}>{d.colors}</b></li>
          <li><span>Bracket <b>{d.bracket}</b></span></li>
          <li><span>Game Changers <b>{d.gc.length} of {d.gcMax ?? 3}</b></span></li>
        </ul>
      {figs.length > 0 && (
        <>
          <div className={a.clock} role="group" aria-label="Kill turns">
            {figs.map((c) => {
              const t = splitTurn(c.value)!;
              return (
                <div key={c.kind} className={a.fig}>
                  <span className={a.figNum}><small>{t.lead}T</small>{t.n}</span>
                  <span className={a.figCap}>{c.label.replace(/^Kills/, "kills")}</span>
                </div>
              );
            })}
          </div>
          <p className={a.clockNote}>Median simulated turn, nobody interfering.</p>
        </>
      )}
      </div>
    </header>
  );
}

/** Summary notes shout with capitals ("resolves BEFORE", "is NOT"); the page uses weight
 *  instead, so a capitalised word is set lower-case in bold. Card-rules abbreviations stay. */
const KEEP_CAPS = new Set(["ETB", "LTB", "MV", "CMC", "P/T", "GC", "AA", "X", "EOT"]);
function emph(text: string) {
  return text.split(/\b([A-Z]{2,}(?:\/[A-Z]+)?)\b/).map((p, i) =>
    i % 2 && !KEEP_CAPS.has(p) && !/\d/.test(p) ? <strong key={i}>{p.toLowerCase()}</strong> : <Fragment key={i}>{mana(p)}</Fragment>);
}

/** How a ruling's bold lead runs into its note: a full stop or bracket needs only a space. */
function runIn(name: string, note: string) {
  return /[.!?)]$/.test(name) || /^[(—]/.test(note) ? " " : ": ";
}

/** A clock phrase that wraps freely, except that a turn ("T9–10") never breaks. */
function Turns({ text }: { text: string }) {
  return <>{text.split(/(T\d+(?:–\d+)?)/).map((p, i) => (i % 2 ? <span key={i} className={a.lineTurn}>{p}</span> : p))}</>;
}

function HowItWins({ d }: { d: DeckPageData }) {
  // only what the idea doesn't already say: the first thing read mid-game must not be read twice
  const note = d.killTree?.pod?.note;
  return (
    <Section id="kills" title="How it wins" tone="wins">
      {d.idea && <p className={a.lead}>{mana(d.idea)}</p>}
      {note && <p className={a.engine}><b>Worth knowing.</b> {brk(note)}</p>}
      <ol className={a.lines}>
        {d.briefKills.map((l, i) => (
          <li key={i}>
            <div className={a.lineHead}>
              <h3 className={a.lineTag}>{l.title || tagLabel(l.tag)}</h3>
              {l.primary && <span className={a.lineMain}>main line</span>}
            </div>
            {l.clock && (
              <p className={a.lineClock}>
                <span className={a.lineWhen}>When it wins this way:</span> <Turns text={l.clock} />
              </p>
            )}
            <p className={a.lineText}>{mana(l.line)}</p>
          </li>
        ))}
      </ol>
    </Section>
  );
}

function HowToBeat({ d }: { d: DeckPageData }) {
  if (!d.beat?.length) return null;
  return (
    <Section id="beat" title="How to beat it" aside="when it's across the table" tone="beat">
      <ul className={a.beatList}>
        {d.beat.map((b, i) => <li key={i}>{mana(b)}</li>)}
      </ul>
    </Section>
  );
}

/* ---------- decklist ---------- */
function Decklist({ d, bind }: { d: DeckPageData; bind: Bind }) {
  const dl = d.decklist;
  const [copied, setCopied] = useState(false);
  const [view, setView] = useState<"role" | "type">("role");
  const touch = useMemo(() => window.matchMedia?.("(hover: none)").matches ?? false, []);
  if (!dl) return null;
  const buckets = view === "type" && dl.groupsByType ? dl.groupsByType : dl.groups;
  const gcSet = new Set(d.gc);
  const curveMax = Math.max(1, ...(dl.curve ?? []).map((c) => c.n));
  const copy = () => navigator.clipboard?.writeText(dl.text).then(
    () => { setCopied(true); setTimeout(() => setCopied(false), 1600); },
    () => {},
  );
  return (
    <section id="decklist" className={a.section} aria-labelledby="decklist-h">
      {/* a full-width band in the deck's dye, so the page still belongs to its deck down here */}
      <div className={a.band}>
        <div>
          <h2 id="decklist-h" className={a.h2}>Decklist</h2>
          <p className={a.h2Aside}>{`${dl.total} cards${d.images ? ` · ${touch ? "tap" : "hover over"} a name to see the card` : ""}`}</p>
          <div className={a.cmdr}>
            <span className={a.cmdrLabel}>Commander</span>
            <span className={a.cmdrName} {...bind(dl.commander.n)}>{dl.commander.n}</span>
            {dl.commander.gc && <span className={a.gc} title="Game Changer">GC</span>}
          </div>
          <div className={a.dlBar}>
            {dl.groupsByType && (
              <div className={a.seg} role="group" aria-label="Group the decklist">
                <button type="button" aria-pressed={view === "role"} onClick={() => setView("role")}>By role</button>
                <button type="button" aria-pressed={view === "type"} onClick={() => setView("type")}>By type</button>
              </div>
            )}
            <button type="button" className={a.btn} onClick={copy} aria-live="polite">{copied ? "Copied" : "Copy list"}</button>
          </div>
        </div>
        {dl.curve && (
          <div className={a.curve} role="img"
               aria-label={`Mana curve: ${dl.curve.map((b) => `${b.n} at ${b.cmc}`).join(", ")}`}>
            <span className={a.curveLabel}>Mana curve</span>
            <div className={a.curveBars} aria-hidden="true">
              {dl.curve.map((b) => (
                <div key={b.cmc} className={a.curveCol}>
                  <span className={a.curveN}>{b.n || ""}</span>
                  <i style={{ height: `${(b.n / curveMax) * 72}%` }} />
                  <span className={a.curveCmc}>{b.cmc}</span>
                </div>
              ))}
            </div>
          </div>
        )}
      </div>
      <div className={a.cols}>
        {buckets.map((g, i) => (
          <div key={`${view}-${i}`} className={a.group}>
            <div className={a.groupHead}>
              <h3 className={a.groupName}>{g.name}</h3>
              <span className={a.groupCount}>{g.count}</span>
            </div>
            <ul className={a.cards}>
              {g.cards.map((c, j) => (
                <li key={j}>
                  {c.q && <span className={a.qty}>{c.q}×</span>}
                  <span {...bind(c.n)}>{c.n}</span>
                  {(c.gc || gcSet.has(c.n)) && <span className={a.gc} title="Game Changer">GC</span>}
                </li>
              ))}
            </ul>
          </div>
        ))}
      </div>
    </section>
  );
}

/* ---------- mulligan trainer ---------- */
// The mulligan model speaks in lab shorthand ("lands 2 vs band 2-4 → ok"); the pod reads
// sentences. Keyed on mulligan_trainer.verdict()'s exact formats, so an unknown reason
// falls through unchanged rather than being guessed at.
const PLAIN_AXIS: Record<string, string> = {
  FINDING: "a key piece, a tutor, or two or more cards that dig for one",
  MANA: "ramp (or enough lands for a top-heavy hand)",
  BOARD: "an early play costing 3 or less, with the commander castable about on time",
};
const plainAxis = (ax: string, gloss?: string) => PLAIN_AXIS[ax] ?? gloss ?? ax;
function plainReason(r: string): string {
  let m = r.match(/^lands (\d+) vs band (\d+)-(\d+) → (ok|OUT OF BAND)$/);
  if (m) return m[4] === "ok"
    ? `${m[1]} lands: inside the ${m[2]}–${m[3]} it wants.`
    : `${m[1]} lands: outside the ${m[2]}–${m[3]} it wants.`;
  if (r === "band fails → ship regardless of plan") return "Wrong number of lands, so it mulligans whatever else is in hand.";
  if (r === "no plan axis advanced → ship") return "Nothing here moves the plan forward, so it mulligans.";
  m = r.match(/^([A-Z]+) \((.*)\): (satisfied|no)$/);
  if (m) return m[3] === "satisfied" ? `Has ${plainAxis(m[1], m[2])}.` : `No ${plainAxis(m[1], m[2])}.`;
  return r;
}
const HAND_TAG: Record<string, string> = { DIG: "draw", KEY: "key piece", TUTOR: "tutor", RAMP: "ramp" };

/** An opening hand as the seven real cards, each named beneath with its job in the deck.
 *  Without card images it falls back to the name and cost. */
function Hand({ cards, images, bind }: { cards: MullHand["cards"]; images: DeckPageData["images"]; bind: Bind }) {
  return (
    <ul className={a.hand}>
      {cards.map((c, i) => {
        const src = images?.[c.n];
        const jobs = c.tags.filter((t) => t !== "LAND").map((t) => HAND_TAG[t] ?? t.toLowerCase());
        return (
          <li key={i}>
            <div className={a.handCard} {...bind(c.n)}>
              {src
                ? <img key={src} className={a.handImg} src={src} alt="" width={488} height={680} loading="lazy" decoding="async" />
                : <span className={a.handBlank}>{c.land ? "Land" : c.cmc != null ? `${c.cmc} mana` : ""}</span>}
              <span className={a.handName}>{c.n}</span>
              {jobs.length > 0 && <span className={a.handTags}>{jobs.join(", ")}</span>}
            </div>
          </li>
        );
      })}
    </ul>
  );
}

function MulliganTrainer({ d, bind }: { d: DeckPageData; bind: Bind }) {
  const m = d.mulligan;
  const order = useMemo(() => {
    const n = m?.hands.length ?? 0;
    const idx = Array.from({ length: n }, (_, i) => i);
    let seed = 0;
    for (const ch of d.slug) seed = (seed * 31 + ch.charCodeAt(0)) >>> 0;
    for (let i = n - 1; i > 0; i--) { seed = (seed * 1103515245 + 12345) >>> 0; const j = seed % (i + 1); [idx[i], idx[j]] = [idx[j], idx[i]]; }
    return idx;
  }, [m, d.slug]);
  const [pos, setPos] = useState(0);
  const [guess, setGuess] = useState<boolean | null>(null);
  const [score, setScore] = useState({ agree: 0, seen: 0 });
  if (!m || m.hands.length === 0) return null;

  const hand: MullHand = m.hands[order[pos % order.length]];
  const answer = (keep: boolean) => {
    if (guess !== null) return;
    setGuess(keep);
    setScore((sc) => ({ agree: sc.agree + (keep === hand.keep ? 1 : 0), seen: sc.seen + 1 }));
  };
  const next = () => { setGuess(null); setPos((p) => p + 1); };

  return (
    <div className={a.trainer}>
      <h3 className={a.trainerTitle}>Keep or mulligan?</h3>
      <p className={a.trainerHelp}>
        Decide on each hand, then see what the simulator does. It keeps a hand with{" "}
        <b>{m.minLands}–{m.maxLands} lands</b> that also has{" "}
        <b>{[m.bottleneck, ...m.also].map((ax) => plainAxis(ax, m.axisGloss[ax])).join(", or ")}</b>.
        That's a simpler rule than the advice above; when they disagree, go with the advice.
      </p>
      <Hand cards={hand.cards} images={d.images} bind={bind} />
      <p className={a.handLands}>{hand.lands} {hand.lands === 1 ? "land" : "lands"} in hand</p>
      {guess === null ? (
        <div className={a.choices}>
          <button type="button" className={`${a.btn} ${a.btnPrimary}`} onClick={() => answer(true)}>Keep</button>
          <button type="button" className={a.btn} onClick={() => answer(false)}>Mulligan</button>
        </div>
      ) : (
        <div aria-live="polite">
          <div className={a.verdictHead}>
            <span className={a.verdictSim}>Simulator: {hand.keep ? "keep" : "mulligan"}</span>
            <span className={guess === hand.keep ? a.agree : a.disagree}>
              {guess === hand.keep ? "You agreed" : `You said ${guess ? "keep" : "mulligan"}`}
            </span>
            <button type="button" className={a.btn} onClick={next}>Next hand</button>
          </div>
          <ul className={a.reasons}>
            {hand.reasons.map((r, i) => <li key={i}>{plainReason(r)}</li>)}
          </ul>
        </div>
      )}
      {score.seen > 0 && (
        <p className={a.score}>You agreed on {score.agree} of {score.seen} ({Math.round((100 * score.agree) / score.seen)}%)</p>
      )}
    </div>
  );
}

/* ---------- lab notes: the owner's numbers ---------- */
function ClockChart({ clock }: { clock: DeckPageData["clock"] }) {
  const mL = 92, mR = 470;
  const span = clock.axisTo - clock.axisFrom || 1;
  const x = (t: number) => mL + ((t - clock.axisFrom) / span) * (mR - mL);
  const rowY: Record<string, number> = { decap: 22, table: 62 };
  const rowH = 28;
  if (!clock.bands.length) return null;
  return (
    <svg className={a.chart} viewBox="0 0 480 136" role="img"
         aria-label={clock.bands.map((b) => `${b.label}: T${b.from}${b.to !== b.from ? `–${b.to}` : ""}`).join("; ")}>
      <line className={a.chartAxis} x1={mL} y1={104} x2={mR} y2={104} />
      {clock.ticks.map((t, i) => (
        <g key={`t${i}`}>
          <line className={a.chartTick} x1={x(t)} y1={101} x2={x(t)} y2={107} />
          <text x={x(t)} y={128} fontSize={16} textAnchor="middle">T{t}</text>
        </g>
      ))}
      {clock.bands.map((b, i) => {
        const y = rowY[b.kind] ?? 22;
        const cls = b.kind === "table" ? a.chartTable : a.chartDecap;
        return (
          <g key={`b${i}`}>
            <text className={a.chartLabel} x={mL - 10} y={y + rowH / 2 + 5} textAnchor="end">{b.label}</text>
            {b.from === b.to ? (
              <>
                <circle className={cls} cx={x(b.from)} cy={y + rowH / 2} r={8} />
                <text className={a.chartLabel} x={x(b.from) + 14} y={y + rowH / 2 + 5}>T{b.from}</text>
              </>
            ) : (
              <>
                <rect className={cls} x={x(b.from)} y={y} width={x(b.to) - x(b.from)} height={rowH} />
                <text className={a.chartOnBand} x={(x(b.from) + x(b.to)) / 2} y={y + rowH / 2 + 5} textAnchor="middle">T{b.from}–{b.to}</text>
              </>
            )}
          </g>
        );
      })}
    </svg>
  );
}

function KillCurve({ kt }: { kt: KillTree }) {
  const c = kt.curve;
  if (!c || !c.length || kt.lethalAt == null) return null;
  const mL = 16, mR = 464, t0 = c[0].t, t1 = c[c.length - 1].t;
  const yMax = Math.max(kt.lethalAt, ...c.map((p) => p.p)) * 1.14;
  const base = 78, top = 14;
  const x = (t: number) => mL + ((t - t0) / (t1 - t0 || 1)) * (mR - mL);
  const y = (p: number) => base - (p / yMax) * (base - top);
  const ly = y(kt.lethalAt);
  return (
    <svg className={a.chart} viewBox="0 0 480 100" role="img" aria-label={`Board power by turn against ${kt.lethalLabel ?? "lethal"}`}>
      <line className={a.chartAxis} x1={mL} y1={base} x2={mR} y2={base} />
      <line className={a.chartTable} x1={mL} y1={ly} x2={mR} y2={ly} strokeDasharray="5 4" />
      <text x={mR} y={ly - 6} fontSize={16} textAnchor="end">{kt.lethalLabel ?? "lethal"}</text>
      <polyline className={a.chartDecap} fill="none" strokeWidth={2} points={c.map((p) => `${x(p.t)},${y(p.p)}`).join(" ")} />
      {c.map((p, i) => <text key={i} x={x(p.t)} y={base + 19} fontSize={16} textAnchor="middle">T{p.t}</text>)}
    </svg>
  );
}

// The composition bar is one ramp of the deck's own dye, light to dark in list order, with
// the win bucket in bone: the legend names every step, so hue doesn't have to.
const compFill = (i: number, n: number, win?: boolean) =>
  win ? "var(--text)" : `oklch(${(0.74 - 0.4 * (i / Math.max(1, n - 1))).toFixed(3)} calc(var(--c) * 1.05) var(--h))`;

function LabNotes({ d, open, setOpen, bind }: { d: DeckPageData; open: boolean; setOpen: (o: boolean) => void; bind: Bind }) {
  const kt = d.killTree;
  const ladder = kt
    ? kt.lines.map((l) => ({ tag: l.tag, primary: l.primary, need: l.need, kill: l.kill, clock: l.clock }))
    : d.finishers.map((f, i) => ({ tag: f.tag, primary: i === 0, need: f.name, kill: f.note, clock: "" }));
  const compTotal = d.composition.reduce((sum, b) => sum + b.count, 0) || 1;
  const lowAxis = d.axes.length ? Math.min(...d.axes.map((x) => x.score)) : 0;
  const sample = d.mulligan?.hands.find((h) => h.keep) ?? null;
  return (
    <details id="lab" className={a.lab} open={open} onToggle={(e) => setOpen((e.currentTarget as HTMLDetailsElement).open)}>
      <summary className={a.labSummary}>
        <span className={a.labTitle}>Lab notes</span>
        <span className={a.labHint}>kill clocks, the full kill ladder, scores and build stats</span>
      </summary>
      <div className={a.labBody}>
        {d.vitals.length > 0 && (
          <div className={a.vitals}>
            {d.vitals.map((v, i) => (
              <div key={i}>
                <div className={a.vitalLabel}>{v.label}</div>
                <div className={a.vitalValue} data-accent={v.accent || undefined}>{v.value}</div>
                <div className={a.vitalSub}>{v.sub}</div>
              </div>
            ))}
          </div>
        )}

        <div id="clock">
          <h3 className={a.labH}>Kill clock</h3>
          {d.clock.note && (
            <p className={a.callout}>
              <b className={a.calloutLabel}>{d.clock.noteLabel}:</b> {d.clock.note}
            </p>
          )}
          <ClockChart clock={d.clock} />
          <p className={a.small}>{d.clock.caption} {d.clock.src}</p>
          <p className={a.small}>
            The two turns at the top of the page are medians over every simulated game. Each way
            to win has its own turn, counted only in the games it wins, so it can be faster or slower.
          </p>
        </div>

        <div id="ladder">
          <h3 className={a.labH}>Every kill line</h3>
          {kt?.curve && <KillCurve kt={kt} />}
          <ol className={a.ladder}>
            {ladder.map((l, i) => (
              <li key={i}>
                <span className={a.ladderNeed}>{brk(l.need)}</span>
                <span>{brk(l.kill)}</span>
                <span className={a.ladderMeta}>
                  <b>{tagLabel(l.tag)}{l.primary ? ", main line" : ""}</b>
                  {l.clock && <span>{l.clock}</span>}
                </span>
              </li>
            ))}
          </ol>
          {kt && <p className={a.small}>{kt.stallLabel}: {brk(kt.stall)} {kt.src}</p>}
        </div>

        <div id="build">
          <h3 className={a.labH}>Composition</h3>
          <div className={a.compBar} role="img" aria-label={d.composition.map((b) => `${b.name} ${b.count}`).join(", ")}>
            {d.composition.map((b, i) => (
              <i key={i} style={{ width: `${(b.count / compTotal) * 100}%`, background: compFill(i, d.composition.length, b.win) }} />
            ))}
          </div>
          <ul className={a.compLegend}>
            {d.composition.map((b, i) => (
              <li key={i}>
                <i className={a.swatch} style={{ background: compFill(i, d.composition.length, b.win) }} />
                <span>{b.name}</span>
                <b>{b.count}</b>
              </li>
            ))}
          </ul>
        </div>

        {d.axes.length > 0 && (
          <div>
            <h3 className={a.labH}>Conversion Check · {d.axesTotal}</h3>
            <div className={a.axes}>
              {d.axes.map((x, i) => (
                <div key={i} className={a.axis} data-low={x.score === lowAxis || undefined}>
                  <div className={a.axisLabel}>{x.label}</div>
                  <div className={a.axisScore}>{x.score}<small>/5</small></div>
                  <div className={a.axisTrack}><i style={{ width: `${(x.score / 5) * 100}%` }} /></div>
                </div>
              ))}
            </div>
          </div>
        )}

        {d.gc.length > 0 && (
          <div>
            <h3 className={a.labH}>Game Changers · {d.gc.length} of {d.gcMax ?? 3}</h3>
            <ul className={a.gcList}>
              {d.gc.map((g) => <li key={g}><span className={a.gc}>GC</span><span {...bind(g)}>{g}</span></li>)}
            </ul>
          </div>
        )}

        {sample && (
          <div>
            <h3 className={a.labH}>A hand the simulator keeps</h3>
            <Hand cards={sample.cards} images={d.images} bind={bind} />
            <p className={a.small}>{sample.lands} {sample.lands === 1 ? "land" : "lands"}. {sample.reasons.map(plainReason).join(" ")}</p>
          </div>
        )}

        <div className={a.colophon}>
          <span>{d.tagline}</span>
          <span>{d.colorLine}</span>
        </div>
      </div>
    </details>
  );
}

// section ids (on the page) and their nav labels; each has its own address,
// #/decks/<slug>/<id>, so a section can be linked directly
const NAV = [
  ["kills", "Wins"], ["beat", "Beat it"], ["rulings", "Rulings"], ["decklist", "List"], ["mulligan", "Mulligan"],
];
// ids inside the folded Lab notes: linking to one opens them
const LAB_IDS = new Set(["lab", "clock", "build", "ladder"]);

/** Scroll a section into view below whatever sticky bars are pinned. */
function scrollToSection(id: string) {
  const el = document.getElementById(id);
  if (!el) return;
  const h = document.querySelector("header[data-shell]");
  const header = h && getComputedStyle(h).position === "sticky" ? h.getBoundingClientRect().height : 0;
  const nav = document.querySelector(`.${a.nav}`)?.getBoundingClientRect().height ?? 0;
  window.scrollTo({ top: el.getBoundingClientRect().top + window.scrollY - header - nav - (id === "decklist" ? 0 : 20) });
}

export function DeckPage({ slug, section }: { slug: string; section: string | null }) {
  const { data: d, error } = usePageData<DeckPageData>(() => getDeck(slug), [slug]);
  const { bind, preview } = useCardPreview(d?.images);
  // the deck's dye takes over the whole interface while its page is open
  const pipKey = d?.pips.join("");
  useLayoutEffect(() => dyePage(slug, pipKey?.split("")), [slug, pipKey]);
  // Lab notes start folded; a link to anything inside them opens them
  const [labOpen, setLabOpen] = useState(() => !!section && LAB_IDS.has(section));
  useEffect(() => {
    if (section && LAB_IDS.has(section)) setLabOpen(true);
  }, [section]);
  useEffect(() => {
    if (!d || !section) return;
    scrollToSection(section);
    // the web fonts change line heights as they arrive: land on the section again once they're in
    document.fonts?.ready.then(() => scrollToSection(section));
  }, [d, section, labOpen]);
  // the nav marks the section being read: the last one whose top has passed the bars
  const [active, setActive] = useState<string | null>(section);
  useEffect(() => {
    if (!d) return;
    const onScroll = () => {
      const line = (document.querySelector(`.${a.nav}`)?.getBoundingClientRect().bottom ?? 0) + 24;
      let cur: string | null = null, curTop = -Infinity;
      for (const [id] of NAV) {
        const top = document.getElementById(id)?.getBoundingClientRect().top;
        // side by side on a wide screen, "Wins" and "Beat it" start level: the first one counts
        if (top != null && top <= line && top > curTop + 60) { cur = id; curTop = top; }
      }
      setActive(cur);
    };
    onScroll();
    window.addEventListener("scroll", onScroll, { passive: true });
    return () => window.removeEventListener("scroll", onScroll);
  }, [d, labOpen]);
  // on a phone the section nav scrolls sideways: keep the current link in view
  const navRef = useRef<HTMLElement>(null);
  useEffect(() => {
    const nav = navRef.current;
    const cur = nav?.querySelector<HTMLElement>("[aria-current]");
    if (!nav || !cur) return;
    nav.scrollTo({ left: cur.offsetLeft - (nav.clientWidth - cur.offsetWidth) / 2 });
  }, [d, active]);

  if (error) return <div className={a.body}><LoadFailed what="deck" error={error} /></div>;
  if (!d) return <div className={a.loading}>Opening the deck…</div>;

  return (
    <article className={a.deck}>
      <CardPreview p={preview} />
      <Head d={d} />

      <nav ref={navRef} className={a.nav} aria-label="On this page">
        {NAV.map(([id, label]) => (
          <a key={id} href={deckHref(slug, id)}
             aria-current={active === id ? "location" : undefined}
             onClick={(e) => {
               // jumping within the page replaces the address, so Back leaves the deck
               e.preventDefault();
               if (section === id) scrollToSection(id);
               else replaceHash(deckHref(slug, id));
             }}>{label}</a>
        ))}
      </nav>

      <div className={a.body}>
      <div className={d.beat?.length ? a.play : undefined}>
        <HowItWins d={d} />
        <HowToBeat d={d} />
      </div>
      {d.rulings.length > 0 && (
        <Section id="rulings" title="Rulings" aside="the ones that decide games">
          <ul className={a.rulings}>
            {d.rulings.map((r, i) => (
              <li key={i}>
                <p className={a.ruling}>
                  {r.name && <b>{emph(r.name)}</b>}
                  {r.name && r.note && runIn(r.name, r.note)}
                  {emph(r.note)}
                </p>
              </li>
            ))}
          </ul>
        </Section>
      )}

      <Decklist d={d} bind={bind} />

      <Section id="mulligan" title="Mulligan" aside="what to keep">
        <p className={a.p}>{mana(d.mull.strategy)}</p>
        <MulliganTrainer d={d} bind={bind} />
      </Section>

      <LabNotes d={d} open={labOpen} setOpen={setLabOpen} bind={bind} />
      <ArtCredit arts={[d.art]} />
      </div>
    </article>
  );
}

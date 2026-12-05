// Deck scouting report — the Pod Gauntlet "Deck Page" design (DeckPage.dc.html),
// ported to React and driven by the baked per-deck payload (getDeck). One page,
// ordered for the pod (people learning to play the deck, or play against it):
//   hero + The Idea → How It Wins → How to Beat It → the full Decklist → Don't Miss rulings →
//   Mulligan (keep heuristic + trainer) → Lab notes (folded: vital signs, the
//   Tale-of-the-Tape band clock, the full kill ladder, composition,
//   Judges' Card, the model's sample keep). Every section has its own address.
// All deck-specific content comes from the data layer; nothing is hardcoded here.
import { useEffect, useMemo, useRef, useState } from "react";
import { SegmentedControl } from "../../components";
import { getDeck } from "../data";
import type { DeckPage as DeckPageData, KillTree, MullHand } from "../data";
import { usePageData } from "../hooks";
import s from "../pages.module.css";
import { LoadFailed } from "../pagekit";
import { deckHref, replaceHash } from "../router";

// round newsprint mana pips (the design's hero pips)
const PIP: Record<string, string> = { W: "#e8e0c8", U: "#0a6c87", B: "#3a3340", R: "#b8331f", G: "#4f6b1e", C: "#8b8273" };
// composition legend — red marks the wincon bucket, everything else a muted ramp
const MUTED = ["var(--spot)", "#946112", "#6f5577", "#08505f", "#4f6b1e", "#a8662e", "#5b544a", "#0a6c87", "#8b8273", "#b57614", "#7a6f5c", "#2a251d"];

/** Trusted KB strings carry `<br/>` line breaks — render them as real breaks. */
function brk(text: string) {
  return text.split(/<br\s*\/?>/i).map((part, i, a) => (
    <span key={i}>{part}{i < a.length - 1 && <br />}</span>
  ));
}

/** Card hover preview — the baked name → Scryfall-image map (d.images) rendered as
 *  a floating card next to the cursor. bind(name) returns the pointer handlers for
 *  any element showing a card name; it returns {} when no image exists (bulk absent
 *  at bake time, or an unresolved spelling), so previews degrade silently. Mouse =
 *  hover; touch = tap to toggle. */
type PreviewState = { src: string; name: string; x: number; y: number } | null;
type Bind = (name: string) => React.HTMLAttributes<HTMLElement>;

function useCardPreview(images: Record<string, string> | null | undefined): { bind: Bind; preview: PreviewState } {
  const [preview, setPreview] = useState<PreviewState>(null);
  // the preview is pinned to the screen, so it closes when the page moves under it
  useEffect(() => {
    if (!preview) return;
    const close = () => setPreview(null);
    window.addEventListener("scroll", close, { passive: true, once: true });
    return () => window.removeEventListener("scroll", close);
  }, [preview]);
  const bind: Bind = (name) => {
    const src = images?.[name];
    if (!src) return {};
    // keyboard: a previewable name is a tab stop; focus shows the card beside it, Escape hides it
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
      onPointerLeave: () => setPreview(null),
      onPointerDown: (e) => {
        if (e.pointerType !== "mouse") setPreview((p) => (p?.src === src ? null : { src, name, x: e.clientX, y: e.clientY }));
      },
      onFocus: (e) => { if (e.currentTarget.matches(":focus-visible")) setPreview(atEl(e.currentTarget)); },
      onBlur: () => setPreview(null),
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
  const W = 250, H = Math.round(W * 1.395), pad = 10, off = 18;   // Scryfall 'normal' is 488×680
  const right = p.x + off + W <= window.innerWidth - pad;
  const x = right ? p.x + off : Math.max(pad, p.x - off - W);
  const y = Math.min(Math.max(pad, p.y - H / 2), Math.max(pad, window.innerHeight - H - pad));
  return (
    <img src={p.src} alt={p.name} width={W} height={H}
      style={{ position: "fixed", left: x, top: y, width: W, height: H, zIndex: 60, pointerEvents: "none",
               borderRadius: 12, background: "var(--ink)", boxShadow: "0 10px 28px rgba(22,19,15,.45)" }} />
  );
}

function Pips({ letters, size = 15 }: { letters: string[]; size?: number }) {
  return (
    <span style={{ display: "flex", gap: 5 }}>
      {letters.map((p, i) => (
        <i key={i} style={{ width: size, height: size, borderRadius: "50%", border: "1.5px solid var(--ink)", background: PIP[p] ?? PIP.C, display: "inline-block" }} />
      ))}
    </span>
  );
}

// Kill-line kinds in the pod's words (the registry tags are lab shorthand: "decap" = the
// line kills one player in combat, "enabler" = it sets up another line).
const CHIP_LABEL: Record<string, string> = {
  decap: "Combat", table: "Whole table", combo: "Combo", enabler: "Setup",
};
function Chip({ text, primary }: { text: string; primary?: boolean }) {
  const c = primary ? "var(--acc)" : "var(--spot)";
  if (!text) return null;
  return (
    <span style={{ fontFamily: "var(--mono)", fontSize: 11, letterSpacing: ".06em", textTransform: "uppercase", color: c, border: `1px solid ${c}`, padding: "1px 6px" }}>{CHIP_LABEL[text] ?? text}</span>
  );
}

/** The Tale-of-the-Tape band chart: decap / table medians (or ranges) on a turn axis. */
function ClockChart({ clock }: { clock: DeckPageData["clock"] }) {
  const mL = 50, mR = 728;
  const span = clock.axisTo - clock.axisFrom || 1;
  const x = (t: number) => mL + ((t - clock.axisFrom) / span) * (mR - mL);
  const kindColor = (k: string) => (k === "table" ? "var(--acc)" : "var(--spot2)");
  const rowY: Record<string, number> = { decap: 30, table: 70 };
  const rowH = 28;
  if (!clock.bands.length) return null;
  return (
    <svg viewBox="0 0 760 140" style={{ width: "100%", height: "auto", display: "block" }}>
      <line x1={mL} y1={112} x2={mR} y2={112} stroke="#16130f" strokeWidth={1} />
      {clock.ticks.map((t, i) => (
        <g key={`t${i}`}>
          <line x1={x(t)} y1={109} x2={x(t)} y2={115} stroke="#8b8273" strokeWidth={0.8} />
          <text x={x(t)} y={130} fontSize={11} fontFamily="'IBM Plex Mono',monospace" fill="var(--ink3)" textAnchor="middle">T{t}</text>
        </g>
      ))}
      {clock.bands.map((b, i) => {
        const y = rowY[b.kind] ?? 30;
        const col = kindColor(b.kind);
        return (
          <g key={`b${i}`}>
            <text x={mL - 8} y={y + rowH / 2 + 4} fontSize={11} fontFamily="'Oswald',sans-serif" fontWeight={600} fill="#16130f" textAnchor="end">{b.label.toUpperCase()}</text>
            {b.from === b.to ? (
              <>
                <line x1={x(b.from)} y1={y} x2={x(b.from)} y2={112} stroke={col} strokeWidth={1} strokeDasharray="2 3" opacity={0.5} />
                <circle cx={x(b.from)} cy={y + rowH / 2} r={8} fill={col} />
                <text x={x(b.from) + 14} y={y + rowH / 2 + 4} fontSize={12} fontFamily="'Oswald',sans-serif" fontWeight={700} fill={col}>T{b.from}</text>
              </>
            ) : (
              <>
                <rect x={x(b.from)} y={y} width={x(b.to) - x(b.from)} height={rowH} fill={col} opacity={0.92} />
                <text x={(x(b.from) + x(b.to)) / 2} y={y + rowH / 2 + 4} fontSize={11} fontFamily="'IBM Plex Mono',monospace" fill="#f1ecdf" textAnchor="middle">T{b.from}–{b.to}</text>
                {b.typical != null && (
                  <>
                    <line x1={x(b.typical)} y1={y - 4} x2={x(b.typical)} y2={y + rowH + 4} stroke="#16130f" strokeWidth={1.5} />
                    <text x={x(b.typical)} y={y - 7} fontSize={11} fontFamily="'IBM Plex Mono',monospace" fill="#16130f" textAnchor="middle">typ T{b.typical}</text>
                  </>
                )}
              </>
            )}
          </g>
        );
      })}
    </svg>
  );
}

function ClockCell({ c }: { c: DeckPageData["clock"]["headline"][number] }) {
  return (
    <div style={{ padding: "14px 18px", textAlign: "center" }}>
      <div style={{ fontFamily: "var(--mono)", fontSize: 11, letterSpacing: ".12em", textTransform: "uppercase", color: "var(--ink2)" }}>{c.label}</div>
      <div style={{ fontFamily: "var(--disp)", fontWeight: 700, fontSize: 40, lineHeight: 1, marginTop: 4, color: c.kind === "table" ? "var(--acc)" : "var(--ink)" }}>{c.value}</div>
      <div style={{ fontFamily: "var(--mono)", fontSize: 11, color: "var(--ink3)", marginTop: 2, textTransform: "uppercase" }}>{c.sub}</div>
    </div>
  );
}

/** Beatdown board-power → alpha curve (Eldrazi): area curve vs a lethal reference line. */
function KillCurve({ kt }: { kt: KillTree }) {
  const c = kt.curve;
  if (!c || !c.length || kt.lethalAt == null) return null;
  const mL = 46, mR = 712, t0 = c[0].t, t1 = c[c.length - 1].t;
  const yMax = Math.max(kt.lethalAt, ...c.map((p) => p.p)) * 1.14;
  const base = 74, top = 12;
  const x = (t: number) => mL + ((t - t0) / (t1 - t0 || 1)) * (mR - mL);
  const y = (p: number) => base - (p / yMax) * (base - top);
  let d = `M ${x(t0)} ${base}`;
  c.forEach((p) => (d += ` L ${x(p.t)} ${y(p.p)}`));
  d += ` L ${x(t1)} ${base} Z`;
  const ly = y(kt.lethalAt);
  return (
    <svg viewBox="0 0 760 94" style={{ width: "100%", height: "auto", display: "block" }}>
      <path d={d} fill="var(--spot)" opacity={0.13} />
      <line x1={mL} y1={base} x2={mR} y2={base} stroke="#16130f" strokeWidth={1} />
      <line x1={mL} y1={ly} x2={mR} y2={ly} stroke="var(--acc)" strokeWidth={1} strokeDasharray="4 3" />
      <text x={mR} y={ly - 4} fontSize={11} fontFamily="'IBM Plex Mono',monospace" fill="var(--acc)" textAnchor="end">{kt.lethalLabel ?? "lethal"}</text>
      <polyline points={c.map((p) => `${x(p.t)},${y(p.p)}`).join(" ")} fill="none" stroke="var(--spot2)" strokeWidth={2} />
      {c.map((p, i) => (
        <g key={i}>
          <circle cx={x(p.t)} cy={y(p.p)} r={2.8} fill="var(--spot2)" />
          <text x={x(p.t)} y={base + 14} fontSize={11} fontFamily="'IBM Plex Mono',monospace" fill="var(--ink3)" textAnchor="middle">T{p.t}</text>
        </g>
      ))}
    </svg>
  );
}

/** The how-it-kills index glyph flips with the kill module's mode. */
function KillIdx({ mode, i }: { mode: string; i: number }) {
  if (mode === "vectors") return <span style={{ fontFamily: "var(--disp)", fontWeight: 700, fontSize: 17, color: "var(--spot)" }}>↗</span>;
  if (mode === "beatdown") {
    return (
      <svg width={18} height={16} viewBox="0 0 18 16" style={{ display: "block" }}>
        <rect x={0} y={9} width={4} height={7} fill="var(--spot)" />
        <rect x={6} y={5} width={4} height={11} fill="var(--spot)" />
        <rect x={12} y={0} width={4} height={16} fill="var(--acc)" />
      </svg>
    );
  }
  return <span style={{ fontFamily: "var(--disp)", fontWeight: 700, fontSize: 16, color: "var(--ink3)" }}>{String(i + 1).padStart(2, "0")}</span>;
}

const SectionBand = ({ id, title, hint, paper2 }: { id?: string; title: string; hint?: string; paper2?: boolean }) => (
  <div id={id} className={s.scoutBand} style={paper2 ? { background: "var(--paper2)" } : undefined}>
    <span className={s.scoutTick} />
    <h2 className={s.scoutBandTitle}>{title}</h2>
    {hint && <span className={s.scoutBandHint}>{hint}</span>}
  </div>
);

const KickerBand = ({ id, kicker, hint, paper2 }: { id?: string; kicker: string; hint?: string; paper2?: boolean }) => (
  <div id={id} className={s.scoutBand} style={paper2 ? { background: "var(--paper2)" } : undefined}>
    <h2 className={s.scoutKicker}>{kicker}</h2>
    <span style={{ flex: 1, height: 1, background: "var(--hair)" }} />
    {hint && <span className={s.scoutBandHint}>{hint}</span>}
  </div>
);

/** Keep-or-mull drill on baked hands. The verdict is the AUTHORITATIVE deck_sim
 *  keep_hand, computed in Python and baked — the client only reveals + scores it. */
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
    <>
      <SectionBand title="Mulligan Trainer" hint="keep or mull?" paper2 />
      <div style={{ background: "var(--paper2)", padding: "16px 26px 6px" }}>
        <p style={{ fontSize: 13.5, lineHeight: 1.5, color: "var(--ink2)", maxWidth: "65ch", margin: "0 0 14px", textWrap: "pretty" }}>
          Keep or mulligan each hand, then see what the simulator would do. It keeps a hand with{" "}
          <strong style={{ color: "var(--ink)" }}>{m.minLands}–{m.maxLands} lands</strong> that also has{" "}
          <strong style={{ color: "var(--ink)" }}>{[m.bottleneck, ...m.also].map((ax) => plainAxis(ax, m.axisGloss[ax])).join(", or ")}</strong>.
          That's a simpler rule than the advice above; when they disagree, go with the advice.
        </p>
        <div className={s.handGrid} style={{ marginBottom: 14 }}>
          {hand.cards.map((c, i) => (
            <div key={i} className={s.scoutHandCard} {...bind(c.n)}>
              <span style={{ fontFamily: "var(--mono)", fontSize: 11, fontWeight: 600, color: "var(--spot)" }}>{c.land ? "▦" : c.cmc ?? "—"}</span>
              <span style={{ fontFamily: "var(--disp)", fontWeight: 500, fontSize: 11, lineHeight: 1.08, textTransform: "uppercase", flex: 1 }}>{c.n}</span>
              <span style={{ display: "flex", flexWrap: "wrap", gap: 3 }}>
                {c.tags.filter((t) => t !== "LAND").map((t) => (
                  <span key={t} style={{ fontFamily: "var(--mono)", fontSize: 11, letterSpacing: ".04em", color: "var(--ink3)", border: "1px solid var(--hair)", padding: "1px 3px" }}>{TAG_LABEL[t] ?? t}</span>
                ))}
              </span>
            </div>
          ))}
        </div>
        <div style={{ fontFamily: "var(--mono)", fontSize: 11, letterSpacing: ".06em", textTransform: "uppercase", color: "var(--ink3)", marginBottom: 12 }}>{hand.lands} lands in hand</div>
        {guess === null ? (
          <div style={{ display: "flex", gap: 10 }}>
            <button onClick={() => answer(true)} style={{ flex: 1, fontFamily: "var(--disp)", fontWeight: 600, fontSize: 15, letterSpacing: ".1em", textTransform: "uppercase", padding: 11, background: "var(--good)", color: "var(--paper)", border: "none", cursor: "pointer" }}>Keep</button>
            <button onClick={() => answer(false)} style={{ flex: 1, fontFamily: "var(--disp)", fontWeight: 600, fontSize: 15, letterSpacing: ".1em", textTransform: "uppercase", padding: 11, background: "transparent", color: "var(--ink)", border: "1.5px solid var(--ink)", cursor: "pointer" }}>Mulligan</button>
          </div>
        ) : (
          <div style={{ border: "1.5px solid var(--ink)", padding: "13px 15px" }}>
            <div style={{ display: "flex", alignItems: "center", gap: 12, flexWrap: "wrap", marginBottom: 9 }}>
              <span style={{ fontFamily: "var(--disp)", fontWeight: 700, fontSize: 15, letterSpacing: ".08em", textTransform: "uppercase", color: hand.keep ? "var(--good)" : "var(--acc)" }}>Simulator: {hand.keep ? "keep" : "mulligan"}</span>
              <span style={{ fontFamily: "var(--mono)", fontSize: 11, fontWeight: 600, color: guess === hand.keep ? "var(--good)" : "var(--acc)" }}>{guess === hand.keep ? "✓ you agreed" : `✗ you said ${guess ? "keep" : "mulligan"}`}</span>
              <button onClick={next} style={{ marginLeft: "auto", fontFamily: "var(--mono)", fontSize: 11, textTransform: "uppercase", letterSpacing: ".06em", background: "var(--ink)", color: "var(--paper)", border: "none", padding: "7px 13px", cursor: "pointer" }}>next hand →</button>
            </div>
            <div style={{ display: "flex", flexDirection: "column", gap: 5 }}>
              {hand.reasons.map((r, i) => (
                <div key={i} style={{ display: "grid", gridTemplateColumns: "auto 1fr", gap: 8, fontSize: 12.5, lineHeight: 1.4, color: "var(--ink2)" }}>
                  <span style={{ fontFamily: "var(--mono)", color: "var(--ink3)" }}>·</span><span>{plainReason(r)}</span>
                </div>
              ))}
            </div>
          </div>
        )}
        {score.seen > 0 && (
          <div style={{ fontFamily: "var(--mono)", fontSize: 11, letterSpacing: ".06em", textTransform: "uppercase", color: "var(--ink3)", marginTop: 11 }}>
            agreed {score.agree}/{score.seen} · {Math.round((100 * score.agree) / score.seen)}%
          </div>
        )}
      </div>
    </>
  );
}

/** The full 100-card list grouped by the Summary's functional buckets, with a
 *  role/type toggle, copy button, and the mana curve — the pick-up-and-play reference. */
function Decklist({ d, bind }: { d: DeckPageData; bind: Bind }) {
  const dl = d.decklist;
  const [copied, setCopied] = useState(false);
  const [view, setView] = useState<"role" | "type">("role");
  // no hover on a touch screen: the hint says tap
  const touch = useMemo(() => window.matchMedia?.("(hover: none)").matches ?? false, []);
  if (!dl) return null;
  const cb = bind(dl.commander.n);
  const buckets = view === "type" && dl.groupsByType ? dl.groupsByType : dl.groups;
  const gcSet = new Set(d.gc);
  const curveMax = Math.max(1, ...(dl.curve ?? []).map((c) => c.n));
  const copy = () => navigator.clipboard?.writeText(dl.text).then(
    () => { setCopied(true); setTimeout(() => setCopied(false), 1600); },
    () => {},
  );
  return (
    <>
      <SectionBand id="decklist" title="The Decklist" hint={`${dl.total} cards · ${d.images ? `${touch ? "tap" : "hover"} a name to see the card` : "pick up & play"}`} />
      <div className={s.scoutBody}>
        <div className={s.scoutDlControls}>
          {dl.groupsByType && (
            <SegmentedControl
              aria-label="group the decklist"
              options={[{ value: "role", label: "By role" }, { value: "type", label: "By type" }]}
              value={view}
              onChange={(v) => setView(v as "role" | "type")}
            />
          )}
          <button className={s.copyBtn} onClick={copy}>{copied ? "copied ✓" : "copy list"}</button>
        </div>
        {dl.curve && (
          <div style={{ display: "flex", alignItems: "flex-end", gap: 8, marginBottom: 16 }}>
            <div style={{ fontFamily: "var(--mono)", fontSize: 11, letterSpacing: ".08em", textTransform: "uppercase", color: "var(--ink2)", writingMode: "vertical-rl", transform: "rotate(180deg)", alignSelf: "stretch", display: "flex", alignItems: "center" }}>Mana curve</div>
            <div style={{ display: "flex", alignItems: "flex-end", gap: 7, height: 74, flex: 1 }}>
              {dl.curve.map((b) => (
                <div key={b.cmc} style={{ flex: 1, display: "flex", flexDirection: "column", alignItems: "center", gap: 4, height: "100%", justifyContent: "flex-end" }}>
                  <span style={{ fontFamily: "var(--mono)", fontSize: 11, color: "var(--ink2)" }}>{b.n || ""}</span>
                  <div style={{ width: "100%", height: `${(b.n / curveMax) * 100}%`, background: "var(--ink2)", minHeight: 2 }} />
                  <span style={{ fontFamily: "var(--mono)", fontSize: 11, color: "var(--ink3)" }}>{b.cmc}</span>
                </div>
              ))}
            </div>
          </div>
        )}
        <div style={{ fontFamily: "var(--mono)", fontSize: 11, letterSpacing: ".06em", textTransform: "uppercase", color: "var(--ink)", borderBottom: "1.5px solid var(--ink)", paddingBottom: 7, marginBottom: 12 }}>
          Commander · <span {...cb} style={{ fontWeight: 600, ...cb.style }}>{dl.commander.n}</span>{dl.commander.gc && <span className={s.dlGc}>GC</span>}
        </div>
        <div className={s.scoutDlCols}>
          {buckets.map((g, i) => (
            <div key={`${view}-${i}`} style={{ breakInside: "avoid", marginBottom: 15 }}>
              <div style={{ display: "flex", alignItems: "baseline", gap: 8, borderBottom: "1px solid var(--hair)", paddingBottom: 5, marginBottom: 6 }}>
                <span style={{ fontFamily: "var(--disp)", fontWeight: 600, fontSize: 12.5, letterSpacing: ".06em", textTransform: "uppercase" }}>{g.name}</span>
                <span style={{ fontFamily: "var(--mono)", fontSize: 11, color: "var(--ink3)", marginLeft: "auto" }}>{g.count}</span>
              </div>
              {g.cards.map((c, j) => (
                <div key={j} style={{ display: "flex", alignItems: "center", gap: 7, fontSize: 12.5, lineHeight: 1.5, color: "var(--ink)" }}>
                  <span {...bind(c.n)}>{c.n}</span>{(c.gc || gcSet.has(c.n)) && <span className={s.dlGc}>GC</span>}
                </div>
              ))}
            </div>
          ))}
        </div>
      </div>
    </>
  );
}

/** How It Kills — the kill module, flipping ladder / vectors / beatdown by mode. */
function HowItKills({ d }: { d: DeckPageData }) {
  const kt = d.killTree;
  // fall back to the Summary finishers for any deck without a registry kill tree
  const lines = kt
    ? kt.lines.map((l, i) => ({ tag: l.tag, primary: l.primary, need: l.need, kill: l.kill, clock: l.clock, i }))
    : d.finishers.map((f, i) => ({ tag: f.tag, primary: i === 0, need: f.name, kill: f.note, clock: "", i }));
  const mode = kt?.mode ?? "ladder";
  return (
    <>
      <SectionBand id="ladder" title="How It Kills" hint={kt?.caption ?? "how it wins"} />
      <div style={{ padding: "18px 26px 8px" }}>
        {kt && (
          <div style={{ display: "grid", gridTemplateColumns: "auto 1fr", gap: 11, alignItems: "start", marginBottom: 14 }}>
            <span style={{ fontFamily: "var(--mono)", fontSize: 11, letterSpacing: ".08em", textTransform: "uppercase", color: "var(--spot)", border: "1px solid var(--spot)", padding: "3px 6px", whiteSpace: "nowrap", marginTop: 1 }}>The engine</span>
            <span style={{ fontFamily: "var(--serif)", fontSize: 13, lineHeight: 1.45, color: "var(--ink2)" }}>{brk(kt.root)}</span>
          </div>
        )}
        {kt?.curve && (
          <div style={{ margin: "2px 0 15px" }}>
            <div style={{ fontFamily: "var(--mono)", fontSize: 11, letterSpacing: ".08em", textTransform: "uppercase", color: "var(--ink3)", marginBottom: 5 }}>Board power → alpha · goldfish</div>
            <KillCurve kt={kt} />
          </div>
        )}
        <div style={{ display: "flex", flexDirection: "column", gap: 9 }}>
          {lines.map((l) => (
            <div key={l.i} style={{ display: "grid", gridTemplateColumns: "30px 1fr auto 1.25fr", gap: 11, alignItems: "center", borderTop: "1px solid var(--hair2)", paddingTop: 9 }}>
              <KillIdx mode={mode} i={l.i} />
              <span style={{ fontFamily: "var(--serif)", fontSize: 12.5, lineHeight: 1.4, color: "var(--ink2)" }}>{brk(l.need)}</span>
              <span style={{ fontFamily: "var(--mono)", color: "var(--ink3)", fontSize: 13 }}>→</span>
              <div>
                <div style={{ fontFamily: "var(--serif)", fontSize: 12.5, lineHeight: 1.35 }}>{brk(l.kill)}</div>
                <div style={{ display: "flex", gap: 9, alignItems: "center", marginTop: 3 }}>
                  <Chip text={l.tag} primary={l.primary} />
                  {l.clock && <span style={{ fontFamily: "var(--mono)", fontSize: 11, color: "var(--ink3)" }}>⏱ {l.clock}</span>}
                </div>
              </div>
            </div>
          ))}
        </div>
        {kt && (
          <>
            <div style={{ display: "flex", gap: 10, alignItems: "baseline", marginTop: 12, paddingTop: 10, borderTop: "1px solid var(--hair)", fontSize: 12, lineHeight: 1.45, color: "var(--ink2)" }}>
              <span style={{ fontFamily: "var(--mono)", fontSize: 11, letterSpacing: ".08em", textTransform: "uppercase", color: "var(--ink)", flex: "none" }}>{kt.stallLabel}</span>
              <span>{brk(kt.stall)}</span>
            </div>
            <div style={{ fontFamily: "var(--mono)", fontSize: 11, color: "var(--ink3)", marginTop: 6 }}>{kt.src}</div>
          </>
        )}
      </div>
    </>
  );
}

// section ids (on the page) and their nav labels; each has its own address,
// #/decks/<slug>/<id>, so a section can be linked directly
const NAV = [
  ["kills", "How it wins"], ["beat", "How to beat it"], ["decklist", "Decklist"], ["rulings", "Rulings"],
  ["mulligan", "Mulligan"], ["lab", "Lab notes"],
];
// ids that live inside the folded Lab notes: linking to one opens it
// ("clock" and "build" are older addresses that pointed at Full-mode sections)
const LAB_IDS = new Set(["lab", "clock", "build"]);

/** Scroll a section into view below the sticky app header and deck nav. */
function scrollToSection(id: string) {
  const el = document.getElementById(id);
  if (!el) return;
  // on phones the app header scrolls away on deck pages (CSS), so only a sticky one counts
  const h = document.querySelector("header");
  const header = h && getComputedStyle(h).position === "sticky" ? h.getBoundingClientRect().height : 0;
  const nav = document.querySelector(`.${s.scoutNav}`)?.getBoundingClientRect().height ?? 0;
  window.scrollTo({ top: el.getBoundingClientRect().top + window.scrollY - header - nav - 8 });
}

/** The pod's kill-line list: what the deck needs, and how it wins with it. */
// The mulligan model speaks in lab shorthand ("lands 2 vs band 2-4 → ok", "BOARD (…):
// satisfied"); the pod reads sentences. Keyed on mulligan_trainer.verdict()'s exact formats,
// so an unknown reason falls through unchanged rather than being guessed at.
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
// hand-card tags from the model's buckets; "DIG" is card selection
const TAG_LABEL: Record<string, string> = { DIG: "DRAW", KEY: "KEY", TUTOR: "TUTOR", RAMP: "RAMP" };

function HowItWins({ d }: { d: DeckPageData }) {
  return (
    <>
      <SectionBand id="kills" title="How It Wins" hint={d.briefKillsCaption} />
      <div className={s.scoutBody}>
        {d.killTree && (d.killTree.pod?.engine || d.killTree.root) && (
          <p className={s.scoutEngine}>
            <span className={s.scoutEngineLabel}>The engine</span>
            <span>{d.killTree.pod?.engine ?? brk(d.killTree.root)}</span>
          </p>
        )}
        <ol className={s.scoutKills}>
          {d.briefKills.map((l, i) => (
            <li key={i}>
              <span className={s.scoutKillIdx}>{l.idx}</span>
              <div>
                <div className={s.scoutKillLine}>{l.line}</div>
                <div className={s.scoutKillMeta}>
                  <Chip text={l.tag} primary={l.primary} />
                  {l.clock && <span className={s.scoutKillClock}>{l.clock}</span>}
                </div>
              </div>
            </li>
          ))}
        </ol>
        <p className={s.scoutKillsNote}>
          Each line's turn is the simulated median when that line is the one that comes together,
          with no one interfering, so it can differ from the deck's overall kill turn on the Decks page.
        </p>
      </div>
    </>
  );
}

/** Playing against a deck is half of what the pod reads a page for (critique F6). */
function HowToBeat({ d }: { d: DeckPageData }) {
  if (!d.beat?.length) return null;
  return (
    <>
      <SectionBand id="beat" title="How to Beat It" hint="when it's across the table" />
      <div className={s.scoutBody}>
        <ul className={s.scoutBeat}>
          {d.beat.map((b, i) => <li key={i}>{b}</li>)}
        </ul>
      </div>
    </>
  );
}

export function DeckPage({ slug, section }: { slug: string; section: string | null }) {
  const { data: d, error } = usePageData<DeckPageData>(() => getDeck(slug), [slug]);
  const { bind, preview } = useCardPreview(d?.images);
  // Lab notes start folded; a link to anything inside them opens them. Not remembered:
  // every deck page opens the same way.
  const [labOpen, setLabOpen] = useState(() => !!section && LAB_IDS.has(section));
  useEffect(() => {
    if (section && LAB_IDS.has(section)) setLabOpen(true);
  }, [section]);
  // a section address scrolls to that section once the deck has loaded (and, for a
  // lab section, once the notes have opened)
  useEffect(() => {
    if (d && section) scrollToSection(section);
  }, [d, section, labOpen]);
  // the nav marks the section being read, tracked from the scroll position (critique F29):
  // the last section whose top has passed the band just under the sticky bars
  const [active, setActive] = useState<string | null>(section);
  useEffect(() => {
    if (!d) return;
    const onScroll = () => {
      const line = (document.querySelector(`.${s.scoutNav}`)?.getBoundingClientRect().bottom ?? 0) + 24;
      let cur: string | null = null;
      for (const [id] of NAV) {
        const el = document.getElementById(id);
        if (el && el.getBoundingClientRect().top <= line) cur = id;
      }
      setActive(cur);
    };
    onScroll();
    window.addEventListener("scroll", onScroll, { passive: true });
    return () => window.removeEventListener("scroll", onScroll);
  }, [d, labOpen]);
  // on a phone the section nav scrolls sideways: keep the current section's link in view
  const navRef = useRef<HTMLElement>(null);
  useEffect(() => {
    const nav = navRef.current;
    const cur = nav?.querySelector<HTMLElement>("[aria-current]");
    if (!nav || !cur) return;
    nav.scrollTo({ left: cur.offsetLeft - (nav.clientWidth - cur.offsetWidth) / 2 });
  }, [d, active]);

  if (error) return <LoadFailed what="deck" error={error} />;
  if (!d) return <div className={s.loading}>loading deck…</div>;

  const compTotal = d.composition.reduce((sum, b) => sum + b.count, 0) || 1;
  const lowAxis = d.axes.length ? Math.min(...d.axes.map((a) => a.score)) : 0;
  // a real baked keep-hand + the model's own reasons (card-accurate)
  const sample = d.mulligan?.hands.find((h) => h.keep) ?? null;

  return (
    <article className={s.scout} style={{ ["--spot" as string]: "#0b6478", ["--spot2" as string]: "#08505f" } as React.CSSProperties}>
      <CardPreview p={preview} />
      {/* the app header's breadcrumb is the way back to the deck list (critique F9) */}
      {/* sticky section nav */}
      <nav ref={navRef} className={s.scoutNav} aria-label="On this page">
        {NAV.map(([id, label]) => (
          <a key={id} className={s.nv} href={deckHref(slug, id)}
             aria-current={active === id ? "location" : undefined}
             onClick={(e) => {
               // jumping within the page replaces the address, so Back leaves the deck
               // instead of walking back through its sections (critique F20)
               e.preventDefault();
               if (section === id) scrollToSection(id);
               else replaceHash(deckHref(slug, id));
             }}>{label}</a>
        ))}
      </nav>

      {/* hero */}
      <div id="overview" className={s.scoutHero}>
        <div style={{ minWidth: 0 }}>
          <h1 className={s.scoutTitle}>{d.name}</h1>
          <div style={{ display: "flex", alignItems: "center", gap: 11, flexWrap: "wrap" }}>
            <Pips letters={d.pips} />
            <span style={{ fontFamily: "var(--mono)", fontSize: 12.5, color: "var(--ink2)" }}>{d.commander} · {d.archetype}</span>
          </div>
          <p className={s.scoutTerms}>
            <strong>Bracket {d.bracket}</strong> is the pod's agreed power level.{" "}
            <strong>{d.gc.length} of 3 Game Changers</strong>: high-impact cards on the official list, and a
            deck may run up to three.
          </p>
        </div>
        <div className={s.scoutIdea}>
          <div className={s.scoutIdeaHead}>The Idea</div>
          <div style={{ fontSize: 13, lineHeight: 1.5, padding: "11px 14px 13px" }}>{d.idea}</div>
        </div>
      </div>

      {/* ===== for the pod: how it plays ===== */}
      <HowItWins d={d} />
      <HowToBeat d={d} />
      <Decklist d={d} bind={bind} />

      {d.rulings.length > 0 && (
        <>
          <KickerBand id="rulings" kicker="Don't Miss" hint="rulings that decide games" />
          <div className={s.scoutRulings}>
            {d.rulings.map((r, i) => (
              <div key={i} style={{ display: "grid", gridTemplateColumns: "auto 1fr", gap: 10 }}>
                <span style={{ width: 8, height: 8, background: "var(--spot)", flex: "none", marginTop: 5 }} />
                <div>
                  {r.name && <div style={{ fontFamily: "var(--disp)", fontWeight: 600, fontSize: 15, lineHeight: 1.3, letterSpacing: ".01em", textWrap: "pretty" }}>{r.name}</div>}
                  <div style={{ fontSize: 13, lineHeight: 1.45, color: "var(--ink2)", marginTop: 2 }}>{r.note}</div>
                </div>
              </div>
            ))}
          </div>
        </>
      )}

      <SectionBand id="mulligan" title="Mulligan" hint="what to keep" />
      <div className={s.scoutBody}>
        <p className={s.scoutMullNote}>{d.mull.strategy}</p>
      </div>
      <MulliganTrainer d={d} bind={bind} />

      {/* ===== for the owner: the lab's numbers, folded away ===== */}
      <details id="lab" className={s.scoutLab} open={labOpen}
               onToggle={(e) => setLabOpen((e.currentTarget as HTMLDetailsElement).open)}>
        <summary className={s.scoutLabSummary}>
          <span className={s.scoutLabTitle}>Lab notes</span>
          <span className={s.scoutLabHint}>simulated kill clocks, the full kill ladder, scores and build stats</span>
        </summary>

        {/* vital signs */}
        <div className={s.scoutVitals}>
          {d.vitals.map((v, i) => (
            <div key={i} className={s.scoutVital}>
              <div style={{ fontFamily: "var(--mono)", fontSize: 11, letterSpacing: ".14em", textTransform: "uppercase", color: "var(--ink3)", marginBottom: 7 }}>{v.label}</div>
              <div style={{ fontFamily: "var(--disp)", fontWeight: 700, fontSize: i === 0 ? 30 : 22, lineHeight: i === 0 ? 1 : 1.04, textTransform: i === 0 ? "none" : "uppercase", color: v.accent ? "var(--acc)" : "var(--ink)" }}>{v.value}</div>
              <div style={{ fontFamily: "var(--mono)", fontSize: 11, color: "var(--ink3)", marginTop: 6, letterSpacing: ".03em" }}>{v.sub}</div>
            </div>
          ))}
        </div>

        {/* clock */}
        <div id="clock" className={s.scoutClockBar}>
          <span style={{ fontFamily: "var(--disp)", fontWeight: 600, fontSize: 18, letterSpacing: ".24em", textTransform: "uppercase", whiteSpace: "nowrap" }}>Tale of the Tape</span>
          <span style={{ flex: 1, height: 1, background: "var(--paper)", opacity: 0.4 }} />
          <span style={{ fontFamily: "var(--mono)", fontSize: 11, letterSpacing: ".1em", textTransform: "uppercase", opacity: 0.85 }}>{d.clock.sub}</span>
        </div>
        <div style={{ padding: "20px 26px 24px" }}>
          <div style={{ display: "grid", gridTemplateColumns: "1fr 56px 1fr", alignItems: "stretch", border: "1.5px solid var(--ink)", marginBottom: 14 }}>
            {d.clock.headline[0] && <ClockCell c={d.clock.headline[0]} />}
            <div style={{ display: "flex", alignItems: "center", justifyContent: "center", fontFamily: "var(--disp)", fontWeight: 700, fontSize: 18, color: "var(--paper)", background: "var(--ink)" }}>VS</div>
            {d.clock.headline[1] && <ClockCell c={d.clock.headline[1]} />}
          </div>
          {d.clock.note && (
            <div style={{ display: "grid", gridTemplateColumns: "auto 1fr", gap: 10, alignItems: "start", marginBottom: 14 }}>
              <span style={{ fontFamily: "var(--mono)", fontSize: 11, letterSpacing: ".06em", textTransform: "uppercase", color: "var(--acc)", border: "1px solid var(--acc)", padding: "3px 6px", whiteSpace: "nowrap", marginTop: 1 }}>{d.clock.noteLabel}</span>
              <span style={{ fontSize: 12.5, lineHeight: 1.45, color: "var(--ink2)" }}>{d.clock.note}</span>
            </div>
          )}
          <ClockChart clock={d.clock} />
          <div style={{ fontSize: 12.5, lineHeight: 1.45, color: "var(--ink2)", marginTop: 8 }}>{d.clock.caption} <span style={{ fontFamily: "var(--mono)", fontSize: 11, color: "var(--ink3)" }}>{d.clock.src}</span></div>
        </div>

        <HowItKills d={d} />

        {/* for the record */}
        <KickerBand id="build" kicker="For the record" hint="100 cards · the build" paper2 />
        <div className={s.buildGrid}>
          <div className={s.buildComp}>
            <div style={{ fontFamily: "var(--mono)", fontSize: 11, letterSpacing: ".1em", textTransform: "uppercase", color: "var(--ink2)", marginBottom: 9 }}>Composition</div>
            <div style={{ display: "flex", height: 30, border: "1.5px solid var(--ink)" }}>
              {d.composition.map((b, i) => (
                <div key={i} style={{ width: `${(b.count / compTotal) * 100}%`, background: b.win ? "var(--acc)" : MUTED[i % MUTED.length] }} />
              ))}
            </div>
            <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: "5px 22px", marginTop: 12 }}>
              {d.composition.map((b, i) => (
                <span key={i} style={{ display: "grid", gridTemplateColumns: "auto 1fr auto", alignItems: "center", gap: 7, fontFamily: "var(--mono)", fontSize: 11, letterSpacing: ".02em", textTransform: "uppercase", color: "var(--ink2)", minWidth: 0 }}>
                  <span style={{ width: 10, height: 10, background: b.win ? "var(--acc)" : MUTED[i % MUTED.length], border: "1px solid var(--ink)", flex: "none", display: "inline-block" }} />
                  <span style={{ overflow: "hidden", textOverflow: "ellipsis", whiteSpace: "nowrap" }}>{b.name}</span>
                  <span style={{ color: "var(--ink)", fontWeight: 600 }}>{b.count}</span>
                </span>
              ))}
            </div>
          </div>
          <div style={{ padding: "18px 26px 22px 22px" }}>
            <div style={{ fontFamily: "var(--mono)", fontSize: 11, letterSpacing: ".1em", textTransform: "uppercase", color: "var(--ink2)", marginBottom: 11 }}>The Judges' Card · {d.axesTotal}</div>
            <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 9, marginBottom: 15 }}>
              {d.axes.map((a, i) => {
                const lc = a.score === lowAxis ? "var(--ink2)" : "var(--ink)";
                return (
                  <div key={i} style={{ border: "1px solid var(--hair)", padding: "9px 11px" }}>
                    <div style={{ fontFamily: "var(--mono)", fontSize: 11, letterSpacing: ".04em", textTransform: "uppercase", color: "var(--ink2)" }}>{a.label}</div>
                    <div style={{ fontFamily: "var(--disp)", fontWeight: 700, fontSize: 21, lineHeight: 1, margin: "5px 0 6px", color: lc }}>{a.score}<span style={{ fontFamily: "var(--mono)", fontSize: 11, color: "var(--ink3)", fontWeight: 400 }}>/5</span></div>
                    <div style={{ height: 7, background: "var(--hair2)" }}><span style={{ display: "block", height: "100%", width: `${(a.score / 5) * 100}%`, background: lc }} /></div>
                  </div>
                );
              })}
            </div>
            <div style={{ fontFamily: "var(--mono)", fontSize: 11, letterSpacing: ".1em", textTransform: "uppercase", color: "var(--ink2)", marginBottom: 9 }}>Game Changers · {d.gc.length}/3</div>
            <div style={{ display: "flex", flexDirection: "column", gap: 7 }}>
              {d.gc.map((g, i) => (
                <div key={i} style={{ display: "flex", alignItems: "center", gap: 9, fontSize: 13, color: "var(--ink2)" }}>
                  <span style={{ fontFamily: "var(--mono)", fontWeight: 600, fontSize: 11, letterSpacing: ".06em", color: "var(--gold)", border: "1.5px solid var(--gold)", padding: "2px 5px", flex: "none" }}>GC</span>{g}
                </div>
              ))}
            </div>
          </div>
        </div>

        {/* the sample keep, with the model's own keep reasons */}
        {sample && (
          <div style={{ padding: "16px 26px 20px" }}>
            <div style={{ display: "flex", alignItems: "baseline", gap: 10, marginBottom: 9 }}>
              <span style={{ fontFamily: "var(--mono)", fontSize: 11, letterSpacing: ".1em", textTransform: "uppercase", color: "var(--ink)" }}>Sample keep</span>
              <span style={{ fontFamily: "var(--mono)", fontSize: 11, color: "var(--ink3)" }}>{sample.lands} lands</span>
            </div>
            <div className={s.handGrid} style={{ marginBottom: 11 }}>
              {sample.cards.map((c, i) => {
                const cb = bind(c.n);
                return (
                  <div key={i} className={s.scoutHandCard} {...cb} style={{ background: "var(--paper)", ...cb.style }}>
                    <span style={{ fontFamily: "var(--mono)", fontSize: 11, fontWeight: 600, color: "var(--spot)" }}>{c.land ? "▦" : c.cmc ?? "—"}</span>
                    <span style={{ fontFamily: "var(--disp)", fontWeight: 500, fontSize: 11, lineHeight: 1.08, textTransform: "uppercase", flex: 1 }}>{c.n}</span>
                    <span style={{ display: "flex", flexWrap: "wrap", gap: 3 }}>
                      {c.tags.filter((t) => t !== "LAND").map((t) => (
                        <span key={t} style={{ fontFamily: "var(--mono)", fontSize: 11, letterSpacing: ".04em", color: "var(--ink3)", border: "1px solid var(--hair)", padding: "1px 3px" }}>{t}</span>
                      ))}
                    </span>
                  </div>
                );
              })}
            </div>
            <div style={{ display: "flex", gap: 10, alignItems: "baseline", fontFamily: "var(--serif)", fontSize: 13, lineHeight: 1.45, color: "var(--ink2)" }}>
              <span style={{ fontFamily: "var(--mono)", fontSize: 11, letterSpacing: ".08em", textTransform: "uppercase", color: "var(--ink)", flex: "none" }}>Why the simulator keeps it</span>
              <span>{sample.reasons.map(plainReason).join(" ")}</span>
            </div>
          </div>
        )}
      </details>

      {/* footer */}
      <div className={s.scoutFoot}>
        <span>{d.tagline}</span>
        <span style={{ flex: "none" }}>{d.colorLine}</span>
      </div>
    </article>
  );
}

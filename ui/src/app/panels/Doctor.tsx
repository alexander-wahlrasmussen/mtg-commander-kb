// Deck Doctor — the roster pre-flight as a triage board. One row per deck from
// the SAME quiet doctor the CLI's --all table runs; a cell is a check, red means
// fix it before the deck hits a table. Click a row to read the doctor's notes
// (the non-OK messages behind the cells). Advisory columns (gap / fp% / frg% and
// the vitals) are context, not verdicts — they never flip a row red.
import { Fragment, useState } from "react";
import { getDoctor } from "../data";
import type { DoctorData, DoctorRow } from "../data";
import { usePageData } from "../hooks";
import { Caret, LoadFailed, Masthead } from "../pagekit";
import s from "../pages.module.css";

const TAG_COLOR: Record<string, string> = {
  PASS: "var(--good)", WARN: "var(--warn)", FAIL: "var(--bad)", ERR: "var(--bad)",
};
const SEV_COLOR: Record<string, string> = {
  ERROR: "var(--bad)", WARN: "var(--warn)", INFO: "var(--text-3)",
};
const WORD: Record<string, string> = {
  PASS: "Pass", WARN: "Warn", FAIL: "Fail", ERR: "Error", ERROR: "Error", INFO: "Info",
};

/** A state: a coloured dot and its word. */
function State({ tag, colors }: { tag: string; colors: Record<string, string> }) {
  return (
    <span className={s.state}>
      <i className={s.stateDot} style={{ background: colors[tag] ?? "var(--text-3)" }} />
      {WORD[tag] ?? tag}
    </span>
  );
}

/** A hard-check cell: all-clear renders as a quiet dot, a problem as a red count. */
function Flag({ v, bad }: { v: number | undefined; bad: boolean }) {
  return <td className={`${s.mid} ${bad ? s.isBad : s.quiet}`}>{v === undefined ? "—" : bad ? v : "·"}</td>;
}

/** An advisory cell: a plain number (amber when flagged), never a verdict. */
function Info({ text, amber }: { text: string; amber?: boolean }) {
  return <td className={`${s.mid} ${amber ? s.isWarn : ""}`}>{text}</td>;
}

function NotesRow({ row, cols }: { row: DoctorRow; cols: number }) {
  const notes = [...row.notes.filter((n) => n.sev !== "INFO"), ...row.notes.filter((n) => n.sev === "INFO")];
  return (
    <tr className={s.notes}>
      <td colSpan={cols}>
        {notes.map((n, i) => (
          <div key={i} className={s.note}>
            <State tag={n.sev} colors={SEV_COLOR} />
            <span className={s.noteSec}>{n.sec}</span>
            <span className={s.noteMsg}>{n.msg}</span>
          </div>
        ))}
        {notes.length === 0 && <span className={s.noteMsg}>Every check is clear; nothing to report.</span>}
      </td>
    </tr>
  );
}

export function Doctor() {
  const { data, error } = usePageData<DoctorData>(getDoctor);
  const [open, setOpen] = useState<string | null>(null);
  if (error) return <LoadFailed what="triage board" error={error} />;
  if (!data) return <div className={s.loading}>Examining the roster…</div>;

  const vitals = data.vitals;
  const nCols = 13 + (vitals ? 3 : 0);
  const th = (label: string, title?: string) => (
    <th key={label} title={title} className={s.mid}>{label}</th>
  );

  return (
    <div className={s.page}>
      <Masthead
        title="Deck doctor"
        sub="The pre-flight check for every deck on the roster."
        right={
          <div className={s.counts}>
            {([["FAIL", data.counts.fail], ["WARN", data.counts.warn], ["PASS", data.counts.ok]] as const)
              .filter(([, n]) => n > 0)
              .map(([tag, n]) => (
                <span key={tag}>
                  <i className={s.stateDot} style={{ background: TAG_COLOR[tag] }} />
                  <b>{n}</b> {WORD[tag].toLowerCase()}
                </span>
              ))}
          </div>
        }
      />

      <p className={s.lede}>
        The mechanical pre-flight (<code>deck_doctor.py --all</code>) over the active roster:
        size, singleton, banlist, colour identity, house rules, Game Changers and Summary
        clock drift. <strong>Red means fix it before the deck hits a table.</strong>{" "}
        The right-hand columns are advisory context (interaction holes, engine footprint,
        wipe fragility{vitals ? ", keepable hands, smoothness" : ""}): screening lenses, not verdicts.
        Open a row for the doctor's notes.
      </p>

      <div className={s.tableWrap}>
      <table className={s.deckTable}>
        <thead>
          <tr>
            <th>Verdict</th>
            <th>Deck</th>
            {th("size", "100 cards exactly")}
            {th("sing", "singleton violations")}
            {th("ill", "Commander-banned cards")}
            {th("off", "off-colour-identity cards")}
            {th("MLD", "house-banned mass land destruction")}
            {th("GC", "Game Changers used / allowed in the target bracket")}
            {th("brk", "bracket the deck is built for")}
            {th("drift", "Summary Clock: line vs lab medians")}
            {th("gap", "interaction-coverage holes (0-6)")}
            {th("fp%", "nonland cards dead without the engine")}
            {th("frg%", "nonland permanents on wipe-vulnerable types")}
            {vitals && th("keep%", "keepable opening hands (deck_sim)")}
            {vitals && th("dead", "mean dead turns T1-10")}
            {vitals && th("hlb%", "hellbent by T8 — lower is smoother")}
          </tr>
        </thead>
        <tbody>
          {data.rows.map((r) => {
            const f = r.facts;
            const expanded = open === r.slug;
            return (
              <Fragment key={r.slug}>
                <tr
                  className={s.openRow}
                  data-open={expanded || undefined}
                  onClick={() => setOpen(expanded ? null : r.slug)}
                >
                  <td><State tag={r.tag} colors={TAG_COLOR} /></td>
                  <td>
                    {/* the row's click does the work; this is its keyboard and screen-reader handle */}
                    <button type="button" className={s.openBtn} aria-expanded={expanded}>
                      <Caret />
                      {r.name}
                    </button>
                  </td>
                  <td className={`${s.mid} ${f.size === 100 ? s.quiet : s.isBad}`}>
                    {f.size === 100 ? "·" : f.size ?? "—"}
                  </td>
                  <Flag v={f.singleton ?? 0} bad={(f.singleton ?? 0) > 0} />
                  <Flag v={f.illegal ?? 0} bad={(f.illegal ?? 0) > 0} />
                  <Flag v={f.offcolor ?? 0} bad={(f.offcolor ?? 0) > 0} />
                  <Flag v={f.mld ?? 0} bad={(f.mld ?? 0) > 0} />
                  <td className={`${s.mid} ${(f.gc ?? 0) > (f.gc_max ?? 3) ? s.isBad : ""}`}>
                    {f.gc ?? "—"}/{f.gc_max ?? 3}
                  </td>
                  <Info text={String(f.target ?? f.bracket ?? "—")} />
                  <Flag v={f.drift} bad={(f.drift ?? 0) > 0} />
                  <Info text={f.intxn_gaps != null ? (f.intxn_gaps === 0 ? "·" : String(f.intxn_gaps)) : "—"} amber={(f.intxn_gaps ?? 0) > 0} />
                  <Info text={f.footprint_pct != null ? `${f.footprint_pct}` : "—"} />
                  <Info text={f.fragility_pct != null ? `${f.fragility_pct}` : "—"} />
                  {vitals && <Info text={f.keepable != null ? `${f.keepable}` : "—"} />}
                  {vitals && <Info text={f.mean_dead != null ? f.mean_dead.toFixed(1) : "—"} />}
                  {vitals && <Info text={f.hellbent8 != null ? `${f.hellbent8}` : "—"} />}
                </tr>
                {expanded && <NotesRow row={r} cols={nCols} />}
              </Fragment>
            );
          })}
        </tbody>
      </table>
      </div>

      <p className={s.foot}>
        Same checks, same code path as the CLI (<code>Report(quiet=True)</code>): a green board
        here means <code>--all</code> prints PASS down the line. Buildability (owned / buy €) is
        deliberately absent: this page is publicly hosted and carries no collection data. Drill
        deeper: <code>python scripts/deck_doctor.py &lt;slug&gt; --deep</code>.
      </p>
    </div>
  );
}

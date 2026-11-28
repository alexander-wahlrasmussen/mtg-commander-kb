#!/usr/bin/env python3
"""magda_meta_lab.py — how do the two Magda candidate builds fare against MY OWN roster?

Candidate OVERLAY on the existing self-meta oracles, without registering the decks (they
are still decks/considering/ candidates, so they stay out of deck_registry / the harvest
chain / the bake-off guards). Each candidate is dropped into the field ONE AT A TIME
(17 active decks + 1 candidate) and measured three ways, all with the roster's own
machinery, unchanged:

  1. SELF-META (self_meta_lab model, TAX=0): random 4-seat pods; earliest TABLE-close by
     T_grind wins, else the most durable seat outlasts. Pure goldfish race.
  2. INTERACTION-META (interaction_meta_lab model, TAX=0.6 default): a closing seat must push
     its close through the other seats' measured live answers (delay_lab P(hold an answer)),
     discounted by its own PROTECT. This is where a fragile fast deck pays.
  3. HEAD-TO-HEAD: the same two rules on a 2-seat race vs each roster deck in turn
     ("whose table-close lands first when both are at the table") — per-matchup view.

CANDIDATE INPUTS (all derived here, nothing hand-typed except PROTECT):
  * table/decap CDFs: harvested live from hob_clock_lab (MagdaCombo / MagdaTurbo goldfish).
  * interact: delay_lab.simulate on each list's answer suite below (oracle text read
    2026-11-24 via card_lookup), the same drawn-composed P(disrupt their T6/T7) every roster
    deck carries in analysis/delay_disruption.json.
  * defense (durability): count of R+P answers in that suite (self_meta convention).
  * PROTECT: JUDGMENT PRIOR (same footing as pod_gauntlet.PROTECT) — SWEPT by --protect-sweep.

HONESTY: inherits every self_meta / interaction_meta caveat (no rules engine, no targeting,
no politics, no blockers). Specific to Magda: the overlay taxes the CLOSE generically; it
does not model "Magda is a 2/1 that dies to every removal spell BEFORE the close" as a
separate earlier failure, so it is if anything generous to a glass commander. Read the
ordering + the TAX/PROTECT sweep direction, not the second decimal.
"""
import argparse
import importlib.util
import random
import sys
from pathlib import Path

ROOT = Path(__file__).parent.parent
for _s in (sys.stdout, sys.stderr):
    if hasattr(_s, "reconfigure"):
        try:
            _s.reconfigure(encoding="utf-8", errors="replace")
        except (ValueError, OSError):
            pass


def _load(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


im = _load("interaction_meta_lab")
pg, sm = im.pg, im.sm
dl = sm.dl
hob = _load("hob_clock_lab")
slc = hob.slc

SEED = 20261124

# answer suites — delay_lab conventions: classes {C counter, R instant removal (also P),
# P preempt-only (own turn)}, effective cost, tags. Card text read 2026-11-24.
# Deflecting Swat is free while we control a commander; Magda costs 2 and is reliably out
# -> cost 0 (delay_lab's "free behind a cheap commander" rule). Pyroblast / REB counter
# only blue spells -> credited as counters at face (delay_lab convention, W_COUNTER
# discount). Redirect / Swat / Untimely Malfunction redirect a single-target kill spell or
# ability -> R (Creative Destruction precedent for Swat).
TURBO_ANS = {
    "Lightning Bolt":       ({"R", "P"}, 1, {"ios"}),
    "Galvanic Blast":       ({"R", "P"}, 1, {"ios"}),
    "Abrade":               ({"R", "P"}, 2, {"ios"}),   # 3 dmg to creature OR destroy artifact
    "Zoyowa's Justice":     ({"R", "P"}, 2, {"ios"}),   # tuck artifact/creature (they discover)
    "Untimely Malfunction": ({"R", "P"}, 2, {"ios"}),   # destroy artifact / redirect
    "Stoke the Flames":     ({"R", "P"}, 4, {"ios"}),   # convoke understates (Dwarves pay)
    "Deflecting Swat":      ({"R", "P"}, 0, {"ios", "inst"}),
    "Redirect Lightning":   ({"R", "P"}, 1, {"ios"}),   # + 5 life or {2}
    "Pyroblast":            ({"C"}, 1, {"ios"}),
    "Red Elemental Blast":  ({"C"}, 1, {"ios"}),
}
COMBO_ANS = {
    "Lightning Bolt":   ({"R", "P"}, 1, {"ios"}),
    "Abrade":           ({"R", "P"}, 2, {"ios"}),
    "Chaos Warp":       ({"R", "P"}, 3, {"ios"}),
    "Deflecting Swat":  ({"R", "P"}, 0, {"ios", "inst"}),
    "Pyroblast":        ({"C"}, 1, {"ios"}),
    "Fury":             ({"P"}, 0, set()),           # evoke = sorcery-speed creature ETB
    "Vandalblast":      ({"P"}, 1, set()),           # sorcery
}

# External $100 budget list (2026-11-28), card text read via oracle dump this session.
# Free spells: Pyrokinesis (exile a red card), Thunderclap (sac a Mountain) -> cost 0;
# Mogg Salvage free only vs an Island -> face 3, artifacts only. Bottle-Cap Blast improvise
# (the deck is all artifacts) -> ~2. Return the Favor / Ricochet Trap redirect -> R.
EXT_ANS = {
    "Lightning Bolt":     ({"R", "P"}, 1, {"ios"}),
    "Galvanic Blast":     ({"R", "P"}, 1, {"ios"}),
    "Abrade":             ({"R", "P"}, 2, {"ios"}),
    "Zoyowa's Justice":   ({"R", "P"}, 2, {"ios"}),
    "Stoke the Flames":   ({"R", "P"}, 4, {"ios"}),
    "Bottle-Cap Blast":   ({"R", "P"}, 2, {"ios"}),
    "Pyrokinesis":        ({"R", "P"}, 0, {"ios"}),
    "Thunderclap":        ({"R", "P"}, 0, {"ios"}),
    "Mogg Salvage":       ({"R", "P"}, 3, {"ios"}),
    "Wild Magic Surge":   ({"R", "P"}, 2, {"ios"}),
    "Return the Favor":   ({"R", "P"}, 3, {"ios"}),
    "Ricochet Trap":      ({"R", "P"}, 2, {"ios"}),
    "Red Elemental Blast": ({"C"}, 1, {"ios"}),
    "Pithing Needle":     ({"P"}, 1, set()),
}

CANDS = {
    "magda_hybrid": dict(name="Magda (hybrid)", answers=EXT_ANS,   # interaction suite kept whole
                         protect=0.30),
    "magda_ext": dict(name="Magda (ext. $100)", answers=EXT_ANS,
                      # REB + Return the Favor + Ricochet Trap + Flare of Duplication; kill is
                      # an activated-ability loop (counter-immune) but Magda is a naked 2/1.
                      protect=0.30),
    "magda_combo": dict(name="Magda (combo)", answers=COMBO_ANS,
                        # Pyroblast + Swat + Greaves + Boots; kill is a trigger loop (counter-
                        # immune once assembled) but Magda/Clock are naked to instant removal.
                        protect=0.20),
    "magda_turbo": dict(name="Magda (turbo)", answers=TURBO_ANS,
                        # Pyro + REB + Swat + Redirect + Malfunction + Greaves + Cavern.
                        protect=0.30),
}
PROTECT_SWEEP = [0.0, 0.15, 0.30, 0.45]


def harvest(key, index, aliases, trials):
    """Goldfish table/decap CDFs from hob_clock_lab, in pod_gauntlet's clock-row shape."""
    res, _n, _why = hob.run(key, index, aliases, trials)
    grid = list(range(1, hob.TURNS + 1))
    table = slc.cum(res, 1, grid)
    decap = slc.cum(res, 0, grid)
    return dict(name=CANDS[key]["name"], grid=grid,
                table=[table[t] for t in grid], decap=[decap[t] for t in grid],
                med=(slc.median(res, 0), slc.median(res, 1)),
                never=(100 - decap[hob.TURNS], 100 - table[hob.TURNS]))


def measure_interact(key, index, aliases, trials):
    """delay_lab drawn composed P(disrupt their T6/T7) across the Abolisher a-grid."""
    path, _cmdr = hob.DECKS[key]
    lib, _ = slc.load_parsed(path, index, aliases, warn=False)
    spec = {"answers": CANDS[key]["answers"], "tutors": {}}
    dl.check_names(key, lib, spec)
    import contextlib
    import io
    with contextlib.redirect_stdout(io.StringIO()):
        comp = dl.simulate(key, lib, spec, trials, random.Random(dl.SEED), 0.5)
    return {k: [round(100.0 * comp[k][a][0] / trials, 1) for a in dl.A_SWEEP] for k in (6, 7)}


def field(cand_key, cand_clock):
    C = pg.merged_clocks()
    C[cand_key] = cand_clock
    slugs = [s for s in dl.ROSTER if s in C and s in pg.MEASURED] + [cand_key]
    tcdf = {s: pg.build_cdf(C[s]["grid"], C[s]["table"]) for s in slugs}
    defense = sm.defense_counts()
    defense[cand_key] = sum(1 for c, _cost, _t in CANDS[cand_key]["answers"].values()
                            if c & {"R", "P"})
    dura = {s: sm.durability(s, C, defense) for s in slugs}
    return C, slugs, tcdf, dura


def pod_rank(cand_key, C, slugs, tcdf, dura, trials, tax, t_grind, seed):
    notax, inter, appear = im.simulate(slugs, C, tcdf, dura, trials, tax, t_grind,
                                       random.Random(seed))
    w0 = {s: 100.0 * notax[s] / (appear[s] or 1) for s in slugs}
    w1 = {s: 100.0 * inter[s] / (appear[s] or 1) for s in slugs}
    return w0, w1


_ORIG_EFF = im.effective_close
STRESS = [(0.6, 1), (0.9, 1), (0.9, 2), (0.9, 3)]   # (TAX, turns lost per stop) — candidate only


def glass_effective_close(key, slip):
    """interaction_meta's effective_close, but each stop costs the CANDIDATE `slip` turns
    instead of 1 (Magda is a 2/1 engine: an answer = recast + rebuild Treasures, not one
    lost turn). Roster decks keep the stock 1-turn slip. slip=1 == the stock function."""
    def eff(slug, t_raw, others, prot, tax, rng):
        if slug != key or slip == 1 or tax <= 0.0:
            return _ORIG_EFF(slug, t_raw, others, prot, tax, rng)
        p, decay, t = prot.get(slug, 0.0), 1.0, t_raw
        while t <= pg.HORIZON:
            leak = 1.0
            for o in others:
                leak *= (1.0 - im.interact_at(o, t) * decay)
            if rng.random() < min(1.0, tax * (1.0 - leak) * (1.0 - p)):
                t += slip
                decay *= pg.ANSWER_DECAY
            else:
                return t
        return pg.HORIZON + 1
    return eff


def h2h(cand_key, opp, tcdf, dura, trials, tax, t_grind, rng):
    """2-seat race: candidate vs one roster deck. Returns (P(win) goldfish, P(win) taxed)."""
    pod = [cand_key, opp]
    w0 = w1 = 0.0
    for _ in range(trials):
        raw = {s: pg.sample_kill(tcdf[s], rng) for s in pod}
        ch = im._winners(raw, pod, dura, t_grind)
        w0 += (cand_key in ch) / len(ch)
        eff = {s: im.effective_close(s, raw[s], [o for o in pod if o != s], pg.PROTECT, tax, rng)
               for s in pod}
        ch = im._winners(eff, pod, dura, t_grind)
        w1 += (cand_key in ch) / len(ch)
    return 100.0 * w0 / trials, 100.0 * w1 / trials


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--lab-trials", type=int, default=20000, help="hob_clock_lab goldfish trials")
    ap.add_argument("--trials", type=int, default=40000, help="pod / h2h Monte-Carlo trials")
    ap.add_argument("--tax", type=float, default=im.TAX)
    ap.add_argument("--t-grind", type=int, default=sm.T_GRIND)
    ap.add_argument("--seed", type=int, default=SEED)
    ap.add_argument("--cands", default="magda_ext,magda_hybrid")
    args = ap.parse_args()
    index = slc.ds.load_oracle_index()
    aliases = slc.ds.load_reskin_aliases()

    summary = {}
    for key in args.cands.split(","):
        clock = harvest(key, index, aliases, args.lab_trials)
        pg.MEASURED[key] = measure_interact(key, index, aliases, args.lab_trials)
        pg.PROTECT[key] = CANDS[key]["protect"]
        C, slugs, tcdf, dura = field(key, clock)
        w0, w1 = pod_rank(key, C, slugs, tcdf, dura, args.trials, args.tax, args.t_grind,
                          args.seed)
        r0 = sorted(slugs, key=lambda s: -w0[s])
        r1 = sorted(slugs, key=lambda s: -w1[s])
        name = clock["name"]
        print(f"\n{'=' * 96}\n{name.upper()} dropped into the roster field "
              f"({len(slugs) - 1} decks + candidate)   [TAX={args.tax} · T_grind={args.t_grind}"
              f" · trials={args.trials}]")
        print(f"  goldfish clock {clock['med'][0]} decap / {clock['med'][1]} table "
              f"(hob_clock_lab @{args.lab_trials}) · int(T6/T7, a=0) "
              f"{pg.MEASURED[key][6][0]:.0f}%/{pg.MEASURED[key][7][0]:.0f}% · prot "
              f"{pg.PROTECT[key]:.2f} · dura {dura[key]:.2f}")
        print(f"\n  {'#':>2} {'deck':26}{'table':>7}{'int7':>6}{'prot':>6}"
              f"{'RACE':>7}{'INTER':>7}{'Δ':>6}")
        for i, s in enumerate(r1, 1):
            mark = "  <== candidate" if s == key else ""
            print(f"  {i:>2} {C[s]['name'][:26]:26}{C[s]['med'][1]:>7}"
                  f"{im.interact_at(s, 7) * 100:>5.0f}%{pg.PROTECT.get(s, 0.0) * 100:>5.0f}%"
                  f"{w0[s]:>6.0f}%{w1[s]:>6.0f}%{w1[s] - w0[s]:>+6.0f}{mark}")
        print(f"\n  RACE rank #{r0.index(key) + 1} / INTER rank #{r1.index(key) + 1} of "
              f"{len(slugs)}  (random 4-seat pod: 25% = par)")

        # head-to-head
        rng = random.Random(args.seed + 1)
        rows = []
        for o in slugs:
            if o == key:
                continue
            a, b = h2h(key, o, tcdf, dura, args.trials // 4, args.tax, args.t_grind, rng)
            rows.append((o, a, b))
        rows.sort(key=lambda r: r[2])
        print(f"\n  HEAD-TO-HEAD — P({name} closes the table first), 2-seat race")
        print(f"  {'vs':26}{'their table':>12}{'RACE':>7}{'INTER':>7}")
        for o, a, b in rows:
            print(f"  {C[o]['name'][:26]:26}{C[o]['med'][1]:>12}{a:>6.0f}%{b:>6.0f}%")
        loses = [C[o]["name"] for o, _a, b in rows if b < 50]
        print(f"  favoured in {sum(1 for r in rows if r[2] >= 50)}/{len(rows)} matchups "
              f"(INTER); underdog vs: {', '.join(loses) or 'none'}")

        # PROTECT sweep (the one judgment prior on the candidate)
        sw = []
        for p in PROTECT_SWEEP:
            pg.PROTECT[key] = p
            _w0, w1p = pod_rank(key, C, slugs, tcdf, dura, args.trials, args.tax,
                                args.t_grind, args.seed)
            rk = sorted(slugs, key=lambda s: -w1p[s]).index(key) + 1
            sw.append((p, w1p[key], rk))
        pg.PROTECT[key] = CANDS[key]["protect"]
        print("\n  PROTECT sweep (INTER P(win), rank):  " + "   ".join(
            f"prot {p:.2f} -> {w:.0f}% #{rk}" for p, w, rk in sw))

        # GLASS-COMMANDER stress: harsher tax + each answer costs the candidate 2-3 turns
        st = []
        for tax, slip in STRESS:
            im.effective_close = glass_effective_close(key, slip)
            try:
                _w0, w1s = pod_rank(key, C, slugs, tcdf, dura, args.trials, tax,
                                    args.t_grind, args.seed)
            finally:
                im.effective_close = _ORIG_EFF
            rk = sorted(slugs, key=lambda s: -w1s[s])
            st.append((tax, slip, w1s[key], rk.index(key) + 1, C[rk[0 if rk[0] != key else 1]]["name"],
                       w1s[rk[0 if rk[0] != key else 1]]))
        print("  GLASS stress (TAX, turns lost per answer -> candidate P(win), rank; best roster deck):")
        for tax, slip, w, rk, bn, bw in st:
            print(f"    TAX {tax:.1f} slip {slip}:  {w:>4.0f}%  #{rk}    (best roster: {bn} {bw:.0f}%)")
        summary[key] = (name, clock["med"], w0[key], w1[key], r0.index(key) + 1,
                        r1.index(key) + 1, len(slugs))

    print(f"\n{'=' * 96}\nSUMMARY")
    for _k, (name, med, a, b, ra, rb, n) in summary.items():
        print(f"  {name:16} {med[0]}/{med[1]}   RACE {a:.0f}% (#{ra}/{n})   "
              f"INTER {b:.0f}% (#{rb}/{n})")


if __name__ == "__main__":
    main()

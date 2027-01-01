#!/usr/bin/env python3
"""ash_matchup_lab.py — the two Ashling candidates against the pod and the roster.

Runs both bigspells lists through the SAME models the roster uses, without adding them to the
roster data (nothing is written):
  1. clock      ash_fair_lab: goldfish, two mana kept up, and 80% of attack damage blocked.
  2. pod        pod_gauntlet's measured opponents (Acererak, Ur-Dragon, H&K, Henzie), raced one
                at a time. DECAP = that opponent is dead first; TABLE = all three are.
  3. dragon     vs_dragon_roster_lab: survive the flying army until the kill gets through. Our
                kill arrives as late as the blocked clock says it does.
                STRESS rows repeat 2 and 3 with a 30% chance each turn that our spell is countered
                and that our best engine is removed. The roster's clocks are not stressed, so
                those rows have no rank: they show how far this deck falls, not where it stands.
  4. roster     interaction_meta_lab: random four-seat pods of our own decks, answers included.
                Each candidate is tested alone, so no pod holds two Ashlings.
The Grand Design is left out of every field: this deck is built from its cards.

JUDGED, not measured: PROTECT (0.40, swept), the pod's weights and answers, and every prior in
the dragon lab. All clocks are goldfish ceilings. Read the ranks and gaps, not the decimals.

  python scripts/ash_matchup_lab.py [--trials N]
"""
import argparse
import contextlib
import io
import os
import random
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import ash_fair_lab as F
import interaction_meta_lab as im
import vs_dragon_roster_lab as dr

pg, sm, dl = im.pg, im.sm, im.sm.dl
ROOT = Path(__file__).parent.parent
CAND = {"ash_owned": ("Ashling owned", "decks/considering/ashling-bigspells-owned-v4-20261230.txt"),
        "ash_upgraded": ("Ashling upgraded", "decks/considering/ashling-bigspells-upgraded-v7-20270101.txt")}
OUT_OF_FIELD = {"grand_design"}
PROTECT = 0.40          # six counters, two of them free; the kill is damage from creatures and triggers
GRID = [4, 5, 6, 7, 8, 9, 10, 11, 12]
CTR = {"ios", "ublue"}
SUITE = {"answers": {   # delay_lab's conventions: the owned list
    "Force of Will": ({"C"}, 0, CTR | {"inst"}), "Fierce Guardianship": ({"C"}, 0, CTR | {"inst"}),
    "Swan Song": ({"C"}, 1, CTR), "An Offer You Can't Refuse": ({"C"}, 1, CTR),
    "Mana Drain": ({"C"}, 2, CTR), "Counterspell": ({"C"}, 2, CTR),
    "Cyclonic Rift": ({"R", "P"}, 2, {"ios"}), "Blasphemous Act": ({"P"}, 5, {"ios"})}, "tutors": {}}
ONE_GC = {"tutors": {}, "answers": {k: v for k, v in SUITE["answers"].items()       # the upgraded list, one Game Changer
                                    if k not in ("Force of Will", "Fierce Guardianship", "Mana Drain", "Cyclonic Rift")} | {
    "Arcane Denial": ({"C"}, 2, CTR), "Long River's Pull": ({"C"}, 2, CTR), "Flare of Denial": ({"C"}, 0, CTR | {"inst"}),
    "Transcendent Dragon": ({"C"}, 6, CTR | {"inst"}), "Hullbreaker Horror": ({"C", "R", "P"}, 7, CTR | {"inst"})}}
SUITES = {"ash_owned": SUITE, "ash_upgraded": ONE_GC}
SCEN = {"goldfish": (0.0, 0, 0.0), "two mana kept up": (0.0, 2, 0.0), "80% of attacks blocked": (0.8, 0, 0.0),
        "30% answers": (0.0, 0, 0.3), "blocked + 30% answers": (0.8, 0, 0.3)}     # ash_fair_lab --answers
NOT_A_SWEEPER = {"Ashling's Command", "Splatter Technique"}      # 2 and 4 damage: Dragons live


def clocks(trials):
    parts = 4
    jobs = [((s, sc), (str(ROOT / f), (), 0, trials // parts, 777 + 1000 * k, ans, False, w, keep))
            for s, (_, f) in CAND.items() for sc, (w, keep, ans) in SCEN.items() for k in range(parts)]
    with ProcessPoolExecutor(max_workers=min(8, os.cpu_count() or 4)) as ex:
        res = list(ex.map(F.run, [j for _, j in jobs]))
    raw = {}
    for (key, _), (out, *_r) in zip(jobs, res): raw.setdefault(key, []).extend((g[1] or 99, g[0] or 99) for g in out)
    C = {}
    for key, v in raw.items():
        c = {"grid": GRID, "med": [], "never": []}
        for i, w in enumerate(("decap", "table")):
            c[w] = [100 * sum(x[i] <= t for x in v) / len(v) for t in GRID]
            m = sorted(x[i] for x in v)[len(v) // 2]; c["med"].append(f"T{m}" if m < 99 else ">T12")
            c["never"].append(100 - c[w][-1])
        c["mean"] = sum(min(x[0], 13) for x in v) / len(v)
        C[key] = c
    return C


def rank(rows, name): return 1 + sum(v > rows[name] for k, v in rows.items() if k not in CAND)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--trials", type=int, default=24000)
    a = ap.parse_args(); N = a.trials
    F.load_cards(None, None)                            # fills the shared cache before the pool starts
    C0 = clocks(N)
    print("1. CLOCK (% of games)" + " " * 24 + "".join(f"T{t:<4d}" for t in GRID) + " median")
    for (s, sc), c in C0.items():
        for w in ("decap", "table"):
            print(f"   {CAND[s][0]:17s}{sc:23s}{w:6s}" + "".join(f"{x:<5.0f}" for x in c[w]) + " " + c["med"][w == "table"])

    # answers in hand, measured the way every roster deck was
    index = dl.ds.load_oracle_index(); al = dl.ds.load_reskin_aliases(); libs = {}
    for s, (_, f) in CAND.items():
        libs[s], _ = dl.slc.load_parsed(ROOT / f, index, al, warn=False); dl.check_names(s, libs[s], SUITES[s])
        with contextlib.redirect_stdout(io.StringIO()):
            comp = dl.simulate(s, libs[s], SUITES[s], N, random.Random(dl.SEED), 0.5)
        pg.MEASURED[s] = {k: [100 * comp[k][x][0] / N for x in dl.A_SWEEP] for k in (6, 7)}
        pg.PROTECT[s] = PROTECT
    C = {k: v for k, v in pg.merged_clocks().items() if k not in OUT_OF_FIELD}
    names = {k: v["name"] for k, v in C.items()} | {s: n for s, (n, _) in CAND.items()}
    C |= {s: C0[s, "goldfish"] | {"name": n} for s, (n, _) in CAND.items()}
    print("\n   answer in hand by T6/T7: " + "; ".join(f"{names[s]} {pg.MEASURED[s][6][0]:.0f}/{pg.MEASURED[s][7][0]:.0f}%" for s in CAND))

    pg.set_profile(True)
    print(f"\n2. POD, one opponent at a time, {len(C) - len(CAND)} roster decks for comparison (# = rank among them)")
    for which in ("decap", "table"):
        tab = {}
        for s, c in C.items():
            fd = pg.build_cdf(c["grid"], c[which])
            tab[s] = {o: 100 * pg.simulate_vs(s, fd, O, None, N, random.Random(5))[0] for o, O in pg.OPPONENTS.items()}
            tab[s]["blend"] = sum(O["weight"] * tab[s][o] for o, O in pg.OPPONENTS.items())
        cols = list(pg.OPPONENTS) + ["blend"]
        print(f"   {which.upper():18s}" + "".join(f"{o[:12]:>14s}" for o in cols))
        for s in CAND:
            print(f"   {names[s]:18s}" + "".join(f"{tab[s][o]:9.0f} #{rank({k: v[o] for k, v in tab.items()}, s):<3d}" for o in cols))
        order = sorted((k for k in tab if k not in CAND), key=lambda k: -tab[k]["blend"])
        print("   blend, roster: " + ", ".join(f"{names[k]} {tab[k]['blend']:.0f}" for k in order))
        for s in CAND:
            b = C0[s, "30% answers"]; fd = pg.build_cdf(b["grid"], b[which])
            v = {o: 100 * pg.simulate_vs(s, fd, O, None, N, random.Random(5))[0] for o, O in pg.OPPONENTS.items()}
            print(f"   STRESS {names[s]:17s}" + "  ".join(f"{o} {x:.0f}" for o, x in v.items())
                  + f"  blend {sum(O['weight'] * v[o] for o, O in pg.OPPONENTS.items()):.0f}")
        if which == "decap":
            for p in (0.20, 0.60):
                r = []
                for s in CAND:
                    pg.PROTECT[s] = p; fd = pg.build_cdf(C[s]["grid"], C[s][which])
                    r.append(f"{names[s]} {sum(O['weight'] * 100 * pg.simulate_vs(s, fd, O, None, N, random.Random(5))[0] for O in pg.OPPONENTS.values()):.0f}")
                    pg.PROTECT[s] = PROTECT
                print(f"   blend if PROTECT is {p:.2f}: " + "; ".join(r))

    D = {k: v for k, v in dr.build_decks(N).items() if k not in OUT_OF_FIELD}
    for s in CAND:
        tk = dr.classify([n for n, _ in libs[s]]); tk["wraths"] = [x for x in tk["wraths"] if x not in NOT_A_SWEEPER]; b = C0[s, "80% of attacks blocked"]
        D[s] = dict(slug=s, name=names[s], axis="over", race=True, late=0, protect=PROTECT, toolkit=tk,
                    F=dr.build_cdf(b["grid"], b["decap"]), **dr.cap_counts(tk))
        print(f"\n   {names[s]} vs dragons: sweepers {tk['wraths']}, spot removal {tk['spot']}" if s == "ash_owned" else
              f"   {names[s]} vs dragons: sweepers {tk['wraths']}, spot removal {tk['spot']}")
    ns = argparse.Namespace(trials=N, dmg_base=16, dmg_step=7, rebuild=1, reset_mult=.70, kill_disrupt=.15, maze_block=8,
                            maze_online=.55, removal_block=7, draw=.58, p_act=.70, p_connect=.22, connect_decay=.5,
                            tax_block=.25, life_per_gain=2, life_cap=12, race_delay=0)
    fast = {5: .15, 6: .35, 7: .32, 8: .13, 9: .05}; slow = {7: .25, 8: .35, 9: .25, 10: .15}
    print("3. UR-DRAGON, survival race")
    for lab, kd, ov in (("usual", dr.G_DIST, {}), ("fast dragons", fast, {}), ("slow dragons", slow, {}),
                        ("hard hits 22+9", dr.G_DIST, dict(dmg_base=22, dmg_step=9))):
        P = dr.params(ns, **ov); w = {k: 100 * dr.simulate(d, d["F"], kd, P, random.Random(9)) for k, d in D.items()}
        print(f"   {lab:16s}" + "; ".join(f"{names[s]} {w[s]:.0f}% #{rank(w, s)}" for s in CAND)
              + ("   roster: " + ", ".join(f"{names[k]} {w[k]:.0f}" for k in sorted(D, key=lambda k: -w[k]) if k not in CAND) if lab == "usual" else ""))

    P = dr.params(ns)
    for s in CAND:
        b = C0[s, "blocked + 30% answers"]
        print(f"   STRESS {names[s]}: {100 * dr.simulate(D[s], dr.build_cdf(b['grid'], b['decap']), dr.G_DIST, P, random.Random(9)):.0f}%")
    print("\n4. OWN DECKS, random four-seat pods (25% is an even share)")
    field = [s for s in dl.ROSTER if s in C and s in pg.MEASURED and s not in CAND]
    T = {s: pg.build_cdf(C[s]["grid"], C[s]["table"]) for s in field + list(CAND)}
    defense = sm.defense_counts() | {s: 2 for s in CAND}
    dura = {s: sm.durability(s, C, defense) for s in T}
    for s in CAND:
        slugs = field + [s]
        for tax in (0.0, 0.6, 0.9):
            _, inter, seen = im.simulate(slugs, C, T, dura, 6 * N, tax, sm.T_GRIND, random.Random(11))
            r = {k: 100 * inter[k] / seen[k] for k in slugs}
            print(f"   {names[s]:18s}answers {tax:.1f}: {r[s]:.0f}% #{rank(r, s)} of {len(slugs)}"
                  + ("   " + ", ".join(f"{names[k]} {r[k]:.0f}" for k in sorted(slugs, key=lambda k: -r[k])) if tax == 0.6 else ""))
        rng = random.Random(12); w = {k: [0, 0, 0] for k in field}
        for _ in range(6 * N):
            pod = [s] + rng.sample(field, 3)
            e = {x: im.effective_close(x, pg.sample_kill(T[x], rng), [o for o in pod if o != x], pg.PROTECT, 0.6, rng) for x in pod}
            ch = im._winners(e, pod, dura, sm.T_GRIND)
            for x in pod[1:]:
                w[x][2] += 1; w[x][0] += (s in ch) / len(ch); w[x][1] += (x in ch) / len(ch)
        print("     same pod, Ashling wins : they win  " + ", ".join(
            f"{names[k]} {100 * v[0] / v[2]:.0f}:{100 * v[1] / v[2]:.0f}" for k, v in sorted(w.items(), key=lambda kv: kv[1][0] / kv[1][2] - kv[1][1] / kv[1][2])))


if __name__ == "__main__":
    main()

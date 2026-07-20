#!/usr/bin/env python3
"""flex_pod_lab.py — pick the FLEX seats of a small fixed pod (travel / borrow pods).

THE QUESTION (recurring): "I'm bringing K decks for an N-player pod; some decks are
locked (staples), the rest come from a candidate list — which flex picks give the most
balanced games?" First instance: the 2026-07 vacation pod (3 players, 4 decks, Croak +
Mass Production locked, 2 flex seats from 4 candidates).

THE MODEL — self_meta_lab's, unchanged, on FIXED pods instead of random roster draws:
  * each seated deck samples a TABLE-close turn from its lab table CDF
    (pod_gauntlet_clocks.json via pod_gauntlet.merged_clocks).
  * CLOSE-RACE (measured): earliest table-close <= T_grind wins (ties shared).
  * GRIND fallback (soft): nobody closes by T_grind -> the most DURABLE seat outlasts
    (self_meta_lab.durability — weights documented + swept THERE; this lab reuses, never
    redefines them).
  Games rotate: each trial seats a uniform-random `--seats`-subset of the pod (3 players
  x 4 decks = each game benches one deck). P(win | seated) is tallied per deck per pod,
  plus the pod's balance SPREAD (max-min of P(win|seated)) — the headline metric.

HONESTY (inherited, plus small-pod caveats):
  * goldfish table clocks — no interaction, no politics, no blockers. A counter-suite
    (Croak, Scarab) is worth more at a real table than here; combat clocks (Mass
    Production, Lorehold) are optimistic vs real blockers. Read ordering, not decimals.
  * the grind fallback is winner-take-all on a soft index — in a FIXED small pod the
    same deck wins every grind game, so a high grind% means the pod's ranking leans on
    the soft overlay. grind% is printed per pod for exactly this reason.
  * pilot skill (the child seat) is outside the model.

Usage:
  python scripts/flex_pod_lab.py                       # the vacation defaults below
  python scripts/flex_pod_lab.py --staples a,b --flex c,d,e,f --pick 2 --seats 3
  python scripts/flex_pod_lab.py --focus-out croak_and_dagger   # also report that
        deck's benched game per pod (default: first staple; "" disables)

Writeup: analysis/Vacation_Pod_Flex_Lab_2026-07-20.md
"""
import argparse
import importlib.util
import itertools
import sys
from pathlib import Path
import random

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


sm = _load("self_meta_lab")          # durability model (weights swept there)
pg, dl = sm.pg, sm.dl                # its pod_gauntlet (clocks) + delay_lab (defense) loads

SEED = 20260720
# 2026-07 vacation defaults: Croak + Mass Production locked, 2 flex seats from 4.
STAPLES = ["croak_and_dagger", "mass_production"]
FLEX = ["lorehold_spirits", "creative_destruction", "exiles_return", "curse_of_the_scarab"]


def simulate_subset(seats, tcdf, dura, rng, trials, t_grind):
    """One fixed seating: P(win)% per deck + grind-decided%.  self_meta_lab's core loop."""
    win = {s: 0.0 for s in seats}
    grind = 0
    for _ in range(trials):
        turns = {s: pg.sample_kill(tcdf[s], rng) for s in seats}
        tmin = min(turns.values())
        if tmin <= t_grind:
            champs = [s for s in seats if turns[s] == tmin]
        else:
            grind += 1
            dmax = max(dura[s] for s in seats)
            champs = [s for s in seats if abs(dura[s] - dmax) < 1e-9]
        for c in champs:
            win[c] += 1.0 / len(champs)
    return {s: 100.0 * win[s] / trials for s in seats}, 100.0 * grind / trials


def run(args):
    C = pg.merged_clocks()
    staples = [s for s in args.staples.split(",") if s]
    flex = [s for s in args.flex.split(",") if s]
    missing = [s for s in staples + flex if s not in C]
    assert not missing, f"no table clock harvested for: {missing} (pod_gauntlet --refresh?)"

    slugs = staples + flex
    tcdf = {s: pg.build_cdf(C[s]["grid"], C[s]["table"]) for s in slugs}
    defense = sm.defense_counts()
    dura = {s: sm.durability(s, C, defense) for s in slugs}

    print(f"\n{'='*96}\nFLEX-POD LAB — staples [{' + '.join(C[s]['name'] for s in staples)}] "
          f"+ {args.pick} flex of {len(flex)}")
    print(f"  {args.seats}-seat games, uniform rotation over each pod's seatings · "
          f"T_grind={args.t_grind} · trials={args.trials}/seating · seed={args.seed}")
    print(f"\n  {'deck':26}{'table med':>10}{'never':>7}{'def':>5}{'dura':>6}")
    for s in slugs:
        print(f"  {C[s]['name']:26}{C[s]['med'][1]:>10}{C[s]['never'][1]:>6}%"
              f"{defense.get(s, 0):>5}{dura[s]:>6.2f}")

    results = []
    for combo in itertools.combinations(flex, args.pick):
        pod = staples + list(combo)
        rng = random.Random(args.seed)          # same stream per pod -> comparable
        wins = {s: 0.0 for s in pod}
        seated = {s: 0 for s in pod}
        grind_w = 0.0
        focus_row = None
        for seats in itertools.combinations(pod, args.seats):
            w, g = simulate_subset(list(seats), tcdf, dura, rng, args.trials, args.t_grind)
            for s in seats:
                wins[s] += w[s]
                seated[s] += 1
            grind_w += g
            if args.focus_out and args.focus_out not in seats:
                focus_row = (seats, w)
        n_seatings = seated[pod[0]] + (1 if args.seats < len(pod) else 0)  # benched once each
        pwin = {s: wins[s] / seated[s] for s in pod}
        spread = max(pwin.values()) - min(pwin.values())
        results.append((spread, pod, pwin, grind_w / (n_seatings or 1), focus_row))

    results.sort(key=lambda r: r[0])
    print(f"\n  {'-'*92}\n  PODS, most balanced first (spread = max-min P(win|seated), rotation):\n")
    for spread, pod, pwin, grind, focus in results:
        flex_names = " + ".join(C[s]["name"] for s in pod if s not in staples)
        print(f"  {flex_names:52}  spread {spread:4.1f}pp   grind {grind:4.1f}%")
        for s in pod:
            print(f"      {C[s]['name']:26}{pwin[s]:5.1f}%")
        if focus:
            seats, w = focus
            fo = C[args.focus_out]["name"]
            row = " · ".join(f"{C[s]['name']} {w[s]:.0f}%" for s in seats)
            fsp = max(w.values()) - min(w.values())
            print(f"      [{fo} benched]  {row}   (spread {fsp:.0f}pp)")
        print()
    print("  spread reads ORDERING, not truth — goldfish clocks (no interaction/blockers),")
    print("  grind games go winner-take-all to the max-dura seat (soft index). High grind% =")
    print("  ranking leans on the soft overlay. Pilot skill is outside the model.")


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--staples", default=",".join(STAPLES))
    ap.add_argument("--flex", default=",".join(FLEX))
    ap.add_argument("--pick", type=int, default=2, help="flex seats to fill")
    ap.add_argument("--seats", type=int, default=3, help="decks seated per game")
    ap.add_argument("--trials", type=int, default=20000)
    ap.add_argument("--seed", type=int, default=SEED)
    ap.add_argument("--t-grind", type=int, default=sm.T_GRIND)
    ap.add_argument("--focus-out", default=STAPLES[0],
                    help="also report each pod's game with this deck benched ('' disables)")
    args = ap.parse_args()
    run(args)


if __name__ == "__main__":
    main()

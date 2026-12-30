#!/usr/bin/env python3
"""cd_fast_mana_lab.py — what do Collateral Damage's fast-mana slots buy?

Swaps one fast-mana card for a Swamp or a tutor and replays the deck's own clock
(bps_clock_lab, goblin_owned_gc) on paired shuffles: every variant plays the same seeds, with
the new card sitting where the old one was. Prompted by the second lesson of Based Deck
Department's video cdWDlzqrew8: burst mana does little when the win is expensive or hard to find.

One correction to the source lab: Chrome Mox costs a card here. It imprints the most expensive
nonland, nonartifact card that isn't a combo piece, a tutor or Skullclamp; with nothing to
imprint it stays in hand (the published clock counts it as a free rock).

Every line is infinite, so one opponent dead = table dead and there is one clock.
Solo goldfish, colours ignored: a Swamp's black mana and a tutor's colour cost are not credited.

  python scripts/cd_fast_mana_lab.py [--trials 10000]
Write-up: analysis/Protected_Clock_2026-12-30.md
"""
import argparse
import math
import os
import random
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
KEY, SEED, SHOW = "goblin_owned_gc", 5550000, (4, 5, 6, 7, 8, 10)
MOX = "Chrome Mox"
VARIANTS = {
    "as listed": None,
    "Chrome Mox -> Swamp": (MOX, "Swamp"),
    "Mana Vault -> Swamp": ("Mana Vault", "Swamp"),
    "Grim Monolith -> Swamp": ("Grim Monolith", "Swamp"),
    "Sol Ring -> Swamp": ("Sol Ring", "Swamp"),
    "Chrome Mox -> Demonic Tutor": (MOX, "Demonic Tutor"),
    "Chrome Mox -> Diabolic Tutor": (MOX, "Diabolic Tutor"),
    "Grim Monolith -> Demonic Tutor": ("Grim Monolith", "Demonic Tutor"),
    "Grim Monolith -> Diabolic Tutor": ("Grim Monolith", "Diabolic Tutor"),
}


def charged(base, ds):
    """The lab's class with Chrome Mox's imprint paid."""
    keep = {p for _l, alts, _r, _k in base.LINES for a in alts for p in a} | set(base.TUT) | {"Skullclamp"}

    class Charged(base):
        def __init__(self, *a):
            super().__init__(*a)
            g, deploy = self.g, self.g.deploy_rocks

            def deploy_rocks():
                mox = [c for c in g.hand if c[0] == MOX]
                if not mox:
                    return deploy()
                fuel = [c for c in g.hand if c[0] not in keep and c[0] != MOX and not ds.is_land(c[1])
                        and "Artifact" not in c[1]["type_line"]]
                if fuel:
                    g.hand.remove(max(fuel, key=lambda c: c[1]["cmc"]))
                    return deploy()
                g.hand.remove(mox[0])
                deploy()
                g.hand.append(mox[0])
            g.deploy_rocks = deploy_rocks
    return Charged


def play(name, start, trials):
    """Kill turns (99 = never) for one variant, games start..start+trials."""
    import bps_clock_lab as lab
    ds = lab.ds
    index = ds.load_oracle_index()
    lib, rec = lab.load(KEY, index, ds.load_reskin_aliases())
    base = lab.CLASSES[KEY]
    base.TUT.setdefault("Demonic Tutor", (2, lambda n, r: True))
    if VARIANTS[name]:
        out, to = VARIANTS[name]
        if all(n != out for n, _ in lib):
            raise SystemExit(f"{out} is no longer in the list; update VARIANTS")
        rec[to] = index[to.lower()]
        lib = [(to, rec[to]) if n == out else (n, r) for n, r in lib]
    cls, res = charged(base, ds), []
    for i in range(start, start + trials):
        t = cls(lib, random.Random(SEED + i), rec)
        for T in range(1, lab.TURNS + 1):
            t.turn(T)
            if t.tbl.done:
                break
        res.append(t.tbl.table or 99)
    return res


def delta(base, res, T):
    """Paired change in P(kill by T), in points, with its 95% half-width."""
    d = [(r <= T) - (b <= T) for b, r in zip(base, res)]
    n, m = len(d), sum(d) / len(d)
    return 100 * m, 196 * math.sqrt((sum(x * x for x in d) / n - m * m) / n)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--trials", type=int, default=10000)
    ap.add_argument("--jobs", type=int, default=max(1, min(10, (os.cpu_count() or 4) - 4)))
    a = ap.parse_args()
    os.environ["PYTHONHASHSEED"] = "0"             # the workers' set order can break ties
    with ProcessPoolExecutor(a.jobs) as ex:
        jobs = {n: ex.submit(play, n, 0, a.trials) for n in VARIANTS}
        res = {n: j.result() for n, j in jobs.items()}
    base = res["as listed"]
    print(f"Collateral Damage fast-mana slots, imprint charged ({a.trials} paired games, seed {SEED})")
    print(f"{'':34}" + "".join(f"{'<=T' + str(T):>12}" for T in SHOW))
    print(f"{'as listed (%)':34}" + "".join(f"{100 * sum(x <= T for x in base) / len(base):>12.1f}" for T in SHOW))
    for n, r in res.items():
        if r is not base:
            print(f"{n:34}" + "".join("{:>+7.1f}±{:.1f}".format(*delta(base, r, T)).rjust(12) for T in SHOW))


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    main()

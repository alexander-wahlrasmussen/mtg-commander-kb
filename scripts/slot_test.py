#!/usr/bin/env python3
"""slot_test.py - what does each slot of a braids_lab list do? Runs on braids_lab's --solo model.

  python scripts/slot_test.py LIST                         # every nonland card swapped for a blank
  python scripts/slot_test.py LIST --swap "Out=In" --swap "A=B;C=D"   # named packages against the base

Same shuffles in every arm, so differences are the card's. Score = wins by T8, averaged over the
blockers-only row and the 35% removal / 35% answer row. Removal, protection and hate cards look
worthless here because the lab barely credits them: judge those by hand.
"""
import argparse
import random
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import braids_lab as L  # noqa: E402

L.K["BLANK"] = (99, "S", 0, {})
L.PIPS["BLANK"] = (0, 0)


def job(a):
    name, base, swaps, games = a
    d = list(base)
    for o, i in swaps:
        d[d.index(o)] = i
    import grave_pool as gp
    for c in set(d) - set(L.K):                         # braids_lab treats an unknown card as a land
        if "Land" not in gp.oracle()[gp.fp.norm(c)]["type_line"]:
            raise SystemExit(f"{c} is not modelled in braids_lab.K")
    L.COLOR = True
    L.load_colors([c for c in d if c != "BLANK"])
    L.LINES[id(d)] = L.lines_for(d)
    out = []
    for hate, ans in ((0, 0), (.35, .35)):
        L.HATE, L.ANSWER = hate, ans
        t8 = t10 = low = n8 = waste = pot = 0
        for i in range(games):
            g = L.Game(d, d[-1], random.Random(77_000_000 + i), {}, True)
            for T in range(1, 11):
                g.turn(T)
                if g.table:
                    break
            t8 += (g.table or 99) <= 8
            t10 += (g.table or 99) <= 10
            if 8 in g.sizes:
                n8 += 1
                low += g.sizes[8] <= 1
            waste, pot = waste + g.waste, pot + g.pot
        out += [t8 / games, t10 / games, low / max(n8, 1), waste / pot]
    return name, out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("list")
    ap.add_argument("--swap", action="append", default=[])
    ap.add_argument("--games", type=int, default=6000)
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    deck = []
    for line in open(a.list, encoding="utf-8"):
        q, _, n = line.strip().partition(" ")
        if q.isdigit():
            deck += [n] * int(q)
    jobs = [("BASE", deck, [], a.games)]
    if a.swap:
        jobs += [(s, deck, [tuple(x.split("=")) for x in s.split(";")], a.games) for s in a.swap]
    else:
        jobs += [(n, deck, [(n, "BLANK")], a.games) for n in dict.fromkeys(deck[:-1]) if n in L.K and L.K[n][1] != "L"]
    with ProcessPoolExecutor() as ex:
        rows = list(ex.map(job, jobs))
    b = rows[0][1]
    print(f"{'':58}{'T8':>6}{'T10':>6}{'T8*':>6}{'T10*':>6}{'0-1 cards':>10}{'unused':>8}   (* = with removal)")
    rows[1:] = sorted(rows[1:], key=lambda r: r[1][0] + r[1][4] - b[0] - b[4])
    for n, r in rows:
        d = (r[0] + r[4] - b[0] - b[4]) / 2
        if len(n) > 57:
            print(n)
        print(f"{'   ^' if len(n) > 57 else n:58}{r[0]:6.1%}{r[1]:6.0%}{r[4]:6.1%}{r[5]:6.0%}{r[2]:10.0%}{r[3]:8.0%}   {d * 100:+.1f}")


if __name__ == "__main__":
    main()

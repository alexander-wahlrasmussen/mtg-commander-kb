#!/usr/bin/env python3
"""combo_scan.py - every Commander Spellbook line a commander's colours allow from the free pool.

  python scripts/combo_scan.py --combos dump.jsonl --ci BG --cmd "Meren of Clan Nel Toth" [--buy 5]

Lists lines of --min cards or more (default 3: the Bracket 3 floor) whose cards are all free, or all but
one free and that one costs <= --buy. Also prints the two-card infinites among those cards, because a
Bracket 3 list must not hold both halves. Counts per card show which pieces do the most work.
"""
import argparse
import json
from collections import Counter

import grave_pool as gp

SKIP = ("infinite turns", "extra turn")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--combos", required=True)
    ap.add_argument("--ci", required=True)
    ap.add_argument("--cmd", required=True)
    ap.add_argument("--roster", default=str(gp.ROOT / "decks"))
    ap.add_argument("--buy", type=float, default=0)
    ap.add_argument("--min", type=int, default=3)
    ap.add_argument("--max", type=int, default=4)
    ap.add_argument("--top", type=int, default=80)
    a = ap.parse_args()
    norm, oracle = gp.fp.norm, gp.oracle()
    free = {k for k, v in gp.pool(a.roster).items() if v["free"] > 0}
    cmd = norm(a.cmd)
    rows, pairs, use = [], [], Counter()
    for line in open(a.combos, encoding="utf-8"):
        r = json.loads(line)
        ks = [norm(u[0]) for u in r["uses"]]
        if not set(r["ci"]) - {"C"} <= set(a.ci) or not all(k in oracle for k in ks):
            continue
        if any(u[1] and norm(u[0]) != cmd for u in r["uses"]):
            continue
        prod = [p for p in r["prod"] if "infinite" in p.lower() or "win" in p.lower() or "lose" in p.lower()]
        if not prod or any(s in p.lower() for p in prod for s in SKIP):
            continue
        miss = [k for k in ks if k != cmd and k not in free]
        if len(miss) > (1 if a.buy else 0):
            continue
        eur = float(oracle[miss[0]]["prices"].get("eur") or 999) if miss else 0
        if eur > max(a.buy, 0):
            continue
        n = len(ks) + len(r["req"])
        row = (cmd not in ks, n, -r["pop"], eur, [oracle[k]["name"] for k in ks], r["req"], prod, miss)
        if n < a.min:
            pairs.append(row)
        elif n <= a.max:
            rows.append(row)
            use.update(oracle[k]["name"] for k in ks)
    rows.sort(key=lambda r: r[:3])
    print(f"{len(rows)} lines of {a.min}-{a.max} pieces, {sum(not r[0] for r in rows)} with the commander")
    for nc, n, pop, eur, ks, req, prod, miss in rows[:a.top]:
        print(f"{'  ' if nc else 'C '}{n} pop{-pop:<6} {'BUY %.2f ' % eur + oracle[miss[0]]['name'] + ' :: ' if miss else ''}"
              f"{' + '.join(ks)}{' + ' + str(req) if req else ''} => {'; '.join(prod)[:150]}")
    print("\nTWO-CARD (keep apart in Bracket 3):")
    for r in sorted(pairs, key=lambda r: r[2])[:60]:
        print("  ", " + ".join(r[4]), "=>", "; ".join(r[6])[:80])
    print("\nMOST USED:", ", ".join(f"{k} {v}" for k, v in use.most_common(45)))


if __name__ == "__main__":
    main()

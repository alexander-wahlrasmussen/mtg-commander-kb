#!/usr/bin/env python3
"""grave_sweep.py — which black / aristocrats / graveyard COMMANDER turns the free pool into a win?

Not limited to owned commanders: a commander is one cheap card, so every legal legend is scored.
The question comes from why the earlier black builds were slow (Sephiroth, Yawgmoth, K'rrik,
Yahenni labs): they had to FIND two or three single copies. So each commander is scored on how
few cards it still needs once it is on the battlefield, and how many copies of each are there.

Data: a trimmed Commander Spellbook dump (jsonl, --combos; {ci,pop,uses,req,prod}) + grave_pool.
For each commander, combos inside its identity whose other cards are free, or cost <= --buy each.
A loop that only makes "infinite death triggers" etc. counts when the pool holds a payoff.

Screen = Monte Carlo over cards seen: P(some combo is complete) after 10 / 14 / 18 cards of 99,
with a greedily chosen package (--slots) and the identity's free tutors as wildcards. SCREEN-grade:
no colours, no mana beyond the reported cost, no kill turn. Winners go to a clock lab.
"""
import argparse
import json
import random
import re
import sys
from collections import Counter, defaultdict

import grave_pool as gp

LETHAL = re.compile(r"(infinite (lifeloss|damage|mill|combat damage|combat phases|creature tokens with haste)|"
                    r"each opponent loses the game|win the game|infinite card draw$)", re.I)
LOOP = {"Infinite death triggers": r"whenever [^.]{0,70}\bdies?\b[^.]{0,80}(each opponent loses|target (player|opponent) loses|deals? 1 damage to (any|each|target))",
        "Infinite creature sacrifice triggers": r"whenever you sacrifice[^.]{0,60}(each opponent loses|deals? \d damage)",
        "Infinite creature ETB": r"whenever [^.]{0,60}(creature|token)[^.]{0,40}enters[^.]{0,60}(each opponent loses|deals? 1 damage to (any|each|target))",
        "Infinite self-mill": r"creature card is put into a graveyard from anywhere",
        "Infinite lifegain triggers": r"whenever you gain life, (each|target) opponent loses"}
MANA = re.compile(r"infinite (colored|black|colorless|green|red) mana", re.I)
SINK = r"\{x\}[^.]*\n?.*(each opponent loses x|deals x damage|target player loses x|loses x life)"
TUTORS = ["Diabolic Intent", "Entomb", "Worldly Tutor", "Enlightened Tutor", "Unmarked Grave", "Increasing Ambition",
          "Crop Rotation", "Eladamri's Call", "Final Parting", "Diabolic Tutor", "Wishclaw Talisman",
          "Demonic Tutor", "Vampiric Tutor", "Grim Tutor", "Beseech the Mirror", "Chord of Calling",
          "Eldritch Evolution", "Buried Alive", "Gamble", "Goblin Matron", "Recruiter of the Guard",
          "Imperial Recruiter", "Fauna Shaman", "Birthing Pod", "Neoform", "Mausoleum Secrets",
          "Lively Dirge", "Rune-Scarred Demon", "Sidisi, Undead Vizier", "Grave Researcher"]


M = 400                         # sampled games
FULL = (1 << M) - 1
SEEN = (10, 14, 18)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--combos", required=True)
    ap.add_argument("--roster", default=str(gp.ROOT / "decks"))
    ap.add_argument("--buy", type=float, default=0, help="also allow buys up to EUR this each")
    ap.add_argument("--slots", type=int, default=16)
    ap.add_argument("--top", type=int, default=40)
    ap.add_argument("--colors", type=int, default=3, help="black commanders with at most this many colours (0 = everyone)")
    ap.add_argument("--pre", type=int, default=400, help="how many commanders get the full screen")
    ap.add_argument("--own-only", action="store_true", help="count only combos the commander is part of")
    ap.add_argument("--show")
    a = ap.parse_args()
    pool, oracle = gp.pool(a.roster), gp.oracle()
    norm = gp.fp.norm
    free = {k for k, v in pool.items() if v["free"] > 0}

    def price(k):
        c = oracle.get(k)
        try:
            return float(c["prices"].get("eur")) if c else None
        except (TypeError, ValueError):
            return None

    memo = {}

    def cost(k):                     # 0 free, eur if buyable under the cap, None = out
        if k not in memo:
            p = price(k)
            memo[k] = 0.0 if k in free else (p if p is not None and p <= a.buy else None)
        return memo[k]

    ci = lambda k: frozenset(oracle[k]["color_identity"])
    # commanders
    cmds, seen = {}, set()
    for k, c in oracle.items():
        f = (c.get("card_faces") or [c])[0]
        tl = f.get("type_line") or c.get("type_line", "")
        if c["legalities"]["commander"] == "legal" and c["oracle_id"] not in seen and \
                ("Legendary" in tl and "Creature" in tl or "can be your commander" in gp.text_of(c)):
            seen.add(c["oracle_id"])
            cmds[norm(c["name"])] = c
    # combos
    combos, junk = {}, Counter()
    for line in open(a.combos, encoding="utf-8"):
        r = json.loads(line)
        if r["req"]:
            junk["template"] += 1
            continue
        if any("turn" in p.lower() and "infinite" in p.lower() and "until" not in p.lower() for p in r["prod"]):
            junk["turns"] += 1
            continue
        ks = frozenset(norm(u[0]) for u in r["uses"])
        if not all(k in oracle for k in ks):
            junk["unknown card"] += 1
            continue
        kind = "win" if any(LETHAL.search(p) and "near" not in p.lower() and "for target" not in p.lower() for p in r["prod"]) else None
        loops = [p for p in r["prod"] if p in LOOP]
        mana = any(MANA.search(p) for p in r["prod"])
        if not (kind or loops or mana):
            junk["no kill"] += 1
            continue
        combos[ks] = (kind, tuple(loops), mana, r["pop"], frozenset(r["ci"]) - {"C"}, [u[0] for u in r["uses"] if u[1]])
    print(f"{len(cmds)} commanders, {len(combos)} usable combos, skipped {dict(junk)}", file=sys.stderr)
    text = {k: gp.text_of(oracle[k]) for k in set(free) | set(cmds) | {x for c in combos for x in c}}
    pays = {lp: {k for k in text if re.search(rx, text[k])} for lp, rx in LOOP.items()}
    sinks = {k for k in text if re.search(SINK, text[k])}
    by_card = defaultdict(set)
    for ks in combos:
        for k in ks:
            by_card[k].add(ks)

    rng = random.Random(7)
    out, mine_of = [], {}
    if a.colors:
        cmds = {k: c for k, c in cmds.items() if "B" in c["color_identity"] and len(c["color_identity"]) <= a.colors}
    # one blank commander per identity = what the colours do on their own
    BASE = {}
    for k, c in cmds.items():
        BASE.setdefault(frozenset(c["color_identity"]), None)
    for cid in BASE:
        BASE[cid] = "blank " + "".join(sorted(cid))
    cmds = {**cmds, **{n: dict(name=n, color_identity=sorted(i), cmc=0, legalities={}) for i, n in BASE.items()}}
    oracle.update({n: cmds[n] for n in BASE.values()})
    for cn, cc in cmds.items():
        cid = frozenset(cc["color_identity"])
        needs = {}                   # frozenset(other cards) -> (needs payoff group or None)
        mine = set()                 # the ones the commander itself is part of
        for ks, (kind, loops, mana, pop, cci, must) in combos.items():
            if not cci <= cid or any(norm(m) != cn for m in must):
                continue
            rest = ks - {cn}
            if cn not in ks and a.own_only:
                continue
            if any(cost(k) is None for k in rest):
                continue
            if kind == "win":
                needs[rest] = None
            else:
                grp = set()
                for lp in loops:
                    grp |= pays[lp]
                if mana:
                    grp |= sinks
                if grp & ks:
                    needs[rest] = None
                elif grp:
                    g = frozenset(k for k in grp if ci(k) <= cid and cost(k) is not None)
                    if g:
                        needs[rest] = g
            if cn in ks and rest in needs:
                mine.add(rest)
        if not mine and cn != BASE.get(cid):
            continue
        one = sum(1 for r in mine if len(r) + (needs[r] is not None) <= 1)
        two = sum(1 for r in mine if len(r) + (needs[r] is not None) == 2)
        quick = sum(0.30 ** (len(r) + (needs[r] is not None)) for r in mine) + (99 if cn == BASE.get(cid) else 0)
        mine_of[cn] = mine
        out.append([quick, cn, one, two, len(needs), needs, cid])
    out.sort(key=lambda t: -t[0])
    print(f"{len(out)} commanders have at least one reachable kill", file=sys.stderr)

    res = []
    pick = out[:a.pre] if not a.show else [o for o in out if a.show.lower() in o[1]]
    for quick, cn, one, two, n, needs, cid in pick:
        tut = [t for t in TUTORS if norm(t) in oracle and ci(norm(t)) <= cid and cost(norm(t)) is not None]
        deg = Counter()
        for r, g in needs.items():
            w = 0.3 ** (len(r) + (g is not None))
            w *= 3 if r in mine_of[cn] else 1
            for k in r:
                deg[k] += w
            for k in (g or ()):
                deg[k] += w / 6
        cand = [k for k, _ in deg.most_common(34)]
        ok = set(cand)
        cs = [(tuple(sorted(r)), None if g is None else tuple(sorted(g & ok)))
              for r, g in sorted(needs.items(), key=lambda t: (t[0] not in mine_of[cn], len(t[0]), sorted(t[0]))) if r <= ok]
        cs = [c for c in cs if c[1] is None or c[1]][:900]
        if not cs:
            continue
        # M sampled games as bitsets: bit g of have[s][card] = card is among the first s cards seen
        have, nt = {s: {} for s in SEEN}, {}
        for k in cand:
            roll = [rng.random() for _ in range(M)]
            for s in SEEN:
                have[s][k] = sum(1 << g for g, x in enumerate(roll) if x < s / 99)
        rolls = [[rng.random() for _ in range(M)] for _ in range(min(len(tut), 8))]
        for s in SEEN:
            n_t = [sum(r[g] < s / 99 for r in rolls) for g in range(M)]
            nt[s] = (sum(1 << g for g in range(M) if n_t[g] >= 1), sum(1 << g for g in range(M) if n_t[g] >= 2))

        def ev(S, s):
            """share of games where some combo is complete, each tutor seen standing in for one card"""
            h, (t1, t2), win = have[s], nt[s], 0
            for r, g in cs:
                if any(k not in S for k in r):
                    continue
                cols = [h[k] for k in r]
                if g is not None:
                    gs = [k for k in g if k in S]
                    if not gs:
                        continue
                    x = 0
                    for k in gs:
                        x |= h[k]
                    cols.append(x)
                m0, m1, m2 = FULL, 0, 0          # exactly-0 / 1 / 2 missing so far
                for c in cols:
                    n_ = FULL & ~c
                    m2 = (m2 & c) | (m1 & n_)
                    m1 = (m1 & c) | (m0 & n_)
                    m0 &= c
                win |= m0 | (m1 & t1) | (m2 & t2)
            return bin(win).count("1") / M

        S = set(cs[0][0]) | ({cs[0][1][0]} if cs[0][1] else set())
        while len(S) < a.slots:
            tries = [(ev(S | {k}, 14), -i, k) for i, k in enumerate(cand) if k not in S]
            if not tries:
                break
            S.add(max(tries)[2])
        pk = [k for k in cand if k in S]
        eur = sum(cost(k) for k in pk) + (0 if cn in free else (0 if cn.startswith('blank') else price(cn) or 0))
        res.append((ev(S, 14), ev(S, 10), ev(S, 18), cn, one, two, len(mine_of[cn]), len(tut), eur, pk, cid, needs))
    res.sort(key=lambda t: -t[0])
    print(f"{'commander':38} {'ci':6}{'mv':>3} own  P10  P14  P18  1-card 2-card  own tut  EUR")
    for p14, p10, p18, cn, one, two, n, t, eur, pk, cid, needs in res[:a.top]:
        c = oracle[cn]
        st = "free" if cn in free else ("used" if cn in pool else "buy ")
        print(f"{c['name'][:37]:38} {''.join(sorted(cid)):6}{c['cmc']:3.0f} {st} {100*p10:3.0f}% {100*p14:3.0f}% {100*p18:3.0f}% {one:6} {two:6} {n:5} {t:3} {eur:5.0f}")
        if a.show:
            print("   package:", ", ".join(oracle[k]["name"] + ("" if k in free else f" (EUR {cost(k)})") for k in pk))
            for r, g in sorted(needs.items(), key=lambda t: len(t[0]) + (t[1] is not None))[:40]:
                print("    ", " + ".join(oracle[k]["name"] for k in r), "" if g is None else f"+ payoff x{len(g)}")


if __name__ == "__main__":
    main()

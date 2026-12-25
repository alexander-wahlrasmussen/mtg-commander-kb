#!/usr/bin/env python3
"""er_mana_lab.py — does the Mardu mana base cast Fire Lord Zuko's deck?

er_exile_lab.py is colour-blind and deck_sim.py only counts land colours. This lab plays
out lands, fetches, rocks and coloured costs, turn by turn, so two mana bases for the same
spells can be compared.

  Zuko T3 / T4   Zuko ({R}{W}{B}) cast by then
  stuck          of the cards in hand you have ENOUGH mana for on T2-T6, the share you
                 cannot cast because the COLOURS are wrong
  spent T7       mana spent on proactive spells through T7 (tapped lands, screw and colours)
  tapped         lands that entered tapped on T1-T5
  life           life paid to shock lands and fetches through T7 (pain-land pings not counted)

Land rules (enters tapped, check, slow, fast, shock, bond, fetch) are read from oracle text.
Each turn the land that lets you spend the most is played, then the one that covers the most
cards in hand, then a tapped one. Mulligan = deck_sim's (2-5 lands, two free).

HEURISTIC. Three opponents alive, so bond lands enter untapped. Exotic Orchard and Fellwar
Stone make each colour with chance ORCHARD, rolled once per game. No card draw or impulse
draw (flood and screw look worse than they are, for every list alike), firebending mana
ignored, signets count as one two-colour source. Utility abilities score NOTHING here: a
colourless land has to earn its slot elsewhere. Compare lists; don't quote the decimals.

  python scripts/er_mana_lab.py --deck A.txt B.txt [--swap "Out>In" ...] [--trials 20000]
"""
import argparse
import json
import random
import re
from pathlib import Path

import er_exile_lab as xl

ds, ROOT = xl.ds, xl.ROOT
W, B, R = 1, 2, 4
BIT = {"W": W, "B": B, "R": R}
TYPES = {"Plains": W, "Swamp": B, "Mountain": R}
ORCHARD, SEED, TURNS = 0.85, 12345, 8
ROCK = {"Sol Ring": (0, 0), "Arcane Signet": (7,), "Boros Signet": (R | W,), "Rakdos Signet": (B | R,),
        "Fellwar Stone": ("orchard",), "Talisman of Conviction": (R | W,), "Talisman of Indulgence": (B | R,)}
HOLD = xl.DEAD | xl.REMOVAL | {"Solitude"}          # interaction is held, not cast
RAW = {}


def raw(name):
    if not RAW:
        for c in json.load(open(ROOT / "collection" / "oracle-cards.json", encoding="utf-8")):
            if c.get("layout") in ("art_series", "token", "double_faced_token"):
                continue
            RAW.setdefault(c["name"].lower(), c)
            RAW.setdefault(c["name"].split(" // ")[0].lower(), c)
        for alias, real in ds.load_reskin_aliases().items():
            if real.lower() in RAW:
                RAW.setdefault(alias.lower(), RAW[real.lower()])
    return RAW[name.lower()]


class Spell:
    land = False

    def __init__(self, name, card):
        face = (card.get("card_faces") or [card])[0]
        cost = card.get("mana_cost") or face.get("mana_cost") or ""
        self.name, self.mv = name, int(card["cmc"])
        pips = []
        for p in re.findall(r"\{([^}]+)\}", cost):
            m = sum(BIT.get(x, 0) for x in p.split("/"))
            if m:
                pips.append(m)
        # need[U]: pips payable only by colours inside U (Hall's condition)
        self.need = [sum(1 for m in pips if not m & ~U) for U in range(8)]
        self.legend = "Legendary" in card["type_line"]


class Land:
    land = True

    def __init__(self, name, card):
        face = (card.get("card_faces") or [card])[0]
        tl, tx = card["type_line"], card.get("oracle_text") or face.get("oracle_text") or ""
        self.name, self.mv = name, 0
        self.mdfc = "Land" not in tl.split(" // ")[0]
        self.basic = tl.startswith("Basic")
        self.types = sum(b for t, b in TYPES.items() if t in tl.split("—")[-1]) if "—" in tl else 0
        self.mask = sum(BIT[c] for c in set(card.get("produced_mana") or []) & set(BIT))
        if name == "Phyrexian Tower":               # black only by sacrificing a creature
            self.mask = 0
        self.fetch = self.fetch_basic = 0
        if "earch your library for a" in tx and "Sacrifice this land" in tx:
            m = re.search(r"earch your library for an? (basic )?(.*?) ?cards?,", tx)
            self.fetch_basic = bool(m[1])
            self.fetch = 7 if m[1] else sum(b for t, b in TYPES.items() if t in m[2])
        self.rule, self.arg = "untapped", 0
        for pat, rule in ((r"two or more opponents", "untapped"), (r"two or more other lands", "slow"),
                          (r"two or fewer other lands", "fast"), (r"two or more basic lands", "basics2"),
                          (r"unless you control a basic land", "basics1"), (r"may pay 2 life", "shock"),
                          (r"opponents control eight or more", "t4"), (r"you may reveal an? (\w+) or (\w+)", "reveal"),
                          (r"tapped unless you control an? (\w+) or an? (\w+)", "check"),
                          (r"enters tapped", "tapped")):
            m = re.search(pat, tx)
            if m:
                self.rule = rule
                if rule in ("check", "reveal"):
                    self.arg = sum(TYPES.get(g, 0) for g in m.groups())
                break
        self.pay1 = "Pay 1 life, Sacrifice" in tx

    def untapped(self, T, bf, hand):
        """(untapped?, life paid)"""
        r, n = self.rule, len(bf)
        if r == "untapped":
            return True, 0
        if r == "shock":
            return True, 2
        if r == "slow":
            return n >= 2, 0
        if r == "fast":
            return n <= 2, 0
        if r == "basics2":
            return sum(1 for x in bf if x.basic) >= 2, 0
        if r == "basics1":
            return any(x.basic for x in bf), 0
        if r == "t4":
            return T >= 4, 0
        if r == "check":
            return any(x.types & self.arg for x in bf), 0
        if r == "reveal":
            return any(x.land and x is not self and x.types & self.arg for x in hand), 0
        return False, 0


ZUKO = Spell("Fire Lord Zuko", {"cmc": 3, "mana_cost": "{R}{W}{B}", "type_line": "Legendary Creature"})


def mask_of(x, orchard, legend):
    if x.name == "Exotic Orchard":
        return orchard
    if x.name == "Plaza of Heroes":                 # any colour for legends, or once Zuko is out
        return 7 if legend else 0
    return x.mask


def have(masks):
    return [sum(1 for m in masks if m & U) for U in range(8)]


def turn_casts(hand, masks_fn, zuko_out):
    """Greedy: Sol Ring, Zuko, rocks, then the most expensive castable. Returns (cards, mana)."""
    pool = [c for c in hand if not c.land and c.name not in HOLD]
    pool.sort(key=lambda c: (c.name != "Sol Ring", c.name not in ROCK, -c.mv))
    if not zuko_out:
        pool.insert(1 if pool and pool[0].name == "Sol Ring" else 0, ZUKO)
    done, need, spent, extra = [], [0] * 8, 0, []
    legend = zuko_out
    for c in pool:
        masks = masks_fn(legend or c is ZUKO) + extra
        if spent + c.mv > len(masks):
            continue
        n2 = [a + b for a, b in zip(need, c.need)]
        h = have(masks)
        if any(n2[U] > h[U] for U in range(1, 8)):
            continue
        done.append(c); need = n2; spent += c.mv
        if c is ZUKO:
            legend = True
        if c.name in ROCK:
            extra = extra + [masks_fn.orchard if m == "orchard" else m for m in ROCK[c.name]]
    return done, spent


class Masks:
    def __init__(self, lands, rocks, orchard):
        self.lands, self.rocks, self.orchard = lands, rocks, orchard

    def __call__(self, legend):
        return [mask_of(x, self.orchard, legend) for x in self.lands] + self.rocks


def options(land, T, bf, hand, lib):
    """Every way to play this land: (land on battlefield, untapped, life, card fetched)."""
    if not land.fetch:
        up, life = land.untapped(T, bf, hand)
        yield land, up, life, None
        if land.rule == "shock":
            yield land, False, 0, None
        return
    seen = set()
    for t in lib:
        if t.land and t.name not in seen and not t.mdfc and t.types & land.fetch and (t.basic or not land.fetch_basic):
            seen.add(t.name)
            up, life = t.untapped(T, bf, hand)
            if land.fetch_basic:
                up = land.name == "Fabled Passage" and len(bf) >= 3
            yield t, up, life + land.pay1, t
            if t.rule == "shock" and not land.fetch_basic:
                yield t, False, land.pay1, t


def play(deck, rng):
    recs, _ = ds.opening_hand(deck, rng)
    hand = [r["obj"] for _, r in recs]
    lib = [r["obj"] for _, r in deck[7:]]
    orchard = sum(b for b in (W, B, R) if rng.random() < ORCHARD)
    bf, rocks, zt, spent, life, tapped = [], [], 99, 0, 0, 0
    stuck = seen = 0
    for T in range(1, TURNS + 1):
        hand.append(lib.pop(0))
        zo = zt < 99
        best = None
        lands = [c for c in hand if c.land and not c.mdfc] or [c for c in hand if c.land]
        tried = set()
        for ld in lands:
            if ld.name in tried:
                continue
            tried.add(ld.name)
            for t, up, lf, got in options(ld, T, bf, hand, lib):
                fn = Masks(bf + [t] if up else bf, rocks, orchard)
                done, sp = turn_casts(hand, fn, zo)
                h = have(Masks(bf + [t], rocks, orchard)(True))
                cover = sum(1 for c in hand + ([] if zo else [ZUKO] * 2)
                            if not c.land and all(c.need[U] <= h[U] for U in range(1, 8)))
                key = (sp + (5 if ZUKO in done else 0), cover, not up, -lf, bool(ld.fetch))
                if best is None or key > best[0]:
                    best = (key, ld, t, up, lf, got, done, sp)
        if best:
            _, ld, t, up, lf, got, done, sp = best
            hand.remove(ld)
            if got is not None:
                lib.remove(got); rng.shuffle(lib)
            life += lf; tapped += (not up) and T <= 5
            fn = Masks(bf + [t] if up else bf, rocks, orchard)
            bf.append(t)
        else:
            fn = Masks(bf, rocks, orchard)
            done, sp = turn_casts(hand, fn, zo)
        if 2 <= T <= 6:
            ms = fn(zo); h = have(ms)
            for c in hand + ([] if zo else [ZUKO]):
                if not c.land and c.mv <= len(ms):
                    seen += 1
                    hc = have(fn(True)) if c.legend else h
                    stuck += any(c.need[U] > hc[U] for U in range(1, 8))
        for c in done:
            if c is ZUKO:
                zt = T
                continue
            hand.remove(c)
            if c.name in ROCK:
                rocks = rocks + [orchard if m == "orchard" else m for m in ROCK[c.name]]
        if T <= 7:
            spent += sp
    return zt, stuck, seen, spent, life, tapped


def load(path, swaps=()):
    lib, _, diag = ds.parse_deck(Path(path), ds.load_oracle_index(), ds.load_reskin_aliases())
    assert not diag["unresolved"], diag["unresolved"]
    names = [n for n, _ in lib if n != "Fire Lord Zuko"]
    for out, new in swaps:
        names.remove(out); names.append(new)
    assert len(names) == 99, len(names)
    deck = []
    for n in names:
        c, front = raw(n), n.split(" // ")[0]
        land = "Land" in c["type_line"]
        obj = Land(front, c) if land else Spell(front, c)
        deck.append((front, {"cmc": c["cmc"], "type_line": c["type_line"], "face_types": [], "land": land,
                             "pure_land": land and not obj.mdfc, "obj": obj}))
    return deck


def run(deck, trials, seed=SEED):
    rng = random.Random(seed)
    deck = list(deck)
    g = [play(deck, rng) for _ in range(trials)]
    f = lambda t: 100 * sum(1 for x in g if x[0] <= t) / trials
    return {"Zuko T3": f(3), "Zuko T4": f(4), "stuck": 100 * sum(x[1] for x in g) / sum(x[2] for x in g),
            "spent T7": sum(x[3] for x in g) / trials, "tapped": sum(x[5] for x in g) / trials,
            "life": sum(x[4] for x in g) / trials}


def show(label, r):
    print(f"  {label:44}" + "".join(f"{v:10.2f}" for v in r.values()))


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--deck", nargs="+", required=True)
    ap.add_argument("--swap", nargs="*", default=[], help='"Out>In", all applied together')
    ap.add_argument("--trials", type=int, default=20000)
    a = ap.parse_args()
    print(f"trials={a.trials} seed={SEED}")
    print(" " * 46 + "".join(f"{h:>10}" for h in ("Zuko T3", "Zuko T4", "stuck %", "spent T7", "tapped", "life")))
    for p in a.deck:
        show(Path(p).stem[-44:], run(load(p), a.trials))
        if a.swap:
            show("  + swaps", run(load(p, [tuple(s.split(">")) for s in a.swap]), a.trials))


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""kefka_combo_lab.py — kill-turn goldfish for the external budget Kefka COMBO list
(decks/considering/kefka-combo-ext-20261227.txt), to compare with Forced Liquidation
(kfk_clock_lab.py). Card text for every piece read 2026-12-27 from the oracle dump.

KILL LINES (all end the game, so decap == table apart from Kefka's chip damage)
  electro    Dualcaster Mage + Electroduplicate, with another creature to target: hasty copies.
             6 mana, or 7 with Electroduplicate flashed back.
  saw        Dualcaster Mage + Saw in Half (any creature on the table can be the target):
             endless 1/1s WITHOUT haste, so the kill is scored on the NEXT turn.
  rionya     Rionya, Fire Dancer + Combat Celebrant: endless combats. The copies have haste,
             so neither card has to survive a turn cycle. 8 mana, splittable.
  flicker    Dualcaster Mage + Ghostly Flicker with Kefka in play: endless mana and Kefka triggers.
  broodlord  Hoarding Broodlord enters (Persist / Necromancy from the graveyard, or hard-cast
             with convoke) -> exile Saw in Half -> saw the Broodlord (convoke, 2 mana left to
             pay) -> two tokens find Burnt Offering + Pinnacle Monk -> 8 mana -> Monk returns
             Saw -> Saw + Burnt Offering + Monk loop (+1 mana a cycle; Commander Spellbook
             500-1777-5913) -> saw the spare Broodlord token for a Lightning Bolt and loop it.
             Needs Saw, Burnt Offering, Monk and a payoff still reachable.

MODELLED: free mulligan and generic mana as in kfk_clock_lab (so the two compare); one-shot
mana (rituals, Treasures, sac creatures) spent once; tutors with their real costs, speed and
restrictions, one use each; Kefka's own discard (bins Broodlord on purpose).
OPTIMISTIC: no opposing interaction or blockers; tapped lands ignored; opponents always have a
card to discard on Kefka's trigger; life paid is free.
CONSERVATIVE: 'saw' never kills the turn it is assembled; no Gogo / Chameleon / Flare lines; no
tutor-for-a-tutor chains; no Coliseum; a Pinnacle Monk played as a land shuts 'broodlord' off.

--mode clock      cumulative kill turns + which line did it (default)
--mode stress     the same clock with one combo turned off, with N extra mana on every kill, with
                  a counterspell held up, and with colours enforced
"""
import importlib.util
import random
from collections import Counter
from multiprocessing import Pool
from pathlib import Path

ROOT = Path(__file__).parent.parent
_spec = importlib.util.spec_from_file_location(
    "speed_lab_core", Path(__file__).parent / "speed_lab_core.py")
slc = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(slc)
ds = slc.ds

DECK = ROOT / "decks" / "considering" / "kefka-combo-ext-20261227.txt"
SEED = 20261227
TURNS = 12
SHOW = [3, 4, 5, 6, 7, 8, 9, 10, 12]
INF = 99

KEFKA, DCM, ELEC, SAW = "Kefka, Court Mage", "Dualcaster Mage", "Electroduplicate", "Saw in Half"
FLICK, RIO, CEL = "Ghostly Flicker", "Rionya, Fire Dancer", "Combat Celebrant"
BROOD, BURNT, MONK = "Hoarding Broodlord", "Burnt Offering", "Pinnacle Monk"
PAYOFFS = ("Thrum of the Vestige", "Lightning Bolt", "Ghostfire Slice", "Mayhem Devil")

ROCKS = {"Sol Ring": (1, 2), "Arcane Signet": (2, 1), "Izzet Signet": (2, 1),
         "Fellwar Stone": (2, 1), "Talisman of Creativity": (2, 1),
         "Talisman of Dominance": (2, 1), "Talisman of Indulgence": (2, 1)}
# one-shot mana left on the board: cast cost -> mana later (Goldhound / Servant tap, so next turn)
STORES = {"Strike It Rich": (1, 1), "Goldhound": (1, 1), "Blood Pet": (1, 1),
          "Skirk Prospector": (1, 1), "Pentad Prism": (2, 2), "Reckless Barbarian": (2, 2),
          "Generator Servant": (2, 2)}
STORE_BODIES = {"Goldhound", "Blood Pet", "Skirk Prospector", "Reckless Barbarian",
                "Generator Servant"}
RITUALS = {"Dark Ritual": 2, "Rite of Flame": 1, "Simian Spirit Guide": 1}
REANIMATE = {"Persist": 2, "Necromancy": 3}
MV3 = {DCM, ELEC, SAW, FLICK, "Buried Alive", "Necromancy", CEL, "Mayhem Devil"}
BLACK = {SAW, BROOD, BURNT, "Persist", "Necromancy", "Buried Alive", "Final Parting"}
RED = {DCM, ELEC, RIO, CEL, MONK}
COUNTERS = {"An Offer You Can't Refuse": 1, "Dispel": 1, "Spell Pierce": 1, "Miscast": 1,
            "Siren Stormtamer": 1, "Misdirection": 0, "Bolt Bend": 1, "Arcane Denial": 2,
            "Delay": 2, "Memory Lapse": 2, "Commandeer": 0, "Malevolent Hermit": 3}
WORTH = {DCM: 9, ELEC: 8, SAW: 8, BROOD: 7, RIO: 7, CEL: 7, FLICK: 6}


class Trial:
    def __init__(self, library, rng, recs, off=frozenset(), extra=0, protect=False, colours=False):
        self.g = slc.Goldfish(library, rng, rocks=ROCKS)
        self.tbl, self.recs = slc.Table(), recs
        self.off, self.extra, self.protect, self.colours = off, extra, protect, colours
        self.bf, self.kefka_turn = set(), None
        self.store, self.new_store, self.bodies = 0, 0, 0
        self.pending, self.why, self.wish = None, None, 0
        self.monk_land, self.top = False, None
        self.sources = Counter()

    # ------------------------------------------------------------- zones / mana
    def names(self):
        return [n for n, _ in self.g.hand]

    def lib(self):
        return {n for n, _ in self.g.deck[self.g.ptr:]}

    def yard(self):
        return {n for n, _ in self.g.yard}

    def total(self):
        return self.g.avail + self.store + sum(RITUALS.get(n, 0) for n in self.names())

    def pay(self, c):
        """Lands and rocks first, then stored mana, then rituals from hand."""
        if c > self.total():
            return False
        a = min(c, self.g.avail); self.g.avail -= a; c -= a
        s = min(c, self.store); self.store -= s; c -= s
        for n in sorted((n for n in self.names() if n in RITUALS), key=RITUALS.get):
            if c <= 0:
                break
            self.g.discard(n); c -= RITUALS[n]
        if c < 0:
            self.g.avail += -c
        return True

    def yard_types(self):
        out = set()
        for _, r in self.g.yard:
            t = r["type_line"].split("//")[0]
            out |= {w for w in ("Land", "Creature", "Instant", "Sorcery", "Artifact",
                                "Enchantment") if w in t}
        return out

    def colour_ok(self, pips):
        """Colour check on LANDS + rocks only (rituals and stores ignored = strict)."""
        return not self.colours or all(self.sources[c] >= k for c, k in pips.items())

    # ------------------------------------------------------------- tutors
    def tutors(self, now):
        """[(tutor, cost, test(card))] usable this turn; now=True means the card must be in
        hand THIS turn (rules out the two to-the-top tutors)."""
        out, hand = [], set(self.names())
        legend = {KEFKA} & self.bf
        if self.wish:
            out.append(("WISH", 1, lambda n: True))
        elif "Wishclaw Talisman" in hand:
            out.append(("Wishclaw Talisman", 3, lambda n: True))
        if "Ringsight" in hand and (legend or RIO in self.bf):
            out.append(("Ringsight", 3, (lambda n: True) if legend else (lambda n: n in RED)))
        for t in ("Drift of Phantasms", "Perplex"):
            if t in hand:
                out.append((t, 3, lambda n: n in MV3))
        if "Demonic Counsel" in hand and len(self.yard_types()) >= 4:
            out.append(("Demonic Counsel", 2, lambda n: True))
        if "Final Parting" in hand:
            out.append(("Final Parting", 5, lambda n: True))
        if "Insatiable Avarice" in hand:
            out.append(("Insatiable Avarice", 5 if now else 3, lambda n: True))
        if "Lim-Dûl's Vault" in hand and not now:
            out.append(("Lim-Dûl's Vault", 2, lambda n: True))
        return out

    def gather(self, need, lib, now=True, used=frozenset()):
        """Cheapest way to get every card in `need` into hand: (cost, [(tutor, card)])."""
        need = [n for n in need if n not in self.names()]
        if not need:
            return 0, []
        head, rest = need[0], need[1:]
        best = (INF, [])
        if head not in lib:
            return best
        for t, c, ok in self._tut(now):
            if t in used or not ok(head):
                continue
            c2, plan = self.gather(rest, lib, now, used | {t})
            if c + c2 < best[0]:
                best = (c + c2, [(t, head)] + plan)
        return best

    def _tut(self, now):
        key = "_t1" if now else "_t0"
        if self._cache.get(key) is None:
            self._cache[key] = self.tutors(now)
        return self._cache[key]

    # ------------------------------------------------------------- lines
    def lines(self, now=True):
        """[(total cost, label, tutor plan, pips)] for every line reachable from here."""
        self._cache = {}
        lib, hand, yard = self.lib(), set(self.names()), self.yard()
        out = []

        def add(label, need, cost, pips):
            if label in self.off:
                return
            c, plan = self.gather(need, lib, now)
            if c < INF:
                out.append((c + cost, label, plan, pips))

        spare = bool(self.bf & {KEFKA, RIO, CEL}) or self.plain_bodies() > 0
        if spare or self.bodies:
            keep = 0 if spare else 1                  # don't sacrifice the only target for mana
            add("electro", [DCM, ELEC], 6 + keep, {"R": 2})
            if ELEC in yard:
                add("electro", [DCM], 7 + keep, {"R": 2})
        add("saw", [DCM, SAW], 6, {"R": 2, "B": 1})
        if KEFKA in self.bf:
            add("flicker", [DCM, FLICK], 6, {"R": 2, "U": 1})
        rio = [(RIO, 5), (CEL, 3)]
        miss = [(n, c) for n, c in rio if n not in self.bf]
        add("rionya", [n for n, _ in miss], sum(c for _, c in miss), {"R": 2})
        if "Lively Dirge" in hand and CEL not in self.bf and (CEL in lib or CEL in yard):
            c = 5 if CEL in lib else 4
            add("rionya", [n for n, _ in miss if n != CEL], c + (0 if RIO in self.bf else 5),
                {"R": 2, "B": 1})

        reach = lib | hand
        if ("broodlord" not in self.off and not self.monk_land
                and all(x in reach for x in (SAW, BURNT, MONK)) and any(p in reach for p in PAYOFFS)):
            conv = min(2, len(self.bf & {KEFKA, RIO, CEL}) + self.plain_bodies())
            tail = 2 - conv
            for r, rc in REANIMATE.items():
                pips = {"B": 1}
                if BROOD in yard:
                    add("broodlord", [r], rc + tail, pips)
                elif BROOD in lib:
                    if "Buried Alive" in hand or "Buried Alive" in lib:
                        add("broodlord", ["Buried Alive", r], 3 + rc + tail, pips)
                    if "Lively Dirge" in hand:
                        add("broodlord", [r], 3 + rc + tail, pips)
                    if "Final Parting" in hand and (r in hand or r in lib):
                        out.append((5 + rc + tail, "broodlord", [("FP", r)], {"B": 2}))
            if BROOD in reach:
                n = len(self.bf & {KEFKA, RIO, CEL}) + self.plain_bodies()
                add("broodlord", [BROOD], max(0, 10 - n), {"B": 3})
        return out

    def plain_bodies(self):
        return sum(1 for n in self.bf if n in ("Tinybones, Bauble Burglar",
                                               "Naban, Dean of Iteration"))

    # ------------------------------------------------------------- Kefka
    def trigger(self, draws, times=1):
        g = self.g
        for _ in range(times):
            if g.hand:
                names = self.names()
                if BROOD in names:
                    g.discard(BROOD)
                else:
                    g.discard(min(names, key=self.keep_value))
            g.draw(draws)

    def keep_value(self, n):
        if ds.is_land(self.recs[n]):
            return 5 if self.g.lands < 5 else 0
        if n in WORTH or n in REANIMATE or n in RITUALS or n in STORES or n in ROCKS:
            return WORTH.get(n, 4)
        return 6 if n in ("Wishclaw Talisman", "Ringsight", "Drift of Phantasms", "Perplex",
                          "Final Parting", "Buried Alive", "Lively Dirge", "Insatiable Avarice",
                          "Lim-Dûl's Vault", "Demonic Counsel") else 1

    # ------------------------------------------------------------- turn
    def protected(self, cost, plan):
        """Is there a counterspell in hand we can also pay for (pitch spells need 1-2 blue)?"""
        spare = self.total() - cost
        busy = {t for t, _ in plan} | {c for _, c in plan}
        return any(n in COUNTERS and n not in busy and COUNTERS[n] <= spare for n in self.names())

    def try_kill(self, T):
        for cost, label, plan, pips in sorted(self.lines(), key=lambda x: (x[1] == "saw", x[0])):
            cost += self.extra
            if cost > self.total() or not self.colour_ok(pips):
                continue
            if self.protect and not self.protected(cost, plan):
                continue
            self.why = label
            if label == "saw":
                self.pay(cost)
                self.pending = T + 1
                return True
            self.tbl.kill_all(T)
            return True
        return False

    def setup(self):
        """Make sorcery-speed progress on the cheapest line with this turn's own mana."""
        g = self.g
        opts = sorted(self.lines(now=False), key=lambda x: x[0])
        if not opts:
            return False
        cost, label, plan, _ = opts[0]
        hand = set(self.names())
        for t, card in plan:
            c = {"FP": 5, "WISH": INF}.get(t) or next(c for n, c, _ in self._tut(False) if n == t)
            if t == "Wishclaw Talisman":
                if g.avail >= 2:                      # cast it now, use it on the kill turn
                    g.discard(t); g.yard.pop(); g.avail -= 2; self.wish = 1
                    return True
                continue
            if g.avail < c:
                continue
            g.avail -= c
            if t == "FP":
                g.discard("Final Parting"); g.fetch(BROOD); g.discard(BROOD)
                if card not in hand:
                    g.fetch(card)
                return True
            g.discard(t)
            if t in ("Insatiable Avarice", "Lim-Dûl's Vault"):
                self.top = card
            else:
                g.fetch(card)
                if t == "Final Parting" and g.fetch(BROOD):
                    g.discard(BROOD)
            return True
        if label == "broodlord" and BROOD not in self.yard() and BROOD in self.lib():
            for t in ("Buried Alive", "Lively Dirge"):
                if t in hand and g.avail >= 3:
                    g.avail -= 3; g.discard(t); g.fetch(BROOD); g.discard(BROOD)
                    return True
        if label == "rionya":
            for n, c in ((RIO, 5), (CEL, 3)):
                if g.has(n) and g.avail >= c:
                    g.avail -= c; g.discard(n); g.yard.pop(); self.bf.add(n)
                    return True
        return False

    def turn(self, T):
        g = self.g
        self._cache = {}
        if self.pending == T:
            self.tbl.kill_all(T)
            return
        if self.top:
            g.fetch(self.top)                         # tutored to the top: this turn's draw
            self.top = None
            played = self.land_only()
        else:
            played = g.begin_turn(T)
        if played:
            if played == MONK:
                self.monk_land = True
            for c in ds.printed_land_colors(self.recs[played]):
                self.sources[c] += 1
        self.store += self.new_store; self.new_store = 0
        rocks0 = g.rock_out
        g.deploy_rocks()
        if g.rock_out > rocks0:
            for c in "UBR":
                self.sources[c] += 1                  # nearly every rock here makes two or three
        if self.try_kill(T):
            return
        # next turn's kill beats casting Kefka now, if the setup really gets there
        plan = min(self.lines(now=False), key=lambda x: x[0], default=None)
        if plan and plan[0] <= g.avail + (g.lands + 1 + g.rock_out) + self.store and T >= 2:
            self.setup()
        if KEFKA not in self.bf and self.total() >= 5:
            self.pay(5); self.bf.add(KEFKA); self.kefka_turn = T
            self.trigger(3, 2 if "Naban, Dean of Iteration" in self.bf else 1)
            g.deploy_rocks()
            if self.try_kill(T):
                return
        while self.setup():
            pass
        self.spend_rest()
        if KEFKA in self.bf and T > self.kefka_turn:
            self.trigger(2)
            self.tbl.hit_focus(4, T)
            self.spend_rest()

    def land_only(self):
        g = self.g
        li = ds.land_drop_index(g.hand)
        name = None
        if li is not None:
            name = g.hand.pop(li)[0]
            g.lands += 1
        g.avail = g.lands + g.rock_out
        return name

    def spend_rest(self):
        g = self.g
        g.deploy_rocks()
        for n, (c, m) in sorted(STORES.items(), key=lambda x: x[1][0]):
            if g.has(n) and g.avail >= c:
                g.avail -= c; g.discard(n); self.new_store += m
                if n in STORE_BODIES:
                    self.bodies += 1
        if KEFKA in self.bf and g.has("Essence Flux") and g.avail >= 1:
            g.avail -= 1; g.discard("Essence Flux")
            self.trigger(3, 2 if "Naban, Dean of Iteration" in self.bf else 1)
        for n in ("Naban, Dean of Iteration", "Tinybones, Bauble Burglar"):
            if g.has(n) and g.avail >= 2:
                g.avail -= 2; g.discard(n); g.yard.pop(); self.bf.add(n); self.bodies += 1


# ---------------------------------------------------------------------------
_CTX = {}


def _init(deck):
    index, aliases = ds.load_oracle_index(), ds.load_reskin_aliases()
    lib, cmd = slc.load_parsed(deck, index, aliases)
    _CTX.update(lib=lib, cmd=cmd, recs=dict(lib))


def _chunk(job):
    n, seed, kw = job
    rng, out = random.Random(seed), []
    for _ in range(n):
        tr = Trial(_CTX["lib"], rng, _CTX["recs"], **kw)
        for T in range(1, TURNS + 1):
            tr.turn(T)
            if tr.tbl.done:
                break
        out.append((tr.tbl.decap, tr.tbl.table, tr.why))
    return out


def sweep(deck, trials, configs):
    """{label: results} for every config, trials split over 4 processes on fixed seeds."""
    with Pool(4, initializer=_init, initargs=(deck,)) as pool:
        jobs = {lab: pool.map_async(_chunk, [(trials // 4, SEED + i, kw) for i in range(4)], 1)
                for lab, kw in configs.items()}
        return {lab: [r for part in j.get() for r in part] for lab, j in jobs.items()}


def mode_clock(index, aliases, trials, deck=None):
    deck = deck or DECK
    _init(deck)
    print(f"CLOCK — {deck.name}: library {len(_CTX['lib'])} + {_CTX['cmd']} "
          f"({trials} trials, seed {SEED})")
    res = sweep(deck, trials, {"base": {}})["base"]
    slc.report_clock(res, SHOW, TURNS, trials)
    kills = [r for r in res if r[1]]
    print("\n  winning line: " + ", ".join(
        f"{k} {100 * v / len(kills):.0f}%" for k, v in Counter(r[2] for r in kills).most_common()))


def mode_stress(index, aliases, trials, deck=None):
    cfg = {"base": {}}
    for ln in ("electro", "saw", "rionya", "flicker", "broodlord"):
        cfg[f"without {ln}"] = {"off": frozenset([ln])}
    cfg["no Dualcaster lines"] = {"off": frozenset(["electro", "saw", "flicker"])}
    cfg["+1 mana on the kill"] = {"extra": 1}
    cfg["+2 mana on the kill"] = {"extra": 2}
    cfg["counterspell held up"] = {"protect": True}
    cfg["colours enforced (lands+rocks)"] = {"colours": True}
    out = sweep(deck or DECK, trials, cfg)
    print("STRESS — table kill, cumulative %".ljust(42) + "".join(f"{t:6d}" for t in SHOW) + "  median")
    for lab, res in out.items():
        print(slc.row(lab, slc.cum(res, 1, SHOW), SHOW) + f"  {slc.median(res, 1)}")


if __name__ == "__main__":
    slc.run_cli(__doc__, {"clock": mode_clock, "stress": mode_stress}, default_trials=20000)

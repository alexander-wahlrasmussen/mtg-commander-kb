#!/usr/bin/env python3
"""ash_clock_lab.py — kill-turn goldfish for Ashling, Rekindled (Izzet "2-4-7").

THE CURVE. T2 Ashling. T3 her trigger: pay {U} from a land already in play, flip, add two
mana of one colour that only casts mana value 4+. The trigger is at the BEGINNING of first
main, so it comes before the land drop: 3 lands make 4 mana, all usable on a 4-drop.
T4: 4 lands + 2 + the 4-drop's mana = 7 or more.

THE KILL (card text read 2026-12-30 with card_lookup.py):
  Peregrine Drake + Deadeye Navigator, paired. Blink Drake for {1}{U}, untap up to five
  lands: infinite mana with three or more lands. Re-pair Deadeye with Ashling and blink HER:
  each time she enters she may discard then draw, so she digs the whole library with one
  spare card in hand. X spells finish.
  Getting there: hard-cast both, or swap creatures for them. Divergent Transformations
  ({6}{R}, undaunted, so 4 mana against three opponents, still mana value 7) and Mass
  Polymorph ({5}{U}) fetch BOTH when they are the only creature cards in the library;
  Transmogrify, Polymorph and Proteus Staff fetch one at random.

OPTIMISTIC: no opposing interaction, all three opponents alive for undaunted, interaction in
hand may be pitched to discards, first-main mana only, Fellwar/Orchard always on-colour.
OMITTED (so the clock is a floor for the fair plan): combat, Insurrection, bounce, value from
Expropriate beyond its one extra turn, Mana Geyser, counterspell mana, Lute on activated mana.
decap == table: the kill is infinite, so one clock covers both.

SUPERSEDED as a plan 2026-12-30: resting the deck on two creatures loses to one exile effect, so
the current candidates (ashling-bigspells-*) are creature-heavy and this lab refuses them. It
stays because ash_fair_lab.py builds on its mana, curve and card tables: use that one for them.

  python scripts/ash_clock_lab.py --deck PATH --trials N
  python scripts/ash_clock_lab.py --deck PATH --swap "Out Card>In Card" [--swap ...]
"""
import argparse
import importlib.util
import os
import random
import statistics
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
_spec = importlib.util.spec_from_file_location(
    "speed_lab_core", Path(__file__).parent / "speed_lab_core.py")
slc = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(slc)
ds = slc.ds

SEED = 20261230
TURNS = 12
SHOW = [3, 4, 5, 6, 7, 8, 9, 10, 12]

DRAKE, EYE = "Peregrine Drake", "Deadeye Navigator"
# mana kinds: 0 = U only, 1 = R only, 2 = either, 3 = colourless
U, R, D, C = 0, 1, 2, 3
ROCKS = {  # name: (generic, u, r, mv, output kinds, enters tapped)
    "Sol Ring": (1, 0, 0, 1, (C, C), 0), "Arcane Signet": (2, 0, 0, 2, (D,), 0),
    "Fellwar Stone": (2, 0, 0, 2, (D,), 0), "Izzet Signet": (2, 0, 0, 2, (D,), 0),
    "Talisman of Creativity": (2, 0, 0, 2, (D,), 0), "Thought Vessel": (2, 0, 0, 2, (C,), 0),
    "Mind Stone": (2, 0, 0, 2, (C,), 0), "Mana Vault": (1, 0, 0, 1, (), 0),
    "Thran Dynamo": (4, 0, 0, 4, (C, C, C), 0), "Hedron Archive": (4, 0, 0, 4, (C, C), 0),
    "Stonespeaker Crystal": (4, 0, 0, 4, (C, C), 0), "Ring of the Lucii": (4, 0, 0, 4, (C, C), 0),
    "Sisay's Ring": (4, 0, 0, 4, (C, C), 0), "Ur-Golem's Eye": (4, 0, 0, 4, (C, C), 0),
    "Firemind Vessel": (4, 0, 0, 4, (U, R), 1), "Worn Powerstone": (3, 0, 0, 3, (C, C), 1)}
TREASURE4 = {"Big Score": (3, 0, 1), "Unexpected Windfall": (2, 0, 2), "Pirate's Pillage": (3, 0, 1)}
# both creatures at once: (generic, u, r, mv)
DOUBLE = {"Divergent Transformations": (3, 0, 1, 7), "Mass Polymorph": (5, 1, 0, 6)}
SINGLE = {"Transmogrify": (3, 0, 1, 4), "Polymorph": (3, 1, 0, 4),
          "Reality Scramble": (2, 0, 2, 4)}      # retrace not modelled
STAFF, LUKKA = "Proteus Staff", "Lukka, Coppercoat Outcast"   # one swap a turn; Lukka two in all
BODY = {  # makes token creatures: (generic, u, r, mv, tokens)
    "Tidings of War": (0, 0, 1, 1, 1), "Dragon Fodder": (1, 0, 1, 2, 2),
    "Vivi's Persistence": (1, 0, 1, 2, 1), "Nimblewright Schematic": (2, 0, 0, 2, 1),
    "Servo Schematic": (2, 0, 0, 2, 1), "Retrofitter Foundry": (3, 0, 0, 1, 1),
    "Call the Mountain Chocobo": (3, 0, 1, 4, 1), "Retrieve the Esper": (3, 1, 0, 4, 1),
    "The Cave of Two Lovers": (3, 0, 1, 4, 2), "Saheeli, Sublime Artificer": (1, 1, 1, 3, 1)}
BODY_LAND = {"Mishra's Factory": 1, "Blinkmoth Nexus": 1, "Inkmoth Nexus": 1, "Mutavault": 1,
             "Mishra's Foundry": 2}
TUTOR = {"Mystical Tutor": (0, 1, 0, 1), "Gamble": (0, 0, 1, 1), "Solve the Equation": (2, 1, 0, 3),
         "Long-Term Plans": (2, 1, 0, 3), "Personal Tutor": (0, 1, 0, 1)}
SORCERY_ONLY = {"Mass Polymorph", "Transmogrify", "Polymorph"}
DIG = {  # name: (generic, u, r, mv, look, take, discard after)
    "Ponder": (0, 1, 0, 1, 3, 1, 0), "Preordain": (0, 1, 0, 1, 3, 1, 0),
    "Brainstorm": (0, 1, 0, 1, 3, 3, 0), "Consider": (0, 1, 0, 1, 2, 1, 0),
    "Opt": (0, 1, 0, 1, 2, 1, 0), "Faithless Looting": (0, 0, 1, 1, 2, 2, 2),
    "Expressive Iteration": (0, 1, 1, 2, 3, 2, 0), "Frantic Search": (2, 1, 0, 3, 2, 2, 2),
    "Consult the Star Charts": (2, 2, 0, 2, 5, 2, 0),        # kicked, five lands assumed
    "Accumulate Wisdom": (1, 1, 0, 2, 3, 1, 0), "Flow State": (1, 1, 0, 2, 3, 1, 0),
    "Stock Up": (2, 1, 0, 3, 5, 2, 0), "Fact or Fiction": (3, 1, 0, 4, 5, 2, 0),
    "Dig Through Time": (6, 2, 0, 8, 7, 2, 0), "Lórien Revealed": (3, 2, 0, 5, 3, 3, 0)}
BIG = {  # haymakers: (generic, u, r, mv)
    "Improvisation Capstone": (5, 0, 2, 7), "Aminatou's Augury": (6, 2, 0, 8),
    "Expropriate": (7, 2, 0, 9), "Insurrection": (5, 0, 3, 8),
    "One with the Multiverse": (6, 2, 0, 8), "Magma Opus": (6, 1, 1, 8)}
MASTERY = "Mizzix's Mastery"
FINISH = {"Expansion // Explosion": 2, "Traumatic Critique": 1, "Electrodominance": 1,
          "Jaya's Immolating Inferno": 3, "Comet Storm": 3, "Crackle with Power": 3}
FREE_COUNTER = {"Force of Will", "Fierce Guardianship"}
CHEAP_COUNTER = {"Swan Song", "An Offer You Can't Refuse", "Counterspell", "Mana Drain", "Arcane Denial"}
FETCH = {"Flooded Strand", "Polluted Delta", "Arid Mesa", "Bloodstained Mire", "Scalding Tarn",
         "Misty Rainforest", "Wooded Foothills"}
DUAL = {"Command Tower", "Exotic Orchard", "Steam Vents", "Shivan Reef", "Cascade Bluffs",
        "Sulfur Falls", "Training Center", "City of Brass", "Reflecting Pool", "Frostboil Snarl",
        "Ferrous Lake", "Riverpyre Verge", "Mana Confluence", "Spirebluff Canal", "Volcanic Island",
        "Stormcarved Coast", "Fiery Islet", "Scorched Geyser", "Turbulent Springs", "Thriving Isle",
        "Thriving Bluff", "Temple of Epiphany"} | FETCH
TAPPED = {"Thriving Isle", "Thriving Bluff", "Temple of Epiphany", "Mystic Sanctuary"}
MDFC = {"Sink into Stupor": U, "Sundering Eruption": R, "Sea Gate Restoration": U,
        "Shatterskull Smashing": R}


def front(nm):
    return nm if nm in FINISH else nm.split(" // ")[0]


def pay(pool, s, g, u, r, mv):
    """Pay {g}{u}{r}. pool = counts by kind; s = Ashling's restricted mana (one colour,
    mana value 4+ only). Returns (pool, s) after payment, or None."""
    opts = [(0, 0, 0)]
    if mv >= 4 and s:
        a = min(s, u); b = min(s, r)
        opts = [(a, 0, min(s - a, g)), (0, b, min(s - b, g))]
    best = None
    for su, sr, sg in opts:
        p = list(pool); nu, nr, ng = u - su, r - sr, g - sg
        k = min(p[U], nu); p[U] -= k; nu -= k
        k = min(p[R], nr); p[R] -= k; nr -= k
        if nu + nr > p[D]:
            continue
        p[D] -= nu + nr
        k = min(p[C], ng); p[C] -= k; ng -= k
        while ng and (p[U] or p[R]):
            p[U if p[U] >= p[R] else R] -= 1; ng -= 1
        if ng > p[D]:
            continue
        p[D] -= ng
        left = s - su - sr - sg
        key = (sum(p) + left, p[D])
        if best is None or key > best[0]:
            best = (key, tuple(p), left)
    return None if best is None else (best[1], best[2])


class Game:
    def __init__(self, lib, rng, hold=0):
        self.rng, self.hold = rng, hold
        deck = lib[:]
        hand, _ = ds.opening_hand(deck, rng)
        self.hand = [front(n) for n, _ in hand]
        self.lib = [front(n) for n, _ in deck[7:]]
        self.lib.reverse()                    # draw from the end
        self.yard = []
        self.lands, self.rocks = [], []       # kinds
        self.body_lands = []                  # animation costs of creature lands in play
        self.treasure = self.tokens = self.tax = 0
        self.ash = 0                          # 0 absent, 1 Rekindled, 2 Rimebound
        self.bf = set()                       # Drake / Eye in play
        self.lukka = 0                        # swaps left on Lukka
        self.staff = self.rhystic = self.capstone = self.multi = False
        self.extra = 0
        self.win = None
        self.m = {}                           # curve metrics
        self.lute = False
        self.via = None

    # -- zones -------------------------------------------------------------
    def draw(self, k=1, must=False):
        for _ in range(k):
            if self.lib:
                self.hand.append(self.lib.pop())

    def shuffle(self):
        self.rng.shuffle(self.lib)

    def in_lib(self):
        return [c for c in (DRAKE, EYE) if c in self.lib]

    def bodies(self):
        return self.tokens + (1 if self.ash else 0) + len(self.body_lands)

    def has_double(self):
        return any(c in DOUBLE for c in self.hand)

    def want(self, c):
        H = self.hand; L = len(self.lands)
        lands_h = sum(1 for x in H if x in LANDS or x in MDFC)
        poly = self.has_double()
        one = sum(1 for x in H if x in SINGLE or x == LUKKA) + self.staff + (self.lukka > 0)
        if c in DOUBLE: return 100 if not poly else 45
        if c in (DRAKE, EYE):
            other = EYE if c == DRAKE else DRAKE
            if other in H or other in self.bf: return 95
            return 6 if poly else 38
        if c in LANDS: return 88 if L + lands_h < 4 else (52 if L + lands_h < 6 else 4)
        if c in MDFC: return 80 if L + lands_h < 4 else 40
        if c in TUTOR: return 92 if not poly else 12
        if c in SINGLE or c in (STAFF, LUKKA): return 74 if not poly else 44
        if c in BODY: return 84 if (poly or one) and self.bodies() < 2 else 30
        if c in TREASURE4 or (c in ROCKS and ROCKS[c][3] >= 4): return 66 if L < 6 else 34
        if c in ROCKS or c in ("Mox Amber", "Chrome Mox", "Springleaf Drum", "Lotus Petal"): return 60
        if c in DIG: return 50 if not poly else 28
        if c in BIG or c == MASTERY: return 42 if self.power >= 6 else 24
        if c in FINISH: return 8
        return 22

    def discard(self, k=1):
        for _ in range(k):
            if not self.hand:
                return
            kills = sum(FINISH.get(x, 0) for x in self.hand + self.lib)
            def key(c):
                if c in (DRAKE, EYE): return 999
                if c in FINISH and kills - FINISH[c] < 3: return 998
                if c in BIG and MASTERY in self.hand: return -1
                return self.want(c)
            c = min(self.hand, key=key)
            self.hand.remove(c); self.yard.append(c)

    # -- mana --------------------------------------------------------------
    def cast(self, g, u, r, mv, spell=False):
        if spell and self.lute and self.x:     # Resonating Lute: a land taps for two
            tot = g + u + r; cut = min(self.x, tot // 2, g)
            res = pay(self.pool, self.s, g - cut, u, r, mv)
            if res:
                self.x -= cut
        else:
            res = pay(self.pool, self.s, g, u, r, mv)
        if not res:
            return False
        self.spent += sum(self.pool) - sum(res[0])
        self.pool, self.s = res
        return True

    def refund(self):
        """Peregrine Drake enters: untap up to five lands."""
        k = min(5, len(self.lands), self.spent)
        p = list(self.pool)
        for kind in sorted(self.lands, key=lambda z: {D: 0, U: 1, R: 2, C: 3}[z])[:k]:
            p[kind] += 1
        self.pool = tuple(p); self.spent -= k

    # -- deterministic kill search ------------------------------------------
    def can_win(self):
        kills = sum(FINISH.get(x, 0) for x in self.hand + self.lib)
        if kills < 3:
            return False
        pool = list(self.pool)
        for _ in range(self.hold):            # mana kept up to protect the kill
            for kind in (U, D, R, C):
                if pool[kind]:
                    pool[kind] -= 1; break
            else:
                return False
        self.lib_c = tuple(self.in_lib())
        return self._search(tuple(pool), self.s, tuple(self.hand), self.tokens, bool(self.ash),
                            tuple(sorted(self.body_lands)), len(self.lands),
                            DRAKE in self.bf, EYE in self.bf, self.lib_c, 0)

    def _untap(self, pool, nl):
        order = sorted(self.lands, key=lambda z: {D: 0, U: 1, R: 2, C: 3}[z])[:min(5, nl)]
        p = [0, 0, 0, 0]
        for k in order: p[k] += 1
        return tuple(max(a, b) for a, b in zip(p, pool))

    def _search(self, pool, s, hand, tok, ash, bl, nl, dr, ey, libc, depth):
        if dr and ey:
            return bool(nl >= 3 and len(hand) >= 1 and pay(pool, 0, 1, 1, 0, 2)
                        and any(k in (U, D) for k in self.lands))
        if depth > 5:
            return False
        def nxt(c):
            h = list(hand); h.remove(c); return tuple(h)
        if DRAKE in hand:
            p = pay(pool, s, 4, 1, 0, 5)
            if p and self._search(self._untap(p[0], nl), p[1], nxt(DRAKE), tok, ash, bl, nl,
                                  True, ey, libc, depth + 1): return True
        if EYE in hand:
            p = pay(pool, s, 4, 2, 0, 6)
            if p and self._search(p[0], p[1], nxt(EYE), tok, ash, bl, nl, dr, True, libc,
                                  depth + 1): return True
        need = (not dr and DRAKE in libc, not ey and EYE in libc)
        if any(need):
            for c in DOUBLE:
                if c not in hand: continue
                if c == "Mass Polymorph" and (dr or ey): continue
                g, u, r, mv = DOUBLE[c]
                for use in range(0, min(2, len(bl)) + 1):
                    if tok + ash + use < 2: continue
                    p = pay(pool, s, g + sum(bl[:use]), u, r, mv) if use == 0 else None
                    if use:
                        q = pay(pool, 0, sum(bl[:use]), 0, 0, 0)
                        p = pay(q[0], s, g, u, r, mv) if q else None
                    if not p: continue
                    k = nl - use
                    pl = self._untap(p[0], k) if need[0] else p[0]
                    t2 = max(0, tok - (2 - use)); a2 = ash and tok >= 2 - use
                    if c == "Mass Polymorph": t2, a2 = 0, False
                    if self._search(pl, p[1], nxt(c), t2, a2, bl[use:], k, dr or need[0],
                                    ey or need[1], (), depth + 1): return True
                    break
            if len(libc) == 1:                 # one creature left: a single swap is certain
                for c in ([x for x in (*SINGLE, LUKKA) if x in hand]
                          + ([STAFF] if self.staff and not self.staff_used else [])
                          + (["loyalty"] if self.lukka and not self.lukka_used else [])):
                    if tok + ash < 1: continue
                    g, u, r, mv = {**SINGLE, LUKKA: (3, 0, 2, 5), STAFF: (2, 1, 0, 0), "loyalty": (0, 0, 0, 0)}[c]
                    p = pay(pool, s, g, u, r, mv)
                    if not p: continue
                    pl = self._untap(p[0], nl) if need[0] else p[0]
                    h = nxt(c) if c in hand else hand
                    if self._search(pl, p[1], h, max(0, tok - 1), ash and tok >= 1, bl, nl,
                                    dr or need[0], ey or need[1], (), depth + 1): return True
        for c in BODY:
            if c in hand and tok + ash + len(bl) < 2:
                g, u, r, mv, t = BODY[c]
                p = pay(pool, s, g, u, r, mv)
                if p and self._search(p[0], p[1], nxt(c), tok + t, ash, bl, nl, dr, ey, libc,
                                      depth + 1): return True
        return False

    def won(self, via="combo"):
        self.via = via; return True

    # -- free casts from Capstone / Augury / Mastery ------------------------
    def resolve_free(self, c):
        """Resolve spell c for free. Returns True if it wins the game."""
        if c in DOUBLE:
            avail = self.tokens + (1 if self.ash else 0)
            if avail < 2 or (c == "Mass Polymorph" and self.bf): self.yard.append(c); return False
            got = self.in_lib()
            if self.tokens >= 2: self.tokens -= 2
            else: self.tokens = 0; self.ash = 0; self.tax += 2
            for x in got: self.lib.remove(x); self.bf.add(x)
            if DRAKE in got: self.refund()
            self.shuffle(); self.yard.append(c)
        elif c in (DRAKE, EYE):
            self.bf.add(c)
            if c == DRAKE: self.refund()
        elif c in ROCKS: self.rocks += ROCKS[c][4]; self.add(ROCKS[c][4] if not ROCKS[c][5] else ())
        elif c in TREASURE4: self.draw(2); self.t_made += 2; self.add((D, D)); self.yard.append(c)
        elif c in BODY: self.tokens += BODY[c][4]
        elif c in DIG: self.dig(c)
        elif c in TUTOR: self.tutor(c)
        elif c in BIG: return self.big(c)
        elif c == "Rhystic Study": self.rhystic = True
        elif c == STAFF: self.staff = True
        else: self.yard.append(c)
        return False

    def add(self, kinds):
        p = list(self.pool)
        for k in kinds: p[k] += 1
        self.pool = tuple(p)

    def dig(self, c):
        look, take, disc = DIG[c][4:]
        if c == "Brainstorm":
            self.draw(3)
            for _ in range(2):
                if self.hand:
                    x = min(self.hand, key=self.want); self.hand.remove(x); self.lib.append(x)
        else:
            seen = [self.lib.pop() for _ in range(min(look, len(self.lib)))]
            seen.sort(key=self.want, reverse=True)
            for x in seen[:take]: self.hand.append(x)
            if c == "Fact or Fiction": self.yard += [x for x in seen[take:]]
            else: self.lib[0:0] = seen[take:]
            self.discard(disc)
        if c == "Frantic Search":
            k = min(3, len(self.lands), self.spent); p = list(self.pool)
            for kind in sorted(self.lands, key=lambda z: {D: 0, U: 1, R: 2, C: 3}[z])[:k]: p[kind] += 1
            self.pool = tuple(p); self.spent -= k
        self.yard.append(c)

    def tutor(self, c):
        legal = [x for x in DOUBLE if x in self.lib]
        spells = [x for x in SINGLE if x in self.lib]
        if c == "Personal Tutor": legal = [x for x in legal + spells if x in SORCERY_ONLY]
        elif not legal and c in ("Gamble", "Long-Term Plans"): legal = [x for x in (STAFF, LUKKA) if x in self.lib] + spells
        elif not legal: legal = spells
        if not legal and c in ("Gamble", "Long-Term Plans"):
            legal = [x for x in (DRAKE, EYE) if x in self.lib and (EYE if x == DRAKE else DRAKE) in list(self.hand) + list(self.bf)]
        self.yard.append(c)
        if not legal: return
        x = legal[0]; self.lib.remove(x); self.shuffle()
        if c in ("Mystical Tutor", "Personal Tutor"): self.lib.append(x)
        elif c == "Long-Term Plans": self.lib.insert(max(0, len(self.lib) - 2), x)
        else:
            self.hand.append(x)
            if c == "Gamble": self.yard.append(self.hand.pop(self.rng.randrange(len(self.hand))))

    def big(self, c):
        self.m.setdefault("big", self.T)
        if c == "Improvisation Capstone":
            self.capstone = True
            tot, seen = 0, []
            while tot < 4 and self.lib:
                x = self.lib.pop(); seen.append(x); tot += MV.get(x, 0)
            for x in seen:
                if x not in LANDS and x not in MDFC and self.resolve_free(x): return True
        elif c == "Aminatou's Augury":
            seen = [self.lib.pop() for _ in range(min(8, len(self.lib)))]
            land = next((x for x in seen if x in LANDS), None)
            if land: self.put_land(land, free=True)
            used = set()
            for x in sorted(seen, key=self.want, reverse=True):
                t = next((k for k in ("Creature", "Instant", "Sorcery", "Artifact", "Enchantment")
                          if k in TYPE.get(x, "")), None)
                if x in LANDS or t is None or t in used: continue
                used.add(t)
                if self.resolve_free(x): return True
            self.yard += []
        elif c == "Expropriate": self.extra += 1
        elif c == "One with the Multiverse": self.multi = True
        elif c == "Magma Opus": self.tokens += 1; self.draw(2)
        if c not in ("Improvisation Capstone", "Expropriate", "One with the Multiverse"): self.yard.append(c)
        return False

    # -- lands ---------------------------------------------------------------
    def put_land(self, c, free=False):
        if c in BODY_LAND: self.lands.append(C); self.body_lands.append(BODY_LAND[c]); k = C
        elif c == "Urza's Saga":
            self.lands.append(C); k = C; self.saga = self.T
        else: k = LANDS.get(c, MDFC.get(c)); self.lands.append(k)
        if c in FETCH: self.shuffle()
        if c not in TAPPED: self.add((k,))

    def play_land(self):
        opts = [c for c in self.hand if c in LANDS] or [c for c in self.hand if c in MDFC]
        if not opts: return
        hu = sum(k in (U, D) for k in self.lands); hr = sum(k in (R, D) for k in self.lands)
        def key(c):
            k = LANDS.get(c, MDFC.get(c)); v = 0
            if k == D: v = 5
            elif k == R: v = 6 if not hr else (3 if hr < 2 else 2)
            elif k == U: v = 5.5 if hr and not hu else (3 if hu < 2 else 2.5)
            else: v = 1 if (hu and hr) else 0
            if c == "Urza's Saga" and self.T <= 3 and hr and hu: v = 4
            if c in TAPPED: v += 3 if self.T == 1 else -2
            return v
        c = max(opts, key=key); self.hand.remove(c); self.put_land(c)

    # -- one turn -------------------------------------------------------------
    def turn(self, T):
        self.T = T; self.spent = 0; self.staff_used = self.lukka_used = False
        if T > 1 or self.extra_now: self.draw(must=True)
        if self.rhystic: self.draw()
        kinds = list(self.lands) + list(self.rocks) + [D] * self.treasure
        if self.drum and (self.ash or self.tokens): kinds.append(D)
        if self.vault: kinds += [C, C, C]; self.vault = False
        self.treasure = 0
        p = [0, 0, 0, 0]
        for k in kinds: p[k] += 1
        self.pool = tuple(p); self.s = 0
        self.x = len(self.lands)
        self.power = sum(p) + 1 + (2 * self.trig() if self.ash else 0)
        # Ashling's trigger resolves before the land drop
        if self.ash == 1:
            q = pay(self.pool, 0, 0, 1, 0, 0)
            if q: self.pool = q[0]; self.spent += 1; self.ash = 2; self.s = 2 * self.trig()
        elif self.ash == 2: self.s = 2 * self.trig()
        if self.saga is not None and T >= self.saga + 2:      # chapter III: Sol Ring, else Drum
            for x in ("Sol Ring", "Mana Vault", "Springleaf Drum"):
                if x in self.lib:
                    self.lib.remove(x); self.shuffle()
                    if x == "Sol Ring": self.rocks += [C, C]; self.add((C, C))
                    elif x == "Springleaf Drum": self.drum = True
                    else: self.add((C, C, C))
                    break
            self.lands.remove(C); self.saga = None
        if self.capstone and self.big("Improvisation Capstone"): return True
        self.play_land(); self.x = len(self.lands)
        tot = sum(self.pool) + self.s
        self.m["mana%d" % T] = tot
        for _ in range(40):
            self.free_mana()
            if self.can_win(): return self.won()
            if not self.act(): break
        self.cleanup()
        self.treasure += self.leftover_treasure()
        return False

    def trig(self): return 1          # how often Ashling's own triggers happen

    def cleanup(self):
        while len(self.hand) > 7: self.discard()

    def leftover_treasure(self):
        return min(self.t_made, self.pool[D]) if self.t_made else 0

    def free_mana(self):
        H = self.hand
        if "Mox Amber" in H and self.ash: H.remove("Mox Amber"); self.rocks.append(R if self.ash == 1 else U); self.add((self.rocks[-1],))
        if "Chrome Mox" in H:
            imp = [c for c in H if c not in LANDS and c not in ROCKS and c not in DOUBLE and c != "Chrome Mox"
                   and c not in (DRAKE, EYE) and c not in FINISH and "Artifact" not in TYPE.get(c, "")]
            if imp:
                c = min(imp, key=self.want); H.remove(c); H.remove("Chrome Mox"); k = U if c in BLUE else R
                self.rocks.append(k); self.add((k,))
        if "Sol Ring" in H and self.cast(1, 0, 0, 1): H.remove("Sol Ring"); self.rocks += [C, C]; self.add((C, C))
        if "Mana Vault" in H and self.power >= 4 and self.cast(1, 0, 0, 1): H.remove("Mana Vault"); self.add((C, C, C))

    def act(self):
        H, T = self.hand, self.T
        if not self.ash and T >= 2 and self.cast(1 + self.tax, 0, 1, 2):
            self.ash = 1; self.m.setdefault("ash", T)
            if H: self.discard(); self.draw()
            return True
        if not self.drum and "Springleaf Drum" in H and self.cast(1, 0, 0, 1):
            H.remove("Springleaf Drum"); self.drum = True
            if self.ash or self.tokens: self.add((D,))
            return True
        poly = self.has_double()
        singles = [c for c in SINGLE if c in H]
        # keep T2 open for Ashling
        early = T == 1
        if early:
            for c in ("Tidings of War",):
                if c in H and self.cast(*BODY[c][:4]): H.remove(c); self.tokens += 1; return True
        if not poly and self.tutor_now():
            for c in TUTOR:
                if c in H and self.cast(*TUTOR[c], spell=True):
                    H.remove(c); self.tutor(c); return True
        if early or (T == 2 and not self.ash):
            for c in ("Ponder", "Preordain", "Consider", "Opt", "Faithless Looting", "Brainstorm"):
                if c in H and self.cast(*DIG[c][:4]): H.remove(c); self.dig(c); return True
            return False
        if (poly or singles or self.staff or self.lukka or LUKKA in H) and self.bodies() < 2:
            for c in sorted((c for c in BODY if c in H), key=lambda c: BODY[c][3]):
                if self.cast(*BODY[c][:4]): H.remove(c); self.tokens += BODY[c][4]; return True
        # four-mana ramp first while the curve is being built
        if self.power < 11:
            for c in ("Thran Dynamo", "Hedron Archive", "Stonespeaker Crystal", "Ring of the Lucii",
                      "Sisay's Ring", "Ur-Golem's Eye", "Firemind Vessel"):
                if c in H and self.cast(*ROCKS[c][:4]):
                    H.remove(c); self.rocks += ROCKS[c][4]; self.four()
                    if not ROCKS[c][5]: self.add(ROCKS[c][4])
                    self.power += len(ROCKS[c][4]); return True
            if "Resonating Lute" in H and self.cast(2, 1, 1, 4):
                H.remove("Resonating Lute"); self.lute = True; self.four(); return True
        if DRAKE in H and len(self.lands) >= 4 and self.cast(4, 1, 0, 5):
            H.remove(DRAKE); self.bf.add(DRAKE); self.refund(); return True
        for c in TREASURE4:
            if c in H and len(H) > 1 and self.cast(TREASURE4[c][0], 0, TREASURE4[c][2], 4, spell=True):
                H.remove(c); self.yard.append(c); self.discard(); self.draw(2); self.add((D, D)); self.t_made += 2
                self.four(); return True
        if MASTERY in H:
            tgt = [c for c in self.yard if c in BIG and c != "One with the Multiverse"]
            if tgt and self.cast(3, 0, 1, 4, spell=True):
                H.remove(MASTERY); c = max(tgt, key=lambda z: ("Expropriate Aminatou's Augury Improvisation Capstone Magma Opus Insurrection".index(z) * -1))
                self.yard.remove(c); self.m.setdefault("cheat", T)
                if self.big(c): self.won("free"); return False
                return True
        for c in ("Aminatou's Augury", "Improvisation Capstone", "Expropriate", "One with the Multiverse", "Magma Opus"):
            if c in H and self.cast(*BIG[c], spell=c != "One with the Multiverse"):
                H.remove(c); self.big(c); return True
        if self.multi and not self.multi_used:
            self.multi_used = True
            for c in (EYE, DRAKE, "Expropriate", "Aminatou's Augury", "Improvisation Capstone", "Mass Polymorph"):
                if c in H: H.remove(c); self.resolve_free(c); return True
        # one-for-one swaps: worth it when the other half is reachable
        if LUKKA in H and self.tokens + bool(self.ash) >= 1 and self.in_lib() and self.cast(3, 0, 2, 5):
            H.remove(LUKKA); self.lukka = 2; return True
        loyal = self.lukka and not self.lukka_used
        if (singles or loyal or (self.staff and not self.staff_used)) and self.tokens + bool(self.ash) >= 1 and self.in_lib():
            c = "loyalty" if loyal else (singles[0] if singles else STAFF)
            if loyal or self.cast(*SINGLE.get(c, (2, 1, 0, 0)), spell=c in SINGLE):
                if loyal: self.lukka -= 1; self.lukka_used = True
                elif c == STAFF: self.staff_used = True
                else: H.remove(c); self.yard.append(c)
                if self.tokens: self.tokens -= 1
                else: self.ash = 0; self.tax += 2
                x = self.rng.choice(self.in_lib()); self.lib.remove(x); self.shuffle(); self.bf.add(x)
                if x == DRAKE: self.refund()
                return True
        if EYE in H and DRAKE in self.bf and self.cast(4, 2, 0, 6): H.remove(EYE); self.bf.add(EYE); return True
        if STAFF in H and self.cast(3, 0, 0, 3): H.remove(STAFF); self.staff = True; return True
        for c in ("Dig Through Time", "Fact or Fiction", "Stock Up", "Consult the Star Charts", "Expressive Iteration", "Frantic Search",
                  "Accumulate Wisdom", "Flow State", "Ponder", "Preordain", "Brainstorm", "Consider", "Opt", "Faithless Looting", "Lórien Revealed"):
            if c not in H: continue
            g, u, r, mv = DIG[c][:4]
            if c == "Dig Through Time":
                k = min(6, len(self.yard)); g -= k
                if g > 3: continue
                if self.cast(g, u, r, mv, spell=True): del self.yard[:k]; H.remove(c); self.dig(c); return True
                continue
            if c == "Lórien Revealed" and len(self.lands) + sum(x in LANDS for x in H) < 4:
                if self.cast(1, 0, 0, 0) and "Island" in self.lib:
                    H.remove(c); self.lib.remove("Island"); self.shuffle(); H.append("Island"); return True
            if self.cast(g, u, r, mv, spell=True):
                H.remove(c); self.dig(c)
                if mv >= 4: self.four()
                return True
        if "Rhystic Study" in H and self.cast(2, 1, 0, 3): H.remove("Rhystic Study"); self.rhystic = True; return True
        for c in ("Arcane Signet", "Izzet Signet", "Talisman of Creativity", "Fellwar Stone", "Mind Stone",
                  "Thought Vessel", "Worn Powerstone"):
            if c in H and T <= 6 and self.cast(*ROCKS[c][:4]):
                H.remove(c); self.rocks += ROCKS[c][4]
                if not ROCKS[c][5]: self.add(ROCKS[c][4])
                return True
        for c in BODY:
            if c in H and self.bodies() < 3 and self.cast(*BODY[c][:4]):
                H.remove(c); self.tokens += BODY[c][4]
                if BODY[c][3] >= 4: self.four()
                return True
        if EYE in H and self.cast(4, 2, 0, 6): H.remove(EYE); self.bf.add(EYE); return True
        return False

    def tutor_now(self): return True

    def four(self):
        self.m.setdefault("four", self.T)

    def play(self):
        self.drum = self.vault = False; self.saga = None; self.multi_used = False
        self.extra_now = False; self.t_made = 0; self.power = 0
        for T in range(1, TURNS + 1):
            while True:
                self.multi_used = False; self.t_made = self.treasure
                if self.turn(T): self.win = T; self.cover = self.covered(); return self
                if self.via == "free": self.win = T; self.cover = self.covered(); return self
                self.extra_now = False
                if self.extra: self.extra -= 1; self.extra_now = True; continue
                break
        return self

    def covered(self):
        """Holding protection when the kill starts: a free counter, or one for 2 or less."""
        H = self.hand
        blue = sum(c in BLUE for c in H)
        if "Fierce Guardianship" in H or ("Force of Will" in H and blue >= 2): return 2
        return 1 if any(c in CHEAP_COUNTER for c in H) else 0


LANDS, MV, TYPE, BLUE = {}, {}, {}, set()


def setup(path, swaps=()):
    index = ds.load_oracle_index(); aliases = ds.load_reskin_aliases()
    lib, cmd, diag = ds.parse_deck(path, index, aliases)
    if diag["unresolved"]: raise SystemExit(f"UNRESOLVED: {diag['unresolved']}")
    if swaps:
        lib = slc.build_lib(lib, index, [a for a, _ in swaps], [b for _, b in swaps])
    known = set()
    for nm, rec in lib:
        f = front(nm); MV[f] = rec["cmc"]; TYPE[f] = rec.get("type_line", "").split(" // ")[0]
        if "U" in rec["color_identity"] and not rec["pure_land"]: BLUE.add(f)
        if "Land" in TYPE[f]:
            LANDS[f] = (D if f in DUAL else C)
            if f not in DUAL:
                pm = {"Island": U, "Snow-Covered Island": U, "Mountain": R, "Snow-Covered Mountain": R,
                      "Otawara, Soaring City": U, "Mystic Sanctuary": U, "Seat of the Synod": U, "Dwarven Mine": R}
                LANDS[f] = pm.get(f, C)
        elif "Creature" in TYPE[f] and f not in (DRAKE, EYE):
            raise SystemExit(f"{nm}: a third creature card breaks the swap spells; lab does not model it")
        for d in (ROCKS, TREASURE4, DOUBLE, SINGLE, BODY, TUTOR, DIG, BIG, FINISH, MDFC, LANDS):
            if f in d: known.add(f)
    known |= {DRAKE, EYE, STAFF, LUKKA, MASTERY, "Rhystic Study", "Mox Amber", "Chrome Mox", "Springleaf Drum", "Resonating Lute"}
    blanks = sorted({front(n) for n, _ in lib} - known)
    return lib, cmd, blanks


def run(args):
    path, swaps, hold, trials, seed = args
    lib, cmd, blanks = setup(Path(path), swaps)
    rng = random.Random(seed); out = []
    for i in range(trials):
        g = Game(lib, random.Random(rng.random()), hold).play()
        out.append((g.win, g.m, g.cover if g.win else None))
    return out, len(lib), blanks


def report(label, out, n, blanks=None):
    N = len(out)
    wins = [w if w else 99 for w, _, _ in out]
    print(f"\n### {label}   ({n} cards + commander, {N} games)")
    print("  P(kill <= turn) %   " + "".join(f"{'T'+str(t):>6}" for t in SHOW))
    print("  decap = table       " + "".join(f"{100*sum(w<=t for w in wins)/N:6.0f}" for t in SHOW))
    med = statistics.median_low(wins)
    print(f"  median kill {'T'+str(med) if med<99 else 'never in %d' % TURNS}")
    return wins


def curve(out):
    N = len(out)
    def pc(f): return 100 * sum(1 for w, m, _ in out if f(w, m)) / N
    print(f"  curve: Ashling by T2 {pc(lambda w,m: m.get('ash',99)<=2):.0f}%"
          f" · 4-drop by T3 {pc(lambda w,m: m.get('four',99)<=3 or (w or 99)<=3):.0f}%"
          f" · 7+ mana on T4 {pc(lambda w,m: m.get('mana4',0)>=7 or (w or 99)<=3):.0f}%"
          f" · haymaker or win by T5 {pc(lambda w,m: m.get('big',99)<=5 or (w or 99)<=5):.0f}%")
    c = [x for _, _, x in out if x is not None]
    if c:
        print(f"  protection in hand at the kill: free {100*sum(x==2 for x in c)/len(c):.0f}%"
              f" · any for 2 or less {100*sum(x>=1 for x in c)/len(c):.0f}%")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--deck", action="append", required=True)
    ap.add_argument("--swap", action="append", default=[], metavar="OUT>IN")
    ap.add_argument("--each", action="store_true", help="test every --swap alone against the list")
    ap.add_argument("--trials", type=int, default=20000)
    ap.add_argument("--seed", type=int, default=SEED)
    ap.add_argument("--hold", type=int, default=2, help="mana kept up in the protected row")
    a = ap.parse_args()
    decks = [slc.resolve_deck_arg(d) for d in a.deck]
    swaps = [tuple(x.strip() for x in s.split(">")) for s in a.swap]
    parts = 4 if not a.each else 1
    arms = []
    for d in decks:
        if a.each:
            arms.append((d.stem, d, (), 0))
            arms += [(f"  {o} -> {i}", d, ((o, i),), 0) for o, i in swaps]
        else:
            arms.append((d.stem, d, tuple(swaps), 0))
            arms.append((f"{d.stem}, {a.hold} mana kept up", d, tuple(swaps), a.hold))
    jobs = [(str(d), sw, h, a.trials // parts, a.seed + 1000 * k) for _, d, sw, h in arms for k in range(parts)]
    with ProcessPoolExecutor(max_workers=min(8, os.cpu_count() or 4)) as ex:
        res = list(ex.map(run, jobs))
    for i, (label, d, sw, h) in enumerate(arms):
        chunk = res[i * parts:(i + 1) * parts]
        out = [x for c, _, _ in chunk for x in c]
        report(label, out, chunk[0][1])
        if h == 0 and not a.each:
            curve(out)
            print("  not modelled (blanks): " + ", ".join(chunk[0][2]))


if __name__ == "__main__":
    main()

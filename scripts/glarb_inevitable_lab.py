#!/usr/bin/env python3
"""glarb_inevitable_lab.py — two-combo assembly clock for Croak and Dagger (Glarb).

REWRITTEN 2026-12-14 with the eight-swap rebuild (decks/croak-and-dagger-20261214.txt).
The 2026-07-01 version printed T9 and was optimistic in three ways, all fixed here:
  1. It called the Top loop free with ANY top-caster. Only Bolas's Citadel does it without
     mana (1 life a cast). The others pay {1} each time unless a cost-reducer is out.
  2. It put surveilled cards straight into hand. Glarb's surveil only keeps a card on top;
     it still has to be drawn. The library is now tracked card by card.
  3. Tutor errors: Green Sun's Zenith fetched non-green creatures, Emergent Ultimatum cost 6
     (it is 7) and delivered everything, Insidious Dreams cost 3 (it is 4), and cards that
     tutors put on TOP of the library went to hand.

LINE A — SENSEI'S TOP   {T}: draw, Top goes on top of the library; recast it; repeat.
  caster   Bolas's Citadel / Mystic Forge / The Reality Chip (attached) / Fortune Teller's
           Talent level 2 / One with the Multiverse (old list)
  free     Citadel (life), or any other caster + Geist of Saint Thalia / Etherium Sculptor /
           Savvy Trader / Talent level 3. A free loop draws the library.
  payoff   Aetherflux Reservoir. A free loop finds it, or Laboratory Maniac, by itself.
           Ancient Cellarspawn drains only 1 per free Top cast, so about one library's worth
           of life: one opponent, two at best (decap), never the table.
LINE B — SPRINGHEART NANTUKO (no Top needed)
  Nantuko bestowed on a land Ba Sing Se earthbent + Lotus Cobra or Nissa, Resurgent Animist:
  each landfall makes {1 from Cobra/Nissa} + {1 from the new land} = the {1}{G} for another
  copy of the land. With BOTH Cobra and Nissa it nets +1 a loop, and Dryad Arbor can stand in
  for the earthbent land (its copies are summoning sick, so there it only breaks even).
  One doubler = any number of TAPPED lands -> unlimited mana next turn. Finishers: Torment of
  Hailfire, Finale of Devastation (X>=10), or Aesi (each land draws -> Laboratory Maniac).

AUDITED 2026-12-21. Fortune Teller's Talent now needs a spell cast that turn before it opens the
library (level 2's own condition; -1 point by T8). Two other gaps stay OPT-IN because the roster
labs share them, so fixing them here alone would skew every cross-deck comparison: coloured mana
(ignored: flatters us) and the turn-1 draw (skipped, though multiplayer games have one: sells us
short). `--mode realism` prices both; together they roughly cancel.

NOT MODELLED. Flatters us: opposing interaction. Sells us short: Cabal Coffers with Urborg,
Seedborn Muse's extra surveils, Muldrotha / Timeless Witness / Noxious Revival recursion,
Torment as a plain haymaker. Heuristic goldfish: trust shapes and deltas, not the second decimal.

Modes: clock (headline), lines (which combo won), exiled (a key piece gone from turn one),
       midgame (Top exiled on the turn it would have won), realism (the opt-in rules above),
       compare (old list vs new, same rules), digsweep (extra surveil looks).
Data: collection/oracle-cards.json
"""
import importlib.util
import random
from pathlib import Path

ROOT = Path(__file__).parent.parent
_spec = importlib.util.spec_from_file_location("speed_lab_core", Path(__file__).parent / "speed_lab_core.py")
core = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(core)
ds = core.ds

DECK = ROOT / "decks" / "croak-and-dagger-20261214.txt"
OLD_DECK = ROOT / "archive" / "old_decklists" / "croak-and-dagger-20260701.txt"
SEED = 20260630
TURNS = 14
SHOW = [4, 5, 6, 7, 8, 9, 10, 12, 14]
CITADEL_LIFE = 20        # life we will spend digging with Citadel + Top for Reservoir
BACKUP_LEAD = 2          # chase Nantuko only when it is this many pieces closer than the Top loop
LAND_CAP = 8             # stop spending mana on ramp past this many lands

TOP, CIT, AF = "Sensei's Divining Top", "Bolas's Citadel", "Aetherflux Reservoir"
FORGE, CHIP, FTT, OWM = "Mystic Forge", "The Reality Chip", "Fortune Teller's Talent", "One with the Multiverse"
GEIST, SCULPT, SAVVY = "Geist of Saint Thalia", "Etherium Sculptor", "Savvy Trader"
CEL, LAB, TRI, MUD = "Ancient Cellarspawn", "Laboratory Maniac", "Trinket Mage", "Muddle the Mixture"
NAN, COB, NIS = "Springheart Nantuko", "Lotus Cobra", "Nissa, Resurgent Animist"
BSS, ARB, SAGA, CAVE = "Ba Sing Se", "Dryad Arbor", "Urza's Saga", "Urza's Cave"
TOR, FIN, AESI = "Torment of Hailfire", "Finale of Devastation", "Aesi, Tyrant of Gyre Strait"
DRM, SYM, ULT = "Insidious Dreams", "Scheming Symmetry", "Emergent Ultimatum"
GSZ, CHORD, SYL, ORACLE = "Green Sun's Zenith", "Chord of Calling", "Sylvan Library", "Oracle of Mul Daya"

CASTERS = (CHIP, FORGE, CIT, FTT, OWM)
REDUCERS = (GEIST, SCULPT, SAVVY)
DOUBLERS = (COB, NIS)
FINISHERS = (TOR, FIN, AESI)
TUTORS = (TRI, MUD, SYM, GSZ, FIN, CHORD, DRM, ULT)

# name -> (full cost, coloured part a reducer can't touch, noncreature?, artifact?)
CARD = {TOP: (1, 0, 1, 1), CIT: (6, 3, 1, 1), AF: (4, 0, 1, 1), FORGE: (4, 0, 1, 1),
        CHIP: (2, 1, 0, 1), FTT: (1, 1, 1, 0), OWM: (8, 2, 1, 0), GEIST: (2, 1, 0, 0),
        SCULPT: (2, 1, 0, 1), SAVVY: (4, 1, 0, 0), CEL: (3, 2, 0, 0), LAB: (3, 1, 0, 0),
        NAN: (2, 1, 1, 0), COB: (2, 1, 0, 0), NIS: (3, 1, 0, 0),          # Nantuko: cast with bestow
        AESI: (6, 2, 0, 0), DRM: (4, 1, 1, 0), SYL: (2, 1, 1, 0), "Sol Ring": (1, 0, 1, 1),
        "Birds of Paradise": (1, 1, 0, 0), "Exploration": (1, 1, 1, 0),
        "Azusa, Lost but Seeking": (3, 1, 0, 0), ORACLE: (4, 1, 0, 0), "Icetill Explorer": (4, 2, 0, 0)}
CHIP_ATTACH, FTT_L2, FTT_L3 = 3, 4, 3           # abilities: spell reducers don't apply
CREATURE_MV = {CHIP: 2, GEIST: 2, SCULPT: 2, SAVVY: 4, TRI: 3, COB: 2, NIS: 3}
GLARB_TOP = {CIT, AF, FORGE, OWM, SAVVY, AESI}                   # MV 4+: Glarb casts them off the top
EXTRA_DROPS = {"Exploration": 1, "Azusa, Lost but Seeking": 2, ORACLE: 1, "Icetill Explorer": 1, AESI: 1}
# ramp spell -> (cost, lands, do they enter untapped?)
RAMP = {"Nature's Lore": (2, 1, True), "Three Visits": (2, 1, True), "Farseek": (2, 1, False),
        "Skyshroud Claim": (4, 2, True), "Open the Way": (4, 2, False)}
# finds ANY land (so Urza's Saga or Ba Sing Se): -> (cost, lands, untapped?, noncreature?)
LAND_TUTOR = {"Tempt with Discovery": (4, 1, True, True), "Sowing Mycospawn": (4, 1, True, False),
              "Pir's Whim": (4, 1, False, True), "Hour of Promise": (5, 2, False, True)}
FETCHES = {"Bloodstained Mire", "Flooded Strand", "Marsh Flats", "Misty Rainforest", "Polluted Delta",
           "Scalding Tarn", "Verdant Catacombs", "Windswept Heath", "Wooded Foothills"}
TAPPED = {BSS, ARB, "Bojuka Bog", "Undercity Sewers", "Golgari Rot Farm", "Underground Mortuary",
          "Hedge Maze", "Vesuva"}                # Arbor: summoning sick, so no mana this turn
NO_MANA = {"Maze of Ith", "Cabal Coffers"}      # Coffers: nothing without Swamps, so count it as 0
BLANK = "(exiled)"
# Cheap cards outside the model that can be cast with no real target, just to switch the Talent on.
STARTERS = {"Noxious Revival": 0, "Veil of Summer": 1, "The Meathook Massacre": 2, "Toxic Deluge": 3,
            "Beast Within": 3, "Valley Floodcaller": 3, "Tidal Barracuda": 4}
BACKUP = (NAN, BSS, COB, NIS, TOR)              # what keep_backup saves from the surveil bin
# coloured pips, for the opt-in colour check (anything absent is colourless)
PIPS = {CIT: "BBB", CHIP: "U", FTT: "U", OWM: "UU", GEIST: "U", SCULPT: "U", SAVVY: "G", CEL: "BB",
        COB: "G", NIS: "G", AESI: "GU", DRM: "B", SYL: "G", "Birds of Paradise": "G", "Exploration": "G",
        "Azusa, Lost but Seeking": "G", ORACLE: "G", "Icetill Explorer": "GG", "Glarb": "BGU",
        TRI: "U", MUD: "UU", SYM: "B", GSZ: "G", FIN: "GG", CHORD: "GGG", ULT: "BBGGGUU",
        "Nature's Lore": "G", "Three Visits": "G", "Farseek": "G", "Skyshroud Claim": "G", "Open the Way": "GG",
        "Tempt with Discovery": "G", "Sowing Mycospawn": "G", "Pir's Whim": "G", "Hour of Promise": "G"}
COLOUR_SETS = [set(x) for x in ("B", "G", "U", "BG", "BU", "GU", "BGU")]


class Trial:
    def __init__(self, deck, lands, rng, exiled=(), dig_bonus=0, cit_life=CITADEL_LIFE,
                 colours=None, t1_draw=False, keep_backup=False):
        deck = deck[:]
        hand, _ = ds.opening_hand(deck, rng)
        blank = lambda n: BLANK if n in exiled else n
        self.hand = [blank(n) for n, _ in hand]
        self.lib = [blank(n) for n, _ in deck[7:]][::-1]           # lib[-1] is the top card
        self.lands, self.rng = lands, rng
        self.ip = set()                                            # relevant permanents in play
        self.T = self.avail = self.left = self.mana = self.nland = self.drops = self.ftt = 0
        self.glarb = self.bss_t = self.saga_t = None               # turn each arrived
        self.chip_on = self.bent = self.inf = False
        self.dig_bonus, self.cit_life = dig_bonus, cit_life
        self.pend = self.decap = self.table = self.line = self.loop_b = None
        self.colours, self.sources = colours, []                   # land -> colours, or None = ignore
        self.t1_draw, self.keep_backup = t1_draw, keep_backup
        self.spelled = False                                       # cast a spell this turn?
        self.top_exiled = None

    # ---- helpers -------------------------------------------------------------
    def cost(self, n):
        full, floor, noncreature, artifact = CARD[n]
        off = (noncreature and GEIST in self.ip) + (artifact and SCULPT in self.ip)
        return max(floor, full - off)

    def spell(self, base):
        """A noncreature spell with at least {1} of generic mana: only Geist helps."""
        return base - (GEIST in self.ip)

    def have(self, n):
        return n in self.ip or n in self.hand

    def exists(self, n):
        return self.have(n) or n in self.lib

    def can(self, c):
        return self.inf or self.avail >= c

    def pay(self, c, spell=True):
        """spell=False for abilities, which don't switch Fortune Teller's Talent on."""
        self.spelled = self.spelled or spell
        if not self.inf:
            self.avail -= c

    def coloured(self, n):
        """Opt-in: do the sources in play cover n's pips? (Hall's condition over B/G/U. It ignores
        what was already tapped this turn, so it is still a little generous.)"""
        if self.colours is None or self.inf:
            return True
        pips = PIPS.get(n, "")
        return all(sum(p in cs for p in pips) <= sum(bool(cs & src) for src in self.sources)
                   for cs in COLOUR_SETS)

    def pull(self, n):
        """Search n out of the library, then shuffle."""
        self.lib.remove(n)
        self.rng.shuffle(self.lib)

    def land_enters(self, n, untapped):
        self.nland += 1
        if self.colours is not None:
            self.sources.append(self.colours.get(n, set("BGU") if n == "a land" else set()))
        self.mana += n not in NO_MANA
        self.avail += untapped and n not in TAPPED and n not in NO_MANA
        self.avail += len(self.ip & set(DOUBLERS)) * (2 if n in FETCHES else 1)
        if AESI in self.ip and self.lib:
            self.hand.append(self.lib.pop())
        if n in (BSS, ARB, CAVE):
            self.ip.add(n)
        if n == BSS:
            self.bss_t = self.T
        elif n == SAGA:
            self.saga_t = self.T

    def working_casters(self):
        out = self.ip & {FORGE, CIT, OWM}
        if self.chip_on:
            out.add(CHIP)
        if self.ftt >= 2:
            out.add(FTT)
        return out

    # ---- what is still missing ------------------------------------------------
    def miss_a(self):
        top = [] if self.have(TOP) else [(TOP,)]
        best = list(top)
        if not any(self.have(c) for c in CASTERS):
            best.append(CASTERS)
        if not any(self.have(r) for r in REDUCERS):
            best.append(REDUCERS)
        if self.have(CIT):
            citadel = top + ([] if self.have(AF) else [(AF,)])
            if len(citadel) <= len(best):
                best = citadel
        ok = self.exists(TOP) and (self.exists(AF) or self.exists(LAB))
        return best, ok and all(any(self.exists(c) for c in role) for role in best)

    def miss_b(self):
        finisher = [] if any(self.have(f) for f in FINISHERS) else [FINISHERS]
        if self.loop_b:
            return finisher, True
        m = [] if self.have(NAN) else [(NAN,)]
        if not any(self.have(d) for d in DOUBLERS):
            m.append(DOUBLERS)
        if not (self.bent or self.have(BSS) or (self.have(ARB) and all(self.have(d) for d in DOUBLERS))):
            m.append((BSS,))
        return m or finisher, self.exists(NAN) and all(any(self.exists(c) for c in r) for r in m)

    def roles(self):
        """Missing roles of the combo being chased. The Top loop is faster, so it gets the
        tutors unless it is out of reach or Nantuko is BACKUP_LEAD pieces closer. (Splitting
        them between both combos cost the table kill ~7 points by T8.)"""
        a, ok_a = self.miss_a()
        b, ok_b = self.miss_b()
        if ok_b and (not ok_a or self.loop_b or len(b) + BACKUP_LEAD <= len(a)):
            return b + (a if ok_a else [])
        return a if ok_a else []

    def wanted(self):
        w = {c for role in self.roles() for c in role}
        if w:
            w |= set(TUTORS)
        if not self.have(AF):
            w.add(AF)
        if TOP in w:
            w.add(SAGA)
        if w & {SAGA, BSS}:
            w |= set(LAND_TUTOR) | {CAVE}
        if self.T <= 6:
            w.add(SYL)
        return w

    # ---- digging ---------------------------------------------------------------
    def rank(self, c, w):
        if c in w:
            return 3
        if c in self.lands:
            need = self.nland < 5 and not any(h in self.lands for h in self.hand)
            return 2 if need or (self.keep_backup and c in BACKUP) else 0
        if self.keep_backup and c in BACKUP:
            return 2
        return int(c in RAMP and self.nland < 5)

    def surveil(self, k):
        w = self.wanted()
        look = [self.lib.pop() for _ in range(min(k, len(self.lib)))]
        self.lib += sorted((c for c in look if self.rank(c, w)), key=lambda c: self.rank(c, w))

    def draw_step(self):
        n = 3 if SYL in self.ip else 1
        w = self.wanted()
        look = sorted((self.lib.pop() for _ in range(min(n, len(self.lib)))), key=lambda c: -self.rank(c, w))
        keep = 1 + (len(look) > 1 and look[1] in w)                # Sylvan: 4 life for a second piece
        self.hand += look[:keep]
        self.lib += look[keep:][::-1]

    # ---- the kills ---------------------------------------------------------------
    def win(self, line, now=True):
        if not now:                              # pieces all there, mana next turn
            self.pend = self.pend or line
            return False
        self.table, self.line = self.T, line
        self.decap = self.decap or self.T
        return True

    def start_talent(self):
        """Cast the cheapest thing in hand to switch the Talent on, if the loop would then matter."""
        if not (self.ip & set(REDUCERS) or self.ftt >= 3 or AF in self.ip):
            return False
        cost = {n: self.cost(n) for n in self.hand if n in CARD and n != NAN and n not in self.ip and self.coloured(n)}
        cost.update((n, c) for n, c in STARTERS.items() if n in self.hand)
        cost.update((n, self.spell(RAMP[n][0])) for n in self.hand if n in RAMP and self.coloured(n))
        n = min(cost, key=lambda k: (cost[k], k), default=None)
        if n is None or not self.can(cost[n]):
            return False
        self.pay(cost[n]); self.hand.remove(n)
        if n in CARD:
            self.ip.add(n)
        return True

    def try_top(self):
        if TOP not in self.ip:
            return False
        casters = self.working_casters()
        paid = casters - {CIT}
        if paid == {FTT} and not self.spelled and not self.start_talent():
            paid = set()                         # level 2 needs a spell cast this turn first
        if paid and (self.ip & set(REDUCERS) or self.ftt >= 3):     # free loop: draws the library
            if AF in self.ip:
                return self.win("top")
            if CEL in self.ip and len(self.lib) >= 40:
                self.decap = self.decap or self.T
            found = [n for n in (AF, LAB) if n in self.hand or n in self.lib]
            return bool(found) and self.win("top", any(self.can(self.cost(n)) for n in found))
        if CIT in casters:
            if AF in self.ip:
                return self.win("top")
            depth = self.cit_life - CARD[AF][0]  # hold back the life to cast Reservoir itself
            if depth > 0 and self.lib:
                seen = self.lib[-depth:][::-1]
                if AF in seen:
                    return self.win("top")
                del self.lib[-depth:]
                self.hand += seen
                self.cit_life = 0
            return False
        if paid and AF in self.ip:               # {1} a cast: n casts gain n(n+1)/2 life
            life = 40 + self.avail * (self.avail + 1) // 2
            if self.inf or life > 150:
                return self.win("top")
            if life > 50:
                self.decap = self.decap or self.T
        return False

    def next_land(self):
        """(card, is it on top of the library?) for the next land drop, or None."""
        if self.drops <= 0:
            return None
        if self.lib and self.lib[-1] in self.lands and (self.glarb or self.ip & {ORACLE, CIT}):
            return self.lib[-1], True
        held = [c for c in self.hand if c in self.lands]
        if not held:
            return None
        special = {BSS} | ({SAGA} if not self.have(TOP) else set())
        return max(held, key=lambda c: (c in special, c not in NO_MANA, (c in TAPPED) == (self.T == 1),
                                        c != "Agadeem's Awakening")), False

    def drop_land(self, land, on_top):
        self.drops -= 1
        if on_top:
            self.lib.pop()
        else:
            self.hand.remove(land)
        self.land_enters(land, True)

    def try_nantuko(self):
        """Start the landfall loop if every piece, the mana and a land to trigger it are here."""
        if self.loop_b or NAN not in self.hand:
            return False
        need = self.cost(NAN)
        held = sorted((d for d in DOUBLERS if d in self.hand and d not in self.ip), key=self.cost)
        total = len(self.ip & set(DOUBLERS)) + len(held)
        bend = not self.bent and BSS in self.ip and self.bss_t < self.T
        on_land = self.bent or bend              # else Dryad Arbor, which needs both doublers
        if not total or (not on_land and (ARB not in self.ip or total < 2)):
            return False
        cast = held if not on_land else held[:1] if total == len(held) else []
        need += sum(map(self.cost, cast)) + (4 if bend else 0)      # {2}{G} and Ba Sing Se's own tap
        doublers = len(self.ip & set(DOUBLERS)) + len(cast)
        land = self.next_land()
        if land:
            need += land[0] in TAPPED and doublers < 2
        else:                                    # no land drop: a ramp spell can start it
            start = [self.spell(RAMP[n][0]) + (not RAMP[n][2]) for n in RAMP if n in self.hand]
            if not start:
                return False
            need += min(start)
        if not self.can(need):
            return False
        self.pay(need)
        for d in cast + [NAN]:
            self.hand.remove(d); self.ip.add(d)
        for d in held:                           # the second doubler too, if the mana is there
            if d in self.hand and self.can(self.cost(d)):
                self.pay(self.cost(d)); self.hand.remove(d); self.ip.add(d)
        self.bent = self.bent or bend
        self.loop_b = self.T
        if land:
            self.drop_land(*land)
        net = on_land and set(DOUBLERS) <= self.ip                  # +1 mana a loop: unlimited now
        decks = self.exists(LAB) or self.exists(AF) or self.exists(TOR)
        if AESI in self.ip and decks:            # every land draws a card: the whole library
            return self.win("nantuko", net or self.avail >= 3)
        if net and (TOR in self.hand or FIN in self.hand):
            return self.win("nantuko")
        if net and decks and (AESI in self.hand or (CHORD in self.hand and AESI in self.lib)):
            return self.win("nantuko")           # Chord is an instant, so it works mid-loop
        return False

    def try_unlimited(self):
        """From the turn after the loop every land has untapped: mana is unlimited."""
        if TOR in self.hand or FIN in self.hand:
            return self.win("nantuko")
        aesi = self.have(AESI) or (AESI in self.lib and (GSZ in self.hand or CHORD in self.hand))
        return bool(aesi and self.next_land() and (self.exists(LAB) or self.exists(AF))
                    and self.win("nantuko"))

    # ---- tutors ------------------------------------------------------------------
    def use_tutor(self):
        roles = self.roles()

        def pick(legal):
            """First missing role this tutor can fill -> the card."""
            return next((c for role in roles for c in role if c in legal and c in self.lib), None)

        for card in (t for t in TUTORS if t in self.hand and self.coloured(t)) if roles else ():
            if card == TRI and (TOP,) in roles and TOP in self.lib and self.can(3):
                self.pay(3); self.hand.remove(TRI)
                self.pull(TOP); self.hand.append(TOP)
                return True
            if card == MUD and self.can(3):      # transmute: same mana value, 2
                n = pick((NAN, COB, GEIST, SCULPT, CHIP))
                if n:
                    self.pay(3, spell=False); self.hand.remove(MUD); self.pull(n); self.hand.append(n)
                    return True
            if card == SYM and self.can(1):      # to the top of the library
                n = pick(self.lib)
                if n:
                    self.pay(1); self.hand.remove(SYM); self.pull(n); self.lib.append(n)
                    return True
            if card in (GSZ, FIN, CHORD):        # straight onto the battlefield
                base = {GSZ: 1, FIN: 2, CHORD: 3}[card]
                n = pick((COB, NIS, SAVVY) if card == GSZ else (COB, NIS, SAVVY, GEIST, SCULPT, CHIP))
                if n is None and card != GSZ and (TOP,) in roles and {TOP, TRI} <= set(self.lib):
                    n = TRI
                if n and self.can(self.spell(base + CREATURE_MV[n])):
                    self.pay(self.spell(base + CREATURE_MV[n])); self.hand.remove(card); self.pull(n)
                    if n == TRI:
                        self.pull(TOP); self.hand.append(TOP)
                    else:
                        self.ip.add(n)
                    return True
            if card == DRM and self.can(self.cost(DRM)):            # discard X, stack X on top
                keep = self.wanted() | set(CASTERS + REDUCERS + DOUBLERS + FINISHERS) | {TOP, AF, NAN, BSS, LAB, DRM}
                junk = [c for c in self.hand if c not in keep]
                picks = [next(c for c in role if c in self.lib) for role in roles
                         if any(c in self.lib for c in role)][:min(2, len(junk))]
                if picks:
                    self.pay(self.cost(DRM)); self.hand.remove(DRM)
                    for j in junk[:len(picks)]:
                        self.hand.remove(j)
                    for n in picks:
                        self.lib.remove(n)
                    self.rng.shuffle(self.lib)
                    self.lib += picks[::-1]
                    return True
            if card == ULT and self.can(7):      # monocoloured only; an opponent removes one pick
                for role, pool in ((REDUCERS, REDUCERS), (DOUBLERS, DOUBLERS), (CASTERS, (CHIP, FTT, CIT))):
                    got = [c for c in pool if c in self.lib]
                    if role in roles and len(got) >= 2:             # they remove the best (listed last)
                        self.pay(7); self.hand.remove(ULT)
                        for n in got[:-1]:
                            self.pull(n); self.ip.add(n)
                        return True
        return False

    def land_tutor(self):
        w = {c for role in self.roles() for c in role}
        want = [n for n, when in ((SAGA, TOP in w and self.saga_t is None), (BSS, BSS in w))
                if when and n in self.lib]
        for n, (c, k, untapped, noncreature) in LAND_TUTOR.items():
            c = self.spell(c) if noncreature else c
            if n in self.hand and self.can(c) and self.coloured(n) and (want or self.nland < LAND_CAP):
                self.pay(c); self.hand.remove(n)
                self.ramp(k, untapped, want[:k])
                return True
        if CAVE in self.ip and want and self.can(4):                # {3} and its own tap
            self.pay(4, spell=False); self.ip.discard(CAVE); self.nland -= 1; self.mana -= 1
            self.ramp(1, False, want[:1])
            return True
        return False

    def ramp(self, k, untapped, named=()):
        for i in range(k):
            n = named[i] if i < len(named) else next(
                (c for c in self.lib if c in self.lands and c not in (SAGA, BSS)), None)
            if n:
                self.pull(n)
                self.land_enters(n if n in named else "a land", untapped)

    # ---- the turn ------------------------------------------------------------------
    def cast(self, n):
        """Cast a permanent from hand, or off the top with Glarb (mana value 4+)."""
        on_top = self.glarb and self.lib and self.lib[-1] == n and n in GLARB_TOP
        if n in self.ip or not (n in self.hand or on_top) or not self.can(self.cost(n)) \
                or not self.coloured(n):
            return False
        self.pay(self.cost(n))
        if n in self.hand:
            self.hand.remove(n)
        else:
            self.lib.pop()
        self.ip.add(n)
        self.drops += EXTRA_DROPS.get(n, 0)
        return True

    def act(self):
        """One main-phase action, in priority order. False = nothing left to do."""
        T = self.T
        land = self.next_land()
        if land:
            self.drop_land(*land)
            return True
        if self.cast("Sol Ring"):
            self.mana += 2; self.avail += 2
            return True
        if self.cast(GEIST):
            return True
        if T <= 4 and self.cast("Birds of Paradise"):
            self.mana += 1
            self.sources.append(set("BGU"))
            return True
        if (T <= 5 and self.cast("Exploration")) or self.cast(COB):
            return True
        for n, (c, k, untapped) in RAMP.items():
            if n in self.hand and self.can(self.spell(c)) and (c == 2 or self.glarb) and self.nland < LAND_CAP \
                    and self.coloured(n):
                self.pay(self.spell(c)); self.hand.remove(n)
                self.ramp(k, untapped)
                return True
        if self.glarb is None and self.can(3) and self.coloured("Glarb"):
            self.pay(3); self.glarb = T
            return True
        if (T <= 6 and self.cast(SYL)) or self.cast(TOP):
            return True
        if CHIP in self.ip and not self.chip_on and self.glarb and self.can(CHIP_ATTACH):
            self.pay(CHIP_ATTACH, spell=False); self.chip_on = True
            return True
        if FTT in self.ip and self.ftt < 2 and self.can(FTT_L2) and not self.working_casters() - {CIT}:
            self.pay(FTT_L2, spell=False); self.ftt = 2
            return True
        if self.ftt == 2 and TOP in self.ip and not self.ip & set(REDUCERS) and self.can(FTT_L3):
            self.pay(FTT_L3, spell=False); self.ftt = 3
            return True
        if not self.ip & set(REDUCERS) and any(self.cast(r) for r in REDUCERS):
            return True
        if not self.ip & set(CASTERS) - {CIT} and any(self.cast(c) for c in CASTERS):
            return True
        if self.cast(CIT) or (self.working_casters() and self.cast(AF)):
            return True
        if not self.ip & set(DOUBLERS) and self.cast(NIS):
            return True
        if self.use_tutor() or self.land_tutor():
            return True
        if self.nland < LAND_CAP and any(self.cast(n) for n in ("Azusa, Lost but Seeking", ORACLE, "Icetill Explorer")):
            return True
        if NAN in self.hand and BSS in self.ip and self.bss_t < T and not self.bent and self.can(4):
            self.pay(4, spell=False); self.bent = True        # earthbend a turn early; it lasts
            return True
        return self.cast(CEL) or self.cast(AESI)

    def turn(self, T):
        """Play turn T. True when the table is dead."""
        self.T, self.spelled = T, False
        if self.pend:
            return self.win(self.pend)
        if self.glarb and self.glarb < T:        # on an opponent's turn, so it precedes the draw
            self.surveil(2)
        if self.dig_bonus:
            self.surveil(self.dig_bonus)
        if TOP in self.ip and self.left >= 1:    # last turn's spare mana
            w = self.wanted()
            self.lib += sorted((self.lib.pop() for _ in range(min(3, len(self.lib)))),
                               key=lambda c: self.rank(c, w))
        if T > 1 or self.t1_draw:
            self.draw_step()
        self.avail = self.mana
        self.inf = self.loop_b is not None
        self.drops = 1 + sum(v for k, v in EXTRA_DROPS.items() if k in self.ip)
        if self.saga_t is not None and T == self.saga_t + 2:        # chapter III, then it is sacrificed
            n = next((x for x in (TOP, "Sol Ring") if x in self.lib), None)
            if n:
                self.pull(n); self.ip.add(n)
                if n == "Sol Ring":
                    self.mana += 2; self.avail += 2
            self.nland -= 1; self.mana -= 1
        while True:
            if self.try_top() or (self.inf and self.try_unlimited()) or self.try_nantuko():
                return True
            if not self.act():
                break
        self.left = self.avail
        return False


class TopExiled(Trial):
    """An opponent exiles Sensei's Top on the turn the loop would first have won."""
    def try_top(self):
        if self.top_exiled:
            return False
        before = (self.table, self.decap, self.line, self.pend, self.cit_life, list(self.lib), list(self.hand))
        won = super().try_top()
        if won or (self.pend and not before[3]):
            (self.table, self.decap, self.line, self.pend, self.cit_life, self.lib, self.hand) = before
            self.ip.discard(TOP)
            self.top_exiled = self.T
            return False
        return won


def colour_map(lib):
    """land -> colours it makes, from deck_sim's fetch-aware map plus the cases it can't see."""
    cmap = ds.land_color_map(lib)
    out = {n: set(cmap[n.lower()]) & set("BGU") for n, r in lib if ds.is_land(r)}
    out.update({"Urborg, Tomb of Yawgmoth": {"B"}, "Yavimaya, Cradle of Growth": {"G"},
                "Alchemist's Refuge": set(), "Talon Gates of Madara": set()})     # colours cost extra mana
    out.update((n, set()) for n in NO_MANA)
    return out


def prep(deck, index, aliases):
    lib, _ = core.load_parsed(deck, index, aliases)
    assert len(lib) == 99, f"{deck}: {len(lib)} cards beside the commander"
    return lib, {n for n, r in lib if ds.is_land(r)}


def run(lib, lands, trials, seed=SEED, cls=Trial, turns=TURNS, **kw):
    """[(decap turn, table turn, winning line, turn the Nantuko loop started, turn Top was exiled)]"""
    out = []
    for i in range(trials):
        t = cls(lib, lands, random.Random(seed * 1000003 + i), **kw)
        for T in range(1, turns + 1):
            if t.turn(T):
                break
        out.append((t.decap, t.table, t.line, t.loop_b, t.top_exiled))
    return out


def never(res, i):
    return 100.0 * sum(1 for r in res if r[i] is None) / len(res)


def header(first="metric"):
    print("  " + first.ljust(46) + "".join(f"{t:>6}" for t in SHOW) + "   median  never")


def show(label, res, i=1):
    print(core.row(label, core.cum(res, i, SHOW), SHOW, 46) + f"   {core.median(res, i):>5}  {never(res, i):3.0f}%")


def protection_curve(library, trials, rng):
    prot = ["Fierce Guardianship", "Force of Negation", "Pact of Negation", "Swan Song",
            "Mana Drain", "Muddle the Mixture", "Veil of Summer", "Tidal Barracuda",
            "Deadly Rollick", "Force of Vigor", "Venser, Shaper Savant"]
    drawn, _ = core.simulate_groups(library, [prot], [], trials, rng, TURNS)
    return drawn


def mode_clock(index, aliases, trials, deck=None):
    deck = deck or DECK
    lib, lands = prep(deck, index, aliases)
    res = run(lib, lands, trials)
    print(f"\n### CROAK AND DAGGER — two-combo assembly clock   {deck.name}  trials={trials} seed={SEED}")
    print("    dig = selection, card by card (surveil keeps on top; only draws reach the hand)\n")
    print("  turn".ljust(48) + "".join(f"{t:>6}" for t in SHOW))
    # no trailing columns on these two rows: pod_gauntlet.parse_row reads the last len(grid) ints
    print(core.row("decap (one opponent, 40)", core.cum(res, 0, SHOW), SHOW, 46))
    print(core.row("table (all three)", core.cum(res, 1, SHOW), SHOW, 46))
    print(f"\n  median decap {core.median(res, 0)} / table {core.median(res, 1)}"
          f"   never in {TURNS} turns: {never(res, 0):.0f}% / {never(res, 1):.0f}%")
    prot = protection_curve(lib, trials, random.Random(SEED + 5))
    print(core.row("protection drawn (>=1 piece)", {t: prot[t] for t in SHOW}, SHOW, 46))


def mode_lines(index, aliases, trials, deck=None):
    res = [r for r in run(*prep(deck or DECK, index, aliases), trials) if r[1]]
    print(f"\n### WHICH COMBO WON   trials={trials}")
    for line in ("top", "nantuko"):
        print(f"  {line:10} {100.0 * sum(r[2] == line for r in res) / len(res):5.1f}% of kills")


def mode_exiled(index, aliases, trials, deck=None):
    print(f"\n### A KEY PIECE IS GONE FROM TURN ONE — table kill, combos only   trials={trials}\n")
    new, old = prep(deck or DECK, index, aliases), prep(OLD_DECK, index, aliases)
    header()
    for label, gone in (("nothing exiled", ()), ("Sensei's Top exiled", (TOP,)),
                        ("Aetherflux Reservoir exiled", (AF,)), ("Springheart Nantuko exiled", (NAN,)),
                        ("Top and Nantuko exiled", (TOP, NAN))):
        show(f"new: {label}", run(*new, trials, exiled=gone))
        if NAN not in gone:
            show(f"old: {label}", run(*old, trials, exiled=gone))


def mode_midgame(index, aliases, trials, deck=None, horizon=20):
    """`exiled` assumes you know from turn one. This is the case you actually meet: tutors spent on
    the Top loop, then Top exiled on the winning turn. Combos only (no recursion, no plain Torment),
    so the real delay is somewhat shorter."""
    cards = prep(deck or DECK, index, aliases)
    print(f"\n### TOP EXILED ON THE TURN IT WOULD HAVE WON   trials={trials} horizon=T{horizon}\n")
    print("  pilot".ljust(48) + "median extra turns   within 5   no combo by horizon")
    for label, keep in (("bins Nantuko pieces when surveilling", False), ("keeps Nantuko pieces", True)):
        res = [r for r in run(*cards, trials, cls=TopExiled, turns=horizon, keep_backup=keep) if r[4]]
        extra = sorted(r[1] - r[4] if r[1] else 99 for r in res)
        n = len(extra)
        print("  " + label.ljust(46) + f"{extra[(n - 1) // 2]:>18}   {100 * sum(x <= 5 for x in extra) / n:7.0f}%"
              f"   {100 * sum(x == 99 for x in extra) / n:18.0f}%")
    print("\n  what keeping them costs when nobody exiles anything (table kill):")
    header()
    show("bins them (headline)", run(*cards, trials))
    show("keeps them", run(*cards, trials, keep_backup=True))


def mode_realism(index, aliases, trials, deck=None):
    cards = prep(deck or DECK, index, aliases)
    cmap = colour_map(cards[0])
    print(f"\n### OPT-IN RULES THE ROSTER LABS SKIP — table kill   trials={trials}\n")
    header()
    for label, kw in (("headline (colour-blind, no turn-1 draw)", {}), ("+ coloured mana", {"colours": cmap}),
                      ("+ turn-1 draw", {"t1_draw": True}), ("+ both", {"colours": cmap, "t1_draw": True})):
        show(label, run(*cards, trials, **kw))


def mode_compare(index, aliases, trials):
    print(f"\n### OLD LIST vs NEW LIST, same rules   trials={trials}\n")
    header()
    for label, deck in (("2026-07-01", OLD_DECK), ("2026-12-14", DECK)):
        cards = prep(deck, index, aliases)
        res = run(*cards, trials)
        show(f"{label}: decap", res, 0)
        show(f"{label}: table", res, 1)
        show(f"{label}: table, no life spent on Citadel digs", run(*cards, trials, cit_life=0))


def mode_digsweep(index, aliases, trials, deck=None):
    cards = prep(deck or DECK, index, aliases)
    print(f"\n### DIG SENSITIVITY — table kill   trials={trials}\n")
    header("extra surveil looks per turn")
    for bonus in (0, 1, 2, 4):
        show(f"+{bonus}", run(*cards, trials, dig_bonus=bonus))


if __name__ == "__main__":
    core.run_cli(__doc__, {"clock": mode_clock, "lines": mode_lines, "exiled": mode_exiled,
                           "midgame": mode_midgame, "realism": mode_realism,
                           "compare": mode_compare, "digsweep": mode_digsweep}, default_trials=20000)

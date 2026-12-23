#!/usr/bin/env python3
"""grave_clock_lab.py - clocks for the 2026-12-22 black / aristocrats / graveyard search.

Three candidates whose COMMANDER is half of the kill (found with grave_sweep.py):

  gitrog  The Gitrog Monster + Dakmor Salvage + any free discard outlet. Discard Dakmor,
          dredge it back with the draw trigger, repeat until Gaea's Blessing is milled
          (it reshuffles the yard = unlimited Songs of the Damned -> Exsanguinate).
          With Blessing NOT in the library one real pass is played instead (it rarely wins).
  eirdu   Isilu gives nontoken creatures persist: looper + free sac outlet + drain.
          Eirdu must survive one turn cycle before it can transform.
  iname   Iname dumps every Spirit; then Songs / Crypt mana, Season of Loss, Syr Konrad,
          Mausoleum Secrets, Exsanguinate, Living Death or Mortal Combat.

Modes: loop (the Gitrog loop, no shortcuts), clock (goldfish), stress (commander answered once / graveyard piece exiled once),
pod (the pod_gauntlet race against the measured opponents).

HEURISTIC and optimistic: colours are ignored (lands that enter tapped are charged), and nobody blocks or
counters outside stress mode. Living Death / Bidding army turns are unblocked combat.
"""
import random
import sys
from functools import lru_cache
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import speed_lab_core as core  # noqa: E402

ds = core.ds
DECKS = {"gitrog": "compound-interest-gitrog-20261222.txt",
         "eirdu": "night-shift-eirdu-20261222.txt",
         "iname": "skeleton-staff-iname-20261222.txt"}
TURNS = 14
SHOW = [4, 5, 6, 7, 8, 9, 10, 12, 14]

# name -> (cost, mana, delay); delay 1 = usable from next turn (dorks, tapped land ramp)
RAMP = {"Sol Ring": (1, 2, 0), "Arcane Signet": (2, 1, 0), "Talisman of Resilience": (2, 1, 0),
        "Orzhov Signet": (2, 1, 0), "Talisman of Hierarchy": (2, 1, 0), "Thought Vessel": (2, 1, 0),
        "Prismatic Lens": (2, 1, 0), "Fractured Powerstone": (2, 1, 0),
        "Liquimetal Torque": (2, 1, 0), "Solar Transformer": (2, 1, 1),
        "Birds of Paradise": (1, 1, 1), "Delighted Halfling": (1, 1, 1), "Lotus Cobra": (2, 1, 1),
        "Skull Prophet": (2, 1, 1), "Nature's Lore": (2, 1, 0), "Farseek": (2, 1, 1),
        "Rampant Growth": (2, 1, 1), "Sakura-Tribe Elder": (2, 1, 1), "Firdoch Core": (3, 1, 0)}
DORKS = {"Birds of Paradise", "Delighted Halfling", "Lotus Cobra", "Skull Prophet"}
FETCH = {"Verdant Catacombs", "Fabled Passage", "Evolving Wilds", "Terramorphic Expanse",
         "Prismatic Vista", "Bloodstained Mire", "Polluted Delta", "Marsh Flats", "Misty Rainforest"}
TAPPED = {"Bojuka Bog", "Crypt of Agadeem", "Dakmor Salvage", "Desert of the Glorified",
          "Evolving Wilds", "Fabled Passage", "Forum of Amity", "Myriad Landscape",
          "Temple of Malady", "Temple of Silence", "Terramorphic Expanse", "Tranquil Thicket"}
TYPES = {}          # name -> type line, filled by load()
LANDS = set()
CHANGELINGS = {"Changeling Outcast", "Universal Automaton", "Three Tree Mascot", "Skeletal Changeling",
               "Changeling Wayfinder", "Firdoch Core", "Graveshifter", "Rooftop Percher"}
RECORD = {}         # name -> deck_sim card record


def is_creature(n):
    return "Creature" in TYPES.get(n, "").split("//")[0]


class Base:
    IMPRINT, KEEP = [], set()

    def __init__(self, lib, rng, stress=None):
        self.rng, self.stress = rng, stress
        self.g = core.Goldfish(lib, rng)
        self.tbl = core.Table()
        self.play = set()
        self.cmd, self.tax, self.hit = False, 0, False
        self.late = self.wasted = 0
        self.acted = False

    def names(self):
        return [n for n, _ in self.g.hand]

    def lib(self):
        return [n for n, _ in self.g.deck[self.g.ptr:]]

    def drop(self, n):
        self.g.hand.pop(self.g.in_hand(n))

    def ramp(self):
        g = self.g
        if g.has("Chrome Mox") and len(g.hand) >= 4:
            spare = next((n for n in self.names() if n in self.IMPRINT), None)
            if spare:
                self.drop("Chrome Mox")
                self.drop(spare)
                g.rock_out += 1
                g.avail += 1
        while True:
            n = next((n for n in sorted((n for n in self.names() if n in RAMP),
                                        key=lambda n: RAMP[n][0]) if g.avail >= RAMP[n][0]), None)
            if n is None:
                return
            c, m, delay = RAMP[n]
            self.drop(n)
            g.avail -= c
            self.acted = True
            if n in DORKS:
                self.play.add(n)
            if delay:
                self.late += m
            else:
                g.rock_out += m
                g.avail += m

    def take(self, n, cost):
        if self.g.cast(n, cost):
            self.acted = True
            return True
        return False

    def petal_for(self, cost):
        """Can we pay cost, cracking Lotus Petal if it is exactly the missing mana?"""
        g = self.g
        if g.avail < cost and g.has("Lotus Petal") and g.avail + 1 >= cost:
            self.drop("Lotus Petal")
            g.avail += 1
        return g.avail >= cost

    def end(self):
        g = self.g                  # interaction / value held up with the mana for it is not a dead turn
        if not self.acted and not self.tbl.done and not any(
                not ds.is_land(r) and n not in self.KEEP and r["cmc"] <= g.lands + g.rock_out
                for n, r in g.hand):
            self.wasted += 1
        while len(self.g.hand) > 7:
            self.shed()

    def shed(self):
        h = self.g.hand
        i = max(range(len(h)), key=lambda i: -1 if h[i][0] in self.KEEP else h[i][1]["cmc"])
        self.g.yard.append(h.pop(i))


# ------------------------------------------------------------------ The Gitrog Monster
class Gitrog(Base):
    CMD, DAK, BLESS = 5, "Dakmor Salvage", "Gaea's Blessing"
    TITAN = "Ulamog, the Infinite Gyre"                # shuffles from anywhere, discard included
    OUT = {"Putrid Imp": 1, "Olivia's Dragoon": 2, "Cabal Initiate": 2, "Wild Mongrel": 2,
           "Noose Constrictor": 2, "Oona's Prowler": 2, "Iron-Shield Elf": 2,
           "Songbird, Sonic Screamer": 2, "Oblivion Crown": 2, "Skirge Familiar": 5}
    # finder -> (total cost, where Dakmor ends up)
    FIND = {"Entomb": (1, "yard"), "Crop Rotation": (1, "bf"), "Sylvan Scrying": (2, "hand"),
            "Unmarked Grave": (2, "yard"), "Expedition Map": (3, "hand"),
            "Carnivorous Cultivator // Enroot": (3, "yard"), "World Map": (4, "hand"),
            "Vile Entomber": (4, "yard"), "Urza's Cave": (4, "bf")}
    IMPRINT = ["Feed the Swarm", "Putrefy", "Tear Asunder", "Culling Ritual",
               "Royal Treatment", "Nature's Claim"]
    KEEP = {DAK, "Songs of the Damned", "Exsanguinate", "Lotus Petal", TITAN, *OUT}
    FILL = (("Skullclamp", 1), ("Wight of the Reliquary", 2),
            ("Tireless Tracker", 3), ("The One Ring", 4))
    bf = dead = cleaned = False

    def outlet(self):
        return any(o in self.play for o in self.OUT)

    def draw(self):
        """One draw, replaced by dredging Dakmor whenever it is in the yard."""
        g = self.g
        if not g.in_yard(self.DAK) or len(g.deck) - g.ptr < 2:
            g.draw()
            return
        g.hand.append(g.take_yard(self.DAK))
        milled = g.mill(2)
        if self.BLESS in milled:
            rest = g.deck[g.ptr:] + g.yard
            self.rng.shuffle(rest)
            g.deck, g.ptr, g.yard = rest, 0, []
        if self.cmd and LANDS & set(milled):
            self.draw()

    def ready(self):
        g = self.g
        return self.cmd and self.outlet() and (
            g.has(self.DAK) or (g.in_yard(self.DAK) and any(n in LANDS for n in self.names())))

    def loop_wins(self):
        """Blessing in library: play_out(). Otherwise one honest pass through the library. A failed attempt is retried next turn,
        which is slightly generous: a real fizzle can leave an empty library."""
        g = self.g
        lib, hand, yard = self.lib(), self.names(), [n for n, _ in g.yard]
        if self.TITAN in hand:                         # discard it: the yard goes back in
            hand.remove(self.TITAN)
            lib += [self.TITAN] + [n for n in yard if n != self.DAK]
            yard = [n for n in yard if n == self.DAK]
        if self.BLESS in lib or self.TITAN in lib:
            self.rng.shuffle(lib)
            return play_out(lib, hand, yard, g.avail, self.rng)
        (hand if self.DAK in hand else yard).remove(self.DAK)
        mana, skirge, trig, songs = g.avail, "Skirge Familiar" in self.play, 0, False
        for _ in range(600):
            if "Lotus Petal" in hand:
                hand.remove("Lotus Petal")
                mana += 1
            bodies = sum(map(is_creature, yard))
            if not songs and "Songs of the Damned" in hand and mana >= 1 and \
                    bodies >= (8 if "Skirge Familiar" in hand and not skirge else 18):
                songs = True
                hand.remove("Songs of the Damned")
                mana += bodies - 1
            if not skirge and "Skirge Familiar" in hand and mana >= 5:
                hand.remove("Skirge Familiar")
                mana -= 5
                skirge = True
            if "Exsanguinate" in hand and mana >= 42:
                return True
            if trig:
                trig -= 1
                if lib:
                    hand.append(lib.pop(0))
                continue
            land = next((n for n in hand if n in LANDS), None)
            if land:                                   # any land is a free cycler here
                hand.remove(land)
                yard.append(land)
                mana += skirge
                trig = 1
                continue
            if len(lib) < 3:
                break
            mana += skirge                             # Dakmor out, dredged straight back
            two = [lib.pop(0), lib.pop(0)]
            yard += two
            trig = 1 if LANDS & set(two) else 0
        return skirge and "Exsanguinate" in hand and mana + len(hand) - 1 >= 42

    def turn(self, T):
        g = self.g
        g.rock_out += self.late
        self.late, self.acted = 0, False
        if self.cmd:                                   # upkeep: sacrifice a land, draw
            n = self.DAK if self.bf else "Swamp"
            g.yard.append((n, RECORD[n]))
            self.bf = False
            g.lands -= 1
            self.draw()
        if T > 1:
            self.draw()
        tapped = 0
        for _ in range(1 + self.cmd):
            pick = next((n for n, r in g.hand if ds.is_land(r)
                         and n not in (self.DAK, "Urza's Cave")), None)
            pick = pick or ("Urza's Cave" if g.has("Urza's Cave") else None)
            if not pick and g.has(self.DAK) and g.lands < 4 and not self.cmd:
                pick, self.bf = self.DAK, True
            if not pick:
                break
            self.drop(pick)
            g.lands += 1
            tapped += pick in TAPPED
            if pick == "Urza's Cave":
                self.play.add(pick)
            if self.cmd and pick in FETCH:
                g.yard.append((pick, RECORD[pick]))
                self.draw()
        g.avail = g.lands + g.rock_out - tapped
        if not self.cmd and T <= 5:
            self.ramp()
        for _ in range(15):
            if self.ready() or not self.step():
                break
        if self.ready():
            if self.stress == "cmd" and not self.hit:
                self.hit, self.cmd, self.tax = True, False, self.tax + 2
            elif self.stress == "grave" and not self.hit:
                self.hit = self.dead = True            # Dakmor exiled with the draw on the stack
                g.discard(self.DAK)
                g.yard = []
            elif self.loop_wins():
                self.tbl.kill_all(T)
        self.end()

    def step(self):
        g, cost = self.g, self.CMD + self.tax
        hold = not self.cmd and g.lands + g.rock_out >= cost
        if not self.cmd and self.petal_for(cost):
            g.avail -= cost
            self.cmd = self.acted = True
            return True
        need_out = not self.outlet()
        need_dak = not (g.has(self.DAK) or g.in_yard(self.DAK) or self.bf or self.dead)
        if need_out:
            for o in sorted((o for o in self.OUT if g.has(o)), key=self.OUT.get):
                if (o != "Oblivion Crown" or self.cmd) and self.take(o, self.OUT[o]):
                    self.play.add(o)
                    return True
        if need_dak and self.DAK in self.lib():
            for f, (c, to) in self.FIND.items():
                cave = f == "Urza's Cave"
                if g.avail < c or not (f in self.play if cave else g.has(f)):
                    continue
                self.play.discard(f) if cave else self.drop(f)
                g.avail -= c
                self.acted = True
                g.fetch(self.DAK)
                if to == "yard":
                    g.discard(self.DAK)
                elif to == "bf":
                    self.drop(self.DAK)
                    self.bf = True
                if self.cmd and to != "hand":          # a land hit the yard: draw
                    self.draw()
                return True
        want = self.DAK if need_dak and self.DAK in self.lib() else None
        if not want and need_out:
            want = next((o for o in self.OUT if o in self.lib()), None)
        if want:
            fodder = sorted((x for x in self.play if is_creature(x)), key=lambda x: x in self.OUT)
            if g.has("Diabolic Intent") and fodder and (fodder[0] not in self.OUT) \
                    and self.take("Diabolic Intent", 2):
                self.play.discard(fodder[0])
                if fodder[0] in DORKS:
                    g.rock_out = max(0, g.rock_out - 1)
                g.fetch(want)
                return True
            if want in self.OUT and self.take("Worldly Tutor", 1):
                g.fetch(want)
                g.deck.insert(g.ptr, g.hand.pop())
                return True
            if not hold and self.take("Grim Servant", 4):
                self.play.add("Grim Servant")
                g.fetch(want)
                return True
            if not hold and (self.take("Diabolic Tutor", 4) or self.take("Increasing Ambition", 5)):
                g.fetch(want)
                return True
        if not hold:
            for n, c in self.FILL:
                if self.take(n, c):
                    self.play.add(n)
                    return True
            self.ramp()
        return False

    def shed(self):
        """8+ cards with Gitrog out: Dakmor needs no outlet and digs a perfect seven."""
        g = self.g
        if self.cmd and g.has(self.DAK) and not self.dead and not self.cleaned:
            self.cleaned = True
            for want in (() if self.outlet() else ("Putrid Imp",)):
                g.fetch(want)
        super().shed()


# ------------------------------------------------------------------ Eirdu // Isilu
class Eirdu(Base):
    CMD = 5
    LOOP = {"Zack Fair": 1, "Marionette Apprentice": 2, "Jeong Jeong's Deserters": 2,
            "Butcher Ghoul": 2, "Arcbound Prototype": 2, "Graft Surgeon": 3,
            "Hancock, Ghoulish Mayor": 3, "Geralf's Messenger": 3, "Arcbound Condor": 4,
            "Gavony Silversmith": 4}
    ENABLE = {"Vizier of Remedies": 2, "Solemnity": 3, "Luminous Broodmoth": 4}
    OUT = {"Carrion Feeder": 1, "Altar of Dementia": 2, "Umbral Collar Zealot": 2,
           "Cartel Aristocrat": 2, "Bartolomé del Presidio": 2, "Woe Strider": 3,
           "Ashnod's Altar": 3, "Yahenni, Undying Partisan": 3, "Yawgmoth, Thran Physician": 4}
    DRAIN = {"Elas il-Kor, Sadistic Pilgrim": 2, "Corpse Knight": 2, "Cruel Celebrant": 2,
             "Zulaport Cutthroat": 2, "Bastion of Remembrance": 3, "Al Bhed Salvagers": 3,
             "Falkenrath Noble": 4, "Vindictive Vampire": 4}
    EXTRA = {"Mother of Runes": 1, "Giver of Runes": 1, "Skrelv, Defector Mite": 1,
             "Esper Sentinel": 1, "Skullclamp": 1, "Drannith Magistrate": 2, "Welcoming Vampire": 3,
             "Midnight Reaper": 3, "Opposition Agent": 3, "Morbid Opportunist": 3,
             "Pitiless Plunderer": 4}
    ALL = {**LOOP, **ENABLE, **OUT, **DRAIN, **EXTRA}
    POOL = {"OUT": OUT, "LOOP": {**LOOP, **ENABLE}, "DRAIN": DRAIN}
    IMPRINT = ["Tragic Slip", "Damn", "Despark", "Generous Gift", "Living Death", "Bitter Triumph"]
    KEEP = {*LOOP, *ENABLE, *OUT, *DRAIN, "Lotus Petal"}
    lit, tap = False, 0

    def bodies(self):
        return [n for n in self.play if is_creature(n)]

    def missing(self):
        p = self.play
        out, loops, en, dr = ([x for x in d if x in p] for d in
                              (self.OUT, self.LOOP, self.ENABLE, self.DRAIN))
        # an enabler loops any body that is not itself the outlet, drain or enabler
        spare = len(self.bodies()) - sum(any(map(is_creature, x[:1])) for x in (out, dr, en)) >= 1
        by_enabler = bool(en) and spare
        looping = bool(loops) or by_enabler
        mill = "Altar of Dementia" in p and (set(loops) - {"Zack Fair"} or by_enabler)
        # Apprentice drains only for ANOTHER creature, so it needs a second looper
        appr = "Marionette Apprentice" in p and (len(loops) > 1 or by_enabler)
        paid = dr or mill or appr or "Geralf's Messenger" in p
        return [m for m, ok in (("OUT", out), ("LOOP", looping), ("DRAIN", paid)) if not ok]

    def cost(self, n):
        c = self.ALL[n]
        return max(0, c - self.tap) if self.cmd and not self.lit and is_creature(n) else c

    def put(self, n):
        c = self.cost(n)
        if not self.take(n, c):
            return False
        self.tap -= self.ALL[n] - c
        self.play.add(n)
        self.tap += is_creature(n)
        return True

    def turn(self, T):
        g = self.g
        g.rock_out += self.late
        self.late, self.acted = 0, False
        land = g.begin_turn(T)
        g.avail -= land in TAPPED
        self.tap = len(self.bodies()) + self.cmd
        if self.cmd and not self.lit and g.avail:
            g.avail -= 1
            self.lit = self.acted = True
        if not self.cmd and T <= 5:
            self.ramp()
        for _ in range(25):
            if (self.lit and not self.missing()) or not self.step():
                break
        if self.lit and not self.missing():
            if self.stress == "grave" and not self.hit:
                self.hit = True                        # looper exiled with persist on the stack
                x = next((x for x in self.LOOP if x in self.play), None) or \
                    next((x for x in self.bodies() if x in self.EXTRA), None)
                self.play.discard(x)
            else:
                self.tbl.kill_all(T)
        if self.stress == "cmd" and self.cmd and not self.hit:
            self.hit, self.cmd, self.lit, self.tax = True, False, False, 2
        self.end()

    def step(self):
        g, c = self.g, self.CMD + self.tax
        if not self.cmd and self.petal_for(c):
            g.avail -= c
            self.cmd = self.acted = True
            self.tap += 1
            return True
        miss = self.missing()
        for m in miss:
            for n in sorted((n for n in self.POOL[m] if g.has(n)), key=self.cost):
                if self.put(n):
                    return True
        hold = not self.cmd and g.lands + g.rock_out >= c
        for m in miss:
            if not hold and not any(g.has(n) for n in self.POOL[m]) and self.tutor(m):
                return True
        for n in sorted((n for n in self.ALL if g.has(n)), key=self.cost):
            if self.put(n):
                return True
        if not hold:
            self.ramp()
        return False

    def tutor(self, m):
        g, lib = self.g, set(self.lib())
        big = {"Yawgmoth, Thran Physician", "Luminous Broodmoth", "Gavony Silversmith",
               "Vindictive Vampire", "Al Bhed Salvagers"}             # toughness 3+
        for t, k, ok in (("Enlightened Tutor", 1, lambda n: not is_creature(n) or "Artifact" in TYPES[n]),
                         ("Diabolic Intent", 2, lambda n: True),
                         ("Recruiter of the Guard", 3, lambda n: is_creature(n) and n not in big),
                         ("Grim Servant", 4, lambda n: self.ALL[n] <= 2),
                         ("Increasing Ambition", 5, lambda n: True)):
            if not g.has(t) or (t == "Diabolic Intent" and not self.bodies()):
                continue
            want = next((n for n in sorted(self.POOL[m], key=self.ALL.get) if n in lib and ok(n)), None)
            if not want or not self.take(t, k):
                continue
            if t == "Diabolic Intent":
                b = self.bodies()
                self.play.discard(next((x for x in b if x in self.EXTRA), b[0]))
            g.fetch(want)
            if t == "Enlightened Tutor":
                g.deck.insert(g.ptr, g.hand.pop())
            return True
        return False


# ------------------------------------------------------------------ Iname, Death Aspect
class Iname(Base):
    CMD = 6
    MV = {"Songs of the Damned": 1, "Season of Loss": 5, "Exsanguinate": 2, "Living Death": 5,
          "Syr Konrad, the Grim": 5, "Mortal Combat": 4}
    TUTOR = (("Mausoleum Secrets", 2), ("Diabolic Intent", 2), ("Diabolic Tutor", 4),
             ("Grim Servant", 4), ("Increasing Ambition", 5))
    PAY = {*MV, "Patriarch's Bidding", "Nihil Spellbomb", "Lotus Petal", *(t for t, _ in TUTOR)}
    IMPRINT = ["Heartless Act", "Feed the Swarm", "Bitter Triumph", "Deadly Dispute"]
    KEEP = PAY
    SPIRITS = set()
    konrad = combat = False
    crypt = 99
    army = 0

    def yard_n(self):
        return sum(is_creature(n) for n, _ in self.g.yard)

    def wins(self, mana, N, crypt):
        """Small exhaustive search: can this turn take 40 from each opponent?"""
        lib = set(self.lib())

        @lru_cache(None)
        def go(mana, hand, N, konrad, crypt, need, depth):
            if need <= 0 or (konrad and mana // 2 >= need):    # {1}{B} mills ~1 creature per round
                return True
            if "Exsanguinate" in hand and mana - 2 >= need:
                return True
            if depth > 8:
                return False

            def play(c, k, dmg=0, gain=0, n2=N, kon=konrad, add=None):
                if c not in hand or mana < k:
                    return False
                h = hand - {c} | ({add} if add else set())
                return go(mana - k + gain, frozenset(h), n2, kon, crypt, need - dmg, depth + 1)

            if play("Lotus Petal", 0, gain=1) or (N > 1 and play("Songs of the Damned", 1, gain=N)):
                return True
            if crypt and mana >= 3 and N > 5 and \
                    go(mana + N - 6, hand, N, konrad, False, need, depth + 1):   # ~3 are colourless
                return True
            if play("Season of Loss", 5, dmg=N) or play("Syr Konrad, the Grim", 5, kon=True):
                return True
            if konrad and N and (play("Nihil Spellbomb", 1, dmg=N, n2=0)
                                 or play("Living Death", 5, dmg=N, n2=0)
                                 or play("Patriarch's Bidding", 5, dmg=N, n2=0)):
                return True
            for t, k in self.TUTOR:
                if t in hand and mana >= k:
                    for w, mv in self.MV.items():
                        if w in lib and w not in hand and \
                                mv <= (N if t == "Mausoleum Secrets" else 2 if t == "Grim Servant" else 99) \
                                and play(t, k, add=w):
                            return True
            return False
        hand = frozenset(n for n in self.names() if n in self.PAY)
        return go(mana, hand, N, self.konrad, crypt, 40 - self.tbl.dmg[-1], 0)

    def turn(self, T):
        g = self.g
        g.rock_out += self.late
        self.late, self.acted = 0, False
        land = g.begin_turn(T)
        g.avail -= land in TAPPED
        if land == "Crypt of Agadeem":
            self.crypt = T
        if self.combat and self.yard_n() >= 20:
            self.tbl.kill_all(T)
            return
        if self.army:                                  # ~25 bodies, unblocked
            self.army += 1
            self.tbl.hit_focus(40, T)
            if self.army > 2:
                self.tbl.kill_all(T)
                return
        if not self.cmd and T <= 6:
            self.ramp()
        cost = self.CMD + self.tax
        if not self.cmd and self.petal_for(cost):
            g.avail -= cost
            self.cmd = self.acted = True
            if self.stress == "cmd" and not self.hit:  # countered: no trigger
                self.hit, self.cmd, self.tax = True, False, 2
            else:
                rest = g.deck[g.ptr:]
                g.yard += [x for x in rest if x[0] in self.SPIRITS]
                rest = [x for x in rest if x[0] not in self.SPIRITS]
                self.rng.shuffle(rest)
                g.deck, g.ptr = rest, 0
                if self.konrad:
                    self.tbl.hit_all(self.yard_n(), T)
                if self.stress == "grave" and not self.hit:
                    self.hit, g.yard = True, []
        N = self.yard_n()
        if self.cmd and N > 5:
            if self.wins(g.avail, N, self.crypt < T):
                self.tbl.kill_all(T)
                return
            self.setup(N)
        elif not self.cmd:
            if not self.konrad and self.take("Syr Konrad, the Grim", 5):
                self.konrad = True
            if not g.has("Songs of the Damned") and self.take("Diabolic Tutor", 4):
                g.fetch("Songs of the Damned")
        for n in sorted({n for n in self.names() if n in self.SPIRITS},
                        key=lambda n: g.hand[g.in_hand(n)][1]["cmc"]):
            if g.avail and self.take(n, None):
                self.play.add(n)
        self.end()

    def setup(self, N):
        """No kill this turn: the best play that threatens one next turn."""
        g = self.g
        for _ in range(4):
            if N >= 20 and not self.combat and self.take("Mortal Combat", 4):
                self.combat = True
            if self.combat or self.army:
                return
            lib = set(self.lib())
            for t, k in self.TUTOR:
                w = next((w for w in ("Mortal Combat", "Season of Loss", "Songs of the Damned", "Exsanguinate")
                          if w in lib and not g.has(w) and (t != "Grim Servant" or self.MV[w] <= 2)), None)
                if w and self.take(t, k):
                    g.fetch(w)
                    break
            else:
                for r in ("Living Death", "Patriarch's Bidding"):
                    if self.take(r, 5):
                        self.army, g.yard = 1, []
                        return
                return


def play_out(lib, hand, yard, mana, rng):
    """Gitrog loop, card by card, no shortcuts. True if Exsanguinate for 40 is really cast.

    1. Answer every draw trigger with dredge (never a real draw, so Blessing is milled, not
       drawn). A mill with a land banks one extra trigger; Blessing reloads the library.
    2. Right after a reload with triggers >= library, take real draws: whole deck in hand.
    3. Discard the creatures, Songs of the Damned, Skirge Familiar, discard the rest for {B}."""
    dak, bless = Gitrog.DAK, Gitrog.BLESS
    lib, hand, yard = lib[:], hand[:], yard[:]
    if dak in yard:                                    # a land discard starts it
        land = next(n for n in hand if n in LANDS)
        hand.remove(land)
        yard.append(land)
    else:
        hand.remove(dak)
        yard.append(dak)
    trig = 1
    for _ in range(20000):
        if len(lib) < 2:
            return False                               # Blessing was the odd last card
        trig -= 1
        if len(lib) % 2 and trig:                      # odd library: one normal draw fixes it
            hand.append(lib.pop())
            if hand[-1] == bless and Gitrog.TITAN not in lib:
                return False
            continue
        two = [lib.pop(), lib.pop()]
        yard.remove(dak)
        yard += two
        trig += bool(LANDS & set(two))
        if bless in two or Gitrog.TITAN in two:
            lib, yard = lib + yard, []
            rng.shuffle(lib)
            if trig >= len(lib):                       # stop HERE: nothing is left in the yard
                yard.append(dak)
                break
        yard.append(dak)                               # discarded again: +1 trigger
        trig += 1
    else:
        return False
    yard.remove(dak)
    hand += lib + [dak]
    if "Lotus Petal" in hand:
        hand.remove("Lotus Petal")
        mana += 1
    if mana < 1 or not {"Songs of the Damned", "Exsanguinate"} <= set(hand):
        return False
    skirge = "Skirge Familiar" not in hand             # else already on the battlefield
    yard += [n for n in hand if is_creature(n) and n != "Skirge Familiar"]
    hand = [n for n in hand if not is_creature(n)]
    mana += sum(map(is_creature, yard)) - 1
    hand.remove("Songs of the Damned")
    if not skirge:
        if mana < 5:
            return False
        mana -= 5
    return mana + len(hand) - 1 - 2 >= 40


def loop(index, aliases, trials):
    """Check loop_wins(): play the Gitrog loop out from random mid-game states."""
    lib, rng = load("gitrog", index, aliases), random.Random(7)
    names = [n for n, _ in lib]
    print("\n=== gitrog loop played out card by card (no floating mana)")
    for seen in (12, 16, 20):
        ok = n = 0
        for _ in range(trials // 10):
            rng.shuffle(names)
            seen_c, rest = names[:seen], names[seen:]
            if Gitrog.BLESS in seen_c:
                continue
            if Gitrog.DAK in rest:                     # tutored up
                rest.remove(Gitrog.DAK)
            else:
                seen_c.remove(Gitrog.DAK)
            seen_c.append(Gitrog.DAK)
            n += 1
            ok += play_out(rest, seen_c[-7:], seen_c[:-7], 0, rng)
        print(f"  {seen} cards seen, Blessing still in library: {100 * ok / n:.1f}% end in a lethal "
              f"Exsanguinate ({n} games; Blessing already drawn in {100 * (1 - n / (trials // 10)):.0f}%)")


CLS = {"gitrog": Gitrog, "eirdu": Eirdu, "iname": Iname}


def load(key, index, aliases):
    path = Path(__file__).parent.parent / "decks" / "considering" / DECKS[key]
    lib, _ = core.load_parsed(path, index, aliases)
    names = {n for n, _ in lib}
    for n, r in lib:
        RECORD[n] = r
        TYPES[n] = r.get("type_line") or r.get("type") or ""
        if ds.is_pure_land(r):                         # a spell//land card is no land in the yard
            LANDS.add(n)
    cls = CLS[key]
    if key == "iname":
        cls.SPIRITS = {n for n in names if "Spirit" in TYPES[n]} | (CHANGELINGS & names)
        print(f"  Spirits/changelings in the 99: {len(cls.SPIRITS)}")
    for attr in ("OUT", "FIND", "ALL", "PAY"):         # the model may not credit absent cards
        gone = [n for n in getattr(cls, attr, ()) if n not in names]
        if gone:
            raise SystemExit(f"{key}: modelled but not in the list: {gone}")
    return lib


def run(key, index, aliases, trials, stress=None):
    lib, rng = load(key, index, aliases), random.Random(20261222)
    out, waste, turns = [], 0, 0
    for _ in range(trials):
        tr = CLS[key](lib, rng, stress)
        for T in range(1, TURNS + 1):
            tr.turn(T)
            if tr.tbl.done:
                break
        out.append((tr.tbl.decap, tr.tbl.table))
        waste, turns = waste + tr.wasted, turns + T
    return out, waste / trials, turns / trials


def clock(index, aliases, trials):
    for key in CLS:
        print(f"\n=== {key} goldfish ({trials} games)")
        r, w, n = run(key, index, aliases, trials)
        core.report_clock(r, SHOW, TURNS, trials)
        print(f"  turns with nothing relevant to do: {w:.1f} of {n:.1f}")


def stress(index, aliases, trials):
    for key in CLS:
        for s, label in (("cmd", "commander answered once"), ("grave", "graveyard piece exiled once")):
            print(f"\n=== {key} stress: {label}")
            r, _, _ = run(key, index, aliases, trials, s)
            core.report_clock(r, SHOW, TURNS, trials)


def pod(index, aliases, trials):
    """Same race as `pod_gauntlet.py --vs --measured`, plus a row where our commander is
    answered once in EVERY game. PROTECT 0.10 is a prior (a few protection spells, no counters)."""
    import pod_gauntlet as pg
    pg.set_profile(True)
    grid = list(range(3, TURNS + 1))
    print("\n=== P(win) against the measured pod, decap clock\n  "
          + "deck".ljust(34) + "".join(pg.opp_label(k)[:9].rjust(10) for k in pg.OPPONENTS) + "     BLEND")

    def show(label, slug, F):
        rng = random.Random(20260614)
        per = [pg.simulate_vs(slug, F, o, pg.K_DIST, 20000, rng)[0] for o in pg.OPPONENTS.values()]
        blend = sum(o["weight"] * x for o, x in zip(pg.OPPONENTS.values(), per))
        print("  " + label.ljust(34) + "".join(f"{100 * x:10.0f}" for x in per) + f"{100 * blend:9.0f}%")

    for key in CLS:
        pg.PROTECT[key] = 0.10
        for s, tag in ((None, "goldfish clock"), ("cmd", "commander answered once")):
            r, _, _ = run(key, index, aliases, trials, s)
            show(f"{key}, {tag}", key, pg.build_cdf(grid, [core.cum(r, 0, grid)[t] for t in grid]))
    clocks = pg.merged_clocks()
    for slug in ("gold_standard", "genome_project", "curse_of_the_scarab", "zero_sum_game", "creative_destruction"):
        c = clocks[slug]
        show("(roster) " + c["name"], slug, pg.build_cdf(c["grid"], c["decap"]))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    core.run_cli(__doc__, {"loop": loop, "clock": clock, "stress": stress, "pod": pod}, default_trials=10000)

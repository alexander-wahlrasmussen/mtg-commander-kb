#!/usr/bin/env python3
"""ash_fair_lab.py — big-spell goldfish for Ashling, Rekindled, on top of ash_clock_lab.py.

ash_clock_lab.py counts only the Drake + Deadeye kill, so it scores a haymaker deck at zero.
This lab plays the same curve and mana, then also resolves the big spells: engines that make
tokens or damage per cast, copies, theft, extra turns, free casts, X spells and combat. A game
is won by the combo (when the list holds it) or by damage. decap = first opponent dead,
table = all three dead; 40 life each.

ASSUMPTIONS, the same for every list (this is a comparison tool, not a promise):
  - Fliers and tramplers connect; ground creatures connect for half (rounded down).
  - Each opponent's best creature has power 2 + T//2 (max 6); opposing creature power in total
    is 3 x (T-1), which is what Insurrection swings with. Theft takes the best creature.
  - Expropriate: your vote is time, the others vote money (one extra turn, three permanents).
  - No opposing interaction. Interaction, bounce and sweepers are blanks for every list.
  - Impulse draws count as draws. Copies re-run the spell's effect, except that Insurrection
    swings once a turn: a copy takes the same creatures.
  - Drawing from an empty library loses. Optional draws stop at DIG_FLOOR cards.
  - DUALCASTER: Dualcaster Mage copying Twinflame, Heat Shimmer, Kindle the Inner Flame or
    Electroduplicate (also flashed back) makes endless hasty copies of itself and kills the table,
    blockers or not. Ashling's mana can pay for Kindle, and for nothing else here. --answers stops it with chance P and both cards are lost. The pieces score
    nothing on their own, which undersells them: Dualcaster could copy Expropriate.
  - STEP THROUGH is only its wizardcycling: {2} finds Dualcaster Mage, at once if a copy spell is
    ready, otherwise with mana left at the end of a turn. Ashling's mana can't pay, it isn't a cast,
    and Solve the Equation can find it. Bouncing two creatures and finding other Wizards score nothing.
  - SAKASHIMA copies Ashling, Rimebound: two more mana each first main phase, from the next turn.
    She is assumed to go when Ashling does, which is harsh. Hullbreaker Horror is only a 7/8 body:
    its bounce and its Sol Ring loops are not modelled.
MV5 = total mana value of the spells cast through turn 5: raw output, no effect assumptions.

ANSWERS (--answers P, default 0). The goldfish flatters a two-card combo, so this row lets the
table fight back, with the same odds for every list. From turn 4: each turn the first spell of
mana value 5+ is countered with chance P; your best engine or creature is removed with chance P;
the board is swept with chance P/4. A combo attempt is stopped with chance P: half the time the
swap spell is lost, half the time a combo creature is gone for good. A counterspell in hand that
you can cast stops one answer and is spent. --no-combo: Drake or Deadeye is already in exile.

BLOCKERS (--wall X, default 0): from turn 6, share X of your attack damage is blocked. Damage
from spells and triggers is untouched. PROTECTED (--keep N, default 0): each game is replayed
from the same shuffle with N mana kept unspent from the first lethal turn on, the
protected_clock.py method.

  python scripts/ash_fair_lab.py --deck A.txt --deck B.txt [--swap "Out>In"] [--each] [--trials N]
"""
import argparse
import importlib.util
import os
import random
import re
import statistics
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

_s = importlib.util.spec_from_file_location("ash_clock_lab", Path(__file__).parent / "ash_clock_lab.py")
A = importlib.util.module_from_spec(_s); _s.loader.exec_module(A)
U, R, D, C = A.U, A.R, A.D, A.C
A.DUAL |= {"Riverglide Pathway", "Prismatic Vista", "Starting Town", "Thundering Falls", "Multiversal Passage",
           "Forbidden Orchard", "Cori Mountain Monastery", "Gemstone Caverns"}
MDFC2 = {"Pinnacle Monk": R, "Sea Gate Restoration": U}
COST, POWER, CRE = {}, {}, set()

# permanent mana: name -> (kinds, enters tapped or summoning sick)
RAMP = {"Ichor Elixir": ((C, C), 0), "Brass Infiniscope": ((C, C), 0), "Primal Amulet": ((C,), 0),
        "Empowered Autogenerator": ((D,), 1), "Mindsplice Apparatus": ((C,), 1), "Coin of Mastery": ((D,), 0),
        "Crystal Skull, Isu Spyglass": ((U,), 0), "Machine God's Effigy": ((U,), 0), "Glóin the Mighty": ((R, R), 1),
        "Chandra, Torch of Defiance": ((R, R), 0), "Chandra, Chill of Compliance": ((U,), 0), "Gilded Lotus": ((D, D, D), 0), "Pyromancer's Goggles": ((R,), 0),
        "Chromatic Orrery": ((C,) * 5, 0), "The Emperor of Palamecia": ((D,), 1), "Tablet of Discovery": ((R, R), 0),
        "Longshot, Rebel Bowman": ((C,), 1), "Thryx, the Sudden Storm": ((C,), 1), "Solemn Simulacrum": ((D,), 1),
        "Scampering Surveyor": ((D,), 1), "Galazeth Prismari": ((D,), 0), "The Regalia": ((D,), 1),
        "Moonsnare Prototype": ((C,), 0), "Coveted Jewel": ((D, D, D), 0), "Arcane Melee": ((C, C), 0),
        "Mizzix of the Izmagnus": ((C,), 1)}
# planeswalkers: name -> mana a turn. With plenty of mana, the two cheap ones switch to their card ability.
WALKER = {"Chandra, Torch of Defiance": (R, R), "Chandra, Chill of Compliance": (U,), "Chandra, Hope's Beacon": (D, D)}
WALKER_TURNS = int(os.environ.get("WALKER_TURNS", 99))     # she is attacked and gone after this many turns
GROW = {"Empowered Autogenerator": D, "Mindsplice Apparatus": C, "Mizzix of the Izmagnus": C}
ENGINE = {"Ovika, Enigma Goliath", "Manaform Hellkite", "Shark Typhoon", "Tellah, Great Sage", "Thor, God of Thunder",
          "Shantotto, Tactician Magician", "Tanufel Rimespeaker", "Jin-Gitaxias", "Jin-Gitaxias, Progress Tyrant",
          "Swarm Intelligence", "Storm of Saruman", "Chandra, Hope's Beacon", "Ral, Storm Conduit",
          "Prismari, the Inspiration", "Sunbird's Invocation", "Zaffai and the Tempests", "Omniscience",
          "Chimil, the Inner Sun", "Wondrous Crucible", "Triple Triad", "Arcane Bombardment",
          "Struggle for Project Purity", "The Theorist, Jace Beleren", "The One Ring", "Renegade Bull",
          "Caldera Pyremaw", "Archmage Emeritus", "Longshot, Rebel Bowman", "Super State", "Consecrated Sphinx",
          "Summon: G.F. Cerberus", "Skyline Despot", "Rite of the Dragoncaller", "Etali, Primal Storm",
          "Mind's Dilation", "Court of Ire", "Drakuseth, Maw of Flames", "Scourge of the Throne",
          "Storm-Kiln Artist", "Archmage of Runes", "Twinflame Travelers"}
EVADE = {"Twinflame Travelers", "Ovika, Enigma Goliath", "Manaform Hellkite", "Thor, God of Thunder", "Prismari, the Inspiration",
         "Galazeth Prismari", "Thryx, the Sudden Storm", "Renegade Bull", "Caldera Pyremaw", "Consecrated Sphinx",
         "Emeritus of Ideation", "Marang River Regent", "Summon: Esper Valigarmanda", "Skyline Despot",
         "Cityscape Leveler", "Knuckles the Echidna", "Drakuseth, Maw of Flames", "Scourge of the Throne",
         "Trumpeting Carnosaur", "Goldspan Dragon", "Impulsivity", "Curse-Marred Demon"}
STEAL = {"Blatant Thievery": 3, "Elminster's Simulacrum": 3, "Take Possession": 1, "Tempted by the Oriq": 3,
         "Subjugate the Hobbits": 5}
DRAWN = {"Ignite the Future": 3, "Splatter Technique": 4, "Mystic Confluence": 3, "Intellectual Offering": 3,
         "Coil and Catch": 3, "Marang River Regent": 3, "Prophetic Bolt": 1, "Treasure Cruise": 3,
         "Season of Weaving": 5, "Emeritus of Ideation": 3, "Knuckles the Echidna": 0, "Coveted Jewel": 3,
         "Will of the Jeskai": 4, "Plan the Heist": 3, "Waterbending Lesson": 2, "Reverse Engineer": 3, "Lake-town Mariners": 0}
TURN = {"Karn's Temporal Sundering", "Nexus of Fate", "Temporal Mastery", "Alrund's Epiphany", "Walk the Aeons"}
OTHER = {"Ashling's Command", "Inspired Tinkering", "Abstract Performance", "Sea Gate Restoration", "Will of the Temur",
         "Volcanic Vision", "Sorceress's Schemes", "Baral's Expertise", "Creative Technique", "Volcanic Torrent",
         "Breaching Dragonstorm", "Hit the Mother Lode", "Call Forth the Tempest", "Mnemonic Deluge", "Spelltwine",
         "Impulsivity", "Apex of Power", "Soulfire Eruption", "Furygale Flocking", "Magma Opus", "Relm's Sketching",
         "Flash Photography", "Clever Impersonator", "Rite of Replication", "Maximum Carnage", "Visionary's Dance",
         "Summon: Esper Valigarmanda", "Pinnacle Monk", "Insurrection", "Commence the Endgame", "Rapturous Moment",
         "Mana Geyser", "Inner Fire", "Desolation of Smaug", "Nezahal, Primal Tide", "Cityscape Leveler",
         "Shadow of the Second Sun", "Twinflame Travelers", "Trumpeting Carnosaur", "Combustible Gearhulk", "Archaeomancer",
         "Dance with Calamity", "Goldspan Dragon", "Jeska's Will", "Curse-Marred Demon", "Hullbreaker Horror"}
NONCREATURE = {"Ovika, Enigma Goliath", "Manaform Hellkite", "Shark Typhoon", "Tellah, Great Sage",
               "Shantotto, Tactician Magician", "Thor, God of Thunder"}   # "whenever you cast a noncreature spell"
FX = set(RAMP) | ENGINE | set(STEAL) | set(DRAWN) | TURN | OTHER
XSPELL = {"Crackle with Power", "Jaya's Immolating Inferno", "Expansion // Explosion", "Comet Storm"}
BEST = ["Omniscience", "Expropriate", "Apex of Power", "Mnemonic Deluge", "Aminatou's Augury", "Call Forth the Tempest",
        "Ovika, Enigma Goliath", "Improvisation Capstone", "Blatant Thievery", "Hit the Mother Lode", "Super State",
        "Jin-Gitaxias, Progress Tyrant", "Prismari, the Inspiration", "Zaffai and the Tempests", "Soulfire Eruption",
        "Chandra, Hope's Beacon", "Sunbird's Invocation", "Arcane Bombardment", "Swarm Intelligence", "Shark Typhoon",
        "Tellah, Great Sage", "Manaform Hellkite", "Thor, God of Thunder", "Elminster's Simulacrum",
        "Rite of the Dragoncaller", "Etali, Primal Storm", "Trumpeting Carnosaur", "Drakuseth, Maw of Flames",
        "Mind's Dilation", "Scourge of the Throne", "Court of Ire",
        "Karn's Temporal Sundering", "Alrund's Epiphany", "Temporal Mastery", "Nexus of Fate", "One with the Multiverse"]
RANK = {c: 60 - i for i, c in enumerate(BEST)}
RANK["Twinflame Travelers"] = 45
COPYABLE = {"Sunbird's Invocation", "Swarm Intelligence", "Shark Typhoon", "Struggle for Project Purity"}   # enchantments that stack

DIG_FLOOR = 20
DUAL_MAGE = "Dualcaster Mage"
STEP = "Step Through"
SAKASHIMA, KINDLE = "Sakashima of a Thousand Faces", "Kindle the Inner Flame"
HASTE = {"Twinflame": (1, 0, 1), "Heat Shimmer": (2, 0, 1), "Electroduplicate": (2, 0, 1), KINDLE: (3, 0, 1)}     # copy spells that give haste
FLASHBACK = {"Electroduplicate": (2, 0, 2)}
# what a tutor looks for when it isn't completing the Dualcaster kill
FIND = {"Omniscience": 10, "Expropriate": 9, "Caldera Pyremaw": 8, "Aminatou's Augury": 7, "Improvisation Capstone": 6.5,
        "Apex of Power": 6, "Prismari, the Inspiration": 6, "Creative Technique": 5, "Sunbird's Invocation": 5,
        "Scourge of the Throne": 5, "Manaform Hellkite": 4.5, "Jeska's Will": 4, "Insurrection": 3}


def parse(cost):
    g = u = r = 0
    for s in re.findall(r"\{([^}]+)\}", cost or ""):
        if s.isdigit(): g += int(s)
        elif s == "U": u += 1
        elif s == "R": r += 1
        elif s != "X": g += 1
    return g, u, r


class Fair(A.Game):
    P, NOCOMBO, WALL, KEEP, KEEP_FROM = 0.0, False, 0.0, 0, 99
    SHIELD = {"Force of Will": (0, 0, 0), "Fierce Guardianship": (0, 0, 0), "Swan Song": (0, 1, 0),
              "An Offer You Can't Refuse": (0, 1, 0), "Mana Drain": (0, 2, 0), "Counterspell": (0, 2, 0),
              "Arcane Denial": (1, 1, 0), "Long River's Pull": (0, 2, 0), "Deflecting Swat": (0, 0, 0), "Commandeer": (0, 0, 0), "Flare of Denial": (1, 2, 0),
              "Transcendent Dragon": (4, 2, 0)}

    def __init__(self, lib, rng, hold=0):
        super().__init__(lib, rng, hold)
        self.off = self.NOCOMBO; self.rolled = False; self.now = None; self.copying = False; self.jewel = False; self.walk = {}
        self.life = [40, 40, 40]; self.board = []; self.eng = []; self.grow = []
        self.decap = None; self.mv_cast = 0; self.nspell = 0; self.copy_next = 0; self.burden = 0
        self.since = {}; self.first_is = False; self.exiled = []; self.depth = 0; self.stolen = 0; self.cerb = []; self.pend = []
        self.lost = None; self.raided = False; self.saka = 0

    def draw(self, k=1, must=False):
        if must and len(self.lib) < k: self.lost = self.lost or self.T
        super().draw(k if must else max(0, min(k, len(self.lib) - DIG_FLOOR)))

    # -- Dualcaster Mage and the tutors ------------------------------------------
    def copy_spell(self): return any(c in self.hand for c in HASTE) or any(c in self.yard for c in FLASHBACK)

    def dualcast(self):
        """Cast a copy spell on any creature, flash in Dualcaster in response. True if it was tried."""
        if DUAL_MAGE not in self.hand or not (self.ash or self.board): return False
        opts = [(HASTE[c], c, self.hand) for c in HASTE if c in self.hand] + [(FLASHBACK[c], c, self.yard) for c in FLASHBACK if c in self.yard]
        help_ = lambda c: self.s if c == KINDLE else 0               # mana value 4: Ashling's mana pays
        for (g, u, r), c, zone in sorted(opts, key=lambda o: sum(o[0]) - help_(o[1])):
            red = min(help_(c), r); free = min(help_(c) - red, g)     # she makes red for it; Dualcaster needs real mana
            res = A.pay(self.pool, 0, g - free + 1, u, r - red + 2, 0)
            if not res or self.T >= self.KEEP_FROM and sum(res[0]) < self.KEEP: continue
            self.pool = res[0]
            self.s -= red + free
            zone.remove(c); self.hand.remove(DUAL_MAGE)
            if not self.answered(): self.life = [0, 0, 0]; self.decap = self.decap or self.T; self.via = "combo"
            return True
        return False

    def copy_ashling(self):
        """Sakashima enters as a second Rimebound (her legend rule text makes that legal)."""
        if SAKASHIMA not in self.hand or self.ash != 2 or self.T > 4 and DUAL_MAGE in self.hand and self.copy_spell(): return False
        if not self.cast(3, 1, 0, 4): return False
        self.hand.remove(SAKASHIMA); self.saka += 1; self.four(); self.board.append([1, 0, 0, 0]); self.power += 2
        return True

    def tutor_now(self):
        """A three-mana tutor waits while there is a four-drop to cast on the curve."""
        return self.T > 3 or not any(A.MV.get(c, 0) == 4 for c in self.hand)

    def cycle_step(self):
        """Step Through: pay {2} and discard it to find Dualcaster, the Wizard that wins."""
        if STEP not in self.hand or DUAL_MAGE not in self.lib or not self.ash or self.T < 3: return False
        res = A.pay(self.pool, 0, 2, 0, 0, 0)
        if not res or self.T >= self.KEEP_FROM and sum(res[0]) < self.KEEP: return False
        self.pool = res[0]; self.hand.remove(STEP); self.yard.append(STEP)
        self.lib.remove(DUAL_MAGE); self.hand.append(DUAL_MAGE); self.shuffle()
        return True

    def fetch(self, spells_only):
        ok = [c for c in set(self.lib) if not spells_only or self.instant(c)]
        x = None
        if DUAL_MAGE in self.hand and not self.copy_spell(): x = next((c for c in HASTE if c in ok), None)
        elif self.copy_spell() and DUAL_MAGE in ok: x = DUAL_MAGE
        elif self.copy_spell() and DUAL_MAGE in self.lib and STEP in ok: x = STEP
        if not x:
            x = max((c for c in ok if c in FIND and c not in self.eng and c not in self.hand),
                    key=lambda c: (FIND[c] - 2 * max(0, A.MV.get(c, 0) - self.power - 1), c), default=None)
        if x: self.lib.remove(x); self.hand.append(x)
        self.shuffle()

    def tutor(self, c):
        if c != "Solve the Equation": return super().tutor(c)
        self.fetch(True); self.yard.append(c)

    def want(self, c):
        if c == DUAL_MAGE: return 70 if self.copy_spell() else 47
        if c in HASTE: return 70 if DUAL_MAGE in self.hand else (10 if any(x in self.hand for x in HASTE if x != c) else 44)
        if c == "Solve the Equation": return 55
        if c == STEP: return 66 if self.copy_spell() and DUAL_MAGE in self.lib else 45
        if c == SAKASHIMA: return 66 if len(self.lands) < 6 else 34
        if c in RAMP and A.MV.get(c, 9) <= 5: return 66 if len(self.lands) < 6 else 34
        if c in MDFC2: return 80 if len(self.lands) + sum(x in A.LANDS for x in self.hand) < 4 else 40
        if c in FX: return (46 if self.power >= A.MV.get(c, 0) - 1 else 26) + RANK.get(c, 0) / 10
        return super().want(c)

    # -- the table fights back ------------------------------------------------
    def answered(self):
        """An opponent answers with chance P, unless a counterspell in hand stops it."""
        if self.T < 4 or self.rng.random() >= self.P: return False
        for c, (g, u, r) in self.SHIELD.items():
            if c not in self.hand: continue
            if c in ("Fierce Guardianship", "Deflecting Swat") and not self.ash: continue
            if c == "Force of Will" and sum(x in A.BLUE for x in self.hand) < 2: continue
            if c == "Commandeer" and sum(x in A.BLUE for x in self.hand) < 3: continue
            res = A.pay(self.pool, 0, g, u, r, 0)
            if not res and c == "Flare of Denial" and self.ash == 2:       # flipped Ashling is blue: sacrifice her
                self.hand.remove(c); self.yard.append(c); self.ash = self.saka = self.s = 0; self.tax += 2; return False
            if res:
                self.pool = res[0]; self.hand.remove(c)
                if c == "Transcendent Dragon": self.board.append([4, 1, 0, 0]); return False
                self.yard.append(c)
                for _ in range({"Force of Will": 1, "Commandeer": 2}.get(c, 0)): self.hand.remove(min((x for x in self.hand if x in A.BLUE), key=self.want))
                return False
        return True

    def can_win(self):
        if self.off or not super().can_win(): return False
        if not self.answered(): return True
        self.pool = (0, 0, 0, 0); self.s = 0               # the attempt is spent
        if self.rng.random() < 0.5: self.off = True
        sw = [c for c in self.hand if c in A.DOUBLE or c in A.SINGLE or c == A.LUKKA]
        if sw: self.hand.remove(sw[0]); self.yard.append(sw[0])
        elif self.staff: self.staff = False
        else: self.off = True
        return False

    def upkeep_answers(self):
        """Removal and sweepers between your turns. Mana left open last turn is not modelled."""
        if self.answered():
            if self.bf: self.off = True; self.bf = set()
            else:
                e = max(self.eng, key=lambda x: RANK.get(x, 1), default=None)
                b = max(self.board, key=lambda x: x[0], default=None)
                if e and (RANK.get(e, 1) > 30 or not b or b[0] < 5):
                    self.eng.remove(e)
                    if e in CRE:
                        k = next((x for x in self.board if x[0] == POWER.get(e, 0)), None)
                        if k: self.board.remove(k)
                elif b: self.board.remove(b); self.tokens = max(0, self.tokens - 1)
                elif self.ash: self.ash = self.saka = 0; self.tax += 2
        if self.T >= 4 and self.rng.random() < self.P / 4:
            self.board = []; self.eng = [e for e in self.eng if e not in CRE]; self.tokens = 0
            if self.ash: self.ash = self.saka = 0; self.tax += 2
            if self.bf: self.off = True; self.bf = set()

    # -- damage --------------------------------------------------------------
    def hit(self, n, all_=False):
        n = int(n)
        if n <= 0: return
        if all_: self.life = [x - n for x in self.life]
        else:
            while n > 0 and any(x > 0 for x in self.life):
                i = min((i for i in range(3) if self.life[i] > 0), key=lambda i: self.life[i])
                d = min(n, self.life[i]); self.life[i] -= d; n -= d
        if self.decap is None and any(x <= 0 for x in self.life): self.decap = self.T

    def dead(self): return all(x <= 0 for x in self.life)

    def tok(self, p, ev=0, haste=0, temp=0, n=1):
        for _ in range(n): self.board.append([p, ev, haste, temp])
        if not temp: self.tokens += n                      # also a body for the swap spells

    def foe(self): return min(6, 2 + self.T // 2)

    # -- casting ---------------------------------------------------------------
    def cast(self, g, u, r, mv, spell=False):
        was = (self.pool, self.s, self.spent, self.x)
        ok = super().cast(g, u, r, mv, spell)
        if ok and self.T >= self.KEEP_FROM and sum(self.pool) < self.KEEP:
            self.pool, self.s, self.spent, self.x = was; return False
        if ok and mv > 0 and not (mv == 2 and r == 1 and u == 0 and not self.ash): self.oncast(mv, g + u + r, spell)
        return ok

    def oncast(self, mv, spent, inst):
        self.nspell += 1
        if self.T <= 5: self.mv_cast += mv
        for e in list(self.eng):
            if self.now in CRE and e in NONCREATURE: continue
            if e == "Ovika, Enigma Goliath": self.tok(1, 0, 1, 0, mv)
            elif e == "Manaform Hellkite": self.tok(spent, 1, 1, 1)
            elif e == "Shark Typhoon": self.tok(mv, 1)
            elif e == "Tellah, Great Sage":
                self.tok(1)
                if spent >= 8: self.hit(spent, True); self.eng.remove(e); self.draw(2)
                elif spent >= 4: self.draw(2)
            elif e == "Thor, God of Thunder": self.hit(mv)
            elif e == "Longshot, Rebel Bowman": self.hit(2, True)
            elif e == "Shantotto, Tactician Magician" and spent >= 4: self.draw(1)
            elif e == "Tanufel Rimespeaker" and mv >= 4: self.draw(self.doubled())
            elif e == "Jin-Gitaxias" and mv >= 3: self.draw(1)
            elif inst:
                if e == "Ral, Storm Conduit": self.hit(1)
                elif e == "Caldera Pyremaw":
                    b = next((x for x in self.board if len(x) > 4), None)
                    if b: b[0] += 1; self.hit(b[0])
                elif e in ("Archmage Emeritus", "Archmage of Runes"): self.draw(1)
                elif e == "Rite of the Dragoncaller": self.tok(5, 1)
                elif e == "Storm-Kiln Artist": self.add((D,))
                elif e == "Renegade Bull": self.bull = getattr(self, "bull", 0) + mv

    def copies(self):
        n = self.copy_next; self.copy_next = 0
        for e in self.eng:
            if e == "Swarm Intelligence": n += 1
            elif e in ("Chandra, Hope's Beacon", "Jin-Gitaxias, Progress Tyrant") and not self.first_is: n += 1
            elif e == "Prismari, the Inspiration": n += max(0, self.nspell - 1)
            elif e == "Storm of Saruman" and self.nspell == 2: n += 1
        return min(n, 6)

    def instant(self, c): return A.TYPE.get(c, "").split(" ")[-1] in ("Instant", "Sorcery") or "Instant" in A.TYPE.get(c, "") or "Sorcery" in A.TYPE.get(c, "")

    def resolve_free(self, c):
        """Cast c without paying (nested free casts stop after six levels)."""
        if self.depth > 6: self.yard.append(c); return False
        self.depth += 1
        self.now = c; self.oncast(A.MV.get(c, 0), 0, self.instant(c)); self.now = None
        w = self.go(c)
        self.depth -= 1
        return w

    def go(self, c):
        """Resolve c, with copies if it is an instant or sorcery."""
        n = self.copies() if self.instant(c) else 0
        bom = "Arcane Bombardment" in self.eng and self.instant(c) and not self.first_is
        if self.instant(c): self.first_is = True
        w = False
        for i in range(n + 1):
            self.copying = i > 0
            if c in FX: self.effect(c)
            elif c in XSPELL or c in A.FINISH: pass
            elif i == 0 or c in A.BIG or c in A.TREASURE4 or c in A.DIG:
                w = super().resolve_free(c) or w
        self.copying = False
        if c in FX and self.instant(c) and c not in ("Karn's Temporal Sundering", "Mnemonic Deluge", "Spelltwine",
                                                      "Volcanic Vision", "Temporal Mastery", "Alrund's Epiphany"):
            self.yard.append(c)
        if bom:
            y = [x for x in self.yard if self.instant(x)]
            if y:
                x = self.rng.choice(y); self.yard.remove(x); self.exiled.append(x)
            for x in list(self.exiled)[:5]: w = self.again(x) or w
        return w

    def again(self, c):
        """Cast a copy of c for free; the card itself goes nowhere."""
        if self.depth > 6: return False
        n = len(self.yard); w = self.resolve_free(c)
        if c in self.yard[n:]: self.yard.remove(c)
        return w

    def cascade(self, cap):
        out = []
        while self.lib:
            x = self.lib.pop()
            if x in A.LANDS or A.MV.get(x, 0) > cap: out.append(x); continue
            self.lib[0:0] = out
            return x
        self.lib[0:0] = out; return None

    def spin(self, cap):
        x = self.cascade(cap)
        if x is None: return 0
        if x in (A.DRAKE, A.EYE) or x in A.DOUBLE: self.hand.append(x)      # discover may put it in hand
        else: self.resolve_free(x)
        return A.MV.get(x, 0)

    def best_yard(self, cap=99):
        y = [x for x in self.yard if self.instant(x) and A.MV.get(x, 0) <= cap and (x in FX or x in A.BIG)]
        return max(y, key=lambda x: (RANK.get(x, 0), A.MV.get(x, 0)), default=None)

    def steal_board(self, n, p=None):
        self.tok(p or self.foe(), 0, 0, 0, n)

    def add_ramp(self, c):
        kinds, tapped = RAMP[c]
        self.rocks += kinds; self.power += len(kinds)
        if not tapped: self.add(kinds)
        if c in GROW: self.grow.append(GROW[c])

    def effect(self, c):
        T = self.T
        if A.MV.get(c, 0) >= 6: self.m.setdefault("big", T)
        if c in RAMP: self.add_ramp(c); self.jewel = self.jewel or c == "Coveted Jewel"
        if c in ENGINE: self.eng.append(c)
        if c in WALKER: self.walk[c] = [T, True]           # turn cast, still making mana
        if c in CRE or c == "The Regalia":
            b = [POWER.get(c, 0), 1 if c in EVADE else 0, 0, 0]
            if c == "Caldera Pyremaw": b.append("pyre")
            self.board.append(b)
        if c in STEAL: self.steal_board(STEAL[c], 2 if c in ("Tempted by the Oriq", "Subjugate the Hobbits") else None)
        if c in DRAWN: self.draw(DRAWN[c])
        if c in TURN: self.extra = min(2, self.extra + 1)
        if c == "Alrund's Epiphany": self.tok(1, 1, 0, 0, 2)
        elif c == "Galazeth Prismari": self.add((D,))
        elif c == "Intellectual Offering":                  # untaps rocks: only the tapped ones gain
            left = list(self.pool); out = []
            for k in self.rocks[:8]:
                if left[k] > 0: left[k] -= 1
                else: out.append(k)
            self.add(out)
        elif c == "Prophetic Bolt": self.hit(4)
        elif c == "Chandra, Hope's Beacon": self.add((D, D)); self.rocks += (D, D); self.power += 2
        elif c == "Ashling's Command": self.draw(2); self.add((D, D)); self.t_made += 2
        elif c == "Inspired Tinkering": self.draw(3); self.add((D,) * 3); self.t_made += 3
        elif c == "Abstract Performance":
            seen = [self.lib.pop() for _ in range(min(4, len(self.lib)))]
            s = [x for x in seen if x not in A.LANDS]
            x = max(s, key=lambda z: (RANK.get(z, 0), A.MV.get(z, 0)), default=None)
            self.hand += [z for z in seen if z is not x]
            if x: self.resolve_free(x)
        elif c == "Sea Gate Restoration": self.draw(len(self.hand) + 1)
        elif c == "Will of the Temur":
            self.tok(4, 1); self.draw(max([4] + [A.MV.get(e, 0) for e in self.eng]))
            if any(k for k in self.rocks): self.rocks += [C, C]
        elif c == "Trumpeting Carnosaur": self.spin(5)
        elif c == "Combustible Gearhulk": self.draw(3)
        elif c == "Dance with Calamity": self.spin(13); self.spin(6)
        elif c in ("Volcanic Vision", "Sorceress's Schemes", "Pinnacle Monk", "Archaeomancer"):
            x = self.best_yard()
            if x: self.yard.remove(x); self.hand.append(x)
            if c == "Sorceress's Schemes": self.add((R,))
        elif c == "Baral's Expertise":
            h = [x for x in self.hand if x not in A.LANDS and A.MV.get(x, 0) <= 4 and (x in RAMP or x in A.ROCKS or x in FX or x in A.TREASURE4)]
            if h: x = max(h, key=lambda z: A.MV.get(z, 0)); self.hand.remove(x); self.resolve_free(x)
        elif c == "Creative Technique": self.spin(99); self.spin(99)
        elif c == "Volcanic Torrent": self.spin(4)
        elif c == "Breaching Dragonstorm": self.spin(8)
        elif c == "Hit the Mother Lode": k = max(0, 10 - self.spin(10)); self.treasure_late = getattr(self, "treasure_late", 0) + k
        elif c == "Call Forth the Tempest": self.spin(7); self.spin(7)
        elif c in ("Mnemonic Deluge", "Impulsivity", "Spelltwine", "Summon: Esper Valigarmanda"):
            x = self.best_yard()
            if x:
                self.yard.remove(x)
                for _ in range(3 if c == "Mnemonic Deluge" else 1): self.again(x)
        elif c == "Apex of Power": self.draw(7); self.add((D,) * 10) if self.depth == 0 and not self.copying else None
        elif c == "Soulfire Eruption": self.draw(5); self.hit(4, True)
        elif c == "Furygale Flocking": self.hit(6, True)
        elif c == "Magma Opus": self.hit(4); self.tok(4); self.draw(2)
        elif c == "Visionary's Dance": self.tok(3, 1, 0, 0, 2)
        elif c == "Commence the Endgame": self.draw(2); self.tok(len(self.hand))
        elif c == "Rapturous Moment": self.draw(3); self.discard(2); self.add((U, U, R, R, R))
        elif c == "Mana Geyser": self.add((R,) * (3 * max(1, min(6, T - 2))))
        elif c == "Jeska's Will": self.add((R,) * 5); self.draw(3)       # a five-card hand, both modes
        elif c == "Inner Fire": self.add((R,) * len(self.hand))
        elif c == "Maximum Carnage": self.pend.append((T + 1, "mana")); self.pend.append((T + 2, "dmg"))
        elif c in ("Relm's Sketching", "Flash Photography", "Clever Impersonator", "Rite of Replication"):
            e = [x for x in self.eng if x in CRE and x in RANK and "Legendary" not in A.TYPE.get(x, "")]   # legend rule
            if c == "Flash Photography": e += [x for x in self.eng if x in COPYABLE]
            if c != "Rite of Replication" and self.jewel:            # Coveted Jewel: three cards and three mana
                self.rocks += [D, D, D]; self.power += 3; self.draw(3); self.add((D, D, D))
            elif c != "Rite of Replication" and self.rocks.count(C) >= 3 and self.power < 12:
                self.rocks += [C, C, C]; self.power += 3
                if c != "Clever Impersonator": self.add((C, C, C))
            elif e and c != "Clever Impersonator":
                x = max(e, key=lambda z: RANK.get(z, 0)); self.eng.append(x)
                if x in CRE: self.tok(POWER.get(x, 0), x in EVADE)
            else: self.steal_board(1)
        elif c == "Curse-Marred Demon":
            self.fetch(False)
            if self.hand: self.yard.append(self.hand.pop(self.rng.randrange(len(self.hand))))
        elif c == "Insurrection" and not self.raided: self.raided = True; self.hit(3 * (T - 1) + sum(b[0] for b in self.board if not b[2]))
        elif c == "Summon: G.F. Cerberus": self.cerb += [(T + 1, 1), (T + 2, 2)]

    def big(self, c):
        if c == "Improvisation Capstone" and self.capstone: self.oncast(7, 0, True)
        if c == "Magma Opus": self.m.setdefault("big", self.T); self.effect(c); self.yard.append(c); return False
        if c == "Insurrection": self.m.setdefault("big", self.T); self.effect(c); self.yard.append(c); return False
        if c == "Expropriate": self.steal_board(3)
        return super().big(c)

    # -- policy ------------------------------------------------------------------
    def mine(self, c, free=False):
        self.hand.remove(c)
        A_ = A.MV.get(c, 0)
        if A_ == 4 and not free: self.four()
        hand_cast = self.eng.count("Sunbird's Invocation")
        if free: self.now = c; self.oncast(A_, 0, self.instant(c)); self.now = None
        if A_ >= 5 and not self.rolled:
            self.rolled = True                              # one roll a turn, on the first such spell
            if self.answered(): self.yard.append(c); return False
        w = self.go(c)
        for _ in range(hand_cast if A_ else 0):
            seen = [self.lib.pop() for _ in range(min(A_, len(self.lib)))]
            s = [x for x in seen if x not in A.LANDS and A.MV.get(x, 0) <= A_]
            x = max(s, key=lambda z: (RANK.get(z, 0), A.MV.get(z, 0)), default=None)
            self.lib[0:0] = [z for z in seen if z is not x]
            if x: w = self.resolve_free(x) or w
        return w

    def castable(self, c):
        g, u, r = COST[c]
        if c == "Furygale Flocking": g = max(0, g - sum(self.instant(x) for x in self.yard))
        if c == "Treasure Cruise": g = max(0, g - len(self.yard))
        self.now = c; ok = self.cast(g, u, r, A.MV[c], spell=self.instant(c)); self.now = None
        return ok

    def finish(self):
        """X spells: only when they kill someone, or with mana to burn."""
        H = self.hand; m = sum(self.pool) + self.s
        lo = min((x for x in self.life if x > 0), default=0); alive = [x for x in self.life if x > 0]
        if "Crackle with Power" in H:
            x = (m - 2) // 3
            if x >= 1 and (5 * x >= lo or x >= 3) and self.cast(3 * x, 0, 2, 3 * x + 2, True):
                H.remove("Crackle with Power")
                for i in sorted(range(3), key=lambda i: self.life[i] if self.life[i] > 0 else 999)[:x]: self.life[i] -= 5 * x
                self.hit(0); self.decap = self.decap or (self.T if min(self.life) <= 0 else None); return True
        if "Jaya's Immolating Inferno" in H and self.ash:
            x = m - 2
            if x >= max(alive, default=99) or x >= 12:
                if self.cast(x, 0, 2, x + 2, True): H.remove("Jaya's Immolating Inferno"); self.hit(x, True); return True
        for f in ("Expansion // Explosion", "Traumatic Critique"):
            if f in H:
                b = (2, 2) if f.startswith("Exp") else (1, 1); x = m - sum(b)
                if (x >= lo or x >= 9) and self.cast(x, b[0], b[1], x + sum(b), True):
                    H.remove(f); self.hit(x); self.draw(min(x, 10) if f.startswith("Exp") else 2); return True
        return False

    def act(self):
        H, T = self.hand, self.T
        if self.dead(): return False
        if self.ash == 0 and T >= 2 or T == 1: return super().act()
        if self.copy_spell() and self.tutor_now() and self.cycle_step(): return True
        if self.finish() or self.dualcast() or self.copy_ashling(): return True
        ramp = [c for c in H if c in RAMP and A.MV.get(c, 0) <= 5]
        if self.power < 11:
            if any(c in A.ROCKS and A.ROCKS[c][3] >= 4 for c in H) and super().act(): return True
            for c in sorted(ramp, key=lambda c: -len(RAMP[c][0])):
                if self.castable(c): self.mine(c); return True
        if "Jeska's Will" in H and self.ash and T >= 3 and any(A.MV.get(x, 0) >= 4 for x in H) and self.castable("Jeska's Will"):
            self.mine("Jeska's Will"); return True
        if A.MASTERY in H and (x := self.best_yard()) and A.MV.get(x, 0) >= 6 and self.cast(3, 0, 1, 4, True):
            H.remove(A.MASTERY); self.yard.remove(x); self.m.setdefault("big", T); self.m.setdefault("cheat", T); self.again(x)
            return True
        for e, tag in (("Zaffai and the Tempests", "zaf"), ("Omniscience", "omni"), ("multi", "mul")):
            if (e in self.eng or (e == "multi" and self.multi)) and (tag == "omni" or tag not in self.used):
                h = [c for c in H if (c in FX or c in A.BIG or c in A.DIG or c in A.TREASURE4) and (self.instant(c) or tag != "zaf")]
                if h:
                    self.used.add(tag); self.mine(max(h, key=lambda z: (RANK.get(z, 0), A.MV.get(z, 0))), free=True); return True
        pool = [c for c in H if (c in FX or c in A.BIG) and c not in ramp and A.MV.get(c, 0) >= 4]
        # a sweep of the opponents' creatures waits until it kills
        for c in sorted(pool, key=lambda c: (RANK.get(c, 0), A.MV.get(c, 0)), reverse=True):
            if c == "Insurrection" and 3 * (T - 1) + sum(b[0] for b in self.board if not b[2]) < min((x for x in self.life if x > 0), default=0): continue
            if c == "Mana Geyser" and not any(A.MV.get(x, 0) >= 7 for x in H): continue
            if c == "Inner Fire" and len(H) < 6: continue
            if c in ("Volcanic Vision", "Sorceress's Schemes", "Impulsivity", "Mnemonic Deluge", "Spelltwine") and not self.best_yard(): continue
            if c in MDFC2 and len(self.lands) < 5: continue
            if self.castable(c): self.mine(c); return True
        if super().act(): return True
        if "Flash Photography" in self.yard and self.cast(4, 2, 0, 4, True):       # flashback
            self.yard.remove("Flash Photography"); n = len(self.yard); self.go("Flash Photography")
            if "Flash Photography" in self.yard[n:]: self.yard.remove("Flash Photography")
            return True
        for c in [c for c in H if c in FX and A.MV.get(c, 0) < 4 or c in ramp]:
            if self.castable(c): self.mine(c); return True
        return self.cycle_step()                           # mana to spare: find her anyway

    def turn(self, T):
        if self.lost: return False
        self.T = T; self.raided = False; self.used = set(); self.nspell = 0; self.first_is = False; self.bull = 0
        self.rolled = False
        if self.P: self.upkeep_answers()
        for b in self.board: b[2] = 1                      # untapped since last turn: can attack
        for k in self.grow: self.rocks.append(k)
        self.treasure += getattr(self, "treasure_late", 0); self.treasure_late = 0; self.t_made = self.treasure
        self.copy_next = sum(n for t, n in self.cerb if t == T)
        for e in list(self.eng):
            if e in ("Struggle for Project Purity", "The Theorist, Jace Beleren"): self.draw(3, must=True)
            elif e == "Consecrated Sphinx": self.draw(0 if self.extra_now else 6)
            elif e == "The One Ring": self.burden += 1; self.draw(self.burden, must=True)
            elif e == "Skyline Despot": self.tok(5, 1); self.draw(1, must=True)
            elif e == "Mind's Dilation": self.spin(5); self.spin(5)
            elif e == "Court of Ire": self.hit(7); self.draw(1)
        for e in list(self.walk): self.walker(e)
        for t, k in self.pend:
            if t == T and k == "dmg": self.hit(5, True)
        self.free_now = "Triple Triad" in self.eng
        if self.lost or not self.lib and (T > 1 or self.extra_now): self.lost = self.lost or T; return False
        self.multi_used = True                              # One with the Multiverse is played in act()
        w = super().turn(T)
        if w: self.life = [0, 0, 0]; self.decap = self.decap or T; return True
        if self.free_now: self.pool = (0, 0, 0, 0); self.spin(99)
        # combat, after the first main phase
        p = sum(b[0] if b[1] else 0 for b in self.board if b[2]) + sum(b[0] for b in self.board if b[2] and not b[1]) // 2
        if "Renegade Bull" in self.eng and self.since.setdefault("Renegade Bull", T) < T:      # no haste
            p += self.bull; x = self.best_yard()
            if x: self.yard.remove(x); self.again(x)
        for e in [e for e in self.eng if e in ("Etali, Primal Storm", "Drakuseth, Maw of Flames", "Scourge of the Throne")]:
            if self.since.setdefault(e, T) < T:
                if e == "Etali, Primal Storm": self.spin(5); self.spin(5)
                elif e == "Drakuseth, Maw of Flames": self.hit(10)
                else: p += sum(b[0] for b in self.board if b[2] and b[1])       # second combat
        self.hit(p * (1 - self.WALL) if T >= 6 else p)
        if "Super State" in self.eng and (self.ash or self.tokens): self.hit(9, True)
        self.board = [b for b in self.board if not b[3]]
        if "Chimil, the Inner Sun" in self.eng: self.spin(5)
        if "Wondrous Crucible" in self.eng and (x := self.best_yard()): self.yard.remove(x); self.again(x)
        if self.dead(): self.via = self.via or "damage"; return True
        super().cleanup()
        return False

    def walker(self, e):
        since, mana = self.walk[e]
        gone = self.T - since >= WALKER_TURNS
        if mana and (gone or self.power >= 10 and e != "Chandra, Hope's Beacon"):
            for k in WALKER[e]:
                if k in self.rocks: self.rocks.remove(k)
            self.walk[e][1] = mana = False
        if gone:
            del self.walk[e]
            if e in self.eng: self.eng.remove(e)
        elif not mana and self.lib:
            x = self.lib[-1]
            if e == "Chandra, Chill of Compliance":        # surveil 1: keep a noncreature, nonland card
                if x not in A.LANDS and x not in CRE: self.hand.append(self.lib.pop())
                elif x in A.LANDS and len(self.lands) >= 7: self.yard.append(self.lib.pop())
            else:                                          # cast it now or two damage to each opponent
                self.lib.pop()
                if x not in A.LANDS and A.MV.get(x, 0) <= self.power / 2: self.hand.append(x)
                else: self.hit(2, True)

    def trig(self): return (1 + self.saka) * self.doubled()                # Ashling, and Sakashima copying her

    def doubled(self): return 1 + self.eng.count("Twinflame Travelers")      # Ashling and Rimespeaker are Elementals

    def cleanup(self): pass                                # hand size waits until after combat


def setup(path, swaps):
    index = A.ds.load_oracle_index(); aliases = A.ds.load_reskin_aliases()
    lib, cmd, diag = A.ds.parse_deck(path, index, aliases)
    if swaps: lib = A.slc.build_lib(lib, index, [a for a, _ in swaps], [b for _, b in swaps])
    A.MDFC.update(MDFC2); CRE.clear()
    known = {A.DRAKE, A.EYE, A.STAFF, A.LUKKA, A.MASTERY, "Rhystic Study", "Mox Amber", "Chrome Mox",
             "Springleaf Drum", "Resonating Lute", DUAL_MAGE, SAKASHIMA, STEP} | FX | XSPELL | set(HASTE)
    for nm, rec in lib:
        f = A.front(nm); A.MV[f] = int(rec["cmc"]); ty = rec.get("type_line", ""); A.TYPE[f] = ty.split(" // ")[0]
        cost, power = CARDS.get(nm) or CARDS.get(f) or ("", 0)
        COST[f] = parse(cost); POWER[f] = power
        if "U" in rec["color_identity"] and not rec["pure_land"]: A.BLUE.add(f)
        if "Land" in A.TYPE[f]:
            pm = {"Island": U, "Mountain": R, "Otawara, Soaring City": U, "Mystic Sanctuary": U, "Mistrise Village": U,
                  "Sokenzan, Crucible of Defiance": R, "Arena of Glory": R}
            A.LANDS[f] = D if f in A.DUAL else pm.get(f, C); known.add(f)
        elif "Creature" in A.TYPE[f]: CRE.add(f)
        for d in (A.ROCKS, A.TREASURE4, A.DOUBLE, A.SINGLE, A.BODY, A.TUTOR, A.DIG, A.BIG, A.FINISH, A.MDFC):
            if f in d: known.add(f)
    others = [f for f in CRE if f not in (A.DRAKE, A.EYE)]
    names = [A.front(n) for n, _ in lib]
    if any(x in A.DOUBLE or x in A.SINGLE for x in names) and others:
        raise SystemExit(f"swap spells with other creatures in the 99: {others[:5]}")
    return lib, sorted({n for n in names} - known), diag["unresolved"]


CARDS = {}


def load_cards(paths, swaps):
    """Mana cost and power, which the shared index does not carry."""
    import json, pickle, sys, tempfile
    cache = Path(tempfile.gettempdir()) / "ash_fair_cards.pkl"
    src = A.ROOT / "collection/oracle-cards.json"
    if cache.exists() and cache.stat().st_mtime > src.stat().st_mtime: return pickle.load(open(cache, "rb"))
    d = {}
    for c in json.load(open(src, encoding="utf-8")):
        if c.get("layout") in ("token", "art_series", "double_faced_token", "emblem"): continue
        f = (c.get("card_faces") or [c])[0]
        p = str(c.get("power") or f.get("power") or 0)
        v = (c.get("mana_cost") or f.get("mana_cost") or "", int(p) if p.isdigit() else 0)
        d[c["name"]] = v; d.setdefault(c["name"].split(" // ")[0], v)
    pickle.dump(d, open(cache, "wb")); return d


def run(args):
    path, swaps, hold, trials, seed, Fair.P, Fair.NOCOMBO, Fair.WALL, Fair.KEEP = args
    CARDS.update(load_cards(None, None))
    lib, blanks, un = setup(Path(path), swaps)
    rng = random.Random(seed); out = []
    for _ in range(trials):
        s = rng.random(); g = Fair(lib, random.Random(s), hold).play()
        if Fair.KEEP and g.decap:
            Fair.KEEP_FROM = g.decap; g = Fair(lib, random.Random(s), hold).play(); Fair.KEEP_FROM = 99
        out.append((g.win, g.decap, g.m, g.mv_cast, g.via, g.lost))
    return out, len(lib), blanks, un


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--deck", action="append", required=True)
    ap.add_argument("--swap", action="append", default=[], metavar="OUT>IN")
    ap.add_argument("--each", action="store_true")
    ap.add_argument("--trials", type=int, default=8000)
    ap.add_argument("--seed", type=int, default=A.SEED)
    ap.add_argument("--hold", type=int, default=0)
    ap.add_argument("--blanks", action="store_true")
    ap.add_argument("--answers", type=float, default=0.0, metavar="P")
    ap.add_argument("--no-combo", action="store_true")
    ap.add_argument("--wall", type=float, default=0.0, metavar="X")
    ap.add_argument("--keep", type=int, default=0, metavar="N")
    a = ap.parse_args()
    sw = [tuple(x.strip() for x in s.split(">")) for s in a.swap]
    load_cards(None, None)
    arms = []
    for d in a.deck:
        arms.append((Path(d).stem, d, () if a.each else tuple(sw)))
        if a.each: arms += [(f"  {o} -> {i}", d, ((o, i),)) for o, i in sw]
    parts = 4
    jobs = [(d, s, a.hold, a.trials // parts, a.seed + 1000 * k, a.answers, a.no_combo, a.wall, a.keep) for _, d, s in arms for k in range(parts)]
    with ProcessPoolExecutor(max_workers=min(8, os.cpu_count() or 4)) as ex: res = list(ex.map(run, jobs))
    show = [4, 5, 6, 7, 8, 9, 10, 12]
    print(f"{'':44s} table-kill % by " + "".join(f"T{t:<4d}" for t in show) + "| med table/decap | 4-drop T3 · 7+mana T4 · 6+drop T5 · MV5 | combo/dmg")
    for i, (lab, _, _) in enumerate(arms):
        ch = res[i * parts:(i + 1) * parts]; out = [x for c in ch for x in c[0]]; N = len(out)
        w = [x[0] or 99 for x in out]; dc = [x[1] or 99 for x in out]
        pc = lambda f: 100 * sum(map(f, out)) / N
        med = lambda v: (lambda m: f"T{m}" if m < 99 else ">12")(statistics.median_low(v))
        print(f"{lab[:58]:58s} " + "".join(f"{100 * sum(x <= t for x in w) / N:<5.0f}" for t in show)
              + f"| {med(w)}/{med(dc)} | {pc(lambda x: x[2].get('four', 99) <= 3 or (x[0] or 99) <= 3):.0f} · {pc(lambda x: x[2].get('mana4', 0) >= 7):.0f} · "
              f"{pc(lambda x: x[2].get('big', 99) <= 5 or (x[0] or 99) <= 5):.0f} · {sum(x[3] for x in out) / N:.1f} | "
              f"{pc(lambda x: bool(x[0]) and x[4] != 'damage'):.0f}/{pc(lambda x: x[4] == 'damage'):.0f} | decked {pc(lambda x: bool(x[5]) and not x[0]):.0f}" + (f"  ({ch[0][1]}+1)" if ch[0][1] != 99 else "") + (f" UNRESOLVED {ch[0][3]}" if ch[0][3] else ""))
        if a.blanks: print("     blanks:", ", ".join(ch[0][2]))


if __name__ == "__main__":
    main()

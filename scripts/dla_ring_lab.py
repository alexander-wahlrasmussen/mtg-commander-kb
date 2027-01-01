#!/usr/bin/env python3
"""dla_ring_lab.py — The Dark Lord's Army (Sauron) KILL-TURN lab: the deck's clock, and a comparison of builds.

--mode clock gives the deck's own clock on its pinned list, twice: without blockers (what every other deck's
lab measures, so this is the row pod_gauntlet harvests) and against normal blockers (the realistic one).
Without --mode it compares the lists given with --deck / --swap.

It replaced dla_clock_lab.py (removed 2026-12-21, when the drain build was retired). That lab modelled drains + an always-unblocked Army. It leaves out what
Sauron's own text is built around: Army connects -> the Ring tempts you -> discard your hand,
draw four. So it cannot tell a drain build from an Army/Ring build. This lab can. It adds:
  * The Ring: tempt count, level 2 loot, level 4 (each opponent loses 3 when the bearer connects).
  * Sauron's discard-and-draw on EVERY tempt, plus the cards paid by it (Monument to Endurance,
    Archfiend of Ifnir, Lazotep Chancellor).
  * Blockers. Opponents build boards and chump the biggest legal attacker, so evasion/trample
    matter. --block 0 is the old goldfish; 0.4 is the default; 0.6 is a creature-heavy pod.
  * Sauron and the other creatures attack too; summoning sickness is respected (the old lab
    attacked with counters amassed the same turn it cast Sauron, about a turn optimistic).
  * Counter payoffs: Mauhur (+1 per amass), All Will Be One (counters -> that much damage).
  * --counter: the first Sauron is countered.
  * --wipe T: a board wipe during the opponents' cycle after turn T (Sauron recast at +2).

Opponent activity is an ASSUMPTION, as in the old lab: --spells per cycle (default 6, the MID pod)
and --draws per cycle (default 4), scaled down as players die.

Card texts verified against collection/oracle-cards.json 2026-12-21.

  * The Army as sacrifice fodder: with a free outlet and a payoff, each opponent spell is another
    death (drain, Treasure, card); The Ozolith saves the counters. --sac sets when that beats growing.
  * Haakon (recasts Nazgul from the graveyard), Displacer Kitten, Terror of the Peaks, Living Death.

  * Coloured pips and lands that enter tapped. Every coloured pip paid in a turn needs its own source,
    so colourless rocks only help with generic costs.

CORRECTED 2026-12-21 after an audit. The first version (a) saw the blocks before choosing whom to
attack, (b) ignored colours and tapped lands, (c) let Ringsight find colourless cards, (d) cast
Diabolic Intent without a sacrifice, (e) used The Black Gate on any player, not only one with the
most life, (f) gave a new Nazgul every counter from earlier tempts, (g) gave Zombie Armies the Orc
payoffs. (a) was worth up to 11 points at a clock mark and (b) up to 5; the rest 0-2 each. Numbers from before
that date (decap T8 77%, table T9 56% for The Nine) are void.

TUNING PASS 2026-12-21 (cards added to the model): Wonder (flying from the graveyard with an Island),
Hexing Squelcher (our spells can't be countered), Proft's Eidetic Memory, Bone Miser, Currency
Converter, Horn of the Mark, Palantir of Orthanc (first trigger = damage, later ones = a card), Key to
the Side-Door, Professional Face-Breaker, Relic of Legends (+1 mana the turn Sauron lands), Lightning
Greaves / Swiftfoot Boots (haste for Sauron or a fresh Army). Rocks that enter tapped now do.

EQUIPMENT PASS 2026-12-22 (the Proft's slot): Mask of Memory, Wizard's Staff (on Sauron: his triggers happen
twice), Scytheclaw, Aggravated Assault, and a Cloak or Shadowspear the Army does not need goes on Sauron.
Lifelink, prowess and the Germ token are left out. By default equip costs are paid from leftover mana; --gear pays them first.

PRESSURE OPTIONS: --hold N keeps N mana unspent each turn once Sauron is out; --home attacks with
only the Army and Orcish Siegemaster; dla_resilience_lab.py adds removal, wipes and a mixed pod.
--race turns each decap curve into P(that opponent is dead before they win), via pod_gauntlet.

OMITTED (every list): opponents racing or attacking us, life we pay, creature deaths in combat,
spot removal (see dla_resilience_lab), artifact/land tutors, Skullclamp.
Relative differences between lists are the output; treat absolute turns as roughly +/-1.

Usage:
  python scripts/dla_ring_lab.py --mode clock
  python scripts/dla_ring_lab.py --deck the-dark-lords-army
  python scripts/dla_ring_lab.py --deck A --deck B --block 0 0.4 0.6 --wipe 0 6
  python scripts/dla_ring_lab.py --deck A --swap "Gray Merchant of Asphodel>All Will Be One"
"""
import argparse
import importlib.util
import os
import random
import json
import re
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

ROOT = Path(__file__).parent.parent
_spec = importlib.util.spec_from_file_location("speed_lab_core", Path(__file__).parent / "speed_lab_core.py")
slc = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(slc)
ds = slc.ds

SEED, TURNS, SHOW = 20261221, 14, [5, 6, 7, 8, 9, 10, 12]
CMDR = "Sauron, the Dark Lord"
DECK = ROOT / "decks" / "the-dark-lords-army-20261222.txt"
GRID, CHUNKS = [5, 6, 7, 8, 9, 10, 12, 14], 8

ROCKS = {"Sol Ring": (1, 2), "Arcane Signet": (2, 1), "Talisman of Dominance": (2, 1),
         "Talisman of Creativity": (2, 1), "Talisman of Indulgence": (2, 1), "Fellwar Stone": (2, 1),
         "Dimir Signet": (2, 1), "Izzet Signet": (2, 1), "Rakdos Signet": (2, 1),
         "Thought Vessel": (2, 1), "Mind Stone": (2, 1), "Commander's Sphere": (3, 1),
         "Chromatic Lantern": (3, 1), "Relic of Sauron": (4, 2), "Coalition Relic": (3, 1),
         "Worn Powerstone": (3, 2), "Liquimetal Torque": (2, 1), "Cursed Mirror": (3, 1),
         "The Soul Stone": (2, 1), "Crowded Crypt": (3, 1), "Relic of Legends": (3, 1),
         "Coldsteel Heart": (2, 1), "Fractured Powerstone": (2, 1), "Prismatic Lens": (2, 1), "Thran Dynamo": (4, 3),
         "Ornithopter of Paradise": (2, 1), "The Irencrag": (2, 1)}
TAPPED_ROCKS = {"Coldsteel Heart", "Worn Powerstone", "Ornithopter of Paradise"}   # the Ornithopter is summoning sick
ONE_SHOT = {"Lotus Petal": (0, 1), "Dark Ritual": (1, 3), "Jeska's Will": (3, 5)}

# permanent evasion: name -> (cast cost, attach cost, kind)
EVASION = {"Whispersilk Cloak": (3, 2, "unblock"), "My Precious": (3, 2, "unblock"),
           "Bilbo's Ring": (3, 4, "unblock"), "Brotherhood Regalia": (2, 1, "unblock"),
           "Trailblazer's Boots": (2, 2, "unblock"), "Cover of Darkness": (2, 0, "fear"),
           "Mask of Riddles": (2, 2, "fear"), "Gleaming Overseer": (3, 0, "menace"),
           "Eternal Skylord": (5, 0, "flying"), "Shadowspear": (1, 2, "trample"),
           "The Reaver Cleaver": (3, 3, "trample")}
# equipment that pays when the Army connects, not evasion: name -> attach cost
GEAR = {"Mask of Memory": 1, "Scytheclaw": 3}
ATTACH = {**{k: v[1] for k, v in EVASION.items()}, **GEAR}
# per-turn evasion: name -> (total mana incl. the land itself, kind)
ACTIVATED = {"Shizo, Death's Storehouse": (2, "fear"), "The Black Gate": (3, "unblock"),
             "Rogue's Passage": (5, "unblock")}
DRAW = {"Night's Whisper": 2, "Ponder": 1, "Preordain": 1, "Brainstorm": 1, "Sauron's Ransom": 2,
        "Birthday Escape": 1, "Deadly Dispute": 2, "Rage into the Valley": 1}
TEMPTS = {"Nazgûl", "Uruk-hai Berserker", "Claim the Precious", "Ringsight", "Sauron's Ransom",
          "Inherited Envelope", "Birthday Escape"}
AMASS_CAST = {"March from the Black Gate": 1, "Orcish Bowmasters": 1, "Goblin Plate Mail": 1,
              "Tidings of War": 1, "Grishnákh, Brash Instigator": 2, "Gleaming Overseer": 1,
              "Eternal Skylord": 2, "Sauron, Lord of the Rings": 5, "Mindless Conscription": 3,
              "Dunland Crebain": 2, "Rage into the Valley": 2}
REANIMATE = {"Reanimate": 1, "Animate Dead": 1, "Necromancy": 1, "Victimize": 2, "Dread Return": 1,
             "Unearth": 1, "Afterlife from the Loam": 1}
# Army-as-fodder engine. Every opponent spell under Sauron makes or grows an Army; with an outlet it
# is sacrificed and the next spell makes a new one. EACH = 1 life from every opponent per death,
# FOCUS = 1 to one opponent per death. Mirkwood Bats is separate (creating AND sacrificing any token).
OUTLETS = ["Goblin Bombardment", "Warren Soultrader", "Yawgmoth, Thran Physician", "Viscera Seer",
           "Carrion Feeder", "Altar of Dementia", "Yahenni, Undying Partisan", "Spawning Pit",
           "Phyrexian Altar", "Razaketh, the Foulblooded"]
EACH = ["Nadier's Nightblade", "Zulaport Cutthroat", "The Meathook Massacre", "Funeral Room",
        "Bastion of Remembrance", "Vindictive Vampire"]
# "creature OR ARTIFACT put into a graveyard": cracked Treasures count too
EACH_ART = ["Marionette Apprentice", "Agent of the Iron Throne"]
FOCUS = ["Sephiroth, Fabled SOLDIER", "Blood Artist", "Mayhem Devil", "Vengeful Bloodwitch", "Al Bhed Salvagers"]
TUTORS = {"Demonic Tutor", "Diabolic Intent", "Ringsight", "Vampiric Tutor"}
WRAITHS = {"Nazgûl", "Witch-king of Angmar"}
UBR = frozenset("UBR")
NEEDS_SAC = {"Diabolic Intent", "Victimize"}         # sacrifice a creature: a small one, or an Army of 1-2
KEEP = {"Sheoldred, the Apocalypse", "Archfiend of Ifnir", "Saruman, the White Hand"}   # never sacrificed
# held for the opponents, never spent by the goldfish
REACTIVE = {"Counterspell", "It'll Quench Ya!", "Swan Song", "Mana Drain", "Force of Negation",
            "Deflecting Swat", "Fierce Guardianship", "Saruman's Trickery", "Cyclonic Rift", "Deadly Rollick",
            "Chaos Warp", "Go for the Throat", "Feed the Swarm", "Blasphemous Act", "Toxic Deluge",
            "Nihil Spellbomb", "Lazotep Plating", "Orcish Medicine", "Propaganda", "Skullclamp", "An Offer You Can't Refuse",
            "Arcane Denial", "Wonder", "Faithless Looting", "Mithril Coat", "Pact of Negation",
            "Dismember", "Damnation", "Strix Serenade", "Soothing of Sméagol", "Withering Torment",
            "Soul Shatter", "Blasphemous Edict", "Sink into Stupor", "Snapcaster Mage", "Solve the Equation",
            "Spiteful Banditry", "Expedition Map", "World Map"}
HASTE = {"Lightning Greaves": 0, "Swiftfoot Boots": 1}      # name -> equip cost
PRIO = {"Mask of Memory": 81, "Wizard's Staff": 81, "Scytheclaw": 70, "Aggravated Assault": 70, "Hexing Squelcher": 93, "Proft's Eidetic Memory": 88, "Bone Miser": 75, "Currency Converter": 82, "Horn of the Mark": 71,
        "Palantír of Orthanc": 80, "Key to the Side-Door": 77, "Professional Face-Breaker": 72, "Lightning Greaves": 63,
        "Swiftfoot Boots": 63, "Mauhúr, Uruk-hai Captain": 60, "Nazgûl": 88, "Call of the Ring": 86, "The One Ring": 92,
        "Black Market Connections": 80, "Monument to Endurance": 84, "Saruman, the White Hand": 78,
        "All Will Be One": 76, "Orcish Siegemaster": 74, "Archfiend of Ifnir": 72,
        "Sheoldred, the Apocalypse": 75, "Orcish Bowmasters": 65, "Sauron, Lord of the Rings": 82,
        "Berserkers' Onslaught": 70, "Underworld Dreams": 62, "Wound Reflection": 68,
        "Gray Merchant of Asphodel": 66, "March from the Black Gate": 58, "Dreadhorde Invasion": 79, "Mindless Conscription": 87, "Dunland Crebain": 57,
        "The Great Goblin": 87, "Mirkwood Bats": 85, "Pitiless Plunderer": 83, "Nadier's Nightblade": 82,
        "Zulaport Cutthroat": 84, "Goblin Bombardment": 84, "Warren Soultrader": 84, "Viscera Seer": 83,
        "Carrion Feeder": 83, "Altar of Dementia": 79, "Yawgmoth, Thran Physician": 84,
        "Yahenni, Undying Partisan": 78, "Funeral Room": 82, "The Meathook Massacre": 81, "Mayhem Devil": 77,
        "Marionette Apprentice": 84, "Agent of the Iron Throne": 84, "Bastion of Remembrance": 83, "Sephiroth, Fabled SOLDIER": 79, "Haakon, Stromgald Scourge": 91, "The Ozolith": 64,
        "Displacer Kitten": 79, "Heartless Summoning": 89, "Rhystic Study": 85, "Mystic Remora": 86,
        "Smaug, Wicked Worm": 73, "Terror of the Peaks": 77, "Griselbrand": 90, "Razaketh, the Foulblooded": 79}
WISH = ["The Reaver Cleaver", "All Will Be One", "Monument to Endurance", "Orcish Siegemaster",
        "Berserkers' Onslaught", "Sheoldred, the Apocalypse", "Saruman, the White Hand",
        "Wound Reflection", "Mauhúr, Uruk-hai Captain", "Call of the Ring"]
EVADE_WISH = ["Brotherhood Regalia", "Whispersilk Cloak", "My Precious", "Trailblazer's Boots",
              "Cover of Darkness", "Bilbo's Ring"]


def land_speed(name, text):
    """How a land enters: '' untapped, 'tap' always tapped, or the condition that untaps it."""
    t = text.lower()
    if name == "Fabled Passage": return "fabled"
    if "onto the battlefield tapped" in t: return "tap"
    if not re.search(r"enters( the battlefield)? tapped", t) or "you may pay" in t or "more opponents" in t: return ""
    if "unless" not in t: return "tap"
    if "legendary creature" in t: return "legend"
    if "two or more other lands" in t: return "slow"
    if "two or fewer other lands" in t: return "fast"
    if re.search(r"unless you control an? (plains|island|swamp|mountain|forest)", t): return "check"
    return "slow"


def annotate(libs):
    """Add 'pips' (coloured mana symbols) and 'speed' (how a land enters) to every record."""
    want = {n for _, l in libs for n, _ in l}
    info = {}
    with (ROOT / "collection" / "oracle-cards.json").open(encoding="utf-8") as f:
        for c in json.load(f):
            if c.get("layout") in ("token", "art_series", "double_faced_token", "emblem"): continue
            nm = c["name"].split(" // ")[0]
            if nm not in want: continue
            face = (c.get("card_faces") or [c])[0]
            cost = c.get("mana_cost") or face.get("mana_cost") or ""
            text = c.get("oracle_text") or " ".join(x.get("oracle_text", "") for x in c.get("card_faces") or [])
            info.setdefault(nm, dict(pips=tuple(re.findall(r"\{([WUBRG])\}", cost)), speed=land_speed(nm, text)))
    missing = want - set(info)
    if missing: raise SystemExit(f"no oracle text for: {sorted(missing)}")
    return [(lab, [(n, {**r, **info[n]}) for n, r in l]) for lab, l in libs]


class Game:
    def __init__(self, lib, rng, power, cfg):
        if "cmap" not in cfg:
            cfg["cmap"] = {k: frozenset(v) & UBR for k, v in ds.land_color_map(lib).items()}
        cfg.setdefault("recs", dict(lib))
        self.g = slc.Goldfish(lib, rng, rocks=ROCKS)
        self.rng, self.power, self.cfg = rng, power, cfg
        power.setdefault("2/2 token", 2)
        self.life = [40] * 3
        self.lost = [0] * 3
        self.cdmg = [0] * 3
        self.crea = [0] * 3            # opponents' creatures
        self.decap = self.table = None
        self.bf = Counter()
        self.sick = Counter()
        self.lands = set()
        self.army = 0; self.army_ready = False
        self.attached = set()
        self.shadow = False
        self.wraiths = []              # [name, turn it entered, +1/+1 counters]
        self.orc = False               # is the Army an Orc? (Dreadhorde and Conscription make Zombies)
        self.colours = []              # one colour set per land and rock
        self.burst = []                # colours of one-shot mana this turn
        self.spent = []                # coloured pips paid this turn
        self.typed = False             # a basic land type in play (check lands)
        self.island = False            # an Island in play (Wonder)
        self.bank = []                 # cards exiled with Currency Converter: is it a land?
        self.main_phase = False
        self.palantir = 0
        self.legend_relic = 0
        self.sauron = False; self.sauron_ready = False; self.tax = 0
        self.on_sauron = set()         # equipment on Sauron (Wizard's Staff, or a Cloak/Spear the Army does not need)
        self.mask_other = False        # Mask of Memory on a creature other than the Army
        self.combats = 0; self.turn_k = set()
        self.tempts = 0; self.treas = 0; self.burden = 0
        self.drawn = 0; self.countered = False; self.oz = 0; self.loops = 0; self.yawg = 0; self.remora = 0
        self.modes = set()
        self.src = Counter()
        self.T = 0
        self.seen = 0

    # ---- damage ----------------------------------------------------------
    def alive(self):
        return [i for i in range(3) if self.life[i] > 0]

    def hurt(self, i, x, why):
        if self.life[i] <= 0 or x <= 0:
            return
        self.src[why] += min(x, self.life[i])
        self.life[i] -= x; self.lost[i] += x
        self._check()

    def _check(self):
        dead = sum(1 for v in self.life if v <= 0)
        if dead and self.decap is None:
            self.decap = self.T
        if dead == 3 and self.table is None:
            self.table = self.T

    def each(self, x, why):
        for i in self.alive():
            self.hurt(i, x, why)

    def focus(self, x, why):
        a = self.alive()
        if a:
            self.hurt(min(a, key=lambda i: self.life[i]), x, why)

    def end_step(self):
        if self.bf["Wound Reflection"]:
            for i in self.alive():
                self.hurt(i, self.lost[i], "drain")
        self.lost = [0] * 3

    # ---- engine ----------------------------------------------------------
    def amass(self, n, orc=True):
        n += 1 if self.bf["Mauhúr, Uruk-hai Captain"] else 0
        if not self.army and self.bf["Mirkwood Bats"]:
            self.each(self.bf["Mirkwood Bats"], "drain")
        self.orc = orc or (self.army > 0 and self.orc)
        self.army += n
        if self.bf["The Great Goblin"]:
            self.focus(2, "goblin")
        if self.bf["All Will Be One"]:
            self.focus(n, "awbo")
        if self.bf["Heartless Summoning"] and self.army == 1:
            self.army_dies(sacrificed=False)          # a 1/1 Army is 0/0 under Heartless

    def draw(self, k):
        for _ in range(k):
            self.g.draw(1); self.seen += 1
            self.drawn += 1
            if self.drawn == 3 and self.bf["Mindless Conscription"]:
                for _ in range(self.bf["Mindless Conscription"]): self.amass(3, orc=False)

    def treasure(self, n):
        self.treas += n
        if self.bf["Mirkwood Bats"]:
            self.each(n * self.bf["Mirkwood Bats"], "drain")

    def art(self):
        """Drain per creature/artifact death (Agent needs Sauron: it grants him the ability)."""
        return self.bf["Marionette Apprentice"] + (self.bf["Agent of the Iron Throne"] if self.sauron else 0)

    def crack(self, n):
        """Sacrifice n Treasures (their mana may or may not be used)."""
        self.treas -= n
        if n:
            self.each(n * (self.bf["Mirkwood Bats"] + self.art()), "drain")
        if n and self.bf["Mayhem Devil"]:
            self.focus(n, "drain")

    def outlet(self):
        return next((o for o in OUTLETS if self.bf[o]), None)

    def loop_worth(self):
        """Opponents' life lost per Army death, summed over the table (plus 2 per card drawn)."""
        a = len(self.alive())
        return (a * (sum(self.bf[x] for x in EACH) + self.art() * (1 + self.bf["Pitiless Plunderer"]) + 2 * self.bf["Mirkwood Bats"] * (1 + self.bf["Pitiless Plunderer"]))
                + sum(self.bf[x] for x in FOCUS) + self.bf["Goblin Bombardment"] + 2 * self.bf["The Great Goblin"]
                + self.bf["Pitiless Plunderer"] + 2 * self.bf["Yawgmoth, Thran Physician"])

    def army_dies(self, sacrificed=True):
        o = self.outlet() if sacrificed else None
        self.loops += 1; small = self.army <= 1
        if self.bf["The Ozolith"]:
            self.oz += self.army
        self.army = 0; self.army_ready = False; self.shadow = False
        self.attached = {n for n in self.attached if ATTACH[n] == 0}
        e = sum(self.bf[x] for x in EACH) + self.art() + (self.bf["Mirkwood Bats"] if sacrificed else 0)
        f = sum(self.bf[x] for x in FOCUS) - (0 if sacrificed else self.bf["Mayhem Devil"]) + (o == "Goblin Bombardment") + (2 * self.bf["Arnyn, Deathbloom Botanist"] if small else 0)
        if e: self.each(e, "drain")
        if f: self.focus(f, "drain")
        if self.bf["Dictate of Erebos"]:
            for i in self.alive(): self.crea[i] = max(0, self.crea[i] - 1)
        if self.bf["Pitiless Plunderer"]: self.treasure(1)
        if o == "Warren Soultrader": self.treasure(1)
        if self.bf["The Great Goblin"]: self.draw(1)
        if self.bf["Yawgmoth, Thran Physician"] and sacrificed and self.yawg < 3:   # life budget: 3 a cycle
            self.yawg += 1; self.draw(1)

    def want_sac(self):
        return self.outlet() and self.loop_worth() >= (1 if self.bf["The Ozolith"] else self.cfg["sac"])

    def discard(self, n, cards=()):
        """n cards have just left the hand: fire the discard payoffs. cards = (name, record) of each."""
        if n <= 0:
            return
        if self.bf["Currency Converter"]:
            self.bank += [ds.is_pure_land(r) for _, r in cards]
        if self.bf["Bone Miser"]:
            for _, r in cards:
                if "Creature" in r["type_line"]: self.bf["2/2 token"] += 1; self.sick["2/2 token"] += 1
                elif ds.is_pure_land(r):
                    if self.main_phase: self.g.avail += 2; self.burst += [frozenset("B")] * 2
                else: self.draw(1)
        if self.bf["Monument to Endurance"]:        # one unused mode per discard, each once a turn
            for m in [x for x in ("drain", "treasure", "draw") if x not in self.modes][:n]:
                self.modes.add(m)
                if m == "drain": self.each(3, "monument")
                elif m == "treasure": self.treasure(1)
                else: self.draw(1)
        if self.bf["Archfiend of Ifnir"]:           # n × -1/-1 on every opposing creature
            hits = 0
            for i in self.alive():
                hits += self.crea[i] * min(n, 3)
                self.crea[i] -= sum(self.rng.random() < n / 3 for _ in range(self.crea[i]))
            if self.bf["All Will Be One"]:
                for _ in range(hits):
                    self.focus(1, "awbo")
        if self.bf["Lazotep Chancellor"]:
            for _ in range(n):
                if self.pay(1):
                    self.amass(2)

    def useful(self):
        av = self.g.lands + self.g.rock_out + self.treas
        return sum(1 for nm, r in self.g.hand
                   if nm not in REACTIVE and not ds.is_land(r) and r["cmc"] <= av + 1)

    def staffed(self):
        """Wizard's Staff on Sauron: each of his triggered abilities triggers an additional time."""
        return self.sauron and "Wizard's Staff" in self.on_sauron

    def tempt(self):
        self.tempts += 1
        w = sum(self.bf[x] for x in WRAITHS)
        if self.bf["Nazgûl"]:
            for x in self.wraiths: x[2] += self.bf["Nazgûl"]
            if self.bf["All Will Be One"]:
                self.focus(w * self.bf["Nazgûl"], "awbo")
        if self.bf["Call of the Ring"] and (self.army or self.sauron):
            self.draw(1)
        if self.sauron:
            pay = self.bf["Monument to Endurance"] or self.bf["Archfiend of Ifnir"] or self.bf["Lazotep Chancellor"]
            for _ in range(1 + self.staffed()):
                if len(self.g.hand) <= 3 or self.useful() <= (3 if pay else 2):
                    n = len(self.g.hand)
                    gone = self.g.hand
                    self.g.yard.extend(gone); self.g.hand = []
                    self.draw(4)
                    self.discard(n, gone)

    # ---- mana ------------------------------------------------------------
    def pay(self, c):
        if self.g.avail + self.treas < c:
            return False
        use = min(c, self.g.avail); self.g.avail -= use
        if c > use: self.crack(c - use); self.burst += [UBR] * (c - use)
        return True

    def funds(self):
        return self.g.avail + self.treas

    def pips_ok(self, need):
        """Can distinct sources cover these coloured pips? (bipartite matching)"""
        need = self.spent + list(need)         # everything already paid this turn still holds its source
        src = self.colours + self.burst + [UBR] * self.treas
        if len(need) > len(src): return False
        used = {}
        def place(i, seen):
            for j, c in enumerate(src):
                if need[i] in c and j not in seen:
                    seen.add(j)
                    if j not in used or place(used[j], seen):
                        used[j] = i
                        return True
            return False
        return all(place(i, set()) for i in range(len(need)))

    def enters_tapped(self, nm):
        k = self.cfg["recs"][nm]["speed"]
        return {"": False, "tap": True, "slow": self.g.lands < 2, "fast": self.g.lands > 2, "fabled": self.g.lands < 3,
                "check": not self.typed,
                "legend": not (self.sauron or any(self.bf[n] and "Legendary" in r["type_line"] and "Creature" in r["type_line"]
                                                  for n, r in self.cfg["recs"].items()))}[k]

    def land_turn(self, T):
        """Draw, then play the land that adds the most missing colours; prefer untapped after T1."""
        g = self.g
        if T > 1: g.draw()
        self.burst = []; self.spent = []
        opts = [i for i, (_, r) in enumerate(g.hand) if ds.is_pure_land(r)] or \
               [i for i, (_, r) in enumerate(g.hand) if ds.is_land(r)]
        nm, tapped = None, False
        if opts:
            have = frozenset().union(*self.colours)
            def worth(i):
                c, tp = self.cfg["cmap"][g.hand[i][0].lower()], self.enters_tapped(g.hand[i][0])
                return 3 * len(c - have) + .5 * len(c) + tp * (1 if T == 1 else -2)
            i = max(opts, key=worth)
            nm = g.hand[i][0]; tapped = self.enters_tapped(nm)
            rec = g.hand.pop(i)[1]; g.lands += 1
            self.colours.append(self.cfg["cmap"][nm.lower()])
            if nm in ds.FETCH_TYPED or nm.lower() in ds.FETCH_TYPED or re.search("Island|Swamp|Mountain", rec["type_line"]):
                self.typed = True
            if "Island" in rec["type_line"] or ((nm.lower() in ds.FETCH_TYPED or nm.lower() in ds.FETCH_BASIC) and "U" in self.colours[-1]):
                self.island = True
        g.avail = g.lands + g.rock_out - tapped
        if self.sauron: g.avail = max(0, g.avail - self.cfg.get("hold", 0))
        return nm

    # ---- sacrifice costs ---------------------------------------------------
    def fodder(self):
        return [n for n, k in self.bf.items() if k > 0 and n not in KEEP and self.power.get(n) is not None and self.power[n] <= 3]

    def can_sac(self):
        return 0 < self.army <= 2 or bool(self.fodder())

    def pay_sac(self):
        if 0 < self.army <= 2:
            self.army_dies(); return
        n = min(self.fodder(), key=lambda x: (x in WRAITHS, self.power[x]))
        self.bf[n] -= 1; self.sick[n] = min(self.sick[n], self.bf[n])
        if n in WRAITHS:
            self.wraiths.remove(min((x for x in self.wraiths if x[0] == n), key=lambda x: x[2]))
        if n in self.cfg["recs"]: self.g.yard.append((n, self.cfg["recs"][n]))

    # ---- casting ---------------------------------------------------------
    def enter(self, nm):
        self.bf[nm] += 1
        self.sick[nm] += 1
        if nm in WRAITHS: self.wraiths.append([nm, self.T, 0])
        if self.bf["Terror of the Peaks"] and nm != "Terror of the Peaks":
            self.focus(self.power.get(nm) or 0, "drain")
        if nm == "Griselbrand": self.draw(14)
        if nm == "Proft's Eidetic Memory": self.draw(1)
        if nm == "Smaug, Wicked Worm": self.treasure(5)    # opponents' artifacts, assumed 5 in total
        if nm == "Dack Fayden": self.draw(2); self.discard(2)
        if nm == "Gray Merchant of Asphodel":
            dev = 1 * self.sauron + sum(v * self.bf[k] for k, v in {
                "Gray Merchant of Asphodel": 2, "Underworld Dreams": 3, "Sheoldred, the Apocalypse": 2,
                "Wound Reflection": 1, "Yawgmoth, Thran Physician": 2, "Braids, Arisen Nightmare": 2,
                "Call of the Ring": 1, "Black Market Connections": 1, "Nazgûl": 1, "Pitiless Plunderer": 1,
                "Dauthi Voidwalker": 2, "Orcish Bowmasters": 1, "Saruman, the White Hand": 1}.items())
            self.each(dev, "drain")
        if nm == "Orcish Bowmasters":
            self.focus(1, "drain")
        if nm == "Archon of Cruelty":
            self.focus(3, "drain"); self.draw(1)
        if nm in ("Nazgûl", "Uruk-hai Berserker"):
            self.tempt()
        if nm in AMASS_CAST and nm != "Sauron, Lord of the Rings":
            self.amass(AMASS_CAST[nm], orc=nm != "Mindless Conscription")

    def best_yard(self):
        c = [(self.power.get(n, 0) or 0) + {"Sheoldred, the Apocalypse": 20, "Sauron, Lord of the Rings": 6,
             "Griselbrand": 25, "Razaketh, the Foulblooded": 9, "Terror of the Peaks": 9, "Archfiend of Ifnir": 12, "Saruman, the White Hand": 9, "Archon of Cruelty": 9,
             "Nazgûl": 7 * self.sauron}.get(n, 0) for n, r in self.g.yard if "Creature" in r["type_line"]]
        if not c:
            return None
        names = [n for n, r in self.g.yard if "Creature" in r["type_line"]]
        return names[c.index(max(c))] if max(c) >= 4 else None

    def resolve(self, nm, rec):
        t = rec["type_line"]
        perm = any(x in t for x in ("Creature", "Artifact", "Enchantment", "Planeswalker"))
        if "Creature" not in t and self.bf["Displacer Kitten"] and self.bf["Nazgûl"]:
            self.tempt()                                   # blink a Nazgûl
        if nm == "Living Death":
            back = [n for n, r in self.g.yard if "Creature" in r["type_line"]]
            self.g.yard = [(n, r) for n, r in self.g.yard if "Creature" not in r["type_line"]]
            if self.army: self.army_dies()
            self.crea = [c // 2 for c in self.crea]
            for n in back: self.enter(n)
            return
        if "Creature" not in t and self.bf["Saruman, the White Hand"]:
            self.amass(int(rec["cmc"]))
        if nm == "Sauron, Lord of the Rings":
            self.amass(5); self.g.mill(5)
            b = self.best_yard()
            if b: self.g.take_yard(b); self.enter(b)
        if nm in TUTORS:
            find = lambda w: not self.bf[w] and not self.g.has(w) and self.g.fetch(w)
            if nm == "Ringsight":      # only a card sharing a colour with a legendary creature you control
                self.tempt()           # (Sauron, or the Ring-bearer: a black Army or Wraith)
                ok = UBR if self.sauron else frozenset("B") if self.army or self.wraiths else frozenset()
                free = find
                find = lambda w: w in self.cfg["recs"] and ok & set(self.cfg["recs"][w]["color_identity"]) and free(w)
            evs = self.perm_evasion()
            pay = self.loop_worth() >= 3
            if not (pay and self.outlet()):
                for w in (OUTLETS if pay else (["Mirkwood Bats", "Agent of the Iron Throne", "Zulaport Cutthroat"] if self.outlet() else [])):
                    if find(w): return
            for w in (WISH if evs else EVADE_WISH + WISH):
                if find(w): break
            return
        if nm in REANIMATE and self.best_yard():
            for _ in range(REANIMATE[nm]):
                b = self.best_yard()
                if b: self.g.take_yard(b); self.enter(b)
            return
        if nm in DRAW:
            self.draw(DRAW[nm])
        if nm in TEMPTS and "Creature" not in t:
            self.tempt()
        if nm == "Inherited Envelope":
            self.g.rock_out += 1; self.g.avail += 1; self.colours.append(UBR); return
        if perm and nm not in ROCKS:
            self.enter(nm)
        elif nm in AMASS_CAST:
            self.amass(AMASS_CAST[nm])

    def cost(self, nm, rec):
        c = int(rec["cmc"])
        if nm == "Cavern-Hoard Dragon": c -= 4            # assume 4 artifacts on the best opponent
        if nm == "Starwinder": c = 4                       # warp
        if nm == "Funeral Room": c = 3
        if nm == "The Meathook Massacre": c = 2            # X = 0, kept as a drain
        if nm == "Afterlife from the Loam": c = max(3, 8 - len(self.g.yard))
        if self.bf["Heartless Summoning"] and "Creature" in rec["type_line"]: c = max(1, c - 2)
        return c

    def castable(self, nm, rec):
        if nm == "Haakon, Stromgald Scourge":              # graveyard only, see main()
            return False
        if nm in REACTIVE or nm in ROCKS or nm in ONE_SHOT or ds.is_land(rec):
            return False
        if nm in ("Temur Battle Rage", "Assault on Osgiliath"):      # combat tricks, see combat()
            return False
        if nm in REANIMATE and not self.best_yard():
            return False
        if nm in NEEDS_SAC and not self.can_sac():
            return False
        if not self.pips_ok(rec["pips"]):
            return False
        if nm == "Deadly Dispute" and not (self.treas or self.army):
            return False
        if nm == "Living Death":
            return sum((self.power.get(n) or 0) for n, _ in self.g.yard) >= 12 + 2 * self.army
        return self.funds() >= self.cost(nm, rec)

    def rocks(self):
        before = Counter(n for n, _ in self.g.hand if n in ROCKS)
        self.g.deploy_rocks()
        for n in (before - Counter(n for n, _ in self.g.hand if n in ROCKS)).elements():
            made = frozenset(self.cfg["recs"][n]["produced_mana"]) & UBR
            if n == "Coldsteel Heart":       # one colour, chosen as it enters: the one we have least of
                made = frozenset(min("RUB", key=lambda c: sum(c in x for x in self.colours)))
            self.colours.append(made)
            if n == "Relic of Legends": self.legend_relic = 1
            if n == "Relic of Sauron": self.colours.append(UBR)       # makes two coloured mana
            if n in TAPPED_ROCKS: self.g.avail = max(0, self.g.avail - ROCKS[n][1])
        for nm, (c, out) in ONE_SHOT.items():
            if self.g.has(nm) and self.funds() >= c and self.pips_ok(self.cfg["recs"][nm]["pips"]):
                need = 6 + self.tax
                if (not self.sauron and self.funds() < need <= self.funds() - c + out) or \
                   (nm == "Jeska's Will" and self.sauron):
                    self.g.cast(nm, 0); self.pay(c); self.g.avail += out
                    self.spent += self.cfg["recs"][nm]["pips"]
                    self.burst += {"Lotus Petal": [UBR], "Dark Ritual": [frozenset("B")] * 3}.get(nm, [frozenset("R")] * 5)
                    if self.bf["Saruman, the White Hand"] and nm != "Lotus Petal":
                        self.amass(c)
                    if nm == "Jeska's Will" and self.sauron:
                        self.draw(3)

    def main(self):
        for _ in range(40):
            self.rocks()
            if self.cfg.get("gear") and not self.combats and (self.sauron or self.funds() < 6 + self.tax):
                self.equip()             # --gear: equip before casting the rest of the hand
            if not self.sauron and self.funds() >= 6 + self.tax and self.pips_ok("UBR"):
                self.pay(6 + self.tax); self.spent += "UBR"
                if self.cfg["counter"] and not self.countered and not self.bf["Hexing Squelcher"]:   # first Sauron is countered
                    self.countered = True; self.tax += 2
                    continue
                self.sauron = True; self.sauron_ready = False; self.on_sauron = set()
                self.g.avail += self.legend_relic        # Relic of Legends taps him at once
                continue
            best = None
            for i, (nm, rec) in enumerate(self.g.hand):
                if not self.castable(nm, rec):
                    continue
                if self.bf[nm] and nm != "Nazgûl" and "Creature" not in rec["type_line"]:
                    continue
                p = PRIO.get(nm, 40)
                if nm in ("Nazgûl", "Uruk-hai Berserker", "Sauron's Ransom", "Birthday Escape", "Claim the Precious") and not self.sauron:
                    p = 15               # hold tempts for Sauron if anything else is castable
                if nm in EVASION and not self.perm_evasion():
                    p = 90
                if nm in TUTORS: p = 83
                if nm in REANIMATE: p = 81
                if best is None or p > best[0]:
                    best = (p, i, nm, rec)
            for i, (nm, rec) in enumerate(self.g.yard):        # Haakon, then Knights through him
                if (nm == "Haakon, Stromgald Scourge" and not self.bf[nm]) or \
                   (nm == "Nazgûl" and self.sauron and self.bf["Haakon, Stromgald Scourge"]):
                    p = PRIO[nm]
                    if self.funds() >= self.cost(nm, rec) and (best is None or p > best[0]):
                        best = (p, -1 - i, nm, rec)
            if best is None:
                break
            _, i, nm, rec = best
            c = self.cost(nm, rec)
            if i < 0: self.g.yard.pop(-1 - i)
            else: self.g.hand.pop(i)
            self.pay(c); self.spent += rec["pips"]
            if nm in NEEDS_SAC: self.pay_sac()
            self.resolve(nm, rec)
            if "Creature" not in rec["type_line"] and not any(x in rec["type_line"] for x in ("Artifact", "Enchantment")):
                self.g.yard.append((nm, rec))
            if self.table: return

    # ---- combat ----------------------------------------------------------
    def wonder(self):
        return self.island and self.g.in_yard("Wonder")

    def perm_evasion(self):
        if self.shadow or self.wonder(): return True
        return any(self.bf[n] for n, v in EVASION.items() if v[2] in ("unblock", "fear", "flying"))

    def equip(self):
        if self.bf["Wizard's Staff"] and self.sauron and not self.staffed() and self.pay(3):
            self.on_sauron.add("Wizard's Staff")
        if not self.army_ready: return
        for n, c in ATTACH.items():
            if self.bf[n] and n not in self.attached and n not in self.on_sauron:
                kinds = self.army_kinds()
                spare = (n == "Whispersilk Cloak" and "unblock" in kinds) or \
                        (n == "Shadowspear" and kinds & {"unblock", "trample"})
                if spare:                # the Army does not need it: give it to Sauron
                    if self.sauron and self.sauron_ready and self.pay(c): self.on_sauron.add(n)
                    continue
                c2 = c if (n != "Brotherhood Regalia" or self.tempts) else 3
                if c == 0 or self.pay(c2):
                    self.attached.add(n)
                    if n == "Mask of Memory": self.mask_other = False

    def army_kinds(self):
        k = {EVASION[n][2] for n in self.attached if n in EVASION and (n != "Cover of Darkness" or self.orc)}
        if self.shadow: k.add("unblock")
        if self.wonder(): k.add("flying")
        if self.bf["Orcish Siegemaster"] and self.orc: k.add("trample")
        if self.bf["Goblin Plate Mail"]: k.add("menace")
        return k

    def begin_combat(self):
        """Haste equipment, then Proft's counters on the Army (or on an attacking Wraith)."""
        for n, c in HASTE.items():
            if self.bf[n] and ((self.sauron and not self.sauron_ready) or (self.army and not self.army_ready)) and (c == 0 or self.pay(c)):
                if self.army and not self.army_ready and (self.army >= 7 or not self.sauron or self.sauron_ready): self.army_ready = True
                else: self.sauron_ready = True
                break
        x = self.drawn - 1
        if self.bf["Proft's Eidetic Memory"] and x > 0:
            old = [w for w in self.wraiths if w[1] < self.T]
            if self.army and (self.army_ready or not old):
                x += self.bf["Mauhúr, Uruk-hai Captain"]; self.army += x
            elif old: old[0][2] += x
            else: x = 0
            if x and self.bf["All Will Be One"]: self.focus(x, "awbo")

    def combat(self):
        self.begin_combat()
        if self.table: return
        dbl = 1
        arm = self.army if self.army_ready else 0
        if arm:
            self.equip()
            k = self.army_kinds() | self.turn_k
            board = sum(self.crea[i] for i in self.alive()) and self.cfg["block"] > 0
            if board and "unblock" not in k:
                if "Minas Morgul, Dark Fortress" in self.lands and not self.shadow and self.pay(5):
                    self.shadow = True; k.add("unblock")
                    if self.bf["All Will Be One"]: self.focus(1, "awbo")
                elif self.bf["Key to the City"] and self.g.hand:
                    j = max(range(len(self.g.hand)), key=lambda x: (ds.is_land(self.g.hand[x][1]) and self.g.lands > 6, self.g.hand[x][0] in REACTIVE, self.g.hand[x][1]["cmc"]))
                    self.g.yard.append(self.g.hand.pop(j)); k.add("unblock"); self.discard(1, self.g.yard[-1:])
                elif self.bf["Key to the Side-Door"] and self.pay(2):
                    k.add("unblock")
                elif self.bf["Corsairs of Umbar"] and self.pay(3):
                    k.add("unblock")
                else:
                    for l, (c, kind) in ACTIVATED.items():
                        if l in self.lands and (kind != "fear" or ("fear" not in k and self.tempts)) and self.pay(c):
                            if l == "The Black Gate":      # only stops a player with the most life blocking
                                k.add("gate"); continue
                            k.add(kind); self.turn_k.add(kind); break
            if self.bf["March from the Black Gate"]:
                self.amass(1)
            if self.bf["Berserkers' Onslaught"]: dbl = 2
            elif self.g.has("Temur Battle Rage") and self.funds() >= 2:
                self.g.cast("Temur Battle Rage", 0); self.pay(2); dbl = 2; k.add("trample")
            elif self.g.has("Assault on Osgiliath") and self.funds() >= 5:
                x = self.funds() - 3; self.g.cast("Assault on Osgiliath", 0); self.pay(x + 3); self.amass(x); dbl = 2
            arm = self.army + ("The Reaver Cleaver" in self.attached) + ("Shadowspear" in self.attached) + (self.bf["Goblin Plate Mail"] > 0)
        else:
            k = set()
            if self.bf["Wizard's Staff"]: self.equip()
        if self.table: return
        atk = []                                # (power, name, kinds)
        if arm: atk.append((arm, "army", k))
        if self.sauron and self.sauron_ready: atk.append((7 + ("Shadowspear" in self.on_sauron), "sauron",
                                                             {EVASION[n][2] for n in self.on_sauron if n in EVASION}))
        for n, c in self.bf.items():
            p = self.power.get(n)
            c -= self.sick[n]
            if p is None or c <= 0: continue
            if n in WRAITHS:
                atk += [(p + x[2], n, {"flying"} if n == "Witch-king of Angmar" else set())
                        for x in self.wraiths if x[0] == n and x[1] < self.T]
                continue
            kk = {"flying"} if n in ("Archfiend of Ifnir", "Archon of Cruelty") else set()
            if n == "Dauthi Voidwalker": kk = {"unblock"}
            if n == "Orcish Siegemaster":
                p = max(arm, 7 * self.sauron); kk = {"trample"}
            if n == "Mauhúr, Uruk-hai Captain": kk = {"menace"}
            if p >= 2 or n == "Orcish Siegemaster":
                atk += [(p, n, kk)] * c
        if self.cfg.get("home"): atk = [x for x in atk if x[1] in ("army", "Orcish Siegemaster")]
        if not atk: return
        if self.wonder(): atk = [(p, n, kk | {"flying"}) for p, n, kk in atk]
        if self.bf["Horn of the Mark"] and len(atk) >= 2:      # best creature of the top five
            top = range(self.g.ptr, min(self.g.ptr + 5, len(self.g.deck)))
            hit = [j for j in top if "Creature" in self.g.deck[j][1]["type_line"] and self.g.deck[j][0] != "Wonder"]
            if hit:
                j = max(hit, key=lambda x: PRIO.get(self.g.deck[x][0], 40)); self.g.hand.append(self.g.deck.pop(j))
            k5 = len(top) - bool(hit)
            self.g.deck += self.g.deck[self.g.ptr:self.g.ptr + k5]; del self.g.deck[self.g.ptr:self.g.ptr + k5]
        atk.sort(key=lambda a: -a[0])
        mask = None                             # who carries Mask of Memory in this combat
        if self.bf["Mask of Memory"]:
            if arm and "Mask of Memory" in self.attached: mask = "army"
            elif not arm and (self.mask_other or self.pay(1)):
                self.attached.discard("Mask of Memory"); self.mask_other = True; mask = atk[0][1]
        def attack(i):                          # one roll of the blocks if we attack player i
            nb = sum(self.rng.random() < self.cfg["block"] for _ in range(self.crea[i]))
            bl = [(self.rng.random() < .35, self.rng.random() < self.cfg.get("fly", .25)) for _ in range(nb)]
            tot, conn, cmd, mk = 0, 0, 0, 0
            for p, n, kk in atk:
                legal = [b for b in bl if "unblock" not in kk and not ("gate" in kk and self.life[i] == max(self.life)) and not ("fear" in kk and not b[0]) and not ("flying" in kk and not b[1])]
                need = 2 if "menace" in kk else 1
                if len(legal) >= need:
                    for b in legal[:need]: bl.remove(b)
                    d = max(0, p - 3 * need) if "trample" in kk else 0
                else:
                    d = p
                m = dbl if (n == "army" or self.bf["Berserkers' Onslaught"]) else 1
                tot += d * m
                if n == mask and d: mk = m
                if n == "army" and d: conn = (d, m)
                if n == "sauron" and d: cmd = d * m
            val = min(tot, self.life[i]) + (8 if conn else 0) + (30 if tot >= self.life[i] or self.cdmg[i] + cmd >= 21 else 0) - self.life[i] * .05
            return val, tot, conn, cmd, mk
        # choose the target on expected value, THEN see the real blocks
        i = max(self.alive(), key=lambda j: sum(attack(j)[0] for _ in range(6)))
        _, tot, conn, cmd, mk = attack(i)
        if self.tempts >= 2 and arm:            # level 2 loot on attack
            self.draw(1)
            if self.g.hand:
                j = max(range(len(self.g.hand)), key=lambda x: (self.g.hand[x][0] in REACTIVE, self.g.hand[x][1]["cmc"]))
                self.g.yard.append(self.g.hand.pop(j)); self.discard(1, self.g.yard[-1:])
        self.hurt(i, tot, "combat")
        if tot and self.bf["Professional Face-Breaker"]: self.treasure(1)
        self.cdmg[i] += cmd
        if self.cdmg[i] >= 21 and self.life[i] > 0:
            self.hurt(i, self.life[i], "combat")
        if conn:
            d, m = conn
            for _ in range(m):
                if self.tempts >= 4: self.each(3, "ring4")
                if "The Reaver Cleaver" in self.attached: self.treasure(d)
                if self.bf["Starwinder"]: self.draw(min(d, 10))
                if "Scytheclaw" in self.attached: self.hurt(i, (self.life[i] + 1) // 2, "claw")
                if self.sauron:
                    for _ in range(1 + self.staffed()): self.tempt()
                    if self.bf["Strionic Resonator"] and m == 1 and self.pay(2): self.tempt()

        for _ in range(mk):                     # Mask of Memory: stacked to resolve after Sauron's draw-four
            self.draw(2)
            if not self.g.hand: break           # library empty
            j = max(range(len(self.g.hand)), key=lambda x: (ds.is_land(self.g.hand[x][1]) and self.g.lands > 6, self.g.hand[x][0] in REACTIVE, self.g.hand[x][1]["cmc"]))
            self.g.yard.append(self.g.hand.pop(j)); self.discard(1, self.g.yard[-1:])

    # ---- turn ------------------------------------------------------------
    def opp_cycle(self):
        a = self.alive()
        self.modes = set(); self.drawn = 0
        for i in a:
            if self.T >= 2 and self.crea[i] < 6 and self.rng.random() < .7: self.crea[i] += 1
        n = sum(self.rng.random() < self.cfg["spells"] / 9 for _ in range(3 * len(a)))
        self.yawg = 0
        if self.sauron:
            for j in range(n):
                for _ in range(1 + self.staffed()): self.amass(1)
                if j < n - 1 and self.army and self.want_sac(): self.army_dies()   # keep the last Army
                if self.table: return
        if self.bf["Rhystic Study"]: self.draw(sum(self.rng.random() < .3 for _ in range(n)))
        if self.bf["Mystic Remora"]: self.draw(sum(self.rng.random() < .45 for _ in range(n)))
        if self.bf["The Theorist, Jace Beleren"]: self.draw(len(a))
        if self.bf["Quark, Humble Proprietor"]: self.treasure(len(a))
        for i in a:
            extra = self.rng.random() < (self.cfg["draws"] - 3) / 3
            n = 1 + extra
            self.hurt(i, n * (2 * self.bf["Sheoldred, the Apocalypse"] + self.bf["Underworld Dreams"]), "drain")
            if extra and self.bf["Orcish Bowmasters"]:
                self.focus(1, "drain"); self.amass(1)
        self.end_step()
        if self.cfg["wipe"] == self.T and not self.table: self.wipe()

    def wipe(self):
        if self.army: self.army_dies(sacrificed=False)
        for n in list(self.bf):
            if self.power.get(n) is not None:
                if n in self.cfg["recs"]: self.g.yard += [(n, self.cfg["recs"][n])] * self.bf[n]
                del self.bf[n]
        self.wraiths = []; self.crea = [0] * 3
        if self.sauron: self.sauron = False; self.tax += 2

    def turn(self, T):
        self.T = T
        self.modes = set(); self.drawn = int(T > 1)       # the draw step counts
        self.sick.clear()
        self.sauron_ready = self.sauron
        self.army_ready = self.army > 0
        l = self.land_turn(T); self.seen += T > 1
        if l: self.lands.add(l)
        if self.bf["Dreadhorde Invasion"]:
            self.amass(1, orc=False)   # an Army made in this upkeep is still summoning sick
        if self.bf["Call of the Ring"]: self.tempt()
        if self.bf["The One Ring"]:
            self.burden += 1; self.draw(self.burden)
            if self.bf["All Will Be One"]: self.focus(1, "awbo")
        if self.bf["Black Market Connections"]:
            self.treasure(1); self.draw(1)
        if self.bf["Quark, Humble Proprietor"]: self.treasure(1)
        if self.bf["Mystic Remora"]:
            self.remora += 1
            if self.remora > 3: del self.bf["Mystic Remora"]; self.remora = 0
        if self.bf["Currency Converter"] and self.bank:          # one exiled card a turn: Treasure or a 2/2
            if self.bank.pop(self.bank.index(True) if True in self.bank else 0): self.treasure(1)
            else: self.bf["2/2 token"] += 1; self.sick["2/2 token"] += 1
        self.combats = 0; self.turn_k = set()
        keep = 5 if self.bf["Aggravated Assault"] and self.army_ready and self.g.avail >= 5 else 0
        self.g.avail -= keep                     # Aggravated Assault: save {3}{R}{R} for a second combat
        self.main_phase = True; self.main(); self.main_phase = False
        self.g.avail += keep
        if self.oz and self.army and not self.table:
            self.army += self.oz; n, self.oz = self.oz, 0   # The Ozolith: counters move at combat
            if self.bf["All Will Be One"]: self.focus(n, "awbo")
            if self.bf["The Great Goblin"]: self.focus(2, "goblin")
        if not self.table: self.combat()
        self.combats = 1
        while not self.table and self.bf["Aggravated Assault"] and self.army_ready and self.combats < 6 \
                and self.funds() >= 5 and self.pips_ok("RR"):
            self.pay(5); self.spent += "RR"; self.combats += 1; self.combat()
        if not self.table: self.main_phase = True; self.main(); self.main_phase = False
        if not self.table and self.army and self.want_sac(): self.army_dies()
        a = self.alive()
        per = self.bf["Mirkwood Bats"] + self.art()
        if a and self.treas and per * self.treas >= min(self.life[i] for i in a):
            self.crack(self.treas)
        if self.bf["Braids, Arisen Nightmare"] and not self.table and (self.treas or self.g.lands > 7):
            if self.treas: self.crack(1)
            else: self.g.lands -= 1
            for i in self.alive():
                if self.rng.random() < .5: self.hurt(i, 2, "drain"); self.draw(1)
        self.end_step()
        if self.bf["Palantír of Orthanc"]:
            self.palantir += 1
            if self.palantir == 1: self.g.mill(1); self.focus(2, "drain")     # average mana value of the list
            else: self.draw(1)
        over = 0 if self.bf["Proft's Eidetic Memory"] or self.bf["Thought Vessel"] else len(self.g.hand) - 7
        if over > 0:
            self.g.hand.sort(key=lambda c: (c[0] in REACTIVE, c[1]["cmc"]))
            gone = self.g.hand[7:]
            self.g.yard += gone; self.g.hand = self.g.hand[:7]
            self.discard(over, gone)
        if not self.table: self.opp_cycle()


def run(job):
    label, lib, power, cfg, trials = job
    rng = random.Random(cfg.get("seed", SEED))
    res, src, seen8, t8 = [], Counter(), 0, 0
    cfg = dict(cfg, recs=dict(lib))
    for _ in range(trials):
        G = Game(lib, rng, power, cfg)
        for T in range(1, TURNS + 1):
            G.turn(T)
            if T == 7: s, t = G.seen + 7, G.tempts
            if G.table: break
        if T < 7: s, t = G.seen + 7, G.tempts
        seen8 += s; t8 += t; src.update(G.src); res.append((G.decap, G.table))
    return label, cfg["block"], cfg["wipe"], res, src, seen8 / trials, t8 / trials


def load(paths):
    """[(stem, library)] with aliases resolved, split cards by front face, and mana annotated."""
    index, aliases, libs = ds.load_oracle_index(), ds.load_reskin_aliases(), []
    for d in paths:
        lib, _ = slc.load_parsed(d, index, aliases)
        libs.append((Path(d).stem, [(aliases.get(n.lower(), n).split(" // ")[0], r) for n, r in lib]))
    return index, libs


def powers(libs):
    names = {n for _, l in libs for n, r in l if "Creature" in r["type_line"]}
    power = slc.load_powers(names)
    return {n: power.get(n.lower()) or 0 for n in names}


def mode_clock(trials, deck=None):
    """The deck's own clock. Fixed chunks and seeds, so the result does not depend on the machine."""
    _, libs = load([deck or DECK])
    libs = annotate(libs); power = powers(libs)
    print(f"\n### CLOCK — The Dark Lord's Army ({libs[0][0]})   trials={trials} seed={SEED}")
    print("    Opponents cast 6 spells and draw 4 cards per cycle (assumption). decap = first opponent dead.\n")
    print(slc.row("", {t: t for t in GRID}, GRID) + "   median")
    with ProcessPoolExecutor(max_workers=min(CHUNKS, os.cpu_count() or 1)) as ex:
        for tag, b in (("no blockers", 0.0), ("normal blockers", 0.4)):
            jobs = [("", libs[0][1], power, dict(block=b, wipe=0, spells=6, draws=4, sac=3, counter=False, seed=SEED + i),
                     trials // CHUNKS) for i in range(CHUNKS)]
            res = [x for out in ex.map(run, jobs) for x in out[3]]
            for i, nm in ((0, "decap"), (1, "table")):
                never = 100 * sum(1 for x in res if x[i] is None) / len(res)
                print(slc.row(f"{tag}: {nm}", slc.cum(res, i, GRID), GRID) + f"   {slc.median(res, i)}")
                print(f"      never by T{TURNS} = {never:.0f}%")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--mode", choices=["clock"], help="clock: the deck's own clock (what pod_gauntlet harvests)")
    ap.add_argument("--deck", action="append", default=[])
    ap.add_argument("--swap", action="append", default=[], help='"out1;out2>in1;in2", applied to the FIRST --deck')
    ap.add_argument("--block", type=float, nargs="+", default=[0.4])
    ap.add_argument("--wipe", type=int, nargs="+", default=[0])
    ap.add_argument("--spells", type=float, default=6); ap.add_argument("--draws", type=float, default=4)
    ap.add_argument("--trials", type=int, default=4000)
    ap.add_argument("--sac", type=float, default=3, help="sacrifice the Army when a death is worth this much opposing life")
    ap.add_argument("--counter", action="store_true", help="the first Sauron is countered (recast at +2)")
    ap.add_argument("--hold", type=int, default=0, help="mana kept unspent each turn once Sauron is out")
    ap.add_argument("--gear", action="store_true", help="equip before casting the rest of the hand")
    ap.add_argument("--home", action="store_true", help="only the Army and Orcish Siegemaster attack")
    ap.add_argument("--fly", type=float, default=.25, help="share of blockers that can block flyers")
    ap.add_argument("--race", action="store_true", help="also race each decap curve against the pod (pod_gauntlet)")
    ap.add_argument("--screen", action="store_true",
                    help="one line per list: change in mean decap/table turn vs the first --deck (negative = faster)")
    a = ap.parse_args()
    if a.mode == "clock":
        return mode_clock(a.trials, slc.resolve_deck_arg(a.deck[0]) if a.deck else None)
    if not a.deck: ap.error("give --deck (or --mode clock)")
    index, libs = load([slc.resolve_deck_arg(d) for d in a.deck])
    for s in a.swap:
        o, i = s.split(">")
        libs.append((s[:60], slc.build_lib(libs[0][1], index, [x for x in o.split(";") if x], [x for x in i.split(";") if x])))
    libs = annotate(libs)
    power = powers(libs)
    jobs = [(nm, l, power, dict(block=b, wipe=w, spells=a.spells, draws=a.draws, sac=a.sac, counter=a.counter,
                                  hold=a.hold, home=a.home, fly=a.fly, gear=a.gear), a.trials)
            for b in a.block for w in a.wipe for nm, l in libs]
    print(f"spells/cycle {a.spells} · draws/cycle {a.draws} · {a.trials} games · seed {SEED}")
    print(f"{'list':62}{'blk':>4}{'wipe':>5}  " + "".join(f"T{t:<4}" for t in SHOW) + " median   seen@T7 tempts@T7  damage mix")
    with ProcessPoolExecutor(max_workers=max(1, min(len(jobs), (os.cpu_count() or 4) - 4))) as ex:
        if a.screen:
            mean = lambda r, i: sum(x[i] or TURNS + 1 for x in r) / len(r)
            base, rows = {}, []
            for label, b, w, res, src, seen, t in ex.map(run, jobs):
                d, tb = mean(res, 0), mean(res, 1)
                base.setdefault((b, w), (d, tb))
                rows.append((b, w, tb - base[b, w][1], d - base[b, w][0], label))
            for b, w, dt, dd, label in sorted(rows, key=lambda r: (r[0], r[1], r[2])):
                print(f"  blk{b} wipe{w}  table {dt:+.2f}  decap {dd:+.2f}  {label}")
            return
        curves = []
        for label, b, w, res, src, seen, t in ex.map(run, jobs):
            curves.append((label, b, w, res))
            tot = sum(src.values()) or 1
            mix = " ".join(f"{k}{100*v//tot}" for k, v in src.most_common(5))
            for idx, nm in ((0, "decap"), (1, "table")):
                c = slc.cum(res, idx, SHOW)
                print(f"{(label if idx == 0 else ''):55.55}{nm:>7}{b:>4}{w or '-':>5}  " + "".join(f"{c[x]:<5.0f}" for x in SHOW)
                      + f" {slc.median(res, idx):8.8}" + (f" {seen:5.1f} {t:7.1f}      {mix}" if idx == 0 else ""))

    if a.race: race(curves)


def race(curves):
    """P(the opponent we aim at is dead before they win). Not P(win the game): two players remain."""
    spec = importlib.util.spec_from_file_location("pod_gauntlet", Path(__file__).parent / "pod_gauntlet.py")
    pg = importlib.util.module_from_spec(spec); spec.loader.exec_module(pg)
    pg.set_profile(True)
    print("\nrace: T6-7 combo player with Grand Abolisher out 30% / 60% · measured pod, weighted")
    for label, b, w, res in curves:
        c = slc.cum(res, 0, range(1, TURNS + 1))
        F = {t: c[min(t, TURNS)] / 100 for t in range(1, pg.HORIZON + 1)}
        combo = [100 * pg.simulate("dark_lords_army", F, x, pg.K_DIST, 40000, random.Random(1))[0] for x in (.3, .6)]
        pod = 0
        for o in pg.OPPONENTS.values():
            v = pg.simulate_vs("dark_lords_army", F, o, pg.K_DIST, 40000, random.Random(3))
            pod += o["weight"] * (v[0] if isinstance(v, tuple) else v)
        print(f"  {label:45.45} blk{b} wipe{w or '-'}  {combo[0]:.0f} / {combo[1]:.0f}   pod {100 * pod:.0f}")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""cd_rebuild_lab.py — Creative Destruction (Hearthhull) rebuild lab, 2026-12-29.

The deck's roster clock since 2026-12-30 (--mode creative). It replaced ws_clock_lab, which
  * needs 8 READY power in ONE turn to station. Charge counters stay on the ship, and
    station's cost has no {T} symbol, so creatures that just arrived can crew it;
  * leaves out the Springheart, Ashaya and Shifting Woodland loops in every list;
  * leaves out Orcish Lumberjack's mana, Valakut Exploration, Scute Swarm doubling,
    Urza's Saga, and the sacrifice-all / return-all / sacrifice-all turn.

Card text for everything encoded here was read with card_lookup on 2026-12-29.

SCENARIOS
  gold       40 life each, unblocked combat (the ceiling every lab uses)
  nocombat   combat damage never connects: drains, pings and loops only
  lifegain   no combat; one opponent gains 6 a turn from turn 4
  wipe       no combat; all your creatures die at the end of turn 6
  blockers   combat, but each opponent chump-blocks with T-2 creatures a turn (max 6),
             always taking the biggest non-fliers
  pod        blockers, plus opponents who remove, sweep, counter and try to win, and your own
             life total. The chances in POD, OTHER and ANSWERS are judgement, not measurement

LOOPS (find_combos 2026-12-29)
  mazirek    Mazirek + Basking Broodscale
  spring     Springheart on an earthbent LAND + a landfall mana source: endless landfall
  ashcub     Ashaya + Badgermole Cub + a sacrifice outlet: endless landfall and land sacs
  ranger     Ashaya + Quirion Ranger + a creature that can tap: endless landfall
  woodland   Shifting Woodland + Aftermath Analyst in the yard + outlet + landfall mana
  lumra      Springheart on Lumra + outlet + landfall mana

TOKENS (added after the first pass undersold Titania and Scute Swarm): every token is
tracked with its power, can crew at once if untapped, attacks across several opponents,
and feeds Mirkwood Bats / Molten Gatekeeper. The big turn is played out card by card on a
copy of the game, so token makers and sacrifice payoffs count inside it.

ENTERS / LEAVES AUDIT (third pass): Ob Nixilis, Korvold, Szarel and Evolution Sage grow
creatures; All Will Be One sees every counter (charge counters too); Syr Konrad, Jarad,
Meathook, Exsanguinate and Woe Strider cash in bodies and spare mana; Springheart makes an
Insect per land; Gitrog eats a land each upkeep; Undergrowth Recon's land arrives tapped.
Not modelled: opponents' own sacrifices (Mayhem Devil) and deaths (Syr Konrad, Meathook).

LANDS (fourth pass, 2026-12-30): lands are named objects, not a count. Fetches take a real
land out of the library and find nothing once it is empty; basics are shared with the
ramp spells; the self-sacrificing fetches trigger again on a mass return; tapped lands,
coloured costs, Koth's Mountains and dredge on Dakmor Salvage count. Lands that enter
together no longer double Scute Swarm once each. cd_land_lab.py optimises the lands.

LIMITS: coloured mana is checked spell by spell (loops and X costs are lenient), hands are
kept on land count, no opposing interaction except the wipe, removal and protection are
dead cards. Compare lists; don't quote the turns as real games.

Run:  python scripts/cd_rebuild_lab.py --mode compare --trials 10000
      --mode creative  the active list's clock, as pod_gauntlet reads it
      --mode compare   every list in LISTS across the four scenarios
      --mode station   crew the ship first vs attack first
      --mode weight    current list: replace each card with a blank, measure the loss
      --mode adds      current list: replace a dead card with each candidate
      --deck PATH      (repeatable) lists for compare
"""
import argparse
import importlib.util
import json
import random
import re
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

ROOT = Path(__file__).parent.parent
_spec = importlib.util.spec_from_file_location(
    "speed_lab_core", Path(__file__).parent / "speed_lab_core.py")
slc = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(slc)
ds = slc.ds

LISTS = ["decks/creative-destruction-20261230.txt",
         "archive/old_decklists/creative-destruction-20260720.txt",
         "decks/considering/world-shapers-external-20261229.txt"]
SEED, TURNS, WORKERS = 20261229, 14, 12
SHOW = [5, 6, 7, 8, 9, 10, 12, 14]
SCEN = {"gold": (1, 0, 0, 0), "nocombat": (0, 0, 0, 0), "lifegain": (0, 6, 0, 0),
        "wipe": (0, 0, 6, 0), "blockers": (1, 0, 0, 1),
        # recovery scenarios (fifth pass): combat with blockers, plus one thing removed
        "hull6": (1, 0, 0, 1), "orbgone": (1, 0, 0, 1), "yard6": (1, 0, 0, 1),
        "rip": (1, 0, 0, 1),
        # sixth pass: three opponents who remove, counter and try to win (see Trial.pod)
        "pod": (1, 0, 0, 1)}
INF = 10 ** 6

ROCKS = {"Sol Ring": (1, 2), "Arcane Signet": (2, 1), "Sonic Screwdriver": (3, 1),
         "Patriar's Seal": (3, 1)}
# -- land data (fourth pass: lands are named objects) --
ANYB = frozenset({"Swamp", "Mountain", "Forest", "Plains", "Island"})
# name -> (land types it finds, basics only, how many, target enters tapped, extra mana to crack)
CRACK = {
    "Arid Mesa": (frozenset({"Mountain", "Plains"}), False, 1, False, 0),
    "Bloodstained Mire": (frozenset({"Swamp", "Mountain"}), False, 1, False, 0),
    "Marsh Flats": (frozenset({"Plains", "Swamp"}), False, 1, False, 0),
    "Misty Rainforest": (frozenset({"Forest", "Island"}), False, 1, False, 0),
    "Polluted Delta": (frozenset({"Island", "Swamp"}), False, 1, False, 0),
    "Scalding Tarn": (frozenset({"Island", "Mountain"}), False, 1, False, 0),
    "Verdant Catacombs": (frozenset({"Swamp", "Forest"}), False, 1, False, 0),
    "Windswept Heath": (frozenset({"Forest", "Plains"}), False, 1, False, 0),
    "Wooded Foothills": (frozenset({"Mountain", "Forest"}), False, 1, False, 0),
    "Rocky Tar Pit": (frozenset({"Swamp", "Mountain"}), False, 1, False, 0),
    "Mountain Valley": (frozenset({"Mountain", "Forest"}), False, 1, False, 0),
    "Prismatic Vista": (ANYB, True, 1, False, 0),
    "Fabled Passage": (ANYB, True, 1, None, 0),                 # untapped with 4+ lands
    "Evolving Wilds": (ANYB, True, 1, True, 0),
    "Terramorphic Expanse": (ANYB, True, 1, True, 0),
    "Escape Tunnel": (ANYB, True, 1, True, 0),
    "Vibrant Cityscape": (ANYB, True, 1, True, 0),
    "Hobbit Hole": (ANYB, True, 1, True, 0),
    "Twisted Landscape": (frozenset({"Swamp", "Mountain", "Forest"}), True, 1, True, 0),
    "Myriad Landscape": (ANYB, True, 2, True, 2)}               # two that share a type
# "When this enters, sacrifice it. When you do, search": works when it RETURNS, too
SELFSAC = {"Cabaretti Courtyard": frozenset({"Mountain", "Forest", "Plains"}),
           "Maestros Theater": frozenset({"Island", "Swamp", "Mountain"}),
           "Riveteers Overlook": frozenset({"Swamp", "Mountain", "Forest"})}
FETCHES = set(CRACK) | set(SELFSAC)
TAPPED = {"Bojuka Bog", "Dakmor Salvage", "Lotus Field", "Commercial District",
          "Raucous Theater", "Underground Mortuary", "Ziatora's Proving Ground",
          "Field of the Dead", "Myriad Landscape", "Rocky Tar Pit", "Mountain Valley",
          "Haunted Mire", "Festering Thicket", "Canyon Slough", "Sheltered Thicket",
          "Wooded Ridgeline", "Path of Ancestry"}
# enters tapped unless you control ... (land types, how many, basics only)
UNLESS = {"Woodland Cemetery": ({"Swamp", "Forest"}, 1, False), "Ba Sing Se": (ANYB, 1, True),
          "Dragonskull Summit": ({"Swamp", "Mountain"}, 1, False),
          "Rootbound Crag": ({"Mountain", "Forest"}, 1, False),
          "Cinder Glade": (ANYB, 2, True), "Smoldering Marsh": (ANYB, 2, True),
          "Vernal Fen": (ANYB, 2, True), "Shifting Woodland": ({"Forest"}, 1, False)}
AMOUNT = {"Ancient Tomb": 2, "Lotus Field": 3}
DEATH = {"Dunes of the Dead": 2, "Gods' Eye, Gate to the Reikai": 1}    # token when it dies
YAV, SAGA, LOTUS, HATCH, DAK, BEACON, FIELD = (
    "Yavimaya, Cradle of Growth", "Urza's Saga", "Lotus Field", "Eumidian Hatchery",
    "Dakmor Salvage", "Command Beacon", "Field of the Dead")
RAMP = {  # cost, sacrifices a land, types found, basics only, onto battlefield, tapped, to hand
    "Farseek": (2, 0, ANYB - {"Forest"}, False, 1, True, 0),
    "Nature's Lore": (2, 0, {"Forest"}, False, 1, None, 0),
    "Cultivate": (3, 0, ANYB, True, 1, True, 1),
    "Skyshroud Claim": (4, 0, {"Forest"}, False, 2, None, 0),
    "Harrow": (3, 1, ANYB, True, 2, None, 0),
    "Roiling Regrowth": (3, 1, ANYB, True, 2, True, 0),
    "Entish Restoration": (3, 1, ANYB, True, 2, True, 0),        # three with 4+ power out
    "Sakura-Tribe Elder": (2, 0, ANYB, True, 1, True, 0),
    "Cycle of Renewal": (3, 1, ANYB, True, 2, True, 0),
    "Planar Engineering": (4, 2, ANYB, True, 4, True, 0),
    "Kodama's Reach": (3, 0, ANYB, True, 1, True, 1),
    "Rampant Growth": (2, 0, ANYB, True, 1, True, 0)}
PERMIT = {"The Gitrog Monster", "Oracle of Mul Daya", "Icetill Explorer", "Exploration",
          "Azusa, Lost but Seeking", "Dryad of the Ilysian Grove", "Zell Dincht"}
YARD = {"Crucible of Worlds", "Ramunap Excavator", "Icetill Explorer",
        "Mole Man, Moloid Master", "Szarel, Genesis Shepherd", "Conduit of Worlds", "Ancient Greenwarden"}
TOP = {"Oracle of Mul Daya", "Traveling Chocobo", "Augur of Autumn"}
LFMANA = {"Lotus Cobra": 2, "Tireless Provisioner": 3, "Nissa, Resurgent Animist": 3,
          "Dal R'El, Augment Orphan": 3}
SLUG = {"Sabotender": 2, "Tannuk, Memorial Ensign": 3, "Koth, the Geomancer": 3,
        "Retreat to Hagra": 3}                                  # 1 to each opponent
DAMAGE = ("Sabotender", "Tannuk, Memorial Ensign", "Koth, the Geomancer")    # not life loss
BATS, GATE, SCOUR, TITAN, SHAPER, BONTU = (
    "Mirkwood Bats", "Molten Gatekeeper", "Scouring Swarm", "Summon: Titan", "World Shaper",
    "God-Eternal Bontu")
TITANIA, PRIME, SPAWN, MORAUG, REVOLT = (
    "Titania, Protector of Argoth", "Baloth Prime", "Skittering Precursor",
    "Moraug, Fury of Akoum", "Aether Revolt")
DOUBLE = ("Wound Reflection", "Archfiend of Despair")
LFTOKEN = {"Rampaging Baloths": 4, "Omnath, Locus of Rage": 5, "Sapling Nursery": 3}
BIG = {"Lumra, Bellow of the Woods", "Ashaya, Soul of the Wild", "Harmonious Grovestrider",
       "Mirkwood Pathmaker", "Old Man Willow", "Zell Dincht"}                    # power = lands
FLY = {"Korvold, Fae-Cursed King", "Mazirek, Kraul Death Priest", "Mirkwood Bats",
       "Scouring Swarm", "Archfiend of Despair", "Curse-Marred Demon",
       "Bloodletter of Aclazotz"}
KONRAD, JARAD, HOOK, AWBO, NIX, KORV, STRIDER, EXS = (
    "Syr Konrad, the Grim", "Jarad, Golgari Lich Lord", "The Meathook Massacre",
    "All Will Be One", "Ob Nixilis, the Fallen", "Korvold, Fae-Cursed King", "Woe Strider",
    "Exsanguinate")
CAP = 2048                                                        # tokens tracked per kind
TSLUG = {"Iridescent Vinelasher": (1, 1), "Ob Nixilis, the Fallen": (5, 3)}   # one opponent
LANDOUT = {"Zuran Orb": 0, "Sylvan Safekeeper": 1, "Squandered Resources": 2,
           "Need for Speed": 1, "Lithatog": 3}
# fifth pass (2026-12-30): cards from the whole-collection search, and cheap unowned ones
(HEART, GARG, RAIN, SEISM, AWAKEN, DRYAD, BOMB, SEER, ZELL, EMER, EWIT, DEMON, SOUL, TORT,
 BRAIDS, SHRED, BILL, JURI, HARM, TRACK, RING, JESKA, CHROME, SPLIT, RAGE, RESTORE, RECLAIM,
 BLOOD, NISSA5, SPEAK, SCREW, SEAL, ELIXIR, KORV_, CMOX) = (
    "Dark Heart of the Wood", "Greater Gargadon", "Rain of Filth", "Mana Seism",
    "Awaken the Woods", "Forest Dryad", "Goblin Bombardment", "Viscera Seer", "Zell Dincht",
    "Emeritus of Abundance", "Eternal Witness", "Curse-Marred Demon", "Soul of Windgrace",
    "Blossoming Tortoise", "Braids, Arisen Nightmare", "Hedge Shredder",
    "Bristly Bill, Spine Sower", "Juri, Master of the Revue", "Mightform Harmonizer",
    "Tireless Tracker", "The One Ring", "Jeska's Will", "Chrome Mox", "Tectonic Split",
    "Worldsoul's Rage", "Restore", "Elvish Reclaimer", "Bloodletter of Aclazotz",
    "Nissa, Who Shakes the World", "Formidable Speaker", "Sonic Screwdriver",
    "Patriar's Seal", "Thousand-Year Elixir", "Korvold, Fae-Cursed King", "Chrome Mox")
HANDS = 5                  # cards in the fullest opposing hand, for Jeska's Will
HONEST = False             # True: decide on the big turn without seeing the real next cards
POD = {"remove": .30, "sweep": .06, "yard": .04, "counter": .50, "help": .20, "eff": 1.0,
       "shift": 0}         # assumptions, not measurements: tests sweep them
# opponent: (how often he brings it, turn he can first win {turn: cumulative %}, combat deck)
RIVALS = {"acererak": (.40, {5: 2, 6: 4, 7: 7, 8: 12, 9: 20, 10: 29, 11: 40, 12: 52}, False),
          "ur_dragon": (.30, {5: 1, 6: 9, 7: 28, 8: 53, 9: 73, 10: 85, 11: 91, 12: 96}, True),
          "hidetsugu": (.20, {4: 4, 5: 11, 6: 27, 7: 46, 8: 60, 9: 70, 10: 78, 11: 83, 12: 87},
                        False),
          "henzie": (.10, {7: 3, 8: 13, 9: 25, 10: 38, 11: 50, 12: 61}, True)}
# the other two players: nothing measured, so a fair combat deck a turn behind Henzie
OTHER = (0, {8: 3, 9: 13, 10: 25, 11: 38, 12: 50, 13: 61}, True)
HAZE = "Obscuring Haze"                                    # free while the commander is out
# our answers: mana, then the judged chance that it stops a winning attempt by each rival
ANSWERS = {"Infernal Grasp": (2, .6, .35, .5, .4), "Bitter Triumph": (2, .6, .35, .5, .4),
           "Beast Within": (3, .7, .35, .5, .4), "Tear Asunder": (4, .7, .35, .7, .4),
           "Rakdos Charm": (2, .35, .1, .6, .2), "Abrade": (2, .3, .1, .2, .2),
           "Murderous Rider": (3, .6, .35, .5, .4), "Putrefy": (3, .6, .35, .5, .4),
           "Windgrace's Judgment": (5, .7, .5, .6, .5), "Boseiju, Who Endures": (2, .3, .05, .2, .05),
           "Assassin's Trophy": (2, .7, .35, .5, .4), "Abrupt Decay": (2, .5, .2, .4, .3),
           "Constant Mists": (2, 0, .95, 0, .95), HAZE: (3, 0, .9, 0, .9),
           "Moonmist": (2, 0, .9, 0, .9), "Arachnogenesis": (3, 0, .9, 0, .9), "Blasphemous Act": (3, 0, .6, 0, .7)}
SHOCKS = {"Blood Crypt", "Overgrown Tomb", "Stomping Ground"}
PAIN = {"Karplusan Forest", "Llanowar Wastes", "Sulfurous Springs", "Ancient Tomb"}
FREEFETCH = {"Fabled Passage", "Evolving Wilds", "Terramorphic Expanse", "Escape Tunnel"}
MOX_EATS_REMOVAL = True    # False: Chrome Mox may only imprint a card that wins races
HEROIC = "Heroic Intervention"
BODYOUT = {"Woe Strider": 3, SEER: 1, BOMB: 2}                    # sacrifice a creature: free
TUTORS = {"Worldly Tutor": 1, "Gamble": 1, "Demonic Tutor": 2, "Vampiric Tutor": 1}
DEAD = {"Abrade", "Beast Within", "Bitter Triumph", "Blasphemous Act", "Deflecting Swat",
        "Infernal Grasp", "Murderous Rider", "Putrefy", "Rakdos Charm", "Tear Asunder",
        "Veil of Summer", "Windgrace's Judgment", "Heroic Intervention",
        HAZE, "Moonmist", "Arachnogenesis"}
EARLY = 3                  # tutors before this turn look for mana and engine instead
TUT = 1                    # first turn tutors are cast
SMART = 2                  # 2: outlet, mass return, engine; 1: outlet, return, loops; 0: loops
RETURN = {"Splendid Reclamation": 4, "Will of the Sultai": 5}
GREEN = {"Ashaya, Soul of the Wild": 5, "Badgermole Cub": 2, "Quirion Ranger": 1,
         "Lumra, Bellow of the Woods": 6, "Famished Worldsire": 8, "Lotus Cobra": 2,
         "Tireless Provisioner": 3, "Nissa, Resurgent Animist": 3, "Sylvan Safekeeper": 1,
         "Mazirek, Kraul Death Priest": 5, "Dal R'El, Augment Orphan": 3,
         "Tannuk, Memorial Ensign": 3, "Titania, Protector of Argoth": 5, "World Shaper": 4,
         "Summon: Titan": 5, "Avenger of Zendikar": 7, "Rampaging Baloths": 6,
         "Omnath, Locus of Rage": 7, "Aftermath Analyst": 2,
         "Icetill Explorer": 4}                 # not Springheart: it must be CAST to bestow
GTUTOR = {"Natural Order": None, "Green Sun's Zenith": 1, "Nature's Rhythm": 2}
LUMRA, SIRE, ASH, CUB = ("Lumra, Bellow of the Woods", "Famished Worldsire",
                         "Ashaya, Soul of the Wild", "Badgermole Cub")
MAZ, BROOD, SPRING, RANGER = ("Mazirek, Kraul Death Priest", "Basking Broodscale",
                              "Springheart Nantuko", "Quirion Ranger")
TOPH, ANALYST = "Toph, Hardheaded Teacher", "Aftermath Analyst"
# cast order once nothing better is on: cheap engine first, then payoffs, then bodies
ORDER = ["Zuran Orb", "Amulet of Vigor", "Need for Speed", "Exploration", BILL, JURI, ZELL,
         "Horizon Explorer", HEART, "Lithatog", RECLAIM, "Orcish Lumberjack", "Lotus Cobra",
         "Iridescent Vinelasher", "Sylvan Safekeeper", "Sabotender", "Tireless Provisioner",
         "Nissa, Resurgent Animist", "Dal R'El, Augment Orphan", "Tannuk, Memorial Ensign",
         "Koth, the Geomancer", "Valakut Exploration", "Retreat to Hagra",
         "Squandered Resources", "Icetill Explorer", "Oracle of Mul Daya",
         "Tezzeret, Cruel Captain", "Mole Man, Moloid Master", "Ramunap Excavator",
         "Crucible of Worlds", TOPH, SOUL, DEMON, EMER, BLOOD, SPEAK, "Augur of Autumn", TRACK,
         BOMB, HARM, NISSA5, "Ancient Greenwarden", RING, SHRED, TORT, ELIXIR, BRAIDS,
         "Dryad of the Ilysian Grove", "Scute Swarm", "Evendo Brushrazer",
         "Traveling Chocobo", "Horn of Greed", "Evolution Sage", "Rydia, Summoner of Mist",
         "The Earth King", "Mayhem Devil", "Ob Nixilis, the Fallen",
         "Titania, Protector of Argoth", "The Gitrog Monster", "Korvold, Fae-Cursed King",
         "Wrenn and Six", "Undergrowth Recon", "Azusa, Lost but Seeking", SPLIT, SEER,
         "Earthbender Ascension", "Conduit of Worlds", "Springbloom Druid", SPAWN, GATE, SCOUR,
         BATS, SHAPER, PRIME, REVOLT, "Mirkwood Pathmaker", "Havoc Jester", TITAN,
         "Harmonious Grovestrider", "Sapling Nursery", MORAUG, "Wound Reflection",
         "Rampaging Baloths", "Omnath, Locus of Rage", "Avenger of Zendikar",
         "Archfiend of Despair",
         "Szarel, Genesis Shepherd", "All Will Be One", "Syr Konrad, the Grim"]
BLANK = ("(blank)", {"cmc": 99, "type_line": "Sorcery", "face_types": ["Sorcery"],
                     "land": False, "pure_land": False})


INFO = {}                                         # land name -> (types, basic, mask, record)
BIT = {"B": 1, "R": 2, "G": 4}
INFO[DRYAD] = (frozenset({"Forest"}), False, 4, None)           # land creature token
SUBSETS = range(1, 8)


def info(nm, rec=None):
    if nm not in INFO:
        t = rec["type_line"].split(" // ")[0]
        INFO[nm] = (frozenset(x for x in ANYB if x in t), "Basic" in t,
                    sum(BIT.get(c, 0) for c in rec["produced_mana"]), rec)
    return INFO[nm]


class Goldfish(slc.Goldfish):
    """The shared goldfish, with named lands and coloured mana.

    L = lands in play [name, tapped, turn]. Colours: src[S] counts this turn's mana that
    can be a colour in S, pip[S] the coloured costs that need one from S; a spell is
    castable when no set S is over-asked (Hall's condition). Generic costs use avail."""

    def __init__(self, library, rng, rocks=None):
        self.L, self.src, self.pip, self.signet, self.split = [], [0] * 8, [0] * 8, False, False
        super().__init__(library, rng, rocks)

    @property
    def lands(self):
        return len(self.L)

    @lands.setter
    def lands(self, v):
        assert v == len(self.L), "change lands through the Trial, not by count"

    def out(self, nm):
        """(amount, colour mask) a land taps for. Uncracked fetches make nothing."""
        yav = False
        for x in self.L:
            if x[0] == YAV:
                yav = True
                break
        if self.split:                              # Tectonic Split: three of any one colour
            return 3, 7
        n = 0 if nm in FETCHES and nm not in ("Myriad Landscape", "Twisted Landscape") \
            else AMOUNT.get(nm, 1)
        return (max(1, n), INFO[nm][2] | 4) if yav else (n, INFO[nm][2])

    def untap(self, endless=False):
        self.src, self.pip = [0] * 8, [0] * 8
        self.avail = 999 if endless else 0
        for x in self.L:
            x[1] = False
            if endless:
                continue
            self.add_mana(*self.out(x[0]))
        if endless:
            self.src = [999] * 8
        self.avail += self.rock_out
        if self.signet:
            self.src = [x + 1 for x in self.src]

    def add_mana(self, n, mask=7):
        self.avail += n
        for S in SUBSETS:
            if S & mask:
                self.src[S] += n

    def need(self, pips):
        return [sum(1 for p in pips if not p & ~S) for S in range(8)]

    def can(self, pips):
        if not pips:
            return True
        for S in SUBSETS:
            k = self.pip[S]
            for p in pips:
                if not p & ~S:
                    k += 1
            if k > self.src[S]:
                return False
        return True

    log = None                                  # a list while a game is being printed

    def note(self, msg):
        if self.log is not None:
            self.log.append(msg)

    def owe(self, pips):
        for S in SUBSETS:
            self.pip[S] += sum(1 for p in pips if not p & ~S)

    def has(self, nm):
        """In hand and castable with this turn's colours."""
        i = self.in_hand(nm)
        return i is not None and self.can(self.hand[i][1].get("pips"))

    def cast(self, nm, cost=None):
        i = self.in_hand(nm)
        rec = self.hand[i] if i is not None else None
        p = rec[1].get("pips") if rec else None
        if not super().cast(nm, cost):
            return False
        self.note(f"  casts {nm} ({cost if cost is not None else int(rec[1]['cmc'])}), {self.avail} mana left")
        if rec[1]["type_line"].startswith(("Instant", "Sorcery")) and nm != "Green Sun's Zenith":
            self.yard.append(rec)
        if p:
            self.owe(p)
        return True

    def deploy_rocks(self):
        had = any(self.in_hand(n) is not None for n in ROCKS if n != "Sol Ring")
        super().deploy_rocks()
        if had and not self.signet and all(self.in_hand(n) is None for n in ROCKS if n != "Sol Ring"):
            self.signet = True
            self.src = [x + 1 for x in self.src]


class Trial:
    def __init__(self, lib, seed, powers, scen, station_first=True):
        self.rng = random.Random(seed)
        for nm, r in lib:
            if nm not in INFO and ds.is_land(r):
                info(nm, r)
        self.g = Goldfish(lib, self.rng, rocks=ROCKS)
        self.combat, self.gain, self.wipe, self.blk = SCEN[scen]
        self.scen = scen
        self.P, self.first = powers, station_first
        self.life, self.decap, self.table, self.kind = [40, 40, 40], None, None, None
        self.bf, self.cr = set(), []             # names; creatures [name, power, sick, tapped]
        self.rd, self.nw, self.nt = {}, {}, {}   # tokens {power: n}: ready, new, new+tapped
        self.qr = self.qn = 0                    # Scouring Swarm copies ready / new
        self.plants = [0, 0, True]               # Avenger: count, power, sick
        self.stun = self.titan = self.extra = 0
        self.left = False
        self.lost, self.sig = [0, 0, 0], None
        self.xsab = 0                            # Springheart copies of Sabotender
        self.sr = self.ss = 0                    # Scute Swarm copies ready / new
        self.charge, self.eb, self.saga = 0, 0, None
        self.inf_lands = self.huge = False
        self.ship, self.tax = False, 0
        self.treas = 0                           # Provisioner Treasures not yet spent
        self.hit = self.dry = self.went = self.dead = False
        self.me, self.debt, self.ringed, self.held, self.why = 40, 0, 0, None, None
        self.rivals = []
        if scen == "pod":
            self.prng = q = random.Random(seed * 7 + 3)      # same rivals for every list
            nm = q.choices(list(RIVALS), [v[0] for v in RIVALS.values()])[0]
            for nm in (nm, "other", "other2"):               # one player rotates the four decks
                _, cdf, fights = RIVALS.get(nm) or OTHER
                u = 100 * q.random()
                k = next((t for t, c in cdf.items() if u <= c), 14) + POD["shift"]
                self.rivals.append([nm, k, fights])
        self.garg = self.burden = self.clues = self.landers = self.boost = 0
        self.prep = self.warped = False
        self.once, self.jw = set(), []           # untappers used this turn; Jeska's Will cards
        self.stat = {"hh": None, "s8": None, "sacs": 0, "nc": 0}

    # -- lands -----------------------------------------------------------------
    def nl(self):
        """Lands you control: Ashaya makes your nontoken creatures Forests as well."""
        return self.g.lands + (len(self.cr) if ASH in self.bf else 0)

    def outlets(self):
        """How many lands we may sacrifice at will."""
        return INF if self.on(*LANDOUT) else self.garg + (HEART in self.bf) * sum(
            1 for x in self.g.L if self.forest(x[0]))

    def forest(self, nm):
        return "Forest" in INFO[nm][0] or self.land(YAV) or self.on("Dryad of the Ilysian Grove")

    def land(self, nm):
        for x in self.g.L:
            if x[0] == nm:
                return True
        return False

    only = False                                 # True while Dark Heart is the outlet
    bass = property(lambda self: self.land("Ba Sing Se"))
    wood = property(lambda self: self.land("Shifting Woodland"))
    field = property(lambda self: self.land(FIELD))

    def colours(self):
        """How many lands in play make each colour."""
        a = b = c = 0
        for x in self.g.L:
            m = INFO[x[0]][2]
            a += m & 1
            b += m >> 1 & 1
            c += m >> 2
        return [a, b, c]

    def worth(self, mask, k):
        v = 0.0
        if mask & 1:
            v += 1 / (1 + k[0]) ** 2
        if mask & 2:
            v += 1 / (1 + k[1]) ** 2
        if mask & 4:
            v += 1 / (1 + k[2]) ** 2
        return v

    def search(self, types, basic, n=1, same=False):
        """Take up to n matching lands out of the library, colours we lack first."""
        g, got, k = self.g, [], self.colours()
        for _ in range(n):
            best = None
            for i in range(g.ptr, len(g.deck)):
                nm = g.deck[i][0]
                t = INFO.get(nm)
                if not t or not t[0] & types or basic and not t[1] or same and got \
                        and not t[0] & INFO[got[0]][0]:
                    continue
                v = self.worth(t[2], k) - 0.01 * t[1]          # keep basics for basic-only
                if best is None or v > best[0]:
                    best = (v, i, nm)
            if best is None:
                break
            got.append(best[2])
            g.deck[best[1]] = g.deck[-1]
            g.deck.pop()
            for j in range(3):
                k[j] += INFO[best[2]][2] >> j & 1
        return got

    def targets(self, nm):
        """Colours a fetch can still find (0 = nothing left to find)."""
        if nm in SELFSAC:
            types, basic = SELFSAC[nm], True
        else:
            types, basic = CRACK[nm][:2]
        g, m = self.g, 0
        for i in range(g.ptr, len(g.deck)):
            t = INFO.get(g.deck[i][0])
            if t and t[0] & types and (t[1] or not basic):
                m |= t[2]
        return m

    def enters_tapped(self, nm):
        if nm in TAPPED:
            return True
        if nm in UNLESS:
            types, n, basic = UNLESS[nm]
            return sum(1 for x in self.g.L if INFO[x[0]][0] & types
                       and (INFO[x[0]][1] or not basic)) < n
        return False

    def arrive(self, names, tapped=None):
        """Lands enter together. tapped None = each land's own rule."""
        g, amulet = self.g, self.on("Amulet of Vigor", "Horizon Explorer")
        g.split = SPLIT in self.bf
        for nm in names:
            t = bool(tapped or self.enters_tapped(nm)) and not amulet
            g.L.append([nm, t, self.T])
            if not t:
                g.add_mana(*g.out(nm))
                self.me -= 2 * (nm in SHOCKS)
            if nm == SAGA:
                self.saga = self.T
        self.landfall(len(names), names=names)
        for nm in sorted(names, key=lambda n: n == LOTUS):   # our triggers: we pick the order
            if self.table:
                return
            if nm in SELFSAC and self.land(nm):
                self.leave(nm)
                self.sac(name=nm)
                got = self.search(SELFSAC[nm], True)
                if got:
                    self.arrive(got, True)
            elif nm == LOTUS:
                for _ in range(2):
                    self.lose(skip=LOTUS)

    def leave(self, nm):
        i = next(i for i, x in enumerate(self.g.L) if x[0] == nm)
        if nm == SAGA:
            self.saga = None
        return self.g.L.pop(i)

    def lose(self, skip=None):
        """Sacrifice the land we need least."""
        k, best = self.colours(), None
        only = self.only
        for x in self.g.L:
            nm = x[0]
            if nm == skip or only and not self.forest(nm):
                continue
            v = AMOUNT.get(nm, 1) + self.worth(INFO[nm][2], k) + (
                3 if nm in (SAGA, FIELD) or nm in CRACK and not x[1] and self.targets(nm)
                else 1 if nm in (YAV, "Ba Sing Se") else 0) - (nm in DEATH)
            if best is None or v < best[0]:
                best = (v, x)
        if best is None:
            return False
        x, tok = best[1], best[1][0] == DRYAD
        self.g.L.remove(x)
        if x[0] == SAGA:
            self.saga = None
        self.sac(name=x[0], age=self.T - x[2], to_yard=not tok, token=tok, creature=tok)
        return True

    def dryads(self, n):
        """Awaken the Woods: n 1/1 Forest Dryad land creature tokens (they are summoning sick,
        so no mana this turn; tapping them to station the ship is fine)."""
        for _ in range(n):
            self.g.L.append([DRYAD, False, self.T])
        self.entered(n)
        self.landfall(n, names=[DRYAD] * n)

    def crack(self, slow):
        """Crack one untapped fetch. slow: only those whose land arrives tapped."""
        g = self.g
        for x in g.L:
            nm = x[0]
            if nm not in CRACK or x[1]:
                continue
            types, basic, n, tap, cost = CRACK[nm]
            if tap is None:
                tap = g.lands < 5                               # itself included
            if slow and not tap:
                continue
            own = g.out(nm)[0]
            if g.avail < cost + own:
                continue
            got = self.search(types, basic, n, same=True)
            if not got:
                continue
            g.avail -= cost + own
            self.me -= nm not in FREEFETCH
            self.leave(nm)
            self.sac(name=nm)
            self.arrive(got, tap)
            return True
        return False

    def payoff(self):
        return self.charge >= 8 or self.count(SLUG) or self.count(TSLUG) or self.lfmana() \
            or self.on(TITANIA, KORV, "Mayhem Devil", "Scute Swarm", "Valakut Exploration",
                       "The Gitrog Monster", "Evendo Brushrazer", SPAWN, SCOUR, JURI, BILL, HARM,
                       TRACK, *LFTOKEN)

    def thirsty(self):
        """Would more or other-coloured mana let us cast something now?"""
        g = self.g
        k = sum(1 for x in g.L if x[0] in CRACK and not x[1])
        if not self.ship and (g.avail < 4 + self.tax <= g.avail + k
                              or not g.can((1, 2, 4))):
            return True
        return any(not ds.is_land(r) and (g.avail < r["cmc"] <= g.avail + k
                   or r["cmc"] <= g.avail and not g.can(r.get("pips"))) for _, r in g.hand)

    def score(self, nm):
        """How good a land drop is this land right now?"""
        k = self.colours()
        if nm in FETCHES:
            m = self.targets(nm)
            if not m:
                return -1.0 + (2 if self.payoff() else 0)
            slow = nm in SELFSAC or CRACK[nm][3]
            v = 1.5 * self.worth(m, k) + (1.5 if self.payoff() else 0)
        else:
            slow = self.enters_tapped(nm)
            v = 1.5 * self.worth(INFO[nm][2], k)
        if nm == LOTUS and self.g.lands < 3:
            return -5.0
        if nm == SAGA:
            v += 0.8
        if nm in (DAK, "Boseiju, Who Endures", "Takenuma, Abandoned Mire", "Bojuka Bog"):
            v -= 0.4
        return v + (0.3 if self.T == 1 else 0) if slow else v + (1 if self.T > 1 else 0)

    def from_yard(self):
        """Best land in the graveyard, removed from it."""
        g = self.g
        i = max((i for i, (_, r) in enumerate(g.yard) if ds.is_land(r)),
                key=lambda i: self.score(g.yard[i][0]))
        return g.yard.pop(i)

    # -- damage ----------------------------------------------------------------
    def _chk(self, kind):
        dead = sum(x <= 0 for x in self.life)
        if dead and self.decap is None:
            self.decap = self.T
        if dead == 3 and self.table is None:
            self.table, self.kind = self.T, kind

    def each(self, n, kind):
        if n and self.table is None:
            n *= 1 + (BLOOD in self.bf)
            self.lost = [y + n if x > 0 else y for x, y in zip(self.life, self.lost)]
            self.life = [x - n if x > 0 else x for x in self.life]
            self.stat["nc"] += n
            self._chk(kind)

    def one(self, n, kind):
        live = [i for i in range(3) if self.life[i] > 0]
        if n and live:
            i = min(live, key=lambda i: self.life[i])
            n *= 1 + (BLOOD in self.bf)
            self.life[i] -= n
            self.lost[i] += n
            self._chk(kind)

    def win(self, kind):
        self.life = [0, 0, 0]
        self._chk(kind)

    def dmg(self, x=1):
        return x + 2 if self.left and REVOLT in self.bf else x

    def entered(self, n, token=True, creature=True):
        """n creatures (or other tokens) arrive: Bats and Gatekeeper see them."""
        if token and BATS in self.bf:
            self.each(n, "token pings")
        if creature and GATE in self.bf:
            self.each(n * self.dmg(), "token pings")

    def ctr(self, n, times=1):
        """n counters go on a permanent, `times` separate permanents."""
        if AWBO in self.bf:
            for _ in range(min(times, 130)):
                self.one(self.dmg(n), "All Will Be One")

    def grow(self, nm, n):
        for c in self.cr:
            if c[0] == nm:
                c[1] += n
                self.ctr(n)

    def mill(self, k):
        names = self.g.mill(k)
        self.binned(names)
        li = [n for n in names if n in INFO]
        if li and self.on("The Gitrog Monster"):    # one or more at once: one card
            self.g.draw(1)
        if li and SHRED in self.bf and not self.table:
            for n in li:
                self.g.take_yard(n)
            self.arrive(li, True)

    def binned(self, names):
        k = sum(1 for n in names if n.lower() in self.P)
        if k and KONRAD in self.bf:
            self.each(k * self.dmg(), "Syr Konrad")

    def bodies(self):
        """(power, toughness, count, owner) of every token and creature."""
        out = [(p, {5: 3, 3: 4}.get(p, max(1, p)), n, d) for d in (self.nt, self.nw, self.rd)
               for p, n in d.items() if n > 0]
        out += [(1, 1, getattr(self, a), a) for a in ("sr", "ss", "qr", "qn")
                if getattr(self, a) > 0]
        return out

    def finish(self, all_in=True):
        """Second main phase: turn bodies and spare mana into life loss."""
        g = self.g
        if self.table:
            return
        if JARAD in self.bf:
            while g.avail >= 3 and not self.table:
                tok = max((b for b in self.bodies() if isinstance(b[3], dict)),
                          key=lambda b: b[0], default=None)
                big = max((c for c in self.cr if c[0] != JARAD), key=lambda c: c[1],
                          default=None) if all_in else None
                if big and (not tok or self.power(big) > tok[0]):
                    self.cr.remove(big)
                    self.bf.discard(big[0])
                    x, isn = self.power(big), False
                elif tok and (tok[0] >= 4 or all_in and tok[0] > 0):
                    tok[3][tok[0]] -= 1
                    x, isn = tok[0], True
                else:
                    break
                g.pay(3)
                self.each(x, "Jarad")
                self.sac(land=False, token=isn, creature=True)
        if all_in and g.has(HOOK) and g.avail >= 3:
            best = max(range(1, g.avail - 1), key=lambda X: (sum(
                b[2] for b in self.bodies() if b[1] <= X), -X))
            n = sum(b[2] for b in self.bodies() if b[1] <= best)
            if n:
                g.pay(best + 2)
                g.hand.pop(g.in_hand(HOOK))
                self.each(n * (1 + (self.dmg() if KONRAD in self.bf else 0)), "Meathook")
                for b in self.bodies():
                    if b[1] <= best:
                        if isinstance(b[3], dict):
                            b[3][b[0]] = 0
                        else:
                            setattr(self, b[3], 0)
                self.left = True
        if all_in and self.on(*BODYOUT):                     # sacrifice every token for free
            per = (HOOK in self.bf) + (self.dmg() if KONRAD in self.bf else 0) \
                + (BATS in self.bf)
            pings = sum(nm in self.bf for nm in ("Mayhem Devil", "Havoc Jester", BOMB))
            n = sum(b[2] for b in self.bodies()) if per or pings else 0
            if BOMB in self.bf:
                n += len(self.cr)                            # nontoken creatures as well
            self.left = self.left or n > 0
            self.each(n * per, "tokens sacrificed")
            for _ in range(min(400, n * pings)):
                if self.table:
                    return
                self.one(self.dmg(), "tokens sacrificed")
            ju = next((c for c in self.cr if c[0] == JURI), None)
            if ju:
                self.one(ju[1] + n, "Juri")
        if all_in and g.has(EXS) and g.avail >= 3:
            self.each(g.avail - 2, EXS)
            g.pay(g.avail)
        if KONRAD in self.bf:                                # {1}{B}: each player mills one
            while g.avail >= 2 and not self.table:
                g.pay(2)
                self.mill(1)
                k = sum(self.rng.random() < 0.28 for _ in range(3))
                if k:
                    self.each(k * self.dmg(), "Syr Konrad")

    def power(self, c):
        return self.nl() if c[0] in BIG else c[1]

    def close(self):
        """Would fighting now and cashing everything in kill the table? Then do it."""
        if self.table or not (self.on(KONRAD, JARAD, *BODYOUT) or self.g.has(HOOK)
                              or self.g.has(EXS)):
            return self.table is not None
        d = self.clone()
        if d.combat:
            d.fight()
        d.finish()
        d.endstep()
        if d.table:
            self.adopt(d)
            return True
        return False

    def make(self, p, n=1, tapped=False):
        d = self.nt if tapped else self.nw
        d[p] = min(CAP, d.get(p, 0) + n)
        self.entered(n)

    def endstep(self):
        g = self.g
        if BRAIDS in self.bf and not self.table and g.lands >= 4:
            self.lose()                                 # each opponent: match it, or lose 2
            for i in range(3):
                if self.life[i] > 0 and self.rng.random() < 0.67:
                    x = 2 * (1 + (BLOOD in self.bf))
                    self.life[i] -= x
                    self.lost[i] += x
                    g.draw(1)
            self._chk("Braids")
        if self.vex and not self.table:
            left = [c for c in g.hand if any(c is v for v in self.vex)]
            g.hand[:] = [c for c in g.hand if not any(c is v for v in self.vex)]
            g.yard.extend(left)
            if left:
                self.each(self.dmg(len(left)), "Valakut Exploration")
            self.vex = []
        for _ in range(self.count(DOUBLE)):
            if self.table:
                return
            now = self.lost[:]
            for i in range(3):
                if self.life[i] > 0:
                    x = now[i] * (1 + (BLOOD in self.bf))
                    self.life[i] -= x
                    self.lost[i] += x
            self._chk("end-step doubling")

    # -- queries ---------------------------------------------------------------
    def on(self, *names):
        return not self.bf.isdisjoint(names)

    def count(self, table):
        return len(self.bf.intersection(table))

    def lfmana(self):
        return self.count(LFMANA) * (2 if self.on("Traveling Chocobo", "Ancient Greenwarden") else 1)

    def yl(self):
        return sum(1 for _, r in self.g.yard if ds.is_land(r))

    def in_lib(self, nm):
        return any(self.g.deck[i][0] == nm for i in range(self.g.ptr, len(self.g.deck)))

    def pw(self, nm):
        return self.nl() if nm in BIG else (self.P.get(nm.lower()) or 0)

    # -- events ----------------------------------------------------------------
    def sac(self, land=True, name=None, to_yard=True, token=False,
            creature=False, age=0):
        g = self.g
        self.left = True
        if MAZ in self.bf:
            for c in self.cr:
                c[1] += 1
            self.ctr(1, len(self.cr) + sum(b[2] for b in self.bodies())
                     if AWBO in self.bf else 0)
            self.rd, self.nw, self.nt = ({p + 1: n for p, n in d.items()}
                                         for d in (self.rd, self.nw, self.nt))
        if land:
            self.stat["sacs"] += 1
            if to_yard:
                g.yard.append((name, INFO[name][3]))
            if not creature and self.on("The Gitrog Monster"):   # earthbent lands die, too
                g.draw(1)
            if self.charge >= 8:
                self.each(2, "drain")
            if name in DEATH:
                self.make(DEATH[name])
            if name == HATCH and age > 0:
                self.make(1, age)
            if TITANIA in self.bf:
                self.make(5)
            if self.on("Squandered Resources"):
                g.add_mana(1)
            if SCOUR in self.bf:
                n = 1 + self.qr + self.qn
                if self.yl() >= 7:
                    self.qn = min(CAP, self.qn + n)
                    self.entered(n)
                else:
                    self.make(1, n, tapped=True)
            if PRIME in self.bf:
                self.make(4, tapped=True)
                if self.stun:
                    self.stun -= 1
                else:
                    for c in self.cr:
                        if c[0] == PRIME:
                            c[3] = False
        if token and BATS in self.bf:
            self.each(1, "token pings")
        for nm in ("Mayhem Devil", "Havoc Jester"):
            if nm in self.bf:
                self.one(self.dmg(), "drain")
        if creature and KONRAD in self.bf:
            self.each(self.dmg(), "Syr Konrad")
        if creature and HOOK in self.bf:
            self.each(1, "Meathook")
        if KORV in self.bf:
            g.draw(1)
            self.grow(KORV, 1)
        if JURI in self.bf:
            self.grow(JURI, 1)
        if not token and "Szarel, Genesis Shepherd" in self.bf:
            c = max((c for c in self.cr if c[0] != "Szarel, Genesis Shepherd"
                     and c[0] not in BIG), key=lambda c: (not c[3], c[1]), default=None)
            if c:
                n = next(x[1] for x in self.cr if x[0] == "Szarel, Genesis Shepherd") \
                    if any(x[0] == "Szarel, Genesis Shepherd" for x in self.cr) else 2
                c[1] += n
                self.ctr(n)
        if not token and self.on("Evendo Brushrazer"):
            g.draw(1)
        if not token and SPAWN in self.bf and not self.table:    # Spawn token -> {C}
            self.entered(1)
            g.add_mana(1, 0)
            self.sac(land=False, token=True, creature=True)

    def landfall(self, n=1, tapped=False, names=()):
        g, dbl = self.g, 2 if self.on("Traveling Chocobo", "Ancient Greenwarden") else 1
        if tapped and self.on("Amulet of Vigor", "Horizon Explorer"):
            g.add_mana(n)
        k0 = self.sr + self.ss              # Scutes already here when these lands enter together
        seven = self.field and len({x[0] for x in g.L}) >= 7
        for j in range(n):
            if self.table:
                return
            self.lf += 1
            self.each(((self.count(DAMAGE) + self.xsab) * self.dmg() + self.on("Retreat to Hagra")) * dbl,
                      "landfall pings")
            for nm, (_, x) in TSLUG.items():
                if nm in self.bf:
                    self.one((self.dmg(x) if x == 1 else x) * dbl, "landfall pings")
            g.add_mana(self.lfmana())
            self.treas += dbl * ("Tireless Provisioner" in self.bf)
            if NIX in self.bf:
                self.grow(NIX, 3 * dbl)
            if SPRING in self.bf:
                if "Sabotender" in self.bf and g.avail >= 2 and self.xsab < 200:
                    g.pay(2)
                    self.xsab += 1
                    self.entered(1)
                else:
                    self.make(1, dbl)
            if self.on("Koth, the Geomancer") and j < len(names) and (
                    "Mountain" in INFO[names[j]][0] or self.on("Dryad of the Ilysian Grove")):
                g.add_mana(1, 2)
            if BILL in self.bf:                             # on whoever crews or attacks best
                c = max((c for c in self.cr if c[0] not in BIG),
                        key=lambda c: (not c[3], c[1]), default=None)
                if c:
                    c[1] += dbl
                    self.ctr(1, dbl)
            if HARM in self.bf:
                self.boost += dbl
            if TRACK in self.bf:
                self.clues += dbl
                self.entered(dbl, creature=False)
            if self.lf == 2 and self.on("Tannuk, Memorial Ensign"):
                g.draw(1)
            if self.lf == 2 and self.on("Nissa, Resurgent Animist"):
                g.draw(1)
            if self.on("Valakut Exploration") and g.ptr < len(g.deck):
                card = tuple(list(g.deck[g.ptr]))
                g.ptr += 1
                g.hand.append(card)
                self.vex.append(card)
            if self.on("Icetill Explorer"):
                self.mill(1)
            if self.on("Mole Man, Moloid Master"):
                self.make(1)
            for nm, p in LFTOKEN.items():
                if nm in self.bf:
                    self.make(p, dbl)
            if seven:                                       # Field of the Dead
                self.make(2)
            if "Tireless Provisioner" in self.bf and self.on(BATS, "Mayhem Devil",
                                                             "Havoc Jester"):
                self.entered(1, creature=False)             # Treasure, cracked for mana
                self.sac(land=False, token=True)
            if self.plants[0]:
                self.plants[1] += 1
                self.ctr(1, self.plants[0])
            if MORAUG in self.bf:
                self.extra = min(10, self.extra + dbl)
            if self.on("Evolution Sage") and self.charge:
                self.charge += 1
                self.ctr(1)
                for c in self.cr:                           # proliferate their +1/+1 counters
                    if c[0] not in BIG and c[1] > (self.P.get(c[0].lower()) or 0):
                        c[1] += 1
                        self.ctr(1)
            if self.on("Scute Swarm"):
                if self.nl() >= 6:
                    self.ss = min(self.ss + k0, CAP)
                    self.entered(k0)
                else:
                    self.make(1, k0)
            if self.on("Rydia, Summoner of Mist"):
                li = [i for i, (_, r) in enumerate(g.hand) if ds.is_land(r)]
                if len(li) > 1:
                    g.yard.append(g.hand.pop(li[0]))
                    g.draw(1)

    def land_source(self):
        g = self.g
        if any(ds.is_land(r) for _, r in g.hand):
            return "hand"
        if self.on(*YARD) and self.yl():
            return "yard"
        if self.on(*TOP) and g.ptr < len(g.deck) and ds.is_land(g.deck[g.ptr][1]):
            return "top"
        return None

    def play_land(self):
        g, src = self.g, self.land_source()
        if src is None or self.drops <= 0:
            return False
        self.drops -= 1
        yard = self.on(*YARD) and self.yl()
        if src == "top":
            nm = g.deck[g.ptr][0]
            g.ptr += 1
        else:
            i = max((i for i, (_, r) in enumerate(g.hand) if ds.is_land(r)),
                    key=lambda i: self.score(g.hand[i][0]), default=None)
            if yard and (i is None or any(n in FETCHES and self.targets(n)
                                          for n, _ in g.yard)):
                nm = self.from_yard()[0]
            else:
                nm = g.hand.pop(i)[0]
        if self.on("Horn of Greed"):
            g.draw(1)
        g.note(f"  land: {nm}" + ("" if src == "hand" else f" ({src})"))
        self.arrive([nm])
        return True

    def cycle(self, keep=0):
        """Sacrifice an earthbent land for nothing: it comes straight back."""
        if not self.outlets():
            return
        while self.eb > keep and self.outlets() and not self.table and (
                self.charge >= 8 or self.count(SLUG) or self.count(TSLUG) or self.lfmana()
                or self.on("Titania, Protector of Argoth", "Mayhem Devil")):
            self.eb -= 1
            if not self.on(*LANDOUT) and self.garg:
                self.garg -= 1
            self.sac(to_yard=False)
            self.landfall(1, tapped=True)

    # -- casting ---------------------------------------------------------------
    def after_cast(self):
        if self.on(TOPH):
            self.eb += 1
            self.ctr(1)

    def put(self, nm):
        """nm arrives on the battlefield."""
        self.bf.add(nm)
        g = self.g
        if nm in PERMIT:
            self.drops += 1 + (nm == "Azusa, Lost but Seeking")
        if nm.lower() in self.P and nm != GATE:
            self.entered(1, token=False)
        if nm == "Scute Swarm":
            self.ss += 1
        elif nm.lower() in self.P or nm == SPRING:
            self.cr.append([nm, self.pw(nm), True, False])
        if ASH in self.bf and nm.lower() in self.P and nm != SPRING:
            self.landfall(1)                    # creatures enter as lands (ruling)
            if self.table:
                return
        if nm == CUB:
            self.eb += 1
        elif nm == "The Earth King":
            self.make(4)
        elif nm == "Woe Strider":
            self.make(0)
        elif nm == PRIME:
            self.stun = 6
            self.cr[-1][3] = True
        elif nm == TITAN:
            self.titan = 1
            self.mill(5)
        elif nm == "Avenger of Zendikar":
            self.plants = [g.lands, 0, True]
            self.entered(g.lands)
        elif nm == "Springbloom Druid" and g.lands >= 2:
            self.lose()
            self.arrive(self.search(ANYB, True, 2), True)
        elif nm == "Earthbender Ascension":
            self.eb += 1
            self.arrive(self.search(ANYB, True), True)
        elif nm == ANALYST:
            self.mill(3)
        elif nm == LUMRA:
            self.mill(4)
            self.reclaim()
        elif nm == "Titania, Protector of Argoth" and self.yl():
            self.arrive([self.from_yard()[0]])
        elif nm == "Iridescent Vinelasher" and g.avail >= 2:
            g.pay(2)
            self.make(1)
        elif nm == "Korvold, Fae-Cursed King" and g.lands > 3:
            self.lose()
        elif nm == "Tezzeret, Cruel Captain":
            if self.on(*LANDOUT) or not self.in_lib("Zuran Orb"):
                self.acts += 1                          # 0: untap the ship right away
            else:
                g.fetch("Zuran Orb")
        elif nm == SPEAK and g.hand:
            w = self.wish(lambda n: n.lower() in self.P)
            if w and g.fetch(w):
                self.discard_worst(w)
        elif nm == TOPH and g.hand:
            w = self.rebuy(False)
            if w:
                g.hand.append(g.take_yard(w))
                self.discard_worst(w)
        elif nm == EWIT:
            w = self.rebuy(True)
            if w:
                g.hand.append(g.take_yard(w))
        elif nm == EMER:
            self.prep = True
        elif nm == DEMON:
            w = self.wish(lambda n: True)
            if w and g.fetch(w):
                self.toss()
        elif nm == SOUL and self.yl():
            self.arrive([self.from_yard()[0]], True)
        elif nm == TORT:
            self.mill(3)
            if self.yl():
                self.arrive([self.from_yard()[0]], True)
        elif nm == RING:
            self.burden, self.ringed = 1, self.T
            g.draw(1)
        elif nm == SPLIT:
            for _ in range(-(-g.lands // 2)):
                self.lose()
            g.split = True

    def toss(self):
        """Discard a card at random."""
        g = self.g
        if g.hand:
            nm, r = c = g.hand.pop(self.rng.randrange(len(g.hand)))
            g.yard.append(c)
            self.binned([nm])
            if ds.is_land(r) and self.on("The Gitrog Monster"):
                g.draw(1)

    def rebuy(self, any_card):
        """Best card to take back from the graveyard, or None."""
        g = self.g
        spells = [n for n in RETURN if g.in_yard(n)]
        if spells and (self.yl() >= 3 or self.outlets()):
            return spells[0]
        if any_card:
            if not self.on(*LANDOUT) and not any(g.has(n) for n in LANDOUT):
                w = next((n for n in LANDOUT if g.in_yard(n)), None)
                if w:
                    return w
            return next((n for n in (ANALYST, ASH, TITANIA, NIX, "Icetill Explorer", KORV)
                         if g.in_yard(n)), None)
        return next((n for n in ("Crop Rotation", "Gamble", "Night's Whisper", "Skyshroud Claim",
                                 "Harrow") if g.in_yard(n)), None)

    def discard_worst(self, keep):
        """A spare land goes first; a land we still need for a drop goes last."""
        g = self.g
        idx = [i for i, (n, _) in enumerate(g.hand) if n != keep]
        if idx:
            land = [i for i in idx if ds.is_land(g.hand[i][1])]
            rest = [i for i in idx if i not in land]
            i = land[0] if land and (len(land) > 1 or g.lands >= 5 or not rest) \
                else max(rest, key=lambda i: g.hand[i][1]["cmc"])
            g.note(f"  discards {g.hand[i][0]}")
            g.yard.append(g.hand.pop(i))

    def cast(self, nm, cost):
        if not self.g.cast(nm, cost):
            return False
        self.after_cast()
        self.put(nm)
        return True

    def reclaim(self):
        g = self.g
        names = [n for n, r in g.yard if ds.is_land(r)]
        g.yard[:] = [c for c in g.yard if not ds.is_land(c[1])]
        self.arrive(names, True)

    def fodder(self):
        c = [x for x in self.cr if x[0] in GREEN or x[0] in (
            ANALYST, "Icetill Explorer", "Oracle of Mul Daya", "Ramunap Excavator",
            "Evolution Sage", "Formidable Speaker", "Rydia, Summoner of Mist",
            "The Earth King", "Mole Man, Moloid Master", "Horizon Explorer",
            "Orcish Lumberjack", TOPH, "Springbloom Druid", "Mirkwood Pathmaker",
            "Azusa, Lost but Seeking", EWIT, EMER, SPEAK, TORT, "Augur of Autumn", TRACK, BILL,
            "Dryad of the Ilysian Grove", RECLAIM)]
        c = [x for x in c if x[0] not in (ASH, CUB, RANGER, MAZ, SPRING, LUMRA)
             and x[0] not in LFMANA and x[0] not in SLUG and x[0] not in LANDOUT]
        return min(c, key=lambda x: x[1], default=None)

    def green_token(self):
        return next((p for p in (4, 5) for d in (self.rd, self.nw, self.nt)
                     if d.get(p, 0) > 0 and self.on(TITANIA, PRIME, "The Earth King",
                                                    *LFTOKEN)), 0)

    def route(self, nm, cost, used):
        """Cheapest way to have nm on the battlefield: (mana, how)."""
        if nm in self.bf:
            return 0, None
        if self.g.has(nm):
            return cost, "hand"
        if nm in GREEN and self.in_lib(nm):
            best = (INF, None)
            for t, plus in GTUTOR.items():
                if t in used or not self.g.has(t):
                    continue
                if t == "Natural Order":
                    if self.fodder() or self.green_token():
                        best = min(best, (4, t), key=lambda x: x[0])
                else:
                    best = min(best, (GREEN[nm] + plus, t), key=lambda x: x[0])
            return best
        return INF, None

    def fulfil(self, nm, mana, how):
        g = self.g
        if how is None:
            return
        if how == "hand":
            self.cast(nm, mana)
            return
        g.cast(how, mana)
        self.after_cast()
        if how == "Natural Order":
            f = self.fodder()
            if f:
                self.cr.remove(f)
                self.bf.discard(f[0])
                if f[0] == SHAPER:
                    self.reclaim()
            else:
                p = self.green_token()
                for d in (self.nt, self.nw, self.rd):
                    if d.get(p, 0) > 0:
                        d[p] -= 1
                        break
            self.sac(land=False, token=not f, creature=True)
        g.fetch(nm)
        i = g.in_hand(nm)
        if i is not None:
            g.hand.pop(i)
            self.put(nm)

    # -- loops -----------------------------------------------------------------
    def pays(self, landfall, landsac, creature):
        """names -> cost of anything that turns the loop into a kill."""
        out = {}
        if landfall:
            out.update(SLUG)
            out.update({n: c for n, (c, _) in TSLUG.items()})
            if len(self.g.deck) - self.g.ptr >= max(self.life):
                out["Valakut Exploration"] = 3
        if landsac or creature:
            out["Mayhem Devil"] = 3
        if creature:
            out[BOMB] = 2
            out.update({"Syr Konrad, the Grim": 5, "The Meathook Massacre": 2})
        return out

    def pick(self, table, used):
        best = (INF, None, None)
        for nm, c in table.items():
            m, how = self.route(nm, c, used)
            if m < best[0]:
                best = (m, how, nm)
        return best

    def assemble(self, slots, extra, kind, free_pay=False):
        """slots = [{name: cost}]; cast what is missing if affordable, then win."""
        used, plan, tot = set(), [], extra
        for s in slots:
            if free_pay and s is slots[-1]:
                continue
            m, how, nm = self.pick(s, used)
            tot += m
            if tot > self.g.avail:
                return False
            if how in GTUTOR:
                used.add(how)
            plan.append((nm, m, how))
        for nm, m, how in plan:
            self.fulfil(nm, m, how)
        self.win(kind)
        return True

    def loops(self):
        g = self.g
        if self.table:
            return True
        ship = self.charge >= 8
        lsac = dict(LANDOUT)
        # Mazirek + Broodscale
        a, b = self.route(MAZ, 5, set()), self.route(BROOD, 2, set())
        if a[0] + b[0] <= g.avail and not self.huge:
            conv = self.pick(self.pays(False, False, True), {a[1]})
            if a[0] + b[0] + conv[0] <= g.avail:
                return self.assemble([{MAZ: 5}, {BROOD: 2}, self.pays(False, False, True)], 0,
                                     "Mazirek loop")
            if g.has("Exsanguinate") and a[0] + b[0] + 2 <= g.avail:
                self.win("Mazirek loop")
                return True
            if (self.on("Jarad, Golgari Lich Lord") or g.has("Jarad, Golgari Lich Lord")
                    and a[0] + b[0] + 7 <= g.avail):
                self.win("Mazirek loop")
                return True
            self.fulfil(MAZ, *a)
            self.fulfil(BROOD, *b)
            self.huge = True
            if self.ship:
                self.charge = max(self.charge, 8)
        # Ashaya + Cub + outlet (Cub must arrive after Ashaya, or be earthbent again)
        cub = 2 if g.has(CUB) else (3 if self.on(CUB) and self.bass else
                                    (1 if self.on(CUB) and self.on(TOPH) else INF))
        if cub < INF or self.in_lib(CUB):
            slots = [{ASH: 5}, {**lsac, **BODYOUT}, self.pays(True, True, True)]
            if cub == INF:
                slots.insert(1, {CUB: 2})
                if self.on(CUB):
                    slots = None
            extra = 0 if cub == INF else cub
            if slots and self.assemble(slots, extra, "Ashaya + Cub loop", ship):
                return True
        # Ashaya + Quirion Ranger
        if any(not c[2] and c[0] != RANGER for c in self.cr) and self.assemble(
                [{ASH: 5}, {RANGER: 1}, self.pays(True, False, False)], 0,
                "Ashaya + Ranger loop"):
            return True
        # Springheart on an earthbent land
        if self.drops > 0 and self.land_source():
            slots = [{SPRING: 2}, dict(LFMANA)]
            extra = 0
            if self.eb <= 0:
                if self.bass and g.avail >= 3:
                    extra = 3
                else:
                    slots.append({CUB: 2})
            if not self.on(CUB) or self.eb > 0 or self.bass:
                if self.assemble(slots + [self.pays(True, False, False)], extra,
                                 "Springheart loop"):
                    return True
                if ship and self.assemble(slots + [lsac], extra, "Springheart loop"):
                    return True
                if self.on("Evolution Sage") and self.charge and self.assemble(
                        slots + [lsac], extra, "Springheart loop"):
                    return True
                tot = sum(self.pick(s, set())[0] for s in slots) + extra
                if tot <= g.avail and not self.inf_lands:       # endless lands, untap, win
                    for s in slots:
                        m, how, nm = self.pick(s, set())
                        self.fulfil(nm, m, how)
                    self.inf_lands = True
        # Shifting Woodland + Analyst, Springheart on Lumra
        eng = self.lfmana() or self.on("Squandered Resources", "Amulet of Vigor")
        if eng and self.on(*LANDOUT) and (ship or self.count(SLUG) or self.count(TSLUG)
                                          or self.on("Mayhem Devil", "Valakut Exploration")):
            if self.wood and g.in_yard(ANALYST) and g.avail >= 8 and g.lands >= 8:
                types = {t for _, r in g.yard for t in ("Creature", "Land", "Artifact",
                         "Enchantment", "Instant", "Sorcery", "Planeswalker")
                         if t in r["type_line"]}
                if len(types) >= 4:
                    self.win("Shifting Woodland loop")
                    return True
            if self.on(LUMRA) and g.has(SPRING) and g.avail >= 3 and self.drops > 0 \
                    and self.land_source():
                self.win("Lumra loop")
                return True
        if self.inf_lands and g.avail > 900:
            if (g.has("Exsanguinate") or self.on("Scute Swarm")
                    or (self.ship and self.on(*LANDOUT)) or
                    self.pick(self.pays(True, True, False), set())[0] < INF):
                self.win("Springheart loop")
                return True
        return self.table is not None

    # -- the big turn ------------------------------------------------------------
    def clone(self):
        c, g = Trial.__new__(Trial), Goldfish.__new__(Goldfish)
        c.__dict__.update(self.__dict__)
        g.__dict__.update(self.g.__dict__)
        g.deck, g.hand, g.yard = g.deck[:], g.hand[:], g.yard[:]
        g.log = g.log[:] if g.log is not None else None
        g.L, g.src, g.pip = [x[:] for x in g.L], g.src[:], g.pip[:]
        c.g, c.rng = g, random.Random(self.T)
        c.life, c.lost, c.vex, c.plants = self.life[:], self.lost[:], self.vex[:], self.plants[:]
        c.bf, c.cr = set(self.bf), [x[:] for x in self.cr]
        c.rd, c.nw, c.nt = dict(self.rd), dict(self.nw), dict(self.nt)
        c.once, c.jw = set(self.once), self.jw[:]
        c.crewed, c.stat = {k: dict(v) for k, v in self.crewed.items()}, dict(self.stat)
        return c

    def adopt(self, d):
        """Take over a played-out copy. The Goldfish object stays the same one, because the
        turn loop holds a reference to it (it used to go on with the old hand and mana)."""
        g, rng = self.g, self.rng
        self.__dict__.update(d.__dict__)
        g.__dict__.update(d.g.__dict__)
        self.g, self.rng, self.went, self.dry = g, rng, True, False

    def stopped(self):
        """A mass return is cast into open blue mana. Veil of Summer or Deflecting Swat
        (new target: Swat itself) beats one counterspell."""
        if self.dry or not self.held:
            return False
        g, self.held = self.g, False
        if g.has("Veil of Summer") and g.avail >= 1:
            g.cast("Veil of Summer", 1)
            return False
        if self.ship and g.discard("Deflecting Swat"):
            return False
        g.note("  !! mass return COUNTERED")
        return True

    def burst(self):
        """HONEST: decide on a copy with a reshuffled library and no counterspell in sight,
        then play the real cards and live with the result."""
        if not HONEST or self.dry or self.table:
            return self._burst()
        d = self.clone()
        d.dry, d.went = True, False
        tail = d.g.deck[d.g.ptr:]
        random.Random(self.T * 31 + len(tail)).shuffle(tail)
        d.g.deck[d.g.ptr:] = tail
        win = d._burst()
        if not d.went:
            self.sig = d.sig
            return bool(win) and self.table is not None
        self.g.note("  >> goes for the big turn")
        return self._burst(True)

    def dump(self, cap=INF, force=False):
        while cap == INF and not self.table and self.crack(False):
            pass
        free = self.on(*LANDOUT)
        if not free and not force:
            cap = min(cap, self.outlets())
        while self.g.lands > 0 and cap > 0 and not self.table:
            cap -= 1
            self.only = not free and not force and not self.garg
            if not self.lose():
                break
            self.me += 2 * ("Zuran Orb" in self.bf)
            if not free and not force and self.garg:
                self.garg -= 1
        self.only = False

    def dump_creatures(self):
        """With Ashaya, nontoken creatures are lands: feed them to a land outlet as well."""
        if ASH not in self.bf or not self.on(*LANDOUT):
            return
        keep = {ASH, BLOOD, KONRAD, *SLUG, *LFTOKEN, *LANDOUT, TITANIA, "Mayhem Devil", KORV, NIX}
        for c in sorted(self.cr, key=lambda c: (c[0] == ASH, c[0] in keep)):
            if self.table:
                return
            if not self.combat or c[2] or c[3] or c[0] in keep or self.power(c) < 4:
                if c[0] in LANDOUT:
                    continue
                self.cr.remove(c)
                self.bf.discard(c[0])
                self.sac(to_yard=False, creature=True)

    def body(self):
        return sum(p * n for d in (self.rd, self.nw, self.nt) for p, n in d.items()) \
            + self.sr + self.ss + self.qr + self.qn

    def waves(self):
        """Ways to get lands onto the battlefield in bulk: (kind, mana, how, card)."""
        g, w = self.g, []
        if g.has("Scapeshift"):
            w.append(("shift", 4, "hand", "Scapeshift"))
        m, how = self.route(SIRE, 8, set())
        if m < INF:
            w.append(("shift", m, how, SIRE))
        if self.on(SHAPER) and self.on("Woe Strider"):
            w.append(("back", 0, "die", SHAPER))
        w += [("back", c, "hand", nm) for nm, c in RETURN.items() if g.has(nm)]
        if g.has(RAGE) and g.avail >= 6:
            w.append(("back", 2, "hand", RAGE))
        if self.on(ANALYST):
            w.append(("back", 4, "die", ANALYST))
        m, how = self.route(LUMRA, 6, set())
        if m < INF and not self.on(LUMRA):
            w.append(("back", m, how, LUMRA))
        if not self.on(ANALYST):
            m, how = self.route(ANALYST, 2, set())
            if m < INF:
                w.append(("analyst", m + 4, how, ANALYST))
        if g.has(AWAKEN) and g.avail >= 5 and self.outlets():
            w.append(("woods", 5, "hand", AWAKEN))
        return w

    def refill(self):
        """Take a mass return back from the graveyard, if the mana covers casting it again."""
        g = self.g
        sp = next((n for n in RETURN if g.in_yard(n)), None)
        if not sp:
            return False
        c = RETURN[sp]
        if self.prep and self.on(EMER) and g.avail >= 2 + c and g.can((4,)):
            self.prep = False
            g.pay(2)
            g.owe((4,))
        elif g.has(EWIT) and g.avail >= 3 + c:
            self.cast(EWIT, 3)
            return g.has(sp)
        elif g.has(EMER) and g.avail >= 5 + c:
            self.cast(EMER, 3)
            return self.refill()
        else:
            return False
        g.hand.append(g.take_yard(sp))
        return True

    def _burst(self, forced=False):
        """Sacrifice everything, bring it back, sacrifice it again, played out on a copy.
        Kept only when it kills the table, or when the lands end up back in play."""
        g = self.g
        if self.table:
            return True
        out = self.outlets()
        ping = self.on(BATS, GATE) and self.on(TITANIA, SCOUR, PRIME, SPAWN, "Scute Swarm",
                                               *LFTOKEN)
        if not (self.charge >= 8 or self.count(SLUG) or ping or self.field
                or self.on(NIX, KONRAD, JARAD, AWBO, HARM, *BODYOUT)
                or self.charge and self.on("Evolution Sage") or self.combat
                and self.on(TITANIA, SCOUR, PRIME, "Scute Swarm", MORAUG, *LFTOKEN)):
            return False
        waves = self.waves()
        ritual = g.has(RAIN) and g.avail >= 1 or g.has(SEISM) and g.avail >= 2
        if not (out or waves or ritual or (g.has(BONTU) and g.avail >= 5)):
            return False
        sig = (g.lands, sum(1 for x in g.L if not x[1]), g.avail, len(g.hand), self.charge,
               tuple(self.life), len(self.bf), self.body(), self.lf)
        if sig == self.sig:
            return False
        self.sig = sig
        c, last, start = self.clone(), None, sum(self.life)
        if ritual and not self.on(*LANDOUT):                # one-turn outlets that make mana
            nm = RAIN if c.g.has(RAIN) and c.g.avail >= 1 else SEISM
            c.g.cast(nm, 1 if nm == RAIN else 2)
            c.after_cast()
            k = c.g.lands
            if nm == RAIN:
                while c.lose():
                    c.g.add_mana(1, 1)
            else:
                c.dump(force=True)
                c.g.add_mana(k, 0)
        for _ in range(12):                                 # cards drawn on the way count, too
            w = None
            for cand in c.waves():
                kind, cost, how, nm = cand
                if kind == "back" and not c.outlets() and c.yl() < 4:
                    continue
                if how in GTUTOR and not c.g.has(how):
                    continue
                pre = c.g.lands if c.on("Squandered Resources", SPAWN) and c.on(*LANDOUT) else 0
                if c.g.avail + pre >= cost:
                    w = cand
                    break
            if c.table:
                break
            if not w:
                if c.refill():
                    continue
                break
            kind, cost, how, nm = w
            L, had = c.g.lands, c.g.avail
            if c.outlets():
                c.dump()
            if c.table or c.g.avail < cost and kind != "shift":
                break
            last = "back" if kind == "analyst" else kind
            if kind == "woods":
                x = c.g.avail - 2
                c.g.cast(AWAKEN, x + 2)
                if c.stopped():
                    continue
                c.after_cast()
                c.dryads(x)
                continue
            c.g.avail -= cost
            i = c.g.in_hand(how if how in GTUTOR else nm)
            if how != "die" and i is not None and kind not in ("analyst",) and nm != LUMRA:
                c.g.owe(c.g.hand[i][1].get("pips") or ())
            if kind == "analyst":
                c.g.avail += cost
                c.fulfil(ANALYST, cost - 4, how)
                if not c.on(ANALYST) or c.g.avail < 4:
                    break
                c.g.avail -= 4
                how = "die"
            if kind == "shift":
                if not c.on(*LANDOUT):
                    c.dump(L if nm == "Scapeshift" else 3, force=True)
                lib = c.g.deck[c.g.ptr:]
                idx = [i for i in range(c.g.ptr, len(c.g.deck)) if ds.is_land(c.g.deck[i][1])]
                k = min(L, len(idx)) if nm == "Scapeshift" else min(
                    len(idx), round(3 * L * len(idx) / max(1, len(lib))))
                drop = set(idx[:k])
                c.g.deck = [x for i, x in enumerate(c.g.deck) if i not in drop]
                for src in (nm, how):
                    i = c.g.in_hand(src)
                    if i is not None:
                        c.g.hand.pop(i)
                if nm == SIRE:                              # it stays on the table
                    c.g.fetch(SIRE)
                    i = c.g.in_hand(SIRE)
                    if i is not None:
                        c.g.hand.pop(i)
                    c.bf.add(SIRE)
                    c.cr.append([SIRE, 3 * L, True, False])
                c.arrive([lib[i - c.g.ptr][0] for i in idx[:k]], True)
            elif how == "die":
                c.bf.discard(nm)
                c.cr = [x for x in c.cr if x[0] != nm]
                c.g.yard.append((nm, {"cmc": 0, "type_line": "Creature",
                                      "face_types": ["Creature"], "land": False,
                                      "pure_land": False}))
                c.sac(land=False, creature=True)
                c.g.note(f"  {nm} dies to return {c.yl()} lands")
                c.reclaim()
            elif nm == RAGE:                                # {X}{R}{G}: X damage, X lands
                x = min(c.g.avail, max(c.yl(), 4))
                c.g.avail -= x
                c.g.yard.append(c.g.hand.pop(c.g.in_hand(RAGE)))
                c.one(c.dmg(x), RAGE)
                got = [c.from_yard()[0] for _ in range(min(x, c.yl()))]
                c.arrive(got, True)
            elif nm in RETURN:
                c.g.yard.append(c.g.hand.pop(c.g.in_hand(nm)))
                c.g.note(f"  casts {nm} with {c.yl()} lands in the graveyard")
                if c.stopped():
                    last = "stopped"
                    continue
                if nm == "Will of the Sultai":              # both modes: commander in play
                    c.mill(3)
                c.reclaim()
                if nm == "Will of the Sultai" and c.ship:
                    t = max((x for x in c.cr if x[0] not in BIG),
                            key=lambda x: (not x[2] and not x[3], x[1]), default=None)
                    if t:
                        t[1] += c.nl()
                        c.ctr(c.nl())
            else:                                                   # Lumra
                c.g.avail += cost
                c.fulfil(nm, cost, how)
            if c.table:
                break
        out = c.outlets()
        safe = c.clone()
        for finish in ((True, False) if last == "back" else (True,)):
            d = c if finish else safe.clone()
            if finish and out:
                d.dump()
                d.dump_creatures()
            elif finish and d.g.has(BONTU) and d.g.avail >= 5:
                d.cast(BONTU, 5)
                d.dump(force=True)
            held = d.clone() if finish and self.combat else None
            if self.combat:
                d.fight()
            d.finish()
            d.endstep()
            if d.table:
                self.adopt(d)
                self.kind = "big sacrifice turn"
                return True
            # lands gone, but the tokens kill next turn
            if held and not (last == "back" and safe.body() - self.body() >= 25) and \
                    held.body() - self.body() >= 25 and \
                    held.body() >= 1.2 * sum(max(0, x) for x in held.life):
                self.adopt(held)
                return False
        gain = start - sum(safe.life)
        if forced:                                          # it fell short: keep what is left
            self.adopt(safe)
            return False
        if last == "back" and (gain >= 30 or (self.combat and safe.body() - self.body() >= 25)):
            self.adopt(safe)
        return False

    # -- combat ---------------------------------------------------------------------
    def fight(self):
        """1 + extra combats. Attackers split across opponents; blockers chump the biggest."""
        blk = [min(6, max(0, self.T - 2)) if self.blk else 0] * 3
        self.attacks()
        m = 1 + (BLOOD in self.bf)
        for k in range(1 + self.extra):
            if self.table:
                return
            up = (k + 1) if MORAUG in self.bf else 0
            air, gnd = [], []
            for c in self.cr:
                if c[2] or (c[3] and k == 0) or (c[0] == PRIME and self.stun):
                    continue
                p = self.power(c) + up
                (air if c[0] in FLY else gnd).append(INF if self.huge else p)
            if SHRED in self.bf and self.cr:                # a 5/5 Vehicle, crew 1
                gnd.append(5 + up)
            if self.charge >= 8:                            # Harmonizer doubles the flier
                air.append(INF if self.huge else (6 + up) * 2 ** min(self.boost, 20))
            elif self.boost and gnd and not k:
                gnd[gnd.index(max(gnd))] *= 2 ** min(self.boost, 20)
            air += [1 + up] * min(self.qr, 200)
            for p, n in self.rd.items():
                gnd += [p + up] * min(n, 200)
            gnd += [1 + up] * min(self.sr, 200)
            if not self.plants[2]:
                gnd += [self.plants[1] + up] * self.plants[0]
            air.sort(reverse=True)
            gnd.sort(reverse=True)
            for i in sorted((i for i in range(3) if self.life[i] > 0),
                            key=lambda i: self.life[i]):
                a = b = tot = 0
                while tot < self.life[i] and (a < len(air) or b < len(gnd)):
                    if a < len(air):
                        tot += air[a] * m
                        a += 1
                    else:
                        tot += gnd[b] * m if b >= blk[i] else 0
                        b += 1
                if tot:
                    self.lost[i] += min(tot, self.life[i])
                    self.life[i] -= tot
                    self._chk("Mazirek loop" if self.huge else "combat")
                blk[i] = max(0, blk[i] - b)
                air, gnd = air[a:], gnd[b:]
                if not air and not gnd:
                    break

    def attacks(self):
        """Attack triggers. Fliers swing in every scenario, ground creatures only in combat ones."""
        g = self.g
        go = [c for c in self.cr if not c[2] and not c[3] and (self.combat or c[0] in FLY)]
        names = {c[0] for c in go}
        if KORV in names and g.lands > 3:
            self.lose()                                     # sacrifice another permanent
        if not self.combat or self.table:
            return
        if SHAPER in names or SHRED in self.bf and self.cr:
            self.mill(3 if SHAPER in names else 2)
        if TORT in names:
            self.mill(3)
        for nm in (SOUL, TORT):
            if nm in names and self.yl() and not self.table:
                self.arrive([self.from_yard()[0]], True)
        if "The Earth King" in names:
            k = sum(1 for c in go if self.power(c) >= 4) + sum(
                n for p, n in self.rd.items() if p >= 4)
            if k:
                self.arrive(self.search(ANYB, True, k), True)
        if "Horizon Explorer" in self.bf and go:
            self.landers += 1
        if EMER in names and g.lands >= 8:
            self.prep = True

    # -- what to tutor for ---------------------------------------------------------
    def wish(self, ok):
        """Best missing card: finish the closest loop, else an outlet, else a payoff."""
        have = lambda n: n in self.bf or self.g.in_hand(n) is not None
        if EARLY and self.T <= EARLY:                # early: mana, then the engine
            w = next((n for n in ("Sol Ring", "Lotus Cobra", CUB, "Evendo Brushrazer",
                                  "Valakut Exploration", "Icetill Explorer")
                      if ok(n) and self.in_lib(n) and not have(n)), None)
            if w:
                return w
        if not any(have(n) for n in LANDOUT):       # no outlet = no big turn: fix that first
            w = next((n for n in LANDOUT if ok(n) and self.in_lib(n)), None)
            if w:
                return w
        if SMART and not any(have(n) for n in (*RETURN, ANALYST, LUMRA, SIRE, "Scapeshift", TITAN)):
            w = next((n for n in ("Splendid Reclamation", ANALYST, LUMRA, SIRE, TITAN)
                      if ok(n) and self.in_lib(n)), None)
            if w:
                return w
        if SMART == 2:                               # nothing urgent: the best engine card
            w = next((n for n in ("Valakut Exploration", "Evendo Brushrazer", CUB,
                                  "Icetill Explorer", "Lotus Cobra", ANALYST, "Will of the Sultai",
                                  "Koth, the Geomancer", "Tannuk, Memorial Ensign")
                      if ok(n) and self.in_lib(n) and not have(n)), None)
            if w:
                return w
        lf = {**SLUG, **{n: 0 for n in TSLUG}, "Valakut Exploration": 0}
        plans = [[{MAZ}, {BROOD}],
                 [{ASH}, {RANGER}, set(lf)],
                 [{ASH}, {CUB}, set(LANDOUT) | set(BODYOUT), set(lf) | {"Mayhem Devil"}],
                 [{SPRING}, set(LFMANA), {CUB, TOPH}, set(lf)],
                 [{SCOUR, "Scute Swarm"}, {BATS, GATE}]]
        best = None
        for p in plans:
            miss = [s for s in p if not any(have(n) for n in s)]
            if not miss or not all(any(self.in_lib(n) for n in s) for s in miss):
                continue
            can = [n for s in miss for n in s if ok(n) and self.in_lib(n)]
            if can and (best is None or len(miss) < best[0]):
                best = (len(miss), can[0])
        if best and best[0] <= 2:
            return best[1]
        if self.charge >= 4 and ok(SIRE) and self.in_lib(SIRE) and not have(SIRE):
            return SIRE
        return best[1] if best else None

    # -- a turn --------------------------------------------------------------------
    def crew(self, everyone):
        if not self.ship or self.charge >= 8:
            return
        for c in sorted(self.cr, key=lambda c: -c[1]):
            if self.charge >= 8:
                break
            if c[3] or c[0] == "Orcish Lumberjack" or (not c[2] and not everyone):
                continue
            p = self.power(c)
            if p > 0:
                self.charge += p
                self.ctr(p)
                c[3] = True
        for attr in ("nw",) + (("rd",) if everyone else ()):
            d, used = getattr(self, attr), self.crewed.setdefault("tok", {})
            for p in sorted(d, reverse=True):
                while d[p] > 0 and p > 0 and self.charge < 8:
                    d[p] -= 1
                    used[p] = used.get(p, 0) + 1
                    self.charge += p
                    self.ctr(p)
        for x in self.g.L:                                  # Dryads that came down this turn
            if x[0] == DRYAD and x[2] == self.T and not x[1] and self.charge < 8:
                x[1] = True
                self.charge += 1
                self.ctr(1)
        for attr in ("ss",) + (("sr", "qr") if everyone else ()):
            use = min(getattr(self, attr), max(0, 8 - self.charge))
            self.charge += use
            setattr(self, attr, getattr(self, attr) - use)
            d, k = self.crewed.setdefault("n", {}), "qr" if attr == "qr" else "sr"
            d[k] = d.get(k, 0) + use
        if self.charge >= 8 and self.stat["s8"] is None:
            self.stat["s8"] = self.T

    def main(self):
        g = self.g
        again = True
        while again and not self.table:
            again = False
            if self.play_land():
                again = True
            if self.loops() or self.close() or self.burst():
                return
            self.cycle(keep=1 if g.has(SPRING) else 0)
            if self.table:
                return
            jack = next((c for c in self.cr if c[0] == "Orcish Lumberjack"
                         and not c[2] and not c[3]), None)
            if jack and g.lands >= 2 and ((not self.ship and g.avail < 4 + self.tax <= g.avail + 3)
                                          or self.charge >= 8 and g.lands > 3):
                jack[3] = True
                g.add_mana(3, 6)
                self.lose()
                again = True
            brush = next((c for c in self.cr if c[0] == "Evendo Brushrazer"
                          and not c[2] and not c[3]), None)
            if brush and (self.charge >= 8 and g.lands > 3 or g.lands >= 3 and any(
                    g.avail < r["cmc"] <= g.avail + 2 and r["cmc"] >= 4 for _, r in g.hand)):
                brush[3] = True                             # {T}, sacrifice a land: {R}{R}
                g.add_mana(2, 2)
                self.lose()
                again = True
            if self.tax and self.land(BEACON) and not self.ship and g.avail >= 4:
                self.leave(BEACON)
                self.sac(name=BEACON)
                self.tax = 0
            if not self.ship and g.avail >= 4 + self.tax and g.can((1, 2, 4)):
                g.pay(4 + self.tax)
                g.owe((1, 2, 4))
                self.after_cast()
                self.ship = True
                self.stat["hh"] = self.stat["hh"] or self.T
                again = True
            if self.ship and self.charge < 2:
                small = [c for c in self.cr if not c[3] and c[1] >= 2]
                if small:
                    c = min(small, key=lambda c: (not c[2], c[1]))
                    c[3] = True
                    self.charge += c[1]
                    self.ctr(c[1])
                    again = True
            if self.ship and self.charge < 8:
                need = -(-(8 - self.charge) // 5)
                if self.on(*LANDOUT) and TITANIA in self.bf and g.lands >= need + 2:
                    self.dump(need)                         # 5/3s crew the ship at once
                    self.crew(False)
                    again = True
                elif self.charge >= 3 and g.avail >= 2 and g.has("Drill Too Deep"):
                    g.cast("Drill Too Deep", 2)
                    self.after_cast()
                    self.charge += 5
                    self.ctr(5)
                    self.stat["s8"] = self.stat["s8"] or self.T
                    again = True
            # Hearthhull: {1}, tap, sacrifice a land, draw two, extra land drop
            if self.charge >= 2 and self.acts <= 0 and (g.lands >= 4 or self.eb > 0):
                self.untap_ship()
            if self.charge >= 2 and self.acts > 0 and g.avail >= 1 and (
                    self.eb > 0 or g.lands >= 4 or (self.on(*YARD) and g.lands >= 2)):
                g.pay(1)
                self.acts -= 1
                if self.eb > 0:
                    self.eb -= 1
                    self.sac(to_yard=False)
                    self.landfall(1, tapped=True)
                else:
                    self.lose()
                self.drops += 1
                for _ in range(2):
                    if g.in_yard("Life from the Loam") and len(g.deck) - g.ptr > 25 and (
                            not self.land_source() or self.outlets() and any(
                                g.has(n) for n in RETURN)):             # dredge 3
                        self.mill(3)
                        g.hand.append(g.take_yard("Life from the Loam"))
                    elif g.in_yard(DAK) and len(g.deck) - g.ptr > 10 and not any(
                            ds.is_land(r) for _, r in g.hand):      # dredge 2
                        self.mill(2)
                        g.hand.append(g.take_yard(DAK))
                    else:
                        g.draw(1)
                again = True
                continue
            if self.tutor() or self.spend():
                again = True
            elif self.crack(True) or (self.payoff() or self.thirsty()) and self.crack(False):
                again = True                    # fetches last, so payoffs are down first

    def untap_ship(self):
        """Another activation this turn: untap Hearthhull with whatever can."""
        g = self.g
        sp = next((c for c in self.cr if c[0] == SPEAK and not c[2] and not c[3]), None)
        if SCREW in self.bf and SCREW not in self.once and g.avail >= 3:
            g.pay(2)                                    # {1}, and the mana it would have made
            self.once.add(SCREW)
        elif self.charge >= 8 and SEAL in self.bf and SEAL not in self.once and g.avail >= 3:
            g.pay(2)
            self.once.add(SEAL)
        elif self.charge >= 8 and ELIXIR in self.bf and ELIXIR not in self.once and g.avail >= 2:
            g.pay(1)
            self.once.add(ELIXIR)
        elif sp and g.avail >= 2 and self.charge >= 8:
            g.pay(1)
            sp[3] = True
        else:
            return
        self.acts += 1

    def tutor(self):
        g = self.g
        for t, tc in TUTORS.items():
            if g.has(t) and g.avail >= tc and self.T >= TUT:
                ok = (lambda n: n.lower() in self.P) if t == "Worldly Tutor" else (lambda n: True)
                w = self.wish(ok)
                if not w:
                    continue
                g.cast(t, tc)
                self.after_cast()
                g.fetch(w)
                if t == "Gamble":
                    self.toss()
                elif t == "Demonic Tutor":
                    pass
                else:                                  # to the top of the library
                    card = g.hand.pop(g.in_hand(w))
                    g.deck.insert(g.ptr, card)
                return True
        if g.has("Crop Rotation") and g.avail >= 1 and g.lands >= 3 and self.T >= 3:
            g.cast("Crop Rotation", 1)
            self.after_cast()
            self.lose()
            self.landfetch()
            return True
        rec = next((c for c in self.cr if c[0] == RECLAIM and not c[2] and not c[3]), None)
        if rec and g.avail >= 2 and g.lands >= 3:           # Elvish Reclaimer
            g.pay(2)
            rec[3] = True
            self.lose()
            self.landfetch(True)
            return True
        if g.has("Victimize") and g.avail >= 3 and self.cr:
            return self.victimize()
        return False

    def landfetch(self, tapped=None):
        g = self.g
        if True:
            tgt = SAGA if not self.on(*LANDOUT) and self.in_lib(SAGA) else (
                FIELD if self.in_lib(FIELD) else None)
            if not tgt:
                pool = {n for n, r in g.deck[g.ptr:] if ds.is_land(r)}
                tgt = max(sorted(pool), key=self.score, default=None)
            if tgt:
                g.fetch(tgt)
                g.hand.pop(g.in_hand(tgt))
                self.arrive([tgt], tapped)

    def victimize(self):
        g = self.g
        if True:
            dead = [n for n in (MAZ, BROOD, ASH, "Titania, Protector of Argoth",
                                "Ob Nixilis, the Fallen", LUMRA) if g.in_yard(n)]
            if len(dead) >= 2:
                g.cast("Victimize", 3)
                self.after_cast()
                f = min(self.cr, key=lambda c: c[1])
                self.cr.remove(f)
                self.bf.discard(f[0])
                self.sac(land=False, creature=True)
                for n in dead[:2]:
                    g.take_yard(n)
                    self.put(n)
                    self.cr[-1][3] = True                   # returned tapped
                return True
        return False

    def spend(self):
        g = self.g
        if g.has(JESKA) and g.avail >= 3 and g.can((2,)) and self.ship:
            g.cast(JESKA, 3)                    # {R} per card in one opponent's hand (say 5),
            self.after_cast()                   # and the top three cards are playable this turn
            g.add_mana(HANDS, 2)
            for _ in range(3):
                if g.ptr < len(g.deck):
                    card = tuple(list(g.deck[g.ptr]))
                    g.ptr += 1
                    g.hand.append(card)
                    self.jw.append(card)
            return True
        if g.has(GARG) and self.T >= 2 and g.avail >= 1 and g.can((2,)):
            g.pay(1)
            g.owe((2,))
            g.hand.pop(g.in_hand(GARG))
            self.garg = 10
            return True
        if g.has(AWAKEN) and g.avail >= 5 and (
                self.ship and self.charge < 8 <= self.charge + g.avail - 2
                or g.avail >= 6 and self.on("Scute Swarm", TITANIA, *SLUG, NIX)):
            x = g.avail - 2
            g.cast(AWAKEN, x + 2)
            self.after_cast()
            self.dryads(x)
            self.crew(False)
            return True
        if g.has(RESTORE) and g.avail >= 2 and self.yl():
            g.cast(RESTORE, 2)
            self.after_cast()
            self.arrive([self.from_yard()[0]])
            return True
        if self.landers and g.avail >= 2 and g.lands < 9:
            g.pay(2)
            self.landers -= 1
            self.sac(land=False, token=True)
            got = self.search(ANYB, True)
            if got:
                self.arrive(got, True)
            return True
        if self.prep and EMER in self.bf and g.avail >= 2 and g.can((4,)):
            w = self.rebuy(True)
            if w and (w not in RETURN or g.avail >= 2 + RETURN[w]):
                self.prep = False
                g.pay(2)
                g.owe((4,))
                g.hand.append(g.take_yard(w))
                return True
        for nm, (cost, sacs, types, basic, n, tap, hand) in RAMP.items():
            if g.has(nm) and g.avail >= cost and g.lands >= sacs and (
                    g.lands < 8 or self.charge >= 8 or self.count(SLUG)):
                if nm == "Entish Restoration" and any(self.power(c) >= 4 for c in self.cr):
                    n = 3
                if not any((t := INFO.get(x[0])) and t[0] & types and (t[1] or not basic)
                           for x in g.deck[g.ptr:]):
                    continue                                # nothing left to find
                g.cast(nm, cost)
                self.after_cast()
                for _ in range(sacs):
                    self.lose()
                got = self.search(types, basic, n + hand)
                if hand and len(got) > n:
                    x = got.pop()
                    g.hand.append((x, INFO[x][3]))
                self.arrive(got, tap)
                return True
        if g.has("Explore") and g.avail >= 2:
            g.cast("Explore", 2)
            self.after_cast()
            g.draw(1)
            self.drops += 1
            return True
        for nm in ORDER:
            i = g.in_hand(nm)
            if i is None or nm in self.bf or not g.can(g.hand[i][1].get("pips")):
                continue
            cost = int(g.hand[i][1]["cmc"])
            if nm == HARM and self.warped and g.avail < cost:
                continue
            if nm == "Sapling Nursery":
                cost = max(2, 8 - g.lands // 2)             # about half the lands are Forests
            if g.avail >= cost:
                return self.cast(nm, cost)
        if g.has("Night's Whisper") and g.avail >= 2:
            g.cast("Night's Whisper", 2)
            self.me -= 2
            self.after_cast()
            g.draw(2)
            return True
        if g.has("Life from the Loam") and g.avail >= 2 and self.yl() >= 2:
            g.cast("Life from the Loam", 2)
            self.after_cast()
            for _ in range(min(3, self.yl())):
                g.hand.append(self.from_yard())
            return True
        for nm, c in RETURN.items():
            if g.has(nm) and g.avail >= c and self.yl() >= 5:
                g.cast(nm, c)
                self.after_cast()
                if not self.stopped():
                    self.reclaim()
                return True
        if g.has("Natural Order") and g.avail >= 4 and self.ship and self.T >= 6:
            best = ([TITANIA] if self.on(*LANDOUT) else []) + [
                "Avenger of Zendikar", "Omnath, Locus of Rage", TITANIA, TITAN]
            nm = next((n for n in best if n not in self.bf and self.in_lib(n)), None)
            if nm and (self.fodder() or self.green_token()):
                self.fulfil(nm, 4, "Natural Order")
                return True
        if g.has("Pest Infestation") and g.avail >= 5:      # {X}{X}{G}: 2X Pests
            x = (g.avail - 1) // 2
            g.cast("Pest Infestation", 2 * x + 1)
            self.after_cast()
            self.make(1, 2 * x)
            return True
        if self.bass and g.avail >= 4 and self.on(*LANDOUT) and not self.bent:
            g.pay(4)
            self.bent = True
            self.eb += 1
            self.ctr(2)
            return True
        # leftovers: any other creature. Hold loop halves that must arrive in order.
        hold = {SIRE, BONTU}
        if not self.rebuy(True):
            hold.add(EWIT)
        if self.on(CUB, TOPH) or g.has(CUB) or self.bass:
            hold.add(SPRING)
        if g.has(ASH) or self.on(ASH):
            hold |= {CUB, RANGER} if not self.on(ASH) else set()
        body = [(n, r) for n, r in g.hand if n.lower() in self.P and n not in hold
                and n not in self.bf and r["cmc"] <= g.avail and g.can(r.get("pips"))]
        if body:
            nm, r = max(body, key=lambda x: self.pw(x[0]))
            return self.cast(nm, int(r["cmc"]))
        if self.clues and g.avail >= 2:
            g.pay(2)
            self.clues -= 1
            self.sac(land=False, token=True)
            self.grow(TRACK, 1)
            g.draw(1)
            return True
        return False

    def event(self, T):
        """Recovery scenarios: one thing is removed, unless a protection card answers it."""
        g = self.g
        if self.scen == "hull6" and T == 6 and self.ship:   # Hearthhull is destroyed
            if self.saved(True):
                return
            self.ship, self.charge, self.tax = False, 0, self.tax + 2
        elif self.scen == "orbgone" and "Zuran Orb" in self.bf and not self.hit:
            self.hit = True                                 # one removal spell, once it is seen
            if not self.saved(True):
                self.bf.discard("Zuran Orb")
        elif self.scen == "yard6" and T == 6:               # Bojuka Bog: Swat can redirect it
            if not self.saved(True, heroic=False):
                g.yard.clear()
        elif self.scen == "rip" and T >= 5:
            g.yard.clear()

    def sweep(self):
        """Every creature dies."""
        g = self.g
        for c in self.cr:
            self.bf.discard(c[0])
            g.yard.append((c[0], {"cmc": 0, "type_line": "Creature",
                                  "face_types": ["Creature"], "land": False,
                                  "pure_land": False}))
        self.bf.discard("Scute Swarm")
        g.L[:] = [x for x in g.L if x[0] != DRYAD]
        self.cr, self.rd, self.nw, self.nt, self.xsab = [], {}, {}, {}, 0
        self.sr = self.ss = self.qr = self.qn = self.titan = 0
        self.plants = [0, 0, True]
        if self.charge >= 8:                            # a stationed ship is a creature
            self.ship, self.charge, self.tax = False, 0, 2

    def pod(self, T):
        """The three opponents' turns. They remove our best piece, sweep, exile the graveyard,
        hold a counterspell (Hidetsugu only) and try to win from their own turn K on. We answer
        with a card from hand; its mana comes off our next turn. Chances are in POD/ANSWERS.
        Every draw below happens each turn, so all lists meet the same luck."""
        g, q = self.g, self.prng
        rolls = [q.random() for _ in range(5)]
        fails = [[q.random() for _ in range(9)] for _ in range(3)]
        live = [x for x, life in zip(self.rivals, self.life) if life > 0]
        if T >= 4 and rolls[0] < POD["remove"]:
            self.removal(rolls[1])
        if T >= 5 and rolls[2] < POD["sweep"] and not self.saved(False):
            g.note("  !! board swept")
            self.sweep()
        if T >= 4 and rolls[3] < POD["yard"]:
            g.note("  !! graveyard exiled")
            g.yard.clear()
        self.held = any(x[0] == "hidetsugu" for x in live) and rolls[4] < POD["counter"]
        self.me -= sum(x[2] for x in live) * (T >= 3)       # chip damage from combat decks
        for x, f in zip(self.rivals, fails):
            nm, k, fights = x
            if x not in live or f[0] < POD["help"]:         # another player stops it
                continue
            if fights:
                hits = 40 * 1.35 ** (T - k)                 # what he could deal to one player
                if hits < self.me or f[1] < .5:             # we survive it, or he aims elsewhere
                    continue
            elif T < k:
                continue
            if self.ringed == T and (nm != "acererak" or f[2] < .5):
                g.note(f"  The One Ring stops {nm}")
                continue
            if self.answer(nm, f[3:]):
                continue
            self.dead, self.why = T, nm
            g.note(f"  ** {nm} wins")
            return

    def answer(self, nm, luck):
        """Spend answers, best first, until one works. A failed one is still gone."""
        g, j = self.g, 1 + (list(RIVALS).index(nm) if nm in RIVALS else 3)
        mana = g.lands + g.rock_out - self.debt
        for u in luck[:3]:
            price = lambda n: 0 if n == HAZE and self.ship else ANSWERS[n][0]
            best = max((n for n, _ in g.hand if n in ANSWERS and price(n) <= mana
                        and ANSWERS[n][j] > 0), key=lambda n: ANSWERS[n][j], default=None)
            if not best:
                return False
            cost, e = price(best), ANSWERS[best][j] * POD["eff"]
            if nm == "hidetsugu":                           # he may counter the answer
                if self.held:
                    if g.has("Veil of Summer") and mana > cost:
                        g.discard("Veil of Summer")
                        cost += 1
                    else:
                        e = 0
                    self.held = False
            g.discard(best)
            mana -= cost
            self.debt += cost
            self.me -= 3 * (best == "Bitter Triumph")
            if best == "Blasphemous Act":
                self.sweep()
            g.note(f"  answers {nm} with {best}: {'works' if u < e else 'fails'}")
            if u < e:
                return True
        return False

    def removal(self, u):
        """One removal spell on the piece that matters most."""
        g = self.g
        pool = [("ship", 4)] if self.ship else []
        pool += [("Zuran Orb", 4)] if "Zuran Orb" in self.bf else []
        pool += [(n, 1) for n in ORDER if n in self.bf]
        if not pool:
            return
        u *= sum(w for _, w in pool)
        for nm, w in pool:
            u -= w
            if u <= 0:
                break
        body = nm == "ship" and self.charge >= 8 or any(c[0] == nm for c in self.cr)
        if self.on("Sylvan Safekeeper") and body and g.lands > (3 if nm == "ship" else 5):
            self.lose()
            g.note(f"  Safekeeper protects {nm}")
            return
        if self.saved(True):
            g.note(f"  protection saves {nm}")
            return
        g.note(f"  !! {nm} removed")
        if nm == "ship":
            self.ship, self.charge, self.tax = False, 0, self.tax + 2
            return
        self.bf.discard(nm)
        if any(c[0] == nm for c in self.cr):
            self.cr = [c for c in self.cr if c[0] != nm]
            g.yard.append((nm, {"cmc": 0, "type_line": "Creature", "face_types": ["Creature"],
                                "land": False, "pure_land": False}))

    def saved(self, targeted, heroic=True):
        """Protection from leftover mana only (nobody holds mana up on purpose here).
        Deflecting Swat is free while the commander is out; it needs a single target."""
        g = self.g
        if targeted and self.ship and g.discard("Deflecting Swat"):
            return True
        if heroic and g.avail >= 2 and g.has(HEROIC):
            g.cast(HEROIC, 2)
            return True
        return False

    def turn(self, T):
        self.T, self.lf, self.vex, self.crewed = T, 0, [], {}
        self.lost, self.left, self.extra, self.sig = [0, 0, 0], False, 0, None
        self.bent, self.once, self.jw, self.boost = False, set(), [], 0
        g = self.g
        if self.garg:
            self.garg -= 1
        if self.gain and T >= 4 and self.life[0] > 0 \
                and "Archfiend of Despair" not in self.bf:
            self.life[0] += self.gain
        for c in self.cr:
            c[2] = c[3] = False
        for c in self.cr:
            if c[0] == PRIME and self.stun:
                self.stun -= 1
                c[3] = True
        for d in (self.nw, self.nt):
            for p, n in d.items():
                self.rd[p] = self.rd.get(p, 0) + n
        self.nw, self.nt = {}, {}
        self.sr, self.ss, self.qr, self.qn = self.sr + self.ss, 0, self.qr + self.qn, 0
        self.plants[2] = False
        if RING in self.bf:
            self.me -= self.burden
            self.burden += 1
        self.me -= any(x[0] in PAIN for x in g.L)
        self.acts = 1 + (1 if self.on("Tezzeret, Cruel Captain") else 0)
        self.drops = 1 + self.count(PERMIT) + self.on("Azusa, Lost but Seeking")
        if T > 1:
            g.draw(1 + (self.burden if RING in self.bf else 0))
        g.split = SPLIT in self.bf
        g.untap(self.inf_lands)
        if self.treas:                                      # saved from last turn
            g.add_mana(self.treas)
        if self.debt:                                       # mana held up on their turns
            g.avail, self.debt = max(0, g.avail - self.debt), 0
        if CUB in self.bf:                                  # earthbent lands are creatures
            g.add_mana(min(self.eb, g.lands), 4)
        if ASH in self.bf and self.charge >= 8:             # creatures tap for {G}
            for c in self.cr:
                if c[0] not in ("Orcish Lumberjack", "Evendo Brushrazer", SPEAK) and not (
                        self.combat and self.power(c) >= 4):
                    c[3] = True
                    g.add_mana(1 + (CUB in self.bf), 4)
        if NISSA5 in self.bf:                               # Forests tap for one more; +1
            g.add_mana(sum(1 for x in g.L if self.forest(x[0])) + 1, 4)
            if self.ship and self.charge < 8:
                self.charge += 3
        for nm in ("Wrenn and Six", "Undergrowth Recon"):
            if nm in self.bf and self.yl():
                card = self.from_yard()
                if nm == "Wrenn and Six":
                    g.hand.append(card)
                else:
                    self.arrive([card[0]], True)
        if self.on("The Gitrog Monster") and g.lands > 1:   # upkeep: sacrifice a land
            self.lose()                                     # tapped for mana first
        if self.titan == 1:
            self.titan = 2
            self.reclaim()
        elif self.titan == 2:
            self.titan = 0
            self.bf.discard(TITAN)
            self.cr = [c for c in self.cr if c[0] != TITAN]
        if self.saga and T - self.saga >= 2:
            self.saga = None
            tgt = next((n for n in ("Zuran Orb", "Sol Ring", "Amulet of Vigor")
                        if n not in self.bf and self.in_lib(n)), None)
            if tgt:
                g.fetch(tgt)
                rec = g.hand.pop(g.in_hand(tgt))
                if tgt == "Sol Ring":
                    g.rock_out += 2
                    g.add_mana(2)
                else:
                    self.bf.add(rec[0])
            if self.land(SAGA):
                self.leave(SAGA)
                self.sac(name=SAGA)
        self.play_land()
        rocks = [n for n in (SCREW, SEAL) if g.has(n)]
        if g.has(CHROME):                                   # imprint the spell we need least
            sp = [(n not in DEAD, -r["cmc"], i, r) for i, (n, r) in enumerate(g.hand)
                  if (MOX_EATS_REMOVAL or n not in DEAD) and not ds.is_land(r) and r.get("pips") and n not in RETURN
                  and n not in LANDOUT and n != ANALYST]
            if sp:
                _, _, i, r = min(sp, key=lambda x: x[:3])
                mask = 0
                for q in r["pips"]:
                    mask |= q
                g.hand.pop(i)
                g.hand.pop(g.in_hand(CHROME))
                g.rock_out += 1
                g.add_mana(1, mask)
        g.deploy_rocks()
        self.bf.update(n for n in rocks if not g.has(n))
        self.main()
        if not self.table:
            before = self.charge >= 8
            self.crew(self.first)
            if self.charge >= 8 and not before:
                self.main()
        if not self.table and self.combat:
            self.fight()
        self.finish(all_in=False)
        if not self.table:
            self.crew(False)
        if self.titan == 1 and not self.table and self.charge >= 8 and self.on(*LANDOUT) \
                and 4 * g.lands >= max(self.life):
            self.dump()                                     # chapter II brings them back
        if self.saga and T - self.saga == 1 and g.avail >= 3:   # chapter II: a Construct
            g.pay(3)
            self.make(1 + self.on("Zuran Orb") + self.ship + g.rock_out // 2)
        self.endstep()
        if ZELL in self.bf and g.lands > 1 and not self.table:      # a land back to hand
            k = self.colours()
            x = min((x for x in g.L if x[0] != DRYAD), default=None,
                    key=lambda x: (x[0] == SAGA, self.worth(INFO[x[0]][2], k)
                                   - (x[0] in FETCHES)))
            if x:
                self.g.L.remove(x)
                g.hand.append((x[0], INFO[x[0]][3]))
        if self.jw:                                         # unplayed exiled cards are gone
            g.hand[:] = [c for c in g.hand if not any(c is v for v in self.jw)]
        self.treas = min(self.treas, max(0, g.avail))
        self.event(T)
        for p, n in self.crewed.get("tok", {}).items():     # crew members untap next turn
            self.rd[p] = self.rd.get(p, 0) + n
        for attr, n in self.crewed.get("n", {}).items():
            setattr(self, attr, getattr(self, attr) + n)
        if self.wipe == T and not self.saved(False):
            self.sweep()
        if self.rivals and not self.table:
            self.pod(T)
        while len(g.hand) > 7:
            g.yard.append(g.hand.pop(max(range(len(g.hand)),
                                         key=lambda i: g.hand[i][1]["cmc"])))


def job(args):
    """One worker chunk: (label, scenario, library, powers, seeds, station_first)."""
    label, scen, lib, powers, lo, hi, first = args
    out = []
    for i in range(lo, hi):
        t = Trial(lib, SEED * 1000 + i, powers, scen, first)
        for T in range(1, TURNS + 1):
            t.turn(T)
            if t.table or t.dead:
                break
        out.append((t.decap, t.table, t.kind, t.stat["hh"], t.stat["s8"], t.stat["sacs"],
                    t.dead, t.why, t.me))
    return (label, scen), out


def run(configs, trials):
    """configs = [(label, scen, lib, powers, station_first)] -> {(label, scen): rows}"""
    step = max(1000, trials // 4)
    jobs = [(la, sc, lib, pw, lo, min(lo + step, trials), f)
            for la, sc, lib, pw, f in configs for lo in range(0, trials, step)]
    res = {}
    with ProcessPoolExecutor(max_workers=WORKERS) as ex:
        for key, rows in ex.map(job, jobs):
            res.setdefault(key, []).extend(rows)
    return res


def avg(rows, i, cap=TURNS + 1):
    return sum(r[i] if r[i] else cap for r in rows) / len(rows)


_COST, _POWER = {}, {}


def read_oracle():
    """Mana costs and printed power. Art-series entries share names with real cards and have
    no power: slc.load_powers reads those first and gave Titania and others power 0."""
    for c in json.loads((ROOT / "collection" / "oracle-cards.json").read_text("utf-8")):
        if c.get("layout") in ("art_series", "token", "double_faced_token", "emblem"):
            continue
        f = (c.get("card_faces") or [c])[0]
        p = c.get("power") or f.get("power") or ""
        for n in (c["name"], c["name"].split(" // ")[0]):
            _COST.setdefault(n.lower(), c.get("mana_cost") or f.get("mana_cost") or "")
            _POWER.setdefault(n.lower(), int(p) if p.isdigit() else 0)


def with_pips(nm, r):
    """Record + coloured cost as colour masks; hybrid = either colour."""
    if not _COST:
        read_oracle()
    if ds.is_land(r):
        return r
    masks = (sum(BIT.get(x, 0) for x in re.findall(r"[BRG]", p))
             for p in re.findall(r"{([^}]+)}", _COST[nm.lower()]) if not re.search("[2P]", p))
    return {**r, "pips": tuple(m for m in masks if m)}


def load(path, index, aliases):
    lib, cmdr = slc.load_parsed(slc.resolve_deck_arg(path), index, aliases)
    if cmdr != "Hearthhull, the Worldseed" or len(lib) != 99:
        raise SystemExit(f"{path}: commander {cmdr}, library {len(lib)}")
    lib = [(aliases.get(n.lower(), aliases.get(n, n)), r) for n, r in lib]
    return [(n, with_pips(n, r)) for n, r in lib]


def powers_of(libs):
    names = {n for lib in libs for n, r in lib if "Creature" in r["type_line"]}
    if not _COST:
        read_oracle()
    return {n.lower(): _POWER.get(n.lower(), 0) for n in names}


def report(label, scen, rows, mix=True):
    n = len(rows)
    print(slc.row(f"{label} [{scen}] decap", slc.cum(rows, 0, SHOW), SHOW, width=46)
          + f"  med {slc.median(rows, 0)}")
    print(slc.row("    table", slc.cum(rows, 1, SHOW), SHOW, width=46)
          + f"  med {slc.median(rows, 1)}   mean {avg(rows, 1):.2f}")
    if mix:
        k = {}
        for r in rows:
            k[r[2] or "no kill by T14"] = k.get(r[2] or "no kill by T14", 0) + 1
        print("      " + ", ".join(f"{a} {100 * b / n:.0f}%"
                                   for a, b in sorted(k.items(), key=lambda x: -x[1])[:8]))
        print(f"      ship cast {slc.median(rows, 3)}, stationed to 8 {slc.median(rows, 4)}"
              f" ({100 * sum(1 for r in rows if r[4]) / n:.0f}% of games),"
              f" {sum(r[5] for r in rows) / n:.1f} land sacrifices a game")


def swap(lib, cut, add):
    i = next(i for i, (n, _) in enumerate(lib) if n == cut)
    return lib[:i] + [add] + lib[i + 1:]


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--mode", choices=["compare", "station", "weight", "adds", "creative"],
                    default="compare")
    ap.add_argument("--trials", type=int, default=10000)
    ap.add_argument("--deck", action="append")
    ap.add_argument("--scen", default=None, help="comma list; default depends on mode")
    ap.add_argument("--adds", default="", help="adds mode: semicolon-separated card names")
    ap.add_argument("--only", default="", help="weight mode: semicolon-separated cards to test")
    ap.add_argument("--cut", default="Rakdos Charm", help="adds mode: card replaced")
    a = ap.parse_args()
    index, aliases = ds.load_oracle_index(), ds.load_reskin_aliases()
    if a.mode == "creative":                    # the roster clock pod_gauntlet harvests
        lib = load((a.deck or LISTS)[0], index, aliases)
        rows = run([("clock", "gold", lib, powers_of([lib]), True)], a.trials)[("clock", "gold")]
        grid = [4, 5, 6, 7, 8, 9, 10, 12, 14]
        print(f"  {(a.deck or LISTS)[0]}, unblocked goldfish, {a.trials} games")
        for label, i in (("decap (one opponent)", 0), ("table (all three)", 1)):
            print(slc.row(label, slc.cum(rows, i, grid), grid, width=46)
                  + f"  med {slc.median(rows, i)}")
        return
    paths = a.deck or LISTS
    libs = {Path(p).stem: load(p, index, aliases) for p in paths}
    print("  P(kill <= T) %".ljust(48) + "".join(f"{t:6d}" for t in SHOW))
    if a.mode in ("compare", "station"):
        pw = powers_of(libs.values())
        scens = (a.scen or ("gold,nocombat,lifegain,wipe" if a.mode == "compare"
                            else "gold,nocombat")).split(",")
        arms = [(True, "")] if a.mode == "compare" else [(True, " crew first"),
                                                         (False, " attack first")]
        cfg = [(la + tag, s, lib, pw, f) for la, lib in libs.items()
               for f, tag in arms for s in scens]
        res = run(cfg, a.trials)
        for la, s, *_ in cfg:
            report(la, s, res[(la, s)])
        return
    label, base = next(iter(libs.items()))
    s = a.scen or "nocombat"
    if a.mode == "weight":
        pw = powers_of([base])
        names = [x.strip() for x in a.only.split(";") if x.strip()] or sorted(
            {n for n, r in base if not ds.is_land(r)})
        cfg = [("base", s, base, pw, True)] + [
            (n, s, swap(base, n, BLANK), pw, True) for n in names]
    else:
        adds = [x.strip() for x in a.adds.split(";") if x.strip()]
        new = [(x, with_pips(x, index[x.lower()])) for x in adds]
        pw = powers_of([base, new])
        cfg = [("base", s, base, pw, True)] + [
            (n, s, swap(base, a.cut, (n, r)), pw, True) for n, r in new]
    res = run(cfg, a.trials)
    b = res[("base", s)]
    print(f"  {label} [{s}] base: mean decap {avg(b, 0):.2f}, mean table {avg(b, 1):.2f}, "
          f"table by T8 {slc.cum(b, 1, [8])[8]:.1f}%")
    sign = -1 if a.mode == "adds" else 1
    rows = [(sign * (avg(r, 1) - avg(b, 1)), sign * (avg(r, 0) - avg(b, 0)),
             -sign * (slc.cum(r, 1, [8])[8] - slc.cum(b, 1, [8])[8]), n)
            for (n, _), r in res.items() if n != "base"]
    print("  turns the card is worth: table, decap | table-by-T8 pp")
    for t, d, p8, n in sorted(rows, reverse=True):
        print(f"    {n:34s}{t:+6.2f}{d:+6.2f} | {p8:+5.1f}")


if __name__ == "__main__":
    main()

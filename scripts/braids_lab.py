#!/usr/bin/env python3
"""braids_lab.py - who should lead the mono-black sacrifice/discard shell: Braids or Tergrid?

Same 100 cards both ways (decks/considering/constructive-dismissal-braids-*.txt); only the command zone changes.
Opponents develop boards, chump with tokens, block, and may answer the engines. Not a rules engine:

  * each opponent, each turn from T2: 55% a creature, 25% a token, 40% another permanent, one land;
  * edicts: they give up a token first, else their weakest creature;
  * discards: a land / spell / permanent card at 40/30/30, or 35/50/15 once Tergrid is out;
  * Braids: they match only with a token or a spare cheap permanent (25%, never into Tergrid),
    otherwise they lose 2 and we draw. That is their choice on the card, so it is modelled as one;
  * --kill T B: chance per round that an on-board Tergrid / Braids is removed;
  * `hold` = keep sacrifice/discard cards back while Tergrid is castable next turn. Both policies are
    run and each arm is scored on its better one.
Colours, opposing attacks and tutor targets beyond "best engine missing" are simplified. Our creatures
never die in combat (optimistic), and the
three-card Pitiless Plunderer loops count as a win only with a drain card out.

  python scripts/braids_lab.py [--games 20000] [--list PATH]

  python scripts/braids_lab.py --solo --list decks/afterlife-insurance-20261225.txt
  python scripts/braids_lab.py --mode clock [--trials 20000]

--mode clock is the roster clock for Afterlife Insurance (Meren, MEREN_DECK below): a goldfish with no blockers
and no interaction, like every other deck's clock. pod_gauntlet.py --refresh and the golden test read its rows.

--solo runs a list under its own commander (Meren or Braids), models every Plunderer / Ashaya / Deathmantle
loop it holds, tutors for the missing piece, and adds removal and answered-loop rows. NOTE: the Braids-vs-
Tergrid result of 2026-12-23 was run on that list before its combo upgrade the same day.
"""
import argparse
import random
import statistics as st
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BR, TG = "Braids, Arisen Nightmare", "Tergrid, God of Fright // Tergrid's Lantern"
MAXT = 16
MEREN_DECK = "decks/afterlife-insurance-20261225.txt"      # the active-roster list (--mode clock)

# name: (cost, kind, power, effects). kind C creature / A artifact / E enchantment / S spell / W walker
K = {
    "Virus Beetle": (2, "C", 1, dict(dis=1)), "Burglar Rat": (2, "C", 1, dict(dis=1)),
    "Elderfang Disciple": (2, "C", 1, dict(dis=1)), "Nezumi Informant": (2, "C", 1, dict(dis=1)),
    "Hopeless Nightmare": (1, "E", 0, dict(dis=1, drain=2, fodder=2)),
    "Tinybones, Pocket Nuisance": (3, "C", 2, dict(dis=1)),
    "Refurbished Familiar": (3, "C", 2, dict(dis=1, fly=1)),
    "Bandit's Talent": (2, "E", 0, dict(dis=1)),
    "Accursed Marauder": (2, "C", 2, dict(edn=1, selfsac=1)),
    "Fleshbag Marauder": (3, "C", 3, dict(ed=1, selfsac=1)),
    "Merciless Executioner": (3, "C", 3, dict(ed=1, selfsac=1)),
    "Merchant of Venom": (4, "C", 4, dict(ed=1, selfsac=1)),
    "Sheoldred's Edict": (2, "S", 0, dict(edn=1)),
    "Tithing Blade // Consuming Sepulcher": (2, "A", 0, dict(ed=1, fodder=2)),
    "Priest of Forgotten Gods": (2, "C", 1, dict(priest=1)),
    "Meathook Massacre II": (8, "E", 0, dict(ed=2)),
    "Liliana of the Veil": (3, "W", 0, dict(lili=1)),
    "Vindictive Lich": (4, "C", 4, dict(lich=1)),
    "Sheoldred, Whispering One": (7, "C", 6, dict(sheo=1, fly=1)),
    "Archon of Cruelty": (8, "C", 6, dict(archon=1, fly=1)),
    "Grave Pact": (4, "E", 0, dict(pact=1)), "Dictate of Erebos": (5, "E", 0, dict(pact=1)),
    TG: (5, "C", 4, dict(engine=1)), BR: (3, "C", 3, dict(engine=1)),
    "Ichor Wellspring": (2, "A", 0, dict(draw=1, fodder=3, ddraw=1)),
    "Nimblewright Schematic": (2, "A", 0, dict(tok=1, fodder=3, dtok=1)),
    "Servo Schematic": (2, "A", 0, dict(tok=1, fodder=3, dtok=1)),
    "Prized Statue": (2, "A", 0, dict(tre=1, fodder=3, dtre=1)),
    "Reassembling Skeleton": (2, "C", 1, dict(fodder=3, back=2)),
    "Gravecrawler": (1, "C", 2, dict(fodder=3, back=1)),
    "Carrier Thrall": (2, "C", 2, dict(fodder=3, dtok=1)),
    "Shirei, Shizo's Caretaker": (5, "C", 2, dict(shirei=1)),
    "Solemn Simulacrum": (4, "C", 2, dict(ramp=1, fodder=2, ddraw=1)),
    "Carrion Feeder": (1, "C", 1, dict(outlet=1)), "Yahenni, Undying Partisan": (3, "C", 2, dict(outlet=1)),
    "Ashnod's Altar": (3, "A", 0, dict(outlet=1)),
    "Yawgmoth, Thran Physician": (4, "C", 2, dict(outlet=1, yawg=1)),
    "Skullclamp": (1, "A", 0, dict(clamp=1)), "Midnight Reaper": (3, "C", 3, dict(reaper=1)),
    "Morbid Opportunist": (3, "C", 1, dict(morbid=1)), "The One Ring": (4, "A", 0, dict(ring=1)),
    "Deadly Dispute": (2, "S", 0, dict(dispute=1)), "Opposition Agent": (3, "C", 3, {}),
    "Kokusho, the Evening Star": (6, "C", 5, dict(koku=1, fly=1)),
    "Gray Merchant of Asphodel": (5, "C", 2, dict(gary=1)),
    "Sephiroth, Fabled SOLDIER // Sephiroth, One-Winged Angel": (3, "C", 3, dict(seph=1)),
    "Pitiless Plunderer": (4, "C", 1, dict(plund=1)), "Massacre Wurm": (6, "C", 6, dict(wurm=1)),
    "Marionette Apprentice": (2, "C", 1, dict(tok=1, appr=1)),
    "Diabolic Intent": (2, "S", 0, dict(tutor=1, needbody=1)), "Grim Servant": (4, "C", 3, dict(tutor=1)),
    "Living Death": (5, "S", 0, dict(mass=1)), "Victimize": (3, "S", 0, dict(rean=2, needbody=1)),
    "Reanimate": (1, "S", 0, dict(rean=1)), "Animate Dead": (2, "S", 0, dict(rean=1)),
    "Bitter Triumph": (2, "S", 0, dict(kill=1)), "Feed the Swarm": (2, "S", 0, dict(kill=1)),
    "Toxic Deluge": (3, "S", 0, dict(sweep=1)), "Swiftfoot Boots": (2, "A", 0, dict(boots=1)),
    "Malakir Rebirth // Malakir Mire": (0, "L", 0, {}),
    "Sol Ring": (1, "A", 0, dict(rock=2)), "Arcane Signet": (2, "A", 0, dict(rock=1)),
    "Prismatic Lens": (2, "A", 0, dict(rock=1)), "Thought Vessel": (2, "A", 0, dict(rock=1)),
    "Liquimetal Torque": (2, "A", 0, dict(rock=1)), "Solar Transformer": (2, "A", 0, dict(rock=1)),
}
K.update({
    "Mirkwood Bats": (4, "C", 2, dict(bats=1, fly=1)), "Nadier's Nightblade": (3, "C", 1, dict(tokdr=1)),
    "Agent of the Iron Throne": (3, "E", 0, dict(agent=1)), "Al Bhed Salvagers": (3, "C", 2, dict(salv=1)),
    "Marionette Master": (6, "C", 4, dict(mm=1)), "Phyrexian Arena": (3, "E", 0, dict(arena=1)),
    "Zulaport Cutthroat": (2, "C", 1, dict(zula=1)), "Bastion of Remembrance": (3, "E", 0, dict(zula=1, tok=1)),
    "Vindictive Vampire": (4, "C", 2, dict(zula=1)), "Blood Artist": (2, "C", 0, dict(artist=1)),
    "Butcher of Malakir": (7, "C", 5, dict(pact=1, fly=1)),
    "Mycosynth Wellspring": (2, "A", 0, dict(fodder=3, basic=1, dbasic=1)),
    "Endrek Sahr, Master Breeder": (5, "C", 2, dict(endrek=1)),
})
K["Grave Titan"] = (6, "C", 6, dict(tok=2))
ME = "Meren of Clan Nel Toth"
AP, PP, AA, AD = "Marionette Apprentice", "Pitiless Plunderer", "Ashnod's Altar", "Altar of Dementia"
CF, YA, GR, SK = "Carrion Feeder", "Yahenni, Undying Partisan", "Gravecrawler", "Reassembling Skeleton"
ST_, QU, ND, GT = "Stridehangar Automaton", "Quina, Qu Gourmet", "Nim Deathmantle", "Grave Titan"
AS, BA = "Ashaya, Soul of the Wild", "Myr Battlesphere"
EB = ("Toph, the Blind Bandit", "Badgermole Cub", "Badgermole", "Bumi, Eclectic Earthbender",
      "Earthbending Student", "Earth Kingdom General")
TM = "Toph, Earthbending Master"
K.update({
    ME: (4, "C", 3, dict(engine=1)), AD: (2, "A", 0, dict(outlet=1)), QU: (3, "C", 1, {}), ST_: (3, "C", 1, {}),
    ND: (2, "A", 0, {}), AS: (5, "C", 5, {}), BA: (7, "C", 4, dict(tok=4)),
    EB[0]: (3, "C", 2, dict(eb=1)), EB[1]: (2, "C", 2, dict(eb=1)), EB[2]: (5, "C", 2, dict(eb=1)),
    EB[3]: (5, "C", 4, dict(eb=1)), EB[4]: (3, "C", 1, dict(eb=1)), EB[5]: (4, "C", 2, dict(eb=1)),
    TM: (4, "C", 2, dict(xpland=1)), "Avatar Kyoshi, Earthbender": (8, "C", 6, dict(kyo=1)),
    "Earth Village Ruffians": (3, "C", 3, dict(ruff=1, fodder=3)), "Beifong's Bounty Hunters": (4, "C", 4, dict(bounty=1)),
    "Earthbender Ascension": (3, "E", 0, dict(ramp=1, eb=1)),
    "Cauldron of Essence": (3, "A", 0, dict(zula=1, cauldron=1)), "Poison-Tip Archer": (4, "C", 2, dict(zula=1)),
    "Dina's Guidance": (3, "S", 0, dict(tutor="C", bin=1)), "Entomb": (1, "S", 0, dict(tutor="C", bin=2)),
    "Unmarked Grave": (2, "S", 0, dict(tutor="N", bin=2)), "Vile Entomber": (4, "C", 2, dict(tutor="C", bin=2)),
    "Buried Alive": (3, "S", 0, dict(tutor="C", bin=2, times=3)), "Worldly Tutor": (1, "S", 0, dict(tutor="C", top=1)),
    "Increasing Ambition": (5, "S", 0, dict(tutor="*")), "Final Parting": (5, "S", 0, dict(tutor="*", times=2)),
    "Eldritch Evolution": (3, "S", 0, dict(evo=1, needbody=1)),
    "Defense of the Heart": (4, "E", 0, dict(heart=1)),
    "Birds of Paradise": (1, "C", 0, dict(rock=1, dork=1)), "Delighted Halfling": (1, "C", 1, dict(rock=1, dork=1)),
    "Sakura-Tribe Elder": (2, "C", 1, {}), "Springbloom Druid": (3, "C", 1, dict(ramp=1, fodder=2)),
    "Nature's Lore": (2, "S", 0, dict(ramp=1)), "Farseek": (2, "S", 0, dict(ramp=1)),
    "Rampant Growth": (2, "S", 0, dict(ramp=1)), "Talisman of Resilience": (2, "A", 0, dict(rock=1)),
    "Stitcher's Supplier": (1, "C", 1, dict(mill=3, dmill=3, fodder=3)),
    "Satyr Wayfinder": (2, "C", 1, dict(mill=3, basic=1, fodder=2)),
    "Eternal Witness": (3, "C", 2, dict(ewit=1, fodder=1)), "Spore Frog": (1, "C", 1, dict(fodder=2)),
    "Haywire Mite": (1, "C", 1, dict(fodder=2)), "Reclamation Sage": (3, "C", 2, dict(fodder=1)),
    "Putrefy": (3, "S", 0, dict(kill=1)), "Beast Within": (3, "S", 0, dict(kill=1)),
    "Noxious Gearhulk": (6, "C", 5, dict(gear=1)), "Heroic Intervention": (2, "S", 0, dict(shield=1)),
})
TP = "Teacher's Pest"
WT, MK, TD, GY = "Warren Soultrader", "Mikaeus, the Unhallowed", "Twilight Diviner", "Gray Merchant of Asphodel"
KO = "Kokusho, the Evening Star"
K.update({WT: (3, "C", 3, dict(outlet=1, trader=1)), MK: (6, "C", 5, dict(mik=1)), TD: (3, "C", 3, dict(diviner=1))})
HUMANS = {"Yawgmoth, Thran Physician", ME, PP, AP, "Zulaport Cutthroat", "Morbid Opportunist", "Al Bhed Salvagers",
          "Eternal Witness", "Sephiroth, Fabled SOLDIER // Sephiroth, One-Winged Angel"}
VS, WS, UC, YW = "Viscera Seer", "Woe Strider", "Umbral Collar Zealot", "Yawgmoth, Thran Physician"
K.update({
    VS: (1, "C", 1, dict(outlet=1)), WS: (3, "C", 3, dict(outlet=1, tok=1)), UC: (2, "C", 3, dict(outlet=1)),
    "Undead Augur": (2, "C", 2, dict(augur=1)), "Guardian Project": (4, "E", 0, dict(gproj=1)),
    "Essenceknit Scholar": (3, "C", 3, dict(tok=1, knit=1)), "Village Rites": (1, "S", 0, dict(rites=1, needbody=1)),
    "Grist, the Hunger Tide": (3, "W", 0, dict(grist=1)), "Diabolic Tutor": (4, "S", 0, dict(tutor="*")),
    "Demonic Tutor": (2, "S", 0, dict(tutor="*")),
    "Fauna Shaman": (2, "C", 2, dict(shaman=1)), "Fiend Artisan": (2, "C", 3, dict(artisan=1)),
    "Mausoleum Secrets": (2, "S", 0, dict(tutor="B", under=1)),
    "Lively Dirge": (3, "S", 0, dict(tutor="*", bin=2)),
    "Sidisi, Undead Vizier": (5, "C", 4, dict(tutor="*", needbody=1)),
    "Golgari Signet": (2, "A", 0, dict(rock=1)), "Commander's Sphere": (3, "A", 0, dict(rock=1)),
})
GX, SV, IK, DR, AG, AY, PB = ("Grave Researcher // Reanimate", "Vastlands Scavenger // Bind to Life",
                              "Invasion of Ikoria // Zilortha, Apex of Ikoria", "Dread Return",
                              "Agent of the Iron Throne", "Arnyn, Deathbloom Botanist", "Plague Belcher")
K.update({                                              # owned stand-ins for the Meren list, 2026-12-23
    GX: (3, "C", 3, dict(research=1)), SV: (3, "C", 4, dict(scav=1)), DR: (4, "S", 0, dict(rean=1)),
    IK: (5, "S", 0, dict(ikoria=1)),                    # real cost is X + 2: see Game.cost
    AY: (3, "C", 2, dict(arnyn=1)), PB: (3, "C", 3, dict(belch=1)),    # Belcher shrinks itself on entering
    "Massacre Girl, Most Wanted": (5, "C", 4, dict(seph1=1)), "Necromancy": (3, "S", 0, dict(rean=1)),
    "The Hunger Tide Rises": (3, "E", 0, dict(tide=1, tok=1)), "The Creation of Avacyn": (3, "E", 0, dict(avacyn=1)),
    "Eviscerator's Insight": (2, "S", 0, dict(rites=1, needbody=1)),   # flashback not modelled
    "Malevolent Rumble": (2, "S", 0, dict(rumble=1)), "Grapple with the Past": (2, "S", 0, dict(grapple=1)),
    "Mire Triton": (2, "C", 2, dict(mill=2, fodder=1)), "Town Greeter": (2, "C", 1, dict(mill=3, basic=1, fodder=2)),
    "Vanille, Cheerful l'Cie": (4, "C", 3, dict(mill=2, ewit=1, fodder=1)),
    "Ripples of Undeath": (2, "E", 0, dict(ripples=1)), "Stinkweed Imp": (3, "C", 1, dict(fodder=2, fly=1)),
    "Dreadhound": (6, "C", 6, dict(hound=1, mill=3)),
    "Studious First-Year // Rampant Growth": (1, "C", 1, dict(study=1, fodder=2)),    # prepared again on every entry
})
K.update({                                              # cards from the physical pull, 2026-12-23
    "Timeless Witness": (4, "C", 2, dict(ewit=1, fodder=1)),           # eternalize not modelled
    "Emeritus of Abundance // Regrowth": (3, "C", 3, dict(emer=1, fodder=1)),
    "Regrowth": (2, "S", 0, dict(tohand=1, anycard=1)), "Gravedig": (2, "S", 0, dict(tohand=1)),
    "Echoing Return": (1, "S", 0, dict(tohand=1)), "Pull from the Grave": (3, "S", 0, dict(tohand=2)),
    "Stitch Together": (2, "S", 0, dict(tohand=1, thresh=1)), "Phyrexian Reclamation": (1, "E", 0, dict(recl=1)),
    "Hermit Druid": (2, "C", 1, dict(hermit=1)), "Dark Matter Manipulator": (1, "C", 1, dict(mill=3, fodder=2)),
    "Nightshade Dryad": (2, "C", 1, dict(rock=1, dork=1)), "Fellwar Stone": (2, "A", 0, dict(rock=1)),
    "Cultivate": (3, "S", 0, dict(ramp=1, basic=1)), "Kodama's Reach": (3, "S", 0, dict(ramp=1, basic=1)),
    "Sméagol, Helpful Guide": (3, "C", 4, dict(smeag=1)), "Wight of the Reliquary": (2, "C", 2, dict(wight=1)),
    "Whisper, Blood Liturgist": (4, "C", 2, dict(whisper=1)), "Corpse Augur": (4, "C", 4, dict(caugur=1, fodder=1)),
    "Tom, Bert, and William": (5, "C", 5, dict(tom=1)), "Endless Obedience": (6, "S", 0, dict(rean=1)),
    "Birthing Ritual": (2, "E", 0, dict(ritual=1)), "Obscuring Haze": (3, "S", 0, dict(shield=1)),   # Haze: a blank here
    "Brightcap Badger // Fungus Frolic": (4, "C", 3, dict(badger=1)),    # a Saproling each end step; Frolic not modelled
    "Teacher's Pest": (2, "C", 1, dict(fodder=3, back=2)),
    "Lich's Relic": (3, "S", 0, dict(kill=3)), "Tear Asunder": (4, "S", 0, dict(kill=1)),
    "Binding the Old Gods": (4, "S", 0, dict(kill=1, late=1)),
})
K["Diabolic Intent"] = (2, "S", 0, dict(tutor="*", needbody=1))
K["Grim Servant"] = (4, "C", 3, dict(tutor="*", cap=4))
PAY = (AP, "Cauldron of Essence", "Zulaport Cutthroat", "Bastion of Remembrance", "Poison-Tip Archer",
       "Vindictive Vampire", "Blood Artist", "Al Bhed Salvagers", "Mirkwood Bats", "Nadier's Nightblade",
       "Sephiroth, Fabled SOLDIER // Sephiroth, One-Winged Angel", AG, AY, PB, "Massacre Girl, Most Wanted", "Dreadhound")
TOKPAY = ("Mirkwood Bats", "Nadier's Nightblade")       # need tokens leaving: only the Treasure lines
HATE = ANSWER = 0.0


LINES = {}
COLOR = False                                           # --solo turns on colours, tapped lands, real pips
PIPS, LCOL, TAPPED = {}, {}, {"Bojuka Bog", "Tranquil Thicket", "Desert of the Glorified", "Temple of Malady",
                             "Myriad Landscape", "Evolving Wilds", "Terramorphic Expanse", "Drownyard Temple",
                             "Golgari Rot Farm", "Malakir Rebirth // Malakir Mire"}
FETCH = {"Verdant Catacombs", "Fabled Passage", "Prismatic Vista", "Evolving Wilds", "Terramorphic Expanse",
         "Myriad Landscape", "Bloodstained Mire", "Polluted Delta", "Marsh Flats", "Misty Rainforest",
         "Windswept Heath", "Wooded Foothills"}


def pays(x, w):
    """Does drain x see this loop's body die? Thopters are 2/2 beside Stridehangar; Belcher wants Zombies."""
    return not (x == AY and w not in (GR, QU) or x == PB and w != GR)


def load_colors(deck):
    """Pips and land colours from the oracle data: B, G, W = either, C = colourless, F = fetch."""
    import re
    import grave_pool as gp
    for n in set(deck):
        c = gp.oracle()[gp.fp.norm(n)]
        cost = (c.get("mana_cost") or "").split(" // ")[0] or (c.get("card_faces") or [{}])[0].get("mana_cost") or ""
        PIPS[n] = (cost.count("{B}"), cost.count("{G}"))
        if n not in K or K[n][1] == "L":
            t, tl = gp.text_of(c), c["type_line"]
            b = "Swamp" in tl or bool(re.search(r"add[^.]*\{b\}", t))
            g = "Forest" in tl or bool(re.search(r"add[^.]*\{g\}", t))
            LCOL[n] = "F" if n in FETCH else "W" if b and g or "any color" in t else "B" if b else "G" if g else "C"


LEGENDS = {AY, TM, "Avatar Kyoshi, Earthbender", "Sméagol, Helpful Guide", "Whisper, Blood Liturgist", "Tom, Bert, and William", "Massacre Girl, Most Wanted", "Vanille, Cheerful l'Cie", MK, AS, YA, QU, TG, BR, ME, EB[0], EB[3], "Kokusho, the Evening Star", "Sheoldred, Whispering One",
           "Yawgmoth, Thran Physician", "Shirei, Shizo's Caretaker"}


def lines_for(deck):
    """Every three-card loop (plus the payoff it needs) this list can assemble."""
    d, out = set(deck), set()
    outs = [o for o in (AA, CF, AD, YA, VS, WS, UC, YW, WT) if o in d]
    if WT in d:                                         # outlet and mana in one card; costs 1 life a loop
        for w in [w for w in (GR, ST_, QU) if w in d]:
            for x in [x for x in (*GAIN, "Nadier's Nightblade", AP, "Mirkwood Bats", AG, PB, "Dreadhound")
                      if x in d and pays(x, w)]:
                out.add((frozenset({WT, w, x}), "Soultrader"))
    if MK in d and YW in d:                             # undying + Yawgmoth's -1/-1 counters, two bodies
        for x in [x for x in (GY, KO, *GAIN) if x in d]:
            out.add((frozenset({MK, YW, x}), "Mikaeus"))
    for o in outs:
        drains = [()] if o == AD else [(x,) for x in (GAIN if o in (YW, WT) else PAY) if x in d]
        for w in [x for x in (GR, SK, TP, ST_, QU) if x in d and PP in d]:
            if w == SK and o not in (AA, WT) or w == TP and o != WT:    # two mana a loop: Plunderer plus the outlet's
                continue
            for x in drains:
                if not x or pays(x[0], w):
                    out.add((frozenset({PP, o, w, *x}), "Plunderer"))
        if AS in d:
            for e in [e for e in EB if e in d]:
                for x in drains:
                    if not x or x[0] not in TOKPAY and pays(x[0], e):
                        out.add((frozenset({AS, e, o, *x}), "Ashaya"))
    if ND in d and AA in d:
        for t in [t for t in (AP, GT, BA) if t in d]:
            for x in [()] if t == AP else [(x,) for x in PAY if x in d]:
                out.add((frozenset({ND, AA, t, *x}), "Deathmantle"))
    return sorted(out, key=lambda t: (len(t[0]), sum(K[n][0] for n in t[0]), sorted(t[0])))


DRAINS = ("arnyn", "belch", "seph1", "hound", "zula", "appr", "agent", "salv", "tokdr", "bats", "mm", "seph", "artist")
ZOMBIES = {"Carrion Feeder", "Midnight Reaper", "Vindictive Lich", "Accursed Marauder", "Fleshbag Marauder",
           "Gray Merchant of Asphodel", "Refurbished Familiar", "Grim Servant", "Undead Augur", WT, MK, PB,
           "Mire Triton", "Wight of the Reliquary", "Corpse Augur"}
GAIN = ("Cauldron of Essence", "Zulaport Cutthroat", "Bastion of Remembrance", "Al Bhed Salvagers",
        "Sephiroth, Fabled SOLDIER // Sephiroth, One-Winged Angel", AY, "Massacre Girl, Most Wanted")   # these refund Yawgmoth's life
GOLDFISH = False
MATCH = 0.25                                            # how often an opponent matches Braids with a real card
ATTACKS = ("dis", "ed", "edn", "lili", "archon", "priest", "sweep")


class Perm:
    __slots__ = ("name", "kind", "pw", "fx", "new", "tok")

    def __init__(self, name, kind, pw, fx, tok=False):
        self.name, self.kind, self.pw, self.fx, self.new, self.tok = name, kind, pw, fx, True, tok


class Opp:
    def __init__(self):
        self.life, self.crea, self.tok, self.other, self.hand = 40, [], 0, 0, 7


class Game:
    def __init__(self, deck, cmd, rng, kill, hold):
        self.r, self.cmd, self.kill, self.hold = rng, cmd, kill, hold
        self.lib = [c for c in deck if c != cmd]
        self.lines, self.xp, self.how, self.fizz = LINES[id(deck)], 0, None, 0
        self.lines_cards = {PP, WT, MK, AS, ME, BR, TG, "Grave Pact"}
        rng.shuffle(self.lib)
        self.hand, self.mulls = [], -1
        for size in (7, 7, 6, 5):                       # first mulligan free; keep 3-4 lands, or 2 with early mana
            rng.shuffle(self.lib)
            self.mulls += 1
            h = self.lib[:7]
            n = sum(self.island(c) for c in h)
            early = sum(1 for c in h if c in K and K[c][0] <= 2 and ("rock" in K[c][3] or "ramp" in K[c][3]))
            if n in (3, 4) or n == 2 and early or n == 5 and size < 7:
                break
        h.sort(key=lambda c: (K[c][0] if not self.island(c) else 0))    # bottom the most expensive cards
        self.hand, self.lib = h[:size], h[size:] + self.lib[7:]
        self.cols, self.stuck, self.waste, self.pot, self.sizes, self.flood = [], 0, 0, 0, {}, 0
        self.bf, self.gy, self.lands, self.tre, self.tax = [], [], 0, 0, 0
        self.czone, self.burden, self.opps = True, 0, [Opp() for _ in range(3)]
        self.stolen = self.lost = self.drawn = self.dead = self.bdraw = 0
        self.died = self.divd = False
        self.prep, self.sagas = False, []
        self.first, self.combo, self.back, self.whole, self.shield = {}, None, 0, frozenset(), False
        self.decap = self.table = None

    @staticmethod
    def island(c):
        return c not in K or K[c][1] == "L"

    # -- mana
    def landdrop(self):
        """Play a land; returns 1 if it is tapped this turn."""
        while len(self.cols) < self.lands:              # ramped lands: fetch whichever colour is short
            self.cols.append("B" if self.cols.count("B") <= self.cols.count("G") else "G")
        while len(self.cols) > self.lands:
            self.cols.pop()
        have = [c for c in self.hand if self.island(c)]
        if not have:
            return 0
        if not COLOR:
            self.hand.remove(have[0])
            self.lands += 1
            return 0
        b, g = (sum(c in (x, "W") for c in self.cols) for x in "BG")

        def tap(c):
            return c in TAPPED or c == "Fabled Passage" and self.lands < 3 or c in ("Deathcap Glade", "Vernal Fen") and self.lands < 2

        def score(c):
            col = LCOL[c]
            fix = (col in "WF" or col == "B" and b < 2 or col == "G" and g < 2) + (min(b, g) == 0 and (
                col in "WF" or col == ("B" if b == 0 else "G")))
            early = self.lands == 0 and not any(K[x][0] == 1 for x in self.hand if x in K)
            return (tap(c) if early else -1.5 * tap(c)) + fix
        c = max(have, key=score)
        self.hand.remove(c)
        col = LCOL[c]
        self.cols.append(("B" if b <= g else "G") if col == "F" else col)
        self.lands += 1
        return int(tap(c))

    def sources(self, tapped):
        if not COLOR:
            return []
        src = self.cols[:len(self.cols) - tapped]
        for p in self.bf:
            if "rock" in p.fx:
                src += {"Sol Ring": ["C", "C"], "Delighted Halfling": ["H"]}.get(p.name, ["W"] * p.fx["rock"])
        return src

    def payable(self, n, src):
        if not COLOR:
            return True
        b, g = PIPS.get(n, (0, 0))
        short = max(0, b - src.count("B")) + max(0, g - src.count("G"))
        return short <= src.count("W") + self.tre + (src.count("H") if n in LEGENDS else 0)

    def pay(self, n, cost, src):
        """Take the cost out of src, coloured pips first; returns what the lands and rocks covered."""
        b, g = PIPS.get(n, (0, 0))
        paid = tre = 0
        for col, k in (("B", b), ("G", g)):
            for _ in range(k):
                pick = next((x for x in ((col, "H", "W") if n in LEGENDS else (col, "W")) if x in src), None)
                if pick:
                    src.remove(pick)
                    paid += 1
                else:
                    tre += 1
        for _ in range(cost - paid - tre):
            if not src:
                break
            order = ["C", "H"] + (["B", "G"] if src.count("B") >= src.count("G") else ["G", "B"]) + ["W"]
            src.remove(next(x for x in order if x in src))
            paid += 1
        return paid

    def has(self, fx):
        return [p for p in self.bf if fx in p.fx]

    def on(self, name):
        return any(p.name == name for p in self.bf)

    def draw(self, n, extra=True):
        for _ in range(n):
            if self.lib:
                self.hand.append(self.lib.pop())
                self.drawn += extra

    def alive(self):
        return [o for o in self.opps if o.life > 0]

    def hurt(self, o, n, T):
        o.life -= n
        if o.life <= 0 and self.decap is None:
            self.decap = T
        if not self.alive() and self.table is None:
            self.table = T

    def made(self, n):
        for _ in range(n * len(self.has("bats"))):
            for o in self.alive():
                self.hurt(o, 1, self.T)

    def treasure(self, n):
        self.tre += n
        self.made(n)

    def crack(self, n):                                 # spending a Treasure: a token AND an artifact goes
        self.tre -= n
        each = len(self.has("bats")) + len(self.has("tokdr")) + len(self.has("appr")) + \
            (len(self.has("agent")) if self.on(self.cmd) else 0)
        one = len(self.has("salv")) + 4 * len(self.has("mm"))
        for _ in range(n):
            for o in self.alive():
                self.hurt(o, each, self.T)
            if one and self.alive():
                self.hurt(min(self.alive(), key=lambda o: o.life), one, self.T)

    def access(self):
        """Names we can count on: in play, in hand, or a creature our recursion can reach."""
        acc = {p.name for p in self.bf} | set(self.hand)
        acc |= {n for n in self.gy if n in (GR, SK, TP)}
        if self.on(ME) or self.prep and self.on(GX) or self.has("recl") or \
                any("rean" in K[n][3] or "tohand" in K[n][3] for n in self.hand if n in K):
            acc |= {n for n in self.gy if K[n][1] == "C"}
        return acc

    def missing(self):
        """The cards the closest line still needs, given what we can reach."""
        acc = self.access()
        best = min(self.lines, key=lambda t: (len(t[0] - acc), sum(K[n][0] for n in t[0] - acc)), default=None)
        return (best[0] - acc, best[0]) if best else (frozenset(), frozenset())

    def infinite(self):
        on = {p.name for p in self.bf}
        acc = on | {n for n in self.gy if n in (GR, SK, TP)}
        for cards, how in self.lines:
            if not cards <= acc:
                continue
            if GR in cards and not any(p.name in ZOMBIES for p in self.bf):
                continue
            if AG in cards and not self.on(self.cmd):
                continue
            if how == "Ashaya" and not any(p.name in cards and p.fx.get("live") for p in self.bf):
                continue                                # it must have entered with Ashaya already out
            if how == "Mikaeus" and sum(p.kind == "C" and p.name not in HUMANS | {MK} for p in self.bf) < 2:
                continue
            self.how = how
            return cards
        return None

    def token(self, n=1):
        self.made(n)
        self.bf += [Perm("token", "C", 1, dict(fodder=4), True) for _ in range(n)]

    # -- opponents giving things up
    def edict(self, o, T, nontoken=False):
        if o.tok and not nontoken:
            o.tok -= 1
        elif o.crea:
            pw = o.crea.pop(0)
            self.lost += 1
            if self.on(TG):
                self.stolen += 1
                self.bf.append(Perm("stolen", "C", pw, {}))
        else:
            return
        for _ in self.has("wurm"):
            self.hurt(o, 2, T)
        for _ in self.has("seph") + self.has("artist"):
            self.hurt(o, 1, T)

    def discard(self, o, T):
        if o.hand <= 0:
            return
        o.hand -= 1
        self.lost += 1
        tg, x = self.on(TG), self.r.random()
        if tg and x < 0.50:                             # 35% land, 15% permanent
            self.stolen += 1
            if x < 0.35:
                self.lands += 1
            else:
                self.bf.append(Perm("stolen", "C", 3, {}))

    def alldiscard(self, T, n=1):
        for _ in range(n):
            for o in self.alive():
                self.discard(o, T)
            if self.on("Tinybones, Pocket Nuisance"):
                for o in self.alive():
                    self.hurt(o, 1, T)

    # -- our permanents dying
    def dies(self, p, T):
        if p not in self.bf:
            return
        self.bf.remove(p)
        fx = p.fx
        if not p.tok and p.name != "stolen":
            if p.name == self.cmd:
                self.czone, self.tax = True, self.tax + 2
            else:
                self.gy.append(p.name)
        if p.name != ME and p.kind == "C" and self.on(ME):
            self.xp += 1
        self.mill(fx.get("dmill", 0))
        if "ddraw" in fx:
            self.draw(1)
        if "dtok" in fx:
            self.token()
        if "dtre" in fx:
            self.treasure(1)
        if "dbasic" in fx:
            self.hand.append("Swamp")
        if p.kind in "CA":
            each = len(self.has("appr")) + (len(self.has("agent")) if self.on(self.cmd) else 0)
            each += p.tok * (len(self.has("bats")) + len(self.has("tokdr")))
            one = len(self.has("salv")) + (4 * len(self.has("mm")) if p.kind == "A" else 0)
            each += len(self.has("zula")) if p.kind == "C" else 0
            one += len(self.has("artist")) if p.kind == "C" else 0
            for o in self.alive():
                self.hurt(o, each, T)
            if one and self.alive():
                self.hurt(min(self.alive(), key=lambda o: o.life), one, T)
        if p.kind != "C":
            return
        self.died = True
        if "ruff" in fx:
            self.bend()
        if "ebl" in fx:                                 # it returns: landfall
            self.xp += len(self.has("xpland"))
        elif self.has("bounty") and p.pw > 0 and (p.tok or not self.on(AS)):
            self.bend()
        if "caugur" in fx:
            self.draw(sum(K[n][1] == "C" for n in self.gy))
        if self.has("mik") and not p.tok and p.name not in HUMANS and p.name in self.gy and "und" not in fx:
            self.gy.remove(p.name)
            self.reenter(p.name, T)
            for q in reversed(self.bf):
                if q.name == p.name and not q.tok:
                    q.fx = dict(q.fx, und=1)
                    break
        if p.name in ZOMBIES or p.name == GR:
            self.draw(len(self.has("augur")) + (p.name == "Undead Augur"))
        for _ in self.has("pact"):
            for o in self.alive():
                self.edict(o, T)
        self.treasure(len(self.has("plund")))
        if self.has("reaper") and not p.tok:
            self.draw(1)
        if self.has("morbid") and not self.morb:
            self.morb = True
            self.draw(1)
        for _ in self.has("seph") + self.has("seph1"):
            if self.alive():
                self.hurt(min(self.alive(), key=lambda o: o.life), 1, T)
        for _ in self.has("arnyn"):
            if self.alive() and (p.pw <= 1 or p.name == GR):
                self.hurt(min(self.alive(), key=lambda o: o.life), 2, T)
        for o in self.alive():
            n = len(self.has("hound")) + len(self.has("belch")) * (p.name in ZOMBIES or p.name == GR)
            n and self.hurt(o, n, T)
        if "koku" in fx:
            for o in self.alive():
                self.hurt(o, 5, T)
        if "lich" in fx:
            a = self.alive()
            if a:
                self.hurt(a[0], 5, T)
            if len(a) > 1:
                self.edict(a[1], T)
            if len(a) > 2:
                self.discard(a[2], T), self.discard(a[2], T)
        if self.has("shirei") and not p.tok and p.pw <= 1 and p.name in self.gy:
            self.gy.remove(p.name)
            self.later.append(p.name)

    def fodder(self, kinds="CAE"):
        c = [p for p in self.bf if p.fx.get("fodder") and p.kind in kinds]
        spent = [p for p in self.bf if p.kind == "C" and p.pw <= 1 and "dis" in p.fx]
        c.sort(key=lambda p: -p.fx["fodder"])
        return c + [p for p in spent if p.kind in kinds]

    def enter(self, name, T):
        cost, kind, pw, fx = K[name]
        if "eb" in fx:
            fx = dict(fx, live=self.on(AS))
        p = Perm(name, kind, pw, fx)
        if kind == "C" and self.has("gproj") and not self.on(name) and name not in self.gy:
            self.draw(1)
        self.bf.append(p)
        self.first.setdefault(name, T)
        self.etb(p, T)

    def reenter(self, name, T):
        """From the graveyard: Twilight Diviner copies it, once each turn."""
        self.enter(name, T)
        if self.has("diviner") and not self.divd and name != TD and K[name][1] == "C":
            self.divd = True
            _, kind, pw, fx = K[name]
            q = Perm("token" if name in (GR, SK, TP) else name, kind, pw, dict(fx, fodder=3), True)
            q.fx.pop("back", None)
            self.bf.append(q)
            self.etb(q, T)
            if name in LEGENDS:                         # legend rule: the copy dies at once
                self.dies(q, T)

    def bend(self):
        """Earthbend: one land is a creature until it dies, and then it is a plain land again."""
        if len(self.has("ebl")) < self.lands:
            self.bf.append(Perm("stolen", "C", 1, dict(fodder=4, ebl=1)))

    def etb(self, p, T):
        fx = p.fx
        if "dis" in fx:
            self.alldiscard(T)
        if "drain" in fx:
            for o in self.alive():
                self.hurt(o, 2, T)
        if "selfsac" in fx:
            f = [q for q in self.fodder("C") if "edn" not in fx or not q.tok]
            self.dies(f[0] if f else p, T)
        for _ in range(fx.get("ed", 0)):
            for o in self.alive():
                self.edict(o, T)
        if "edn" in fx:
            for o in self.alive():
                self.edict(o, T, True)
        if "eb" in fx and self.lands:                   # the earthbent land: one free sacrifice, then a plain land again
            self.bend()
        if "tide" in fx:
            self.sagas.append([p, 1, None])
        if "avacyn" in fx:                              # chapter I exiles the card at once
            want = next((n for n in sorted(self.missing()[0], key=lambda n: (-K[n][0], n)) if n in self.lib), None)
            if want:
                self.lib.remove(want)
            self.sagas.append([p, 1, want])
        self.draw(fx.get("draw", 0))
        self.token(fx.get("tok", 0))
        self.treasure(fx.get("tre", 0))
        self.hand += ["Swamp"] * fx.get("basic", 0)
        self.lands += fx.get("ramp", 0)
        if "archon" in fx:
            self.archon(T)
        if "gary" in fx:
            dev = sum(PIPS.get(q.name, (0, 0))[0] for q in self.bf if not q.tok or q.name != "token") if COLOR else 2 + sum({"Grave Pact": 3, "Dictate of Erebos": 2, TG: 2, BR: 2}.get(q.name, 1)
                          for q in self.bf if q.name not in ("token", "stolen") and q.kind != "A")
            for o in self.alive():
                self.hurt(o, dev, T)
        if "wurm" in fx:
            for o in self.alive():
                n = o.tok + sum(1 for x in o.crea if x <= 2)
                o.tok, o.crea = 0, [x for x in o.crea if x > 2]
                self.hurt(o, 2 * n, T)
        if "tutor" in fx:
            if "needbody" in fx and self.fodder("C"):
                self.dies(self.fodder("C")[0], T)
            self.tutor(fx)
        self.mill(fx.get("mill", 0))
        if "diviner" in fx:
            for _ in range(2):                          # surveil 2: bin creatures and spare lands
                if self.lib:
                    c = self.lib.pop()
                    if c in K and K[c][1] == "C":
                        self.gy.append(c)
                    elif self.island(c) and self.lands >= 5:
                        pass
                    else:
                        self.lib.insert(0, c) if self.island(c) and self.lands >= 5 else self.lib.append(c)
                        break
        if "ewit" in fx and self.gy:
            miss = self.missing()[0]
            pick = next((n for n in self.gy if n in miss), None) or max(self.gy, key=lambda n: K[n][0])
            self.gy.remove(pick)
            self.hand.append(pick)
        if "gear" in fx:
            o = max(self.alive() or self.opps, key=lambda o: max(o.crea, default=0))
            o.crea = o.crea[:-1]

    def mill(self, n):
        for _ in range(n):
            if self.lib:
                c = self.lib.pop()
                if c in K and K[c][1] != "L":
                    self.gy.append(c)

    def cost(self, n, pool):
        """Printed cost, except Invasion of Ikoria: X + 2 for the best missing non-Human it can reach (99 = none)."""
        if n != IK:
            return K[n][0]
        t = self.ikoria(pool)
        return K[t][0] + 2 if t else 99

    def ikoria(self, pool):
        ok = [x for x in self.missing()[0] | {x for x in self.missing()[1] if not self.on(x) and x not in self.hand}
              if K[x][1] == "C" and x not in HUMANS and (x in self.lib or x in self.gy) and K[x][0] + 2 <= pool]
        return max(ok, key=lambda x: (K[x][0], x), default=None)

    def fetch(self, n, T):
        (self.lib if n in self.lib else self.gy).remove(n)
        self.enter(n, T)

    def upkeep(self, T):
        """Grave Researcher, the two Sagas (chapter resolves once a turn), Ripples of Undeath."""
        if self.on(GX):
            if self.lib and (K.get(self.lib[-1], (0, "L"))[1] == "C" or self.island(self.lib[-1]) and self.lands >= 5):
                c = self.lib.pop()
                if not self.island(c):
                    self.gy.append(c)
            if sum(K[n][1] == "C" for n in self.gy) >= 3:
                self.prep = True
        for s in list(self.sagas):
            p, ch, target = s
            if p not in self.bf:
                self.sagas.remove(s)
                continue
            s[1] = ch = ch + 1
            if "tide" in p.fx and ch <= 3:
                self.token()
            elif "tide" in p.fx:
                f = self.fodder("C")
                ok = [x for x in self.missing()[0] | {x for x in self.missing()[1] if not self.on(x)}
                      if K[x][1] == "C" and (x in self.lib or x in self.gy) and K[x][0] <= len(f)]
                t = max(ok, key=lambda x: (K[x][0], x), default=None)
                for q in f[:K[t][0]] if t else []:
                    self.dies(q, T)
                if t and (t in self.lib or t in self.gy):
                    self.fetch(t, T)
            elif ch == 3 and target:
                self.enter(target, T) if K[target][1] == "C" else self.hand.append(target)
            if ch == (4 if "tide" in p.fx else 3):
                self.sagas.remove(s)
                self.dies(p, T)

    def ripples(self, mana):
        """Mill three; pay 1 for a missing piece Meren cannot simply return, or for a needed land."""
        top = [self.lib.pop() for _ in range(3) if self.lib]
        miss = self.missing()[0]
        pick = next((c for c in top if c in miss and (K[c][1] != "C" or not self.on(ME))), None) or \
            (next((c for c in top if self.island(c)), None) if self.lands < 4 else None)
        if pick and mana >= 1:
            top.remove(pick)
            self.hand.append(pick)
            mana -= 1
        self.gy += [c for c in top if not self.island(c)]
        return mana

    def study(self, mana, src):
        """Studious First-Year's prepared Rampant Growth: {1}{G}, the land enters tapped."""
        for p in self.has("study"):
            g = next((x for x in ("G", "W") if x in src), None)
            if "used" not in p.fx and mana >= 2 and len(src) >= 2 and g:
                p.fx = dict(p.fx, used=1)
                src.remove(g)
                src.remove(next((x for x in "CBGW" if x in src), src[0]))
                self.lands += 1
                mana -= 2
        return mana

    def regrow(self, n=1, anycard=False):
        """Graveyard to hand: a missing loop piece first, then (any card) a tutor, then the biggest creature."""
        for _ in range(n):
            miss, whole = self.missing()
            ok = [c for c in self.gy if anycard or K[c][1] == "C"]
            c = max(ok, key=lambda c: (c in whole and not self.on(c), "tutor" in K[c][3], K[c][0], c), default=None)
            if c:
                self.gy.remove(c)
                self.hand.append(c)

    def ritual(self, T):
        """Birthing Ritual, end step: look at seven, sacrifice a creature, put in one of up to its mana value + 1."""
        for _ in self.has("ritual"):
            top = [self.lib.pop() for _ in range(7) if self.lib]
            miss, whole = self.missing()
            acc = self.access()                         # any creature that brings SOME loop closer counts
            miss = {c for c in top if c in K and K[c][1] == "C" and
                    any(len(t[0] - acc - {c}) < len(miss) for t in self.lines)}

            def mv(p):
                return 0 if p.name in ("token", "stolen") else K[p.name][0]
            spare = [p for p in self.bf if p.kind == "C" and p.name not in whole | {self.cmd} and
                     "rock" not in p.fx or p.name == GR and self.has("outlet")]
            plays = []
            for c in top:
                if c in K and K[c][1] == "C" and not (c in LEGENDS and self.on(c)):
                    f = [p for p in spare if mv(p) + 1 >= K[c][0] and (c in miss or p.fx.get("fodder"))]
                    if f:
                        plays.append((c in miss, K[c][0], c, min(f, key=lambda p: (not p.fx.get("fodder"), mv(p)))))
            if plays:
                *_, c, f = max(plays, key=lambda t: t[:3])
                if c in miss or K[c][0] >= mv(f):
                    top.remove(c)
                    self.dies(f, T)
                    self.enter(c, T)
            self.r.shuffle(top)
            self.lib[:0] = top

    def emeritus(self, mana, src):
        """Emeritus of Abundance's prepared Regrowth, {1}{G}: prepared again each time it enters."""
        for p in self.has("emer"):
            g = next((x for x in ("G", "W") if x in src), None)
            if "used" not in p.fx and mana >= 2 and len(src) >= 2 and g and self.gy:
                p.fx = dict(p.fx, used=1)
                src.remove(g)
                src.remove(next((x for x in "CBGW" if x in src), src[0]))
                self.regrow(1, True)
                mana -= 2
        return mana

    def tricks(self, mana, T):
        """Mana left after casting: the prepared spells and Dread Return's flashback."""
        if self.has("recl") and mana >= 2:
            whole = self.missing()[1]
            if any(c in whole and not self.on(c) for c in self.gy) or T >= 6 and mana >= 4:
                self.regrow()
                mana -= 2
        if self.prep and self.on(GX) and mana + self.tre >= 1:
            b = self.best_dead()
            if b and (b in self.whole or K[b][0] >= 3):
                self.prep = False
                self.gy.remove(b)
                self.reenter(b, T)
                mana, self.tre = (mana - 1, self.tre) if mana else (0, self.tre - 1)
        mana = self.study(mana, self.src) if self.lands < 9 else mana
        for p in [p for p in self.has("scav") if "used" not in p.fx]:
            if mana >= 5:
                p.fx = dict(p.fx, used=1)
                k = len(self.gy)
                self.mill(7)
                c = [n for n in self.gy[k:] if K[n][1] == "C"]
                miss = self.missing()[1]
                t = max(c, key=lambda n: (n in miss and not self.on(n), K[n][0]), default=None)
                if t:
                    self.gy.remove(t)
                    self.enter(t, T)
                mana -= 5
        if DR in self.gy:
            f, b = self.fodder("C"), self.best_dead()
            miss, whole = self.missing()
            if len(f) >= 3 and b and b in whole and not self.on(b) and not any(q.name in whole for q in f[:3]):
                self.gy.remove(DR)
                self.gy.remove(b)
                for q in f[:3]:
                    self.dies(q, T)
                self.reenter(b, T)
        return mana

    def archon(self, T):
        a = self.alive()
        if a:
            o = max(a, key=lambda o: len(o.crea))
            self.edict(o, T), self.discard(o, T), self.hurt(o, 3, T)
            self.draw(1)

    def tutor(self, fx):
        kind, cap = fx["tutor"], fx.get("cap", 99)
        if cap != 99 and COLOR:                         # Grim Servant: devotion to black
            cap = sum(PIPS.get(p.name, (0, 0))[0] for p in self.bf)
        for _ in range(fx.get("times", 1)):
            ok = [n for n in self.lib if n in K and K[n][1] != "L" and K[n][0] <= cap and
                  (kind in "*B" or K[n][1] == "C")]
            if fx.get("bin") == 2 and kind == "*":
                ok = [n for n in ok if K[n][1] == "C"]
            if kind == "B":                             # black card, mana value up to creatures in our yard
                und = sum(K[n][1] == "C" for n in self.gy)
                ok = [n for n in self.lib if n in K and K[n][1] != "L" and PIPS.get(n, (0, 0))[0] and K[n][0] <= und]
            if kind == "N":
                ok = [n for n in ok if n not in LEGENDS]
            miss = self.missing()[0]
            fallback = (ME, TG, "Grave Pact", "Dictate of Erebos", "Sheoldred, Whispering One", "The One Ring",
                        "Archon of Cruelty", "Kokusho, the Evening Star", GT, PP)
            want = next((n for n in sorted(miss, key=lambda n: (-K[n][0], n)) if n in ok), None) or \
                next((n for n in fallback if n in ok), None)
            if not want:
                return
            self.lib.remove(want)
            if fx.get("top"):
                self.lib.append(want)
                return
            b = fx.get("bin", 0)
            back = self.on(ME) and self.xp >= K[want][0] or any("rean" in K[n][3] for n in self.hand if n in K)
            (self.gy if b == 2 or b == 1 and back or want in (GR, SK, TP) and b else self.hand).append(want)

    def best_dead(self):
        c = [n for n in self.gy if K[n][1] == "C"]
        miss, whole = self.missing()
        near = [n for n in c if n in whole and not self.on(n)]
        if near and len(miss) <= 1:
            return max(near, key=lambda n: K[n][0])
        order = {"Archon of Cruelty": 9, TG: 8.5, "Sheoldred, Whispering One": 8, "Massacre Wurm": 7}
        return max(c, key=lambda n: order.get(n, K[n][0]), default=None)

    def value(self, n, mana, tgsoon):
        fx, T = K[n][3], self.T
        if "rock" in fx or "ramp" in fx and "fodder" not in fx:
            return 90 if T <= 5 else 5
        if n == ME:
            return 88
        if n in self.whole and not self.on(n):
            if "eb" in fx and not self.on(AS):
                return -1                               # wants Ashaya first
            return 84
        if "shield" in fx:
            return -1
        if "tohand" in fx:
            near = [c for c in self.gy if c in self.whole and not self.on(c) and ("anycard" in fx or K[c][1] == "C")]
            return 83 if near else 45 if T >= 6 and any(K[c][1] == "C" and K[c][0] >= 4 for c in self.gy) else -1
        if "ritual" in fx:
            return 85
        if "hermit" in fx or "recl" in fx or "smeag" in fx:
            return 79
        if "under" in fx and sum(K[x][1] == "C" for x in self.gy) < 2:
            return -1
        if "shaman" in fx or "artisan" in fx:
            return 85
        if n == IK or "avacyn" in fx or "tide" in fx:
            return 82
        if "rumble" in fx or "grapple" in fx or "ripples" in fx or "research" in fx:
            return 76
        if "tutor" in fx and not (fx.get("needbody") and not self.fodder("C")):
            if fx.get("bin") == 2 and not self.on(ME) and not any("rean" in K[x][3] for x in self.hand if x in K):
                return -1
            return 82
        if n == TG:
            return 88
        if n == BR:
            return 86
        if any(k in fx for k in ATTACKS):
            if self.hold and tgsoon and not self.on(TG):
                return -1
            if "sweep" in fx:
                return 40 if sum(len(o.crea) for o in self.alive()) >= 7 else -1
            return 60 + K[n][0]
        if "needbody" in fx and not self.fodder("C"):
            return -1
        if "rean" in fx:
            b = self.best_dead()
            if b and b in self.whole and not self.on(b):    # a missing loop piece, however cheap (Soultrader)
                return 83
            return 80 if b and K[b][0] >= 4 else -1
        if "mass" in fx:
            return 75 if sum(1 for x in self.gy if K[x][1] == "C") >= 4 else -1
        if "dispute" in fx and not self.fodder():
            return -1
        if "kill" in fx:
            return 30
        if "pact" in fx or "ring" in fx:
            return 78
        return 50 + K[n][0]

    def turn(self, T):
        self.T, self.morb, self.later, self.shield = T, False, [], False
        self.died = self.divd = False
        for p in self.bf:
            p.new = False
        for _ in self.has("sheo"):
            b = self.best_dead()
            if b:
                self.gy.remove(b)
                self.reenter(b, T)
        self.upkeep(T)
        if "Stinkweed Imp" in self.gy and self.lands >= 4 and len(self.lib) > 25 and self.on(ME):
            self.gy.remove("Stinkweed Imp")             # dredge 5 instead of the draw step
            self.mill(5)
            self.hand.append("Stinkweed Imp")
        else:
            self.draw(1, False)
        self.draw(len(self.has("arena")))
        for p in self.has("heart"):
            if any(len(o.crea) + o.tok >= 3 for o in self.alive()):
                self.dies(p, T)
                for _ in range(2):
                    miss = [n for n in self.missing()[0] if n in self.lib and K[n][1] == "C"]
                    n = max(miss, key=lambda n: (K[n][0], n), default=None) or next((x for x in (GT, "Kokusho, the Evening Star") if x in self.lib), None)
                    if n:
                        self.lib.remove(n)
                        self.enter(n, T)
        if self.has("ring"):
            self.burden += 1
            self.draw(self.burden)
        used = 0
        for p in [p for p in self.has("hermit") if not p.new]:
            if self.lands and "G" in self.cols or "W" in self.cols:
                used += 1
                while self.lib:
                    c = self.lib.pop()
                    if c in ("Swamp", "Forest"):
                        self.hand.append(c)
                        break
                    if not self.island(c):
                        self.gy.append(c)
        self.seen = self.lands
        tapped = self.landdrop()
        mana = self.lands - tapped + sum(p.fx["rock"] for p in self.bf if "rock" in p.fx)
        src = self.sources(tapped)
        if self.on("Badgermole Cub"):                   # an extra G for each creature tapped for mana
            extra = len(self.has("dork")) + min(len(self.has("ebl")), max(0, self.lands - tapped))
            mana += extra
            src += ["G"] * extra
        if used and mana:
            mana -= 1
            src and src.remove("G" if "G" in src else "W" if "W" in src else src[0])
        for _ in self.has("ripples"):
            m, mana = mana, self.ripples(mana)
            if m > mana and src:
                src.pop()
        start = mana + self.tre
        spent = 0
        for p in [p for p in self.has("shaman") if not p.new]:
            miss = [n for n in self.missing()[0] if K[n][1] == "C" and n in self.lib]
            spare = [n for n in self.hand if n in K and K[n][1] == "C" and n not in self.missing()[1]]
            if mana >= 1 and spare and (miss or T >= 5):
                n = max(spare, key=lambda n: K[n][0])
                self.hand.remove(n)
                self.gy.append(n)
                self.tutor(dict(tutor="C"))
                mana, spent = mana - 1, spent + 1
                src and src.remove("G" if "G" in src else "W" if "W" in src else src[0])
        for p in [p for p in self.has("artisan") if not p.new]:
            miss = [n for n in self.missing()[0] if K[n][1] == "C" and n in self.lib and K[n][0] + 1 <= mana]
            f = [q for q in self.fodder("C") if q is not p]
            if miss and f:
                n = max(miss, key=lambda n: (K[n][0], n))
                self.dies(f[0], T)
                if n in self.lib:                       # the death may have milled or drawn it
                    self.lib.remove(n)
                    self.enter(n, T)
                mana, spent = mana - K[n][0] - 1, spent + K[n][0] + 1
                del src[:K[n][0] + 1]
        while True:
            mana = self.study(mana, src) if T <= 5 else mana
            mana = self.emeritus(mana, src)
            pool = mana + self.tre
            ccost = K[self.cmd][0] + self.tax
            tgsoon = (TG in self.hand or (self.cmd == TG and self.czone)) and \
                (K[TG][0] + (self.tax if self.cmd == TG else 0)) <= start + 1
            self.whole = self.missing()[1]
            opts = [(self.value(n, pool, tgsoon), n) for n in set(self.hand)
                    if not self.island(n) and self.cost(n, pool) <= pool and self.payable(n, src)]
            if self.czone and ccost <= pool and self.payable(self.cmd, src):
                opts.append((self.value(self.cmd, pool, tgsoon), self.cmd + "*"))
            opts = [o for o in opts if o[0] > 0]
            if not opts:
                break
            v, n = max(opts)
            cz = n.endswith("*")
            n = n.rstrip("*")
            cost = ccost if cz else self.cost(n, pool)
            iko = self.ikoria(pool) if n == IK else None
            pay = self.pay(n, cost, src) if COLOR else min(mana, cost)
            mana -= pay
            self.crack(cost - pay)
            spent += cost
            if cz:
                self.czone = False
            else:
                self.hand.remove(n)
            fx = K[n][3]
            if K[n][1] == "C" and self.has("endrek") and n != "Endrek Sahr, Master Breeder":
                k = len(self.bf)
                self.token(min(K[n][0], 6))
                for q in self.bf[k:]:
                    q.fx["thrull"] = 1
                if len(self.has("thrull")) >= 7:
                    for q in self.has("endrek"):
                        self.dies(q, T)
            if K[n][1] != "S":
                self.enter(n, T)
                if "rock" in fx and n != "Solar Transformer" and "dork" not in fx:
                    mana += fx["rock"]
                    src += ["C"] * fx["rock"] if n == "Sol Ring" else ["W"] * fx["rock"]
                if n == "The One Ring":
                    self.burden = 1
                    self.draw(1)
                continue
            self.gy.append(n) if n != "Animate Dead" else None
            if "needbody" in fx:
                self.dies(self.fodder("C")[0], T)
            if "rites" in fx:
                self.draw(2)
            if iko:
                self.fetch(iko, T)
            if "rumble" in fx or "grapple" in fx:
                k, land = len(self.gy), 0
                for _ in range(4 if "rumble" in fx else 3):
                    if self.lib:
                        c = self.lib.pop()
                        land += self.island(c)
                        if not self.island(c):
                            self.gy.append(c)
                miss = self.missing()[1]
                ok = [c for c in (self.gy[k:] if "rumble" in fx else self.gy) if K[c][1] == "C" or
                      "rumble" in fx and K[c][1] in "AE"]
                c = max(ok, key=lambda c: (c in miss and not self.on(c), K[c][0]), default=None)
                if land and (self.lands < 4 or not c):
                    self.hand.append("Swamp")
                elif c:
                    self.gy.remove(c)
                    self.hand.append(c)
                if "rumble" in fx:
                    self.token()
            if "dispute" in fx:
                self.dies(self.fodder()[0], T)
                self.draw(2)
                self.treasure(1)
            if "edn" in fx:
                for o in self.alive():
                    self.edict(o, T, True)
            if "tutor" in fx:
                self.tutor(fx)
            self.lands += fx.get("ramp", 0) + fx.get("late", 0)
            self.hand += ["Swamp"] * fx.get("basic", 0)
            if "tohand" in fx:
                b = self.best_dead() if "thresh" in fx and len(self.gy) > 7 else None
                if b:                                   # threshold (lands in the yard are not counted: cautious)
                    self.gy.remove(b)
                    self.reenter(b, T)
                else:
                    self.gy.remove(n)                   # it cannot return itself
                    self.regrow(fx["tohand"], "anycard" in fx)
                    self.gy.append(n)
            if "evo" in fx:
                miss = [n for n in self.missing()[0] if n in self.lib and K[n][1] == "C" and K[n][0] <= 5]
                n = max(miss, key=lambda n: (K[n][0], n), default=None) or (GT if GT in self.lib and T >= 6 else None)
                if n:
                    self.lib.remove(n)
                    self.enter(n, T)
            for _ in range(fx.get("rean", 0)):
                b = self.best_dead()
                if b:
                    self.gy.remove(b)
                    self.reenter(b, T)
            if "mass" in fx:
                back = [x for x in self.gy if K[x][1] == "C"]
                for p in [p for p in self.bf if p.kind == "C"]:
                    if p in self.bf:
                        self.dies(p, T)
                for o in self.opps:
                    o.crea, o.tok = [], 0
                for x in back:
                    if x in self.gy:
                        self.gy.remove(x)
                        self.reenter(x, T)
            if "kill" in fx and self.alive():
                for o in sorted(self.alive(), key=lambda o: -max(o.crea, default=0))[:fx["kill"]]:
                    if o.crea:
                        o.crea.pop()
            if "sweep" in fx:
                for p in [p for p in self.bf if p.kind == "C" and p.pw <= 3]:
                    if p in self.bf:
                        self.dies(p, T)
                for o in self.opps:
                    o.crea, o.tok = [x for x in o.crea if x > 3], 0
        self.src = src
        mana = self.tricks(mana, T)
        if 2 <= T <= 8:
            self.waste, self.pot = self.waste + mana, self.pot + start
            left = [n for n in self.hand if not self.island(n)]
            if COLOR and any(K[n][0] <= mana + self.tre and not self.payable(n, src) and
                             self.value(n, 99, False) > 0 for n in left):
                self.stuck += 1
        self.sizes[T] = len(self.hand)
        if T >= 3 and spent <= 1:
            self.dead += 1
            self.flood += self.lands >= 4
        loop = self.infinite() if self.table is None else None
        if loop:
            answered = self.r.random() < ANSWER
            if answered and "Heroic Intervention" in self.hand and mana + self.tre >= 2:
                self.hand.remove("Heroic Intervention")
                answered = False
            if answered:
                self.fizz += 1                          # someone responds: the engine piece dies
                key = {"Plunderer": PP, "Ashaya": AS, "Deathmantle": AA, "Soultrader": WT, "Mikaeus": MK}[self.how]
                for p in [p for p in self.bf if p.name == key]:
                    self.dies(p, T)
            else:
                self.combo = self.how
                for o in self.alive():
                    self.hurt(o, 999, T)
                return
        # repeatable sacrifice
        if self.has("clamp"):
            n = 0
            while mana >= 1 and n < 3:
                small = [p for p in self.fodder("C") if p.pw <= 1]
                if not small:
                    break
                mana -= 1
                n += 1
                self.dies(small[0], T)
                self.draw(2)
        for p in self.has("priest"):
            f = self.fodder("C")
            if not p.new and len(f) >= 2 and p in self.bf:
                self.dies(f[0], T)
                if f[1] in self.bf:
                    self.dies(f[1], T)
                self.draw(1)
                for o in self.alive():
                    self.hurt(o, 2, T), self.edict(o, T)
        for p in self.has("wight"):
            f = [q for q in self.fodder("C") if q is not p]
            if not p.new and f:
                self.dies(f[0], T)
                self.lands += 1
        for p in self.has("whisper"):
            f, b = [q for q in self.fodder("C") if q is not p], self.best_dead()
            if not p.new and len(f) >= 2 and b and (b in self.whole and not self.on(b) or K[b][0] >= 4):
                self.gy.remove(b)
                self.dies(f[0], T)
                f[1] in self.bf and self.dies(f[1], T)
                self.reenter(b, T)
        for p in self.has("tom"):                       # {1}, sacrifice: draw its power, then discard
            for _ in range(3):
                f = [q for q in self.fodder("C") if q is not p]
                if mana < 1 or not f:
                    break
                q = max(f, key=lambda q: q.pw)
                self.dies(q, T)
                self.draw(q.pw)
                mana -= 1
                if self.hand:
                    c = min(self.hand, key=lambda c: (c in self.whole, not self.island(c)))
                    self.hand.remove(c)
                    self.island(c) or self.gy.append(c)
        for p in self.has("xpland"):
            if not p.new:                               # she (or a hasty land) attacks; lands before that uncounted
                self.xp += self.lands - self.seen
                self.xp and self.bend()
        for _ in self.has("kyo"):
            self.bend()
        payoff = sum(len(self.has(d)) for d in DRAINS)
        if self.has("outlet") and (self.has("pact") or self.has("yawg") or payoff >= 2 or self.on(ME)):
            n = 0
            while n < 6:
                f = self.fodder("C")
                worth = self.has("yawg") or payoff >= 2 or self.on(ME) and self.xp < 5 or any(o.crea or o.tok for o in self.alive())
                if not f or not worth:
                    break
                p = f[0]
                self.dies(p, T)
                if self.has("yawg"):
                    self.draw(1)
                self.treasure(len(self.has("trader")))
                if p.fx.get("back") and p.name in self.gy and mana >= p.fx["back"]:
                    mana -= p.fx["back"]
                    self.gy.remove(p.name)
                    self.reenter(p.name, T)
                n += 1
        if self.has("lili"):
            a = [o for o in self.alive() if o.crea and not o.tok]
            if a and T % 3 == 0:
                self.edict(a[0], T)
            else:
                self.alldiscard(T)
                if self.hand:
                    self.hand.pop()
        for _ in self.has("grist"):
            self.token()
            self.mill(1)
        self.combat(T)
        if self.died and self.has("smeag"):             # the Ring tempts: an opponent's next land is ours
            self.lands += len(self.has("smeag"))
        if self.died and self.has("knit"):
            self.draw(1)
        # Braids, at our end step
        if self.on(BR):
            f = self.fodder()
            spare = self.lands >= 7
            if f or spare:
                kind = f[0].kind if f else "L"
                if f:
                    back = f[0]
                    self.dies(back, T)
                    if back.fx.get("back") and back.name in self.gy and mana >= back.fx["back"]:
                        self.gy.remove(back.name)
                        self.reenter(back.name, T)
                else:
                    self.lands -= 1
                for o in self.alive():
                    if kind == "C" and o.tok:
                        o.tok -= 1
                    elif not self.on(TG) and self.r.random() < MATCH:
                        self.lost += 1
                    else:
                        self.hurt(o, 2, T)
                        self.draw(1)
                        self.bdraw += 1
        if self.on(ME):
            for p in [p for p in self.bf if p.name == "Sakura-Tribe Elder"]:
                self.dies(p, T)
                self.lands += 1
            b = self.best_dead()
            if b:
                self.gy.remove(b)
                if K[b][0] <= self.xp:
                    self.reenter(b, T)
                    self.back += 1
                else:
                    self.hand.append(b)
        for _ in self.has("badger"):
            self.token()
        self.ritual(T)                                  # stacked under Meren's trigger, so it sees her return
        if not self.on("Thought Vessel"):
            while len(self.hand) > 7:                   # spare lands first, then the least useful card
                lands = [c for c in self.hand if self.island(c)]
                worst = lands[0] if len(lands) > 1 else min(
                    [c for c in self.hand if not self.island(c)], key=lambda c: (c in self.whole, K[c][0]))
                self.hand.remove(worst)
                if worst in K and K[worst][1] != "L":
                    self.gy.append(worst)
        # the round: Shirei returns, Sheoldred taxes, opponents answer and rebuild
        for n in self.later:
            if self.has("shirei"):
                self.enter(n, T)
            else:
                self.gy.append(n)
        self.later = []
        for o in self.alive():
            for _ in self.has("sheo"):
                self.edict(o, T)
            o.hand = min(7, o.hand + 1)
            o.hand -= o.hand > 0                         # land
            if not GOLDFISH and (T >= 2 or o is not self.opps[0]):
                if o.hand > 0 and self.r.random() < 0.55:
                    o.hand -= 1
                    o.crea = sorted(o.crea + [min(6, self.r.randint(1, 2 + T // 2))])
                o.tok += self.r.random() < 0.25
                o.other += self.r.random() < 0.40
        if self.r.random() < HATE:
            t = [p for p in self.bf if p.name in K and K[p.name][0] >= 2 and "rock" not in p.fx and p.kind in "CAE"
                 and "ring" not in p.fx and not p.fx.get("fodder")]
            if t:
                self.dies(max(t, key=lambda p: (p.name in self.lines_cards, "engine" in p.fx, K[p.name][0])), T)
        boots = 0.4 if self.has("boots") else 1.0
        for name, pr in self.kill.items():
            for p in [p for p in self.bf if p.name == name]:
                if self.r.random() < pr * boots:
                    self.dies(p, T)

    def combat(self, T):
        att = [p for p in self.bf if p.kind == "C" and not p.new and p.pw > 0]
        for p in att:
            if "archon" in p.fx:
                self.archon(T)
        a = self.alive()
        if not att or not a:
            return
        fly = sum(p.pw for p in att if "fly" in p.fx)
        ground = sorted((p.pw for p in att if "fly" not in p.fx), reverse=True)

        def dmg(o):
            return fly + sum(ground[len(o.crea) + o.tok:])
        o = max(a, key=lambda o: (dmg(o) >= o.life, dmg(o), -o.life))
        self.hurt(o, dmg(o), T)


def run(deck, cmd, games, kill, hold, seed):
    out = []
    for i in range(games):
        g = Game(deck, cmd, random.Random(seed * 1_000_003 + i), kill, hold)
        snap = None
        for T in range(1, MAXT + 1):
            g.turn(T)
            if T == 8 or (g.table and snap is None):
                snap = snap or (g.stolen, g.lost, g.drawn, g.dead)
            if g.table:
                break
        out.append((g.decap or 99, g.table or 99, *snap, g.first.get(TG, 99), g.first.get(BR, 99), g.combo))
    return out


def LANDTYPE(n):
    import grave_pool as gp
    c = gp.oracle()[gp.fp.norm(n)]
    return c["type_line"]


def solo(deck, a):
    """One list, its own commander: clean / some interaction / heavy interaction."""
    from collections import Counter
    cmd = deck[-1]
    globals()["COLOR"] = True
    load_colors(deck)
    print(f"{a.list}\n  {cmd}: {len(LINES[id(deck)])} card sets that win, {a.games} games per row")
    print(f"  {'opponents':34}{'decap':>6}{'table':>6}{'<=T6':>6}{'<=T7':>6}{'<=T8':>6}{'<=T10':>7}{'loop':>6}"
          f"{'fizz':>6}{'cards':>7}{'dead':>6}  how the loops split")
    for lab, hate, ans in (("blockers only", 0, 0), ("removal 35%/round, 35% answer", .35, .35),
                           ("removal 60%/round, 60% answer", .6, .6)):
        globals().update(HATE=hate, ANSWER=ans)
        dec, tab, how, fizz, cards, dead = [], [], Counter(), 0, 0, 0
        fl = Counter()
        for i in range(a.games):
            g = Game(deck, cmd, random.Random(11 * 1_000_003 + i), {}, True)
            for T in range(1, MAXT + 1):
                g.turn(T)
                if T == 8:
                    cards, dead = cards + g.drawn, dead + g.dead
                if g.table:
                    break
            if T < 8:
                cards, dead = cards + g.drawn, dead + g.dead
            dec.append(g.decap or 99), tab.append(g.table or 99)
            how[g.combo] += 1
            fl["mull"] += g.mulls > 0
            fl["mull2"] += g.mulls > 1
            fl["cmd4"] += g.first.get(cmd, 99) <= 4
            fl["cmd5"] += g.first.get(cmd, 99) <= 5
            fl["stuck"] += g.stuck
            fl["waste"] += g.waste
            fl["pot"] += g.pot
            fl["flood"] += g.flood
            for t in (4, 6, 8):
                if t in g.sizes:
                    fl[f"n{t}"] += 1
                    fl[f"h{t}"] += g.sizes[t]
                    fl[f"e{t}"] += g.sizes[t] <= 1
            fizz += g.fizz
        n = a.games
        won = sum(v for k, v in how.items() if k)
        cdf = "".join(f"{sum(t <= x for t in tab) / n:{w}.0%}" for x, w in ((6, 6), (7, 6), (8, 6), (10, 7)))
        split = ", ".join(f"{k} {v / max(won, 1):.0%}" for k, v in how.most_common() if k)
        print(f"  {lab:34}{fmt(dec):>6}{fmt(tab):>6}{cdf}{won / n:6.0%}{fizz / n:6.2f}{cards / n:7.1f}{dead / n:6.2f}  {split}")
        print(f"      smoothness: mulligan {fl['mull'] / n:.0%} (twice {fl['mull2'] / n:.0%}) | commander by T4 "
              f"{fl['cmd4'] / n:.0%}, T5 {fl['cmd5'] / n:.0%} | colour-stuck turns {fl['stuck'] / n:.2f} | mana unused "
              f"T2-8 {fl['waste'] / fl['pot']:.0%} | hand after T4/6/8: "
              + "/".join(f"{fl[f'h{t}'] / max(1, fl[f'n{t}']):.1f}" for t in (4, 6, 8))
              + f" | 0-1 cards at T6 {fl['e6'] / max(1, fl['n6']):.0%}, T8 {fl['e8'] / max(1, fl['n8']):.0%}")


def clock(deck, trials):
    """Roster clock: cumulative decap / table odds per turn, goldfish (no blockers, no interaction)."""
    globals().update(COLOR=True, GOLDFISH=True, HATE=0, ANSWER=0)
    load_colors(deck)
    grid = (4, 5, 6, 7, 8, 9, 10, 12, 14)
    dec, tab = [], []
    for i in range(trials):
        g = Game(deck, deck[-1], random.Random(11 * 1_000_003 + i), {}, True)
        for T in range(1, MAXT + 1):
            g.turn(T)
            if g.table:
                break
        dec.append(g.decap or 99), tab.append(g.table or 99)
    print(f"### CLOCK - {deck[-1]} goldfish   trials={trials}")
    print(f"  {'cumulative %':28}" + "".join(f"{'T' + str(t):>6}" for t in grid))
    for lab, v in (("decap (one opponent)", dec), ("table (all three)", tab)):
        print(f"  {lab:28}" + "".join(f"{100 * sum(x <= t for x in v) / trials:6.0f}" for t in grid))
        print(f"      median {fmt(v)}, never by T{MAXT} {sum(x > MAXT for x in v) / trials:.0%}")


def fmt(v):
    m = st.median(v)
    return f">{MAXT}" if m > MAXT else f"T{m:.0f}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--games", type=int, default=20000)
    ap.add_argument("--list", default="decks/considering/constructive-dismissal-braids-20261223.txt")
    ap.add_argument("--match", type=float, default=MATCH)
    ap.add_argument("--quick", action="store_true", help="only the no-removal and middle removal rows")
    ap.add_argument("--solo", action="store_true", help="the list's own commander, with the combo report")
    ap.add_argument("--goldfish", action="store_true", help="opponents play nothing: no blockers")
    ap.add_argument("--mode", choices=["clock"], help="clock = the roster goldfish clock for Meren")
    ap.add_argument("--trials", type=int, default=20000, help="games for --mode clock")
    a = ap.parse_args()
    if a.mode == "clock":
        a.list, a.solo = MEREN_DECK, True
    globals().update(MATCH=a.match, GOLDFISH=a.goldfish)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    deck = []
    for line in (ROOT / a.list).read_text(encoding="utf-8").splitlines():
        q, _, n = line.strip().partition(" ")
        if q.isdigit():
            deck += [n] * int(q)
    assert len(deck) == 100, len(deck)
    lands = {"Swamp", "Urborg, Tomb of Yawgmoth", "Nykthos, Shrine to Nyx", "Bojuka Bog", "Drownyard Temple",
             "Shizo, Death's Storehouse", "Myriad Landscape", "Geier Reach Sanitarium",
             "Desert of the Glorified", "Fabled Passage"}
    LINES[id(deck)] = lines_for(deck)
    unknown = set(deck) - set(K) - lands
    if a.solo:
        unknown = {n for n in unknown if "Land" not in LANDTYPE(n)}
    assert not unknown, unknown
    if a.mode == "clock":
        return clock(deck, a.trials)
    if a.solo:
        return solo(deck, a)
    print(f"{a.games} games per row; same 100 cards, only the command zone differs\n")
    print(f"{'removal/round':16}{'leader':9}{'hold':5}{'decap':>6}{'table':>6}{'tab<=8':>8}{'tab<=10':>8}"
          f"{'stolen':>8}{'lost':>6}{'cards':>7}{'dead':>6}{'Terg<=7':>9}{'Braids<=4':>10}{'loop':>6}   (counts by T8)")
    for lab, kill in (("none", {}), ("T 35% B 15%", {TG: .35, BR: .15}), ("T 60% B 25%", {TG: .6, BR: .25}),
                      ("equal 35%", {TG: .35, BR: .35})):
        if a.quick and lab not in ("none", "T 35% B 15%"):
            continue
        for cmd, nm in ((BR, "Braids"), (TG, "Tergrid")):
            for hold in (False, True):
                r = run(deck, cmd, a.games, kill, hold, 7)
                c = list(zip(*r))
                n = len(r)
                print(f"{lab:16}{nm:9}{'yes' if hold else 'no':5}{fmt(c[0]):>6}{fmt(c[1]):>6}"
                      f"{sum(x <= 8 for x in c[1]) / n:8.0%}{sum(x <= 10 for x in c[1]) / n:8.0%}"
                      f"{st.mean(c[2]):8.1f}{st.mean(c[3]):6.1f}{st.mean(c[4]):7.1f}{st.mean(c[5]):6.2f}"
                      f"{sum(x <= 7 for x in c[6]) / n:9.0%}{sum(x <= 4 for x in c[7]) / n:10.0%}{sum(bool(x) for x in c[8]) / n:6.0%}")


if __name__ == "__main__":
    main()

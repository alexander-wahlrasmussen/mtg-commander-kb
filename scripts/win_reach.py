#!/usr/bin/env python3
"""win_reach.py — can this deck find its own win? A design-time check, before any clock lab.

A win line is a set of SLOTS, each filled by any one of several cards. A slot's REACH is its
copies in the deck plus the tutors whose text can fetch one of them. Reach is what Based Deck
Department's Aragorn lists get right: the win's card types are chosen first, then the tutors
for those types, so no slot is thin. Method: workflows/WF_Build_A_Deck.md

  reach      copies + tutors that find it. Anchors: about 12 to see one by T2, 9 by T5, 6 by T8
  complete   % of games where the cards drawn by turn T (on the play) fill every slot of at
             least one line, each tutor filling as many slots as it can fetch cards

LIMITS. No mana, no colours, no commander digging, cantrips or mulligans, and a tutor that
finds another tutor is not counted. So `complete` measures how well a deck is BUILT to find
its win. It is not a clock: use it to compare builds, then run the clock lab.
Graveyard tutors count only for decks marked yard=True, and only for creatures. Conditions on a
tutor (Mausoleum Secrets needs creatures in the graveyard) are not checked. "Does another job"
uses the ramp/draw/tutor/interaction/protection tagger, so it is rough.

  python scripts/win_reach.py                      # every deck in LINES
  python scripts/win_reach.py zero_sum_game -v     # which tutor finds which piece
  python scripts/win_reach.py --tutor-mix          # what matching tutor types is worth
"""
import argparse
import random
import re
import sys
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT / "scripts") not in sys.path:
    sys.path.insert(0, str(ROOT / "scripts"))

import framework_bakeoff as fb  # noqa: E402

SEED, TURNS = 20270101, (5, 7, 9)
_PERSIST = "Metallic Mimic|Thran Vigil|Gev, Scaled Scorch"
_GOB_OUT = "Skirk Prospector|Goblin Chirurgeon|Sling-Gang Lieutenant|Viscera Seer|Goblin Bombardment"
_DRAIN = ("Marionette Apprentice|Agent of the Iron Throne|Cauldron of Essence|Nadier's Nightblade|"
          "Al Bhed Salvagers|Sephiroth, Fabled SOLDIER")
_BODY = "Gravecrawler|Stridehangar Automaton|Quina, Qu Gourmet"
_OUT = "Carrion Feeder|Ashnod's Altar|Yawgmoth, Thran Physician"
EXT = ROOT / "decks" / "considering"

# deck -> {path or None (latest registry list), yard, lines: {name: [slot, ...]}}. Lines are
# the ones each deck's Summary documents; the commander is assumed available when a line needs it.
LINES = {
    "aragorn_b3": {"path": EXT / "aragorn-bdd-b3-ext-20270101.txt", "lines": {
        "draw engine": ["Vivi Ornitier|Coruscation Mage|Guttersnipe|Kessig Flamebreather",
                        "Curiosity|Keen Sense|Ophidian Eye|Tandem Lookout"]}},
    "aragorn_b4": {"path": EXT / "aragorn-bdd-b4-ext-20270101.txt", "lines": {
        "Food Chain": ["Food Chain", "Squee, the Immortal"],
        "Aluren": ["Aluren", "Grinning Ignus|Horned Kavu"],
        "Birgi": ["Birgi, God of Storytelling", "Grinning Ignus"]}},
    "zero_sum_game": {"lines": {
        "lifeloop": ["Exquisite Blood|Bloodthirsty Conqueror",
                     "Vito, Thorn of the Dusk Rose|Sanguine Bond|Enduring Tenacity|Defiant Bloodlord"],
        "Chain of Smog": ["Chain of Smog", "Witherbloom Apprentice|Professor Onyx"]}},
    "collateral_damage": {"lines": {
        "Redcap": ["Murderous Redcap", _PERSIST],
        "Putrid Goblin": ["Putrid Goblin", _PERSIST, _GOB_OUT],
        "Recruiter pile": ["Goblin Recruiter", _GOB_OUT],
        "Dualcaster": ["Dualcaster Mage", "Twinflame|Electroduplicate|Heat Shimmer"],
        "Kiki-Jiki": ["Kiki-Jiki, Mirror Breaker", "Zealous Conscripts"]}},
    "croak_and_dagger": {"lines": {
        "Top + Citadel": ["Sensei's Divining Top", "Bolas's Citadel", "Aetherflux Reservoir"],
        "Top + caster": ["Sensei's Divining Top", "Mystic Forge|The Reality Chip|Fortune Teller's Talent",
                         "Geist of Saint Thalia|Etherium Sculptor|Savvy Trader"],
        "Nantuko": ["Springheart Nantuko", "Ba Sing Se", "Lotus Cobra|Nissa, Resurgent Animist"]}},
    "forced_liquidation": {"lines": {
        "one wheel": ["Notion Thief", "Psychosis Crawler",
                      "Jace's Archivist|Windfall|Echo of Eons|Reforge the Soul|Magus of the Wheel|"
                      "Molten Psyche|Dark Deal"]}},
    # Kefka flips himself from the command zone, so each loop is one slot
    "forced_liquidation_rebuild": {"path": EXT / "forced-liquidation-rebuild-20270101.txt", "lines": {
        "flipped Kefka": ["Psychosis Crawler|Magmakin Artillerist"]}},
    # the big-spell finish needs no finder; this is only the compact ending
    "climate_change": {"path": EXT / "ashling-bigspells-upgraded-v6-20270101.txt", "lines": {
        "Dualcaster": ["Dualcaster Mage", "Twinflame|Kindle the Inner Flame|Electroduplicate"]}},
    "afterlife_insurance": {"yard": True, "lines": {
        "Soultrader": ["Warren Soultrader", _BODY, _DRAIN],
        "Plunderer": ["Pitiless Plunderer", _OUT, _BODY, _DRAIN],
        "Ashaya": ["Ashaya, Soul of the Wild", "Badgermole Cub|Toph, the Blind Bandit|Earthbending Student",
                   _OUT, _DRAIN]}},
}

TYPES = ("artifact", "creature", "enchantment", "instant", "sorcery", "planeswalker", "permanent")
COLORS = {"white": "W", "blue": "U", "black": "B", "red": "R", "green": "G"}
NUM = {"two": 2, "three": 3, "four": 4}
SEARCH = re.compile(r"search your library(?: and/or graveyard)? for (.+?)(?:\.|, then|, put|, reveal|"
                    r" and put|, exile| and exile|$)([^/]*)")


# Wording the patterns can't read. Oracle text read 2027-01-01.
BY_HAND = {
    "emergent ultimatum": [("monocolored card", 2, False)],   # finds 3, an opponent removes one
    "scheming symmetry": [("a card", 1, False)],              # "each of them searches their library"
}


def colors(card):
    return set(card.get("colors") or [c for f in card.get("card_faces", []) for c in f.get("colors") or []])


def front_type(card):
    """Type line in the library: a double-faced card is only its front face there."""
    return (card.get("card_faces") or [card])[0].get("type_line", card.get("type_line", "")).lower()


def tutor_rules(card):
    """[(what, how many, goes to graveyard)] for each non-land search on the card."""
    name = card["name"].lower()
    if name in BY_HAND:
        return BY_HAND[name]
    text = fb.card_text(card)
    if "transmute" in text:                      # the search is inside the reminder text
        return [("a card with the same mana value as this card", 1, False)]
    out = []
    for what, rest in SEARCH.findall(fb._REMINDER_RE.sub(" ", text).replace("\n", " / ")):
        if "card" not in what or re.search(r"\b(lands?|forest|plains|island|swamp|mountain)\b", what):
            continue
        n = re.search(r"\b(two|three|four)\b", what)
        yard = "graveyard" in rest and not re.search(r"into your hand|onto the battlefield", rest)
        out.append((what, NUM[n.group(1)] if n else 1, yard))
    return out


def finds(what, tutor, card):
    """Does "search for <what>" on `tutor` fetch `card`?"""
    types, cmc = front_type(card), fb.card_cmc(card)
    if "same mana value" in what:
        return cmc == fb.card_cmc(tutor)
    lim = re.search(r"mana value (?:less than or equal to )?(\d+) or less", what)
    if (lim and cmc > int(lim.group(1))) or ("mana cost {0} or {1}" in what and cmc > 1):
        return False
    if "power 2 or less" in what and float(re.sub(r"\D", "", card.get("power") or "9") or 9) > 2:
        return False
    if "nonlegendary" in what and "legendary" in types or "monocolored" in what and len(colors(card)) != 1:
        return False
    head = what.split(" card")[0]
    if "non-human" in head and "human" in types:
        return False
    want = [c for w, c in COLORS.items() if re.search(rf"\b{w}\b", head)]
    if want and not colors(card) & set(want):
        return False
    kinds = [t for t in (*TYPES, "goblin", "dragon", "zombie", "elf") if re.search(rf"\b{t}\b", head)]
    if "permanent" in kinds:
        if "instant" in types or "sorcery" in types:
            return False
        kinds.remove("permanent")
    return not kinds or any(k in types for k in kinds)


def load(key, idx, aliases):
    path = LINES[key].get("path")
    if path is None:
        return [(n, can, card) for c, n, can, card, cmd in fb.deck_cards(key, idx, aliases)
                for _ in range(c) if not cmd]
    main, _ = fb.parse_deck(path)
    return [(n, n.lower(), idx.get(n.lower())) for c, n in main for _ in range(c)]


def analyse(key, idx, aliases, trials, lines=None, swaps=()):
    """`lines` overrides the deck's own; `swaps` is [(card out, card in)] for what-if tests."""
    spec, deck = {**LINES[key], **({"lines": lines} if lines else {})}, load(key, idx, aliases)
    for out, new in swaps:
        i = next(j for j, (name, _, _) in enumerate(deck) if name == out)
        deck[i] = (new, new.lower(), idx[new.lower()])
    have = {can.split(" // ")[0]: card for _, can, card in deck if card}
    slots, lines = [], {}
    for name, parts in spec["lines"].items():
        lines[name] = []
        for part in parts:
            want = [p.lower() for p in part.split("|")]
            gone = [p for p in want if p not in have]
            if gone:
                sys.exit(f"{key}: not in the decklist: {', '.join(gone)}")
            if want not in slots:
                slots.append(want)
            lines[name].append(slots.index(want))
    pieces = {p for s in slots for p in s}
    # what each physical card can do: (slots it fills itself, slots it can tutor for, how many)
    role, tutors = [], {}
    for name, can, card in deck:
        face = can.split(" // ")[0]
        own = frozenset(i for i, s in enumerate(slots) if face in s)
        reach, count = set(), 1
        for what, n, yard in (tutor_rules(card) if card else []):
            hit = {i for i, s in enumerate(slots) for p in s if p != face and finds(what, card, have[p])
                   and (not yard or (spec.get("yard") and "creature" in front_type(have[p])))}
            if hit:
                reach |= hit
                count = max(count, n)
        if reach:
            tutors[name] = (reach, count)
        role.append((own, frozenset(reach), count))

    @lru_cache(maxsize=None)
    def fills(need, cards):
        """Can `cards` cover every slot in `need`? Each card does one job."""
        if not need:
            return True
        for j, (own, reach, count) in enumerate(cards):
            rest = cards[:j] + cards[j + 1:]
            if need[0] in own and fills(need[1:], rest):
                return True
            if need[0] in reach:
                left = (rest + ((frozenset(), reach, count - 1),)) if count > 1 else rest
                if fills(need[1:], tuple(sorted(left, key=repr))):
                    return True
        return False

    rng, done = random.Random(SEED), dict.fromkeys(TURNS, 0)
    for _ in range(trials):
        draw = rng.sample(role, 6 + TURNS[-1])
        for T in TURNS:
            hand = tuple(sorted((r for r in draw[:6 + T] if r[0] or r[1]), key=repr))
            done[T] += any(fills(tuple(need), hand) for need in lines.values())
    jobs = {p: fb.tag_card(have[p]) for p in pieces}
    return {"slots": slots, "lines": lines, "tutors": tutors, "jobs": jobs,
            "copies": [len(s) for s in slots],
            "reach": [len(s) + sum(i in r for r, _ in tutors.values()) for i, s in enumerate(slots)],
            "done": {T: 100 * v / trials for T, v in done.items()}}


def tutor_mix(idx, aliases, trials):
    """Aragorn B4 with its nine tutors swapped for one type: what matching the types is worth."""
    lines = LINES["aragorn_b4"]["lines"]
    ench = ["Enlightened Tutor", "Idyllic Tutor", "Sterling Grove", "Pia, Aether Ascetic"]
    crea = ["Worldly Tutor", "Eladamri's Call", "Formidable Speaker", "Imperial Recruiter",
            "Finale of Devastation"]
    mixes = {"5 creature + 4 enchantment": [], "9 creature": [(t, "Worldly Tutor") for t in ench],
             "9 enchantment": [(t, "Idyllic Tutor") for t in crea],
             "none": [(t, "Sol Ring") for t in ench + crea]}
    print("Aragorn B4, a line complete by T5/T7/T9 (%): enchantment + creature lines | all lines")
    for name, swaps in mixes.items():
        pair = [analyse("aragorn_b4", idx, aliases, trials, use, swaps)["done"]
                for use in ({k: v for k, v in lines.items() if k != "Birgi"}, lines)]
        print(f"   {name:28}" + "  |  ".join(" / ".join(f"{v:.0f}" for v in d.values()) for d in pair))


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("deck", nargs="?", choices=sorted(LINES))
    ap.add_argument("-v", "--verbose", action="store_true", help="show which slots each tutor finds")
    ap.add_argument("--trials", type=int, default=20000)
    ap.add_argument("--tutor-mix", action="store_true", help="Aragorn B4 with other tutor types")
    a = ap.parse_args()
    idx, aliases = fb.load_oracle(), fb.load_aliases()
    if a.tutor_mix:
        return tutor_mix(idx, aliases, a.trials)
    for key in [a.deck] if a.deck else LINES:
        r = analyse(key, idx, aliases, a.trials)
        solo = [p for p, t in r["jobs"].items() if t]
        print(f"\n== {key}: a line complete by " + ", ".join(f"T{T} {v:.0f}%" for T, v in r["done"].items())
              + f" | {len(r['jobs'])} pieces, {len(r['tutors'])} useful tutors, {len(solo)} pieces do another job")
        for name, need in r["lines"].items():
            parts = []
            for i in need:
                n = r["copies"][i]
                more = f" (or {n - 1} more)" if n > 1 else ""
                parts.append(f"{r['slots'][i][0]}{more} [reach {r['reach'][i]}]")
            print(f"   {name}: " + "  +  ".join(parts))
        if a.verbose:
            for t, (hit, n) in sorted(r["tutors"].items()):
                times = f" x{n}" if n > 1 else ""
                print(f"      {t}{times} finds: " + "; ".join(r["slots"][i][0] for i in sorted(hit)))


if __name__ == "__main__":
    main()

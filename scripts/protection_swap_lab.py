#!/usr/bin/env python3
"""protection_swap_lab.py — what does a cheap protection card buy, and which slot pays for it?

protected_clock.py asks how much a deck slows down when it keeps mana up. This lab asks the
deckbuilding question that follows: swap card X for protection card Y and count the games
where the kill is lethal by turn T, a protection card has been drawn by T, AND its mana was
still there to cast it. Same shuffles in every row, so only the differences matter.

Written 2027-01-01 from the Based Deck Department Aragorn lists (Brackets 1-5), whose
interaction gets cheaper, not more numerous, as the bracket rises.
Write-up: analysis/BDD_Aragorn_Build_Study_2027-01-01.md

  gold   lethal on one opponent by T, no mana held (the goldfish clock)
  spell  ... with a card that beats a counterspell drawn and paid for
  any    ... with that, or a card that saves a creature from removal

LIMITS. Natural draws only (tutors and cantrips find more). Colours, and a deck's own lock
pieces (Rule of Law stops a protection spell plus the kill in one turn), are not checked.
Orim's Chant counts in full but stops ONE opponent; Silence and Mandate of Peace stop all.
Creature shields do nothing for an enchantment half such as Exquisite Blood. A card the
source lab never models costs nothing to cut here, which proves nothing (Mirkwood Bats).

  python scripts/protection_swap_lab.py                     # both decks
  python scripts/protection_swap_lab.py --deck zero_sum_game --trials 8000
"""
import argparse
import importlib
import os
import random
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT / "scripts") not in sys.path:
    sys.path.insert(0, str(ROOT / "scripts"))

import deck_registry  # noqa: E402
import protected_clock as pc  # noqa: E402

SEED = 20270101
TURNS = (5, 6, 7, 8)
# Oracle text read 2027-01-01. Price = mana on our own turn.
SPELL = {**pc.PROTECT, "Orim's Chant": 1, "Silence": 1, "Autumn's Veil": 1}
SHIELD = {**pc.SHIELD, "Legolas's Quick Reflexes": 1, "Collective Resistance": 2,
          "Sylvan Safekeeper": 1}                 # cast once, then free: sacrifice a land
SPELL = {k.lower(): v for k, v in SPELL.items()}
ANY = {**{k.lower(): v for k, v in SHIELD.items()}, **SPELL}

SAFE, LEG = "Sylvan Safekeeper", "Legolas's Quick Reflexes"
RES, VEIL = "Collective Resistance", "Autumn's Veil"
CHANT, SIL = "Orim's Chant", "Silence"
SWAPS = {                                        # deck -> [(cards out, cards in)]
    "zero_sum_game": [
        ((), ()),
        (("Hornet Queen",), (SAFE,)),
        (("Hornet Queen",), (LEG,)),
        (("Hornet Queen",), (VEIL,)),
        (("Hornet Queen", "Tendershoot Dryad"), (SAFE, RES)),
        (("Hornet Queen", "Tendershoot Dryad", "Cabal Ritual"), (SAFE, RES, VEIL)),
    ],
    "foreign_aid": [
        ((), ()),
        (("Unexplained Absence",), (CHANT,)),
        (("Mandate of Peace",), (CHANT,)),
        (("Unexplained Absence", "Grasp of Fate"), (CHANT, SIL)),
    ],
}


def build(slug, outs, ins, blocked):
    """(lab's deck_sim module, play(rng) -> first lethal turn or None) with the swap made."""
    lab = importlib.import_module(deck_registry.DECKS[slug]["lab"][0])
    ds = getattr(lab, "ds", None) or lab.slc.ds
    index, aliases = ds.load_oracle_index(), ds.load_reskin_aliases()
    pc.hook_goldfish(lab.slc)
    if slug == "zero_sum_game":
        lib, rec = lab.slc.load_parsed(lab.DECK, index, aliases)[0], None
    else:
        lib, rec = lab.load("dack", index, aliases)
    lib = list(lib)
    for out, new in zip(outs, ins):
        i = next(n for n, (name, _) in enumerate(lib) if name == out)
        lib[i] = (new, index.get(new.lower()) or index[new])
    if slug == "zero_sum_game":
        return ds, lambda rng: lab.goldfish(lib, 1, rng, combat_ign=not blocked)[0][0]
    play = pc._play_trial(lambda rng: lab.CLASSES["dack"](lib, rng, rec), lab.TURNS)
    return ds, lambda rng: play(rng)[0]


def job(args):
    slug, outs, ins, blocked, trials = args
    ds, play = build(slug, outs, ins, blocked)
    drawn, inner = {}, ds.opening_hand

    def opening_hand(deck, rng):                 # remember the order the cards are drawn in
        hand = inner(deck, rng)
        drawn["top"] = [name.lower() for name, _ in deck[:7 + TURNS[-1]]]
        return hand
    ds.opening_hand = opening_hand
    hits = {k: dict.fromkeys(TURNS, 0) for k in ("gold", "spell", "any")}
    try:
        for g in range(trials):
            rng = lambda: random.Random(SEED * 1_000_003 + g)  # noqa: E731
            pc.HOLD.set(pc.NEVER, 0)
            kill = {0: play(rng()) or pc.NEVER}
            top = drawn["top"]
            for h in (1, 2):
                pc.HOLD.set(kill[0], h)
                kill[h] = (play(rng()) or pc.NEVER) if kill[0] < pc.NEVER else pc.NEVER
            for T in TURNS:
                hits["gold"][T] += kill[0] <= T
                for key, table in (("spell", SPELL), ("any", ANY)):
                    p = pc.price(top[:6 + T], table)           # on the play: 7 cards + T-1 draws
                    hits[key][T] += p is not None and p <= 2 and kill[p] <= T
    finally:
        pc.HOLD.set(pc.NEVER, 0)
        ds.opening_hand = inner
    return {k: [100 * v[T] / trials for T in TURNS] for k, v in hits.items()}


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--deck", choices=sorted(SWAPS), help="default: both")
    ap.add_argument("--trials", type=int, default=6000)
    ap.add_argument("--jobs", type=int, default=max(1, min(8, (os.cpu_count() or 4) - 4)))
    a = ap.parse_args()
    jobs = [(slug, outs, ins, blocked, a.trials)
            for slug in ([a.deck] if a.deck else SWAPS)
            for blocked in ((False, True) if slug == "zero_sum_game" else (False,))
            for outs, ins in SWAPS[slug]]
    with ProcessPoolExecutor(a.jobs) as ex:
        results = list(ex.map(job, jobs))
    seen = None
    for (slug, outs, ins, blocked, _), res in zip(jobs, results):
        if (slug, blocked) != seen:
            seen = (slug, blocked)
            print(f"\n{deck_registry.DECKS[slug]['name']}{' (attacks blocked)' if blocked else ''}"
                  f" - % of games by T{'/T'.join(map(str, TURNS))} ({a.trials} games, seed {SEED})")
        label = f"-{', '.join(outs)} +{', '.join(ins)}" if outs else "as listed"
        print("  " + label)
        for key in ("gold", "spell", "any"):
            print(f"      {key:6}" + "".join(f"{x:7.1f}" for x in res[key]))


if __name__ == "__main__":
    main()

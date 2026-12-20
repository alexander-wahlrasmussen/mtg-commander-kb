#!/usr/bin/env python3
"""brackets.py — the deckbuilding limits for each bracket we build to.

We build to Bracket 3 ("Clash") or Bracket 4 ("High-Power"), as WotC defined them on
2026-12-14. Each deck has a TARGET bracket (deck_registry.BRACKET_TARGETS; anything not
listed there, such as a candidate, defaults to DEFAULT) and is checked against that
bracket's limits. The prose version, plus the house rules that go beyond WotC's, is
reference/REF_Bracket_3_House_Rules.md.

Pure data + tiny helpers, no imports from this repo, so anything can use it.
"""
from collections import namedtuple

# max_gc           Game Changers allowed
# max_fast         how many of those may be in WotC's "Permanent Fast Mana" category
# two_card_combos  may the deck intend to win / go infinite with two cards?
Limits = namedtuple("Limits", "max_gc max_fast two_card_combos")

LIMITS = {
    3: Limits(max_gc=3, max_fast=0, two_card_combos=False),
    4: Limits(max_gc=6, max_fast=3, two_card_combos=True),
}
DEFAULT = 4     # the pod mostly plays Bracket 4


def gc_problems(bracket, gc, fast):
    """Every way these Game Changers break `bracket`'s limits, as readable strings.

    `gc` = names of all the deck's Game Changers; `fast` = the Permanent Fast Mana ones."""
    lim = LIMITS[bracket]
    out = []
    if len(gc) > lim.max_gc:
        out.append(f"{len(gc)} Game Changers (Bracket {bracket} max {lim.max_gc}): "
                   + ", ".join(sorted(gc)))
    if len(fast) > lim.max_fast:
        allowed = f"max {lim.max_fast}" if lim.max_fast else "none allowed"
        out.append(f"{len(fast)} fast-mana Game Changer(s) (Bracket {bracket}: {allowed}): "
                   + ", ".join(sorted(fast)))
    return out


def lowest_fit(gc_n, fast_n, two_card=False, mld=False):
    """The lowest WotC bracket whose card limits the deck meets (2-5).

    Card limits only: expected speed is the other half of a bracket and stays a judgment
    call, so treat this as a floor. Mass land denial is only allowed in Bracket 5."""
    if mld:
        return 5
    if gc_n == 0 and not two_card:
        return 2
    for b, lim in sorted(LIMITS.items()):
        if (gc_n <= lim.max_gc and fast_n <= lim.max_fast
                and (lim.two_card_combos or not two_card)):
            return b
    return 5

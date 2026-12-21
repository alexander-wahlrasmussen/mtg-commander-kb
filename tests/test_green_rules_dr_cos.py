"""REGRESSION (2026-06-29 codebase audit, 🟢 lower-impact rules nits).

A SECONDARY-line rules misread, fixed clock-neutrally (CoS decap T8 / table T11
held on a full re-run):

  * cos_clock_lab.py — Diregraf Colossus SELF-TRIGGERED. "Whenever you cast a Zombie
    spell, create a tapped 2/2" only fires when Colossus is ALREADY on the battlefield
    (ruling: "won't trigger when you cast it because it's not on the battlefield yet").
    The deploy loop set the colossus flag, THEN ran the cast trigger -> a self-token.

All card text verified via scripts/card_lookup.py 2026-06-29. Hermetic: toy library +
synthetic records only (no Scryfall bulk).
"""
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

import cos_clock_lab as cos    # noqa: E402
from helpers import rec, toy_library  # noqa: E402


def _cos_trial():
    return cos.Trial(toy_library(), random.Random(0), index={}, pips={})


# --------------------------------------------------------------------------
# CoS — Diregraf Colossus does not trigger off its own casting
# --------------------------------------------------------------------------

def test_diregraf_does_not_self_trigger():
    """Casting Diregraf itself: colossus_active is the pre-cast state (False), so
    no 2/2 token even though the deploy loop has already set self.colossus=True."""
    t = _cos_trial()
    zombie = rec(cmc=3, type_line="Creature — Zombie Giant")
    t.new_z = 0
    t.colossus = True                                  # flag set for THIS card
    t.cast_zombie_spell(zombie, colossus_active=False)  # ...but it wasn't in play yet
    assert t.new_z == 1                                # just itself, no self-token


def test_diregraf_tokens_for_later_zombie_spells():
    """Once Colossus is on the battlefield, the NEXT zombie spell makes a token."""
    t = _cos_trial()
    zombie = rec(cmc=2, type_line="Creature — Zombie")
    t.new_z = 0
    t.cast_zombie_spell(zombie, colossus_active=True)
    assert t.new_z == 2                                # the zombie + the Colossus token

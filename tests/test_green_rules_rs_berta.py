"""REGRESSION (2026-06-29 codebase audit, 🟢 lower-impact rules nits — rs cluster).

A secondary-line summoning-sickness bug: a creature acting the turn it enters (no haste):

  * rs_clock_lab.goldfish_kill — The Wise Mothman (3/3, no haste) was added straight to
    `board`/`ncre` on its deploy turn, so a freshly-cast Mothman *swung* the same turn:
    its 3 combat power fed `hit_focus` and the per-turn ATTACK rad counter fired
    immediately (`if mothman and T > 1`). The ETB rad legitimately fires on entry; the
    ATTACK does not. Fixed: route Mothman through `new_board`/`new_cre` like every other
    creature here (combat online next turn) and gate the attack rad on `T > mothman_turn`.
    Published clock is unmoved (decap T7 / table T10 hold) — this only delays the front edge.

Hermetic: no Scryfall bulk — pure-function asserts on the lab internals using toy records.
"""
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

import rs_clock_lab as RS          # noqa: E402
from helpers import land   # noqa: E402


# --------------------------------------------------------------------------- RS

def _pure_land_lib(n=60):
    """A library whose ONLY creature is the command-zone Mothman: 60 lands, no
    spells. Every hand is 7 lands, a land drops each turn, so Mothman (4 mana)
    deploys on T4 in every trial — a clean, rng-robust entry turn."""
    return [("Island", land()) for _ in range(n)]


def test_mothman_is_the_only_creature_and_comes_from_the_command_zone():
    """Premise guard: the kill-shape under test relies on Mothman being the sole
    attacker, deployed from the command zone (it is never in the library)."""
    lib = _pure_land_lib()
    assert not any("creature" in r["type_line"].lower() for _, r in lib)


def test_rs_mothman_does_not_attack_the_turn_it_enters():
    """A freshly-deployed Mothman must NOT swing on its entry turn (no haste).

    The ETB rad counter (a player counter) legitimately fires on entry -> the rad
    DRAIN (`hit_all`) starts the entry turn. Combat (`hit_focus`, board power) must
    wait at least one turn. So the first combat turn is strictly after the first
    drain turn. Under the bug both fired on the same (entry) turn."""
    captured = []

    class _Spy(RS.slc.Table):
        def __init__(self, *a, **k):
            super().__init__(*a, **k)
            self.focus, self.alls = [], []
            captured.append(self)

        def hit_focus(self, x, T):
            self.focus.append(T)
            super().hit_focus(x, T)

        def hit_all(self, x, T):
            self.alls.append(T)
            super().hit_all(x, T)

    orig = RS.slc.Table
    RS.slc.Table = _Spy
    try:
        RS.goldfish_kill(_pure_land_lib(), "The Wise Mothman", None, {},
                         random.Random(20260613))
    finally:
        RS.slc.Table = orig

    tbl = captured[-1]
    assert tbl.alls, "ETB rad drain (hit_all) should fire on Mothman's entry turn"
    assert tbl.focus, "Mothman should attack (hit_focus) on a later turn"
    assert min(tbl.focus) > min(tbl.alls), (
        f"combat began T{min(tbl.focus)} but Mothman entered ~T{min(tbl.alls)} "
        "— a summoning-sick Mothman swung the turn it entered")

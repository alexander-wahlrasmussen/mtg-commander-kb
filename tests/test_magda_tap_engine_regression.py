"""REGRESSION (2026-11-28): the Magda tap engine missed four Treasure lines that the creator's
goldfish video (Budget Pub Stomper, YouTube l-C0QXRWx7k) plays on camera. Card text was read
2026-11-28:

  * Dwarven Bloodboiler "Tap an untapped Dwarf you control: ...": no {T} symbol, so it
    repeatedly taps every Dwarf, summoning-sick ones included, like a Vehicle crew.
  * Dermotaxi "Tap two untapped creatures you control: ...": the same, two at a time.
  * Axgard Cavalry "{T}: target creature gains haste": taps itself once it isn't summoning sick.
  * Gogo, Mysterious Mime copies Magda at the beginning of combat, which gives a second
    "whenever a Dwarf you control becomes tapped" trigger. Roaming Throne naming Dwarf makes
    Magda's trigger trigger an additional time.

Without these, both kept Magda lists clocked about 5-7pp too slow at T5. This pins the engine.
"""
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

import hob_clock_lab as H
from helpers import land, rec

MAGDA = "Magda, Brazen Outlaw"


def _trial(bf, ready_turn=0, T=5):
    lib = [("Mountain", land(produced=("R",), basic_type="Mountain")) for _ in range(99)]
    t = H.MagdaExt(lib, random.Random(1), {})
    dwarf = "Creature — Dwarf"
    t.typeline = {MAGDA: "Legendary Creature — Dwarf Berserker", "Dwarf A": dwarf,
                  "Dwarf B": dwarf, "Axgard Cavalry": "Creature — Dwarf Berserker",
                  "Dwarven Bloodboiler": dwarf, "Gogo, Mysterious Mime": "Legendary Creature — Wizard",
                  "Dermotaxi": "Artifact — Vehicle", "Roaming Throne": "Artifact Creature — Golem"}
    t.creature_names = {MAGDA, "Dwarf A", "Dwarf B", "Axgard Cavalry", "Dwarven Bloodboiler",
                        "Gogo, Mysterious Mime", "Roaming Throne"}
    t.T = T
    t.bf = {n: ready_turn for n in bf}
    t.tapped = set()
    t.tre = 0
    return t


def test_bloodboiler_is_a_mass_tapper():
    t = _trial([MAGDA, "Dwarf A", "Dwarf B", "Dwarven Bloodboiler"])
    t.tap_engine()
    assert t.tre == 4                      # Magda + 2 Dwarves + Bloodboiler itself


def test_dermotaxi_is_a_mass_tapper():
    t = _trial([MAGDA, "Dwarf A", "Dwarf B", "Dermotaxi"])
    t.tap_engine()
    assert t.tre == 3


def test_axgard_taps_itself_only_when_not_summoning_sick():
    t = _trial([MAGDA, "Axgard Cavalry", "Dwarf A"], ready_turn=5, T=5)   # entered this turn
    t.tap_engine()
    assert t.tre == 0
    t = _trial([MAGDA, "Axgard Cavalry", "Dwarf A"], ready_turn=4, T=5)
    t.tap_engine()
    assert t.tre == 1


def test_gogo_and_throne_multiply_magda_triggers():
    t = _trial([MAGDA, "Dwarf A", "Dwarven Bloodboiler", "Gogo, Mysterious Mime"])
    t.tap_engine()
    assert t.tre == 3 * 2                  # 3 Dwarves (Gogo is a Wizard) x 2 Magda triggers
    t = _trial([MAGDA, "Dwarf A", "Dwarven Bloodboiler", "Roaming Throne"])
    t.tap_engine()
    assert t.tre == 3 * 2


def test_old_engine_reproducible_with_flag_off():
    H.MagdaExt.FULL_TAP = False
    try:
        t = _trial([MAGDA, "Dwarf A", "Dwarf B", "Dwarven Bloodboiler"])
        t.tap_engine()
        assert t.tre == 0                  # the pre-fix blind spot: no Vehicle, no tap-land
    finally:
        H.MagdaExt.FULL_TAP = True

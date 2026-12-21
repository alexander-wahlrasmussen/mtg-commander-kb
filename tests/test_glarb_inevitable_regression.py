"""Regression guards for Croak and Dagger's combo clock (glarb_inevitable_lab.py).

PROMOTED to the active roster 2026-07-01; rebuilt with eight swaps on 2026-12-14, when the
lab was rewritten. The curve lives in CLOCKS["croak_and_dagger"], and the old pending
BUILD_CLOCKS candidate stays retired.

Fast + hermetic (no oracle load). Two halves: the harvested clock wiring, and the Top-loop
rules the first lab got wrong, driven through hand-built board states. The lab's full curve
is pinned by the golden tier (test_clock_golden.py).
"""
import importlib.util
import random
from pathlib import Path

ROOT = Path(__file__).parent.parent


def _load(name, rel):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


pg = _load("pod_gauntlet", "scripts/pod_gauntlet.py")


def test_croak_clock_is_the_combo_t8():
    e = pg.CLOCKS["croak_and_dagger"]
    assert e["lab"] == ("glarb_inevitable_lab", "clock")
    assert all(0 <= d - t <= 2 for d, t in zip(e["decap"], e["table"])), "the loop kills the whole table at once"
    assert e["med"] == ("T8", "T8")
    assert e["disrupt_class"] == "warn"      # keeps Croak's counter suite


def test_candidate_promoted_not_pending():
    # the "inevitable" build IS the roster deck now — its curve lives in CLOCKS under the
    # croak_and_dagger slug, and it must NOT linger as a pending BUILD_CLOCKS candidate.
    assert "croak_and_dagger" in pg.CLOCKS
    assert "glarb_inevitable" not in pg.BUILD_CLOCKS
    assert "glarb_inevitable" not in pg.PROTECT


def test_protect_reflects_counter_immune_kill():
    # Aetherflux "Pay 50: deal 50" is an ABILITY (counter-immune) + Tidal Barracuda soft-lock,
    # so our protect-own capability jumped from the old counterable-Torment 0.35 to 0.50.
    assert pg.PROTECT["croak_and_dagger"] == 0.50


def test_combo_clock_beats_the_grind_it_replaced():
    kd = pg.K_DIST
    e = pg.merged_clocks()["croak_and_dagger"]
    F_new = pg.build_cdf(e["grid"], e["decap"])
    # the old grind curve it replaced (decap T13 / table >T14)
    old_decap = [0, 0, 1, 3, 8, 30, 50, 58]
    old_grid = [5, 6, 7, 8, 9, 11, 13, 14]
    F_old = pg.build_cdf(old_grid, old_decap)
    w_new, _, _ = pg.simulate("croak_and_dagger", F_new, 0.5, kd, 20000, random.Random(1))
    w_old, _, _ = pg.simulate("croak_and_dagger", F_old, 0.5, kd, 20000, random.Random(1))
    assert w_new > 0.20, "rebuild should reach a fair-share band vs the pod"
    assert w_new > 2 * w_old, "must be materially better than the T13 grind"


def test_pure_race_lifts_above_grind():
    kd = pg.K_DIST
    e = pg.merged_clocks()["croak_and_dagger"]
    F_new = pg.build_cdf(e["grid"], e["decap"])
    assert pg.pure_race(F_new, kd) > 0.15     # was ~3% for the T13 grind


# ---- the Top loop's rules (what the 2026-07-01 lab got wrong) ------------------------------
lab = _load("glarb_inevitable_lab", "scripts/glarb_inevitable_lab.py")


def _board(*in_play, hand=(), library=("Swan Song",) * 60, avail=0, ftt=0, chip=False):
    t = lab.Trial.__new__(lab.Trial)
    t.hand, t.lib, t.lands, t.rng = list(hand), list(library), {"Bayou", "Ba Sing Se"}, random.Random(1)
    t.ip, t.T, t.avail, t.ftt, t.chip_on = set(in_play), 8, avail, ftt, chip
    t.left = t.mana = t.nland = t.drops = 0
    t.glarb, t.bss_t, t.saga_t = 3, 5, None
    t.bent = t.inf = False
    t.cit_life = 0
    t.pend = t.decap = t.table = t.line = t.loop_b = None
    t.colours, t.sources, t.keep_backup, t.top_exiled = None, [], False, None
    t.spelled = True
    return t


def test_REGRESSION_top_loop_costs_mana_without_a_reducer():
    """Mystic Forge + Top + Reservoir pays {1} a cast: no kill on an empty mana pool. The old
    lab called this a win. Geist or Sculptor makes it free; Bolas's Citadel never needed one."""
    assert not _board(lab.TOP, lab.FORGE, lab.AF).try_top()
    assert _board(lab.TOP, lab.FORGE, lab.AF, lab.GEIST).try_top()
    assert _board(lab.TOP, lab.FORGE, lab.AF, lab.SCULPT).try_top()
    assert _board(lab.TOP, lab.CIT, lab.AF).try_top()


def test_REGRESSION_cellarspawn_is_not_a_table_kill():
    b = _board(lab.TOP, lab.FORGE, lab.GEIST, lab.CEL)               # no Reservoir or Maniac anywhere
    assert not b.try_top() and b.table is None and b.decap == 8


def test_REGRESSION_lab_maniac_needs_top():
    """Maniac covers losing Reservoir, not losing Top."""
    assert _board(lab.TOP, lab.FORGE, lab.GEIST, hand=[lab.LAB], avail=3).try_top()
    assert not _board(lab.FORGE, lab.GEIST, lab.LAB, avail=9).try_top()


def test_nantuko_loop_needs_every_piece_and_a_land():
    ready = dict(hand=[lab.NAN, "Bayou"], avail=6)

    def start(*in_play, **kw):
        b = _board(*in_play, **{**ready, **kw})
        b.drops = 1
        b.try_nantuko()
        return b.loop_b
    assert start(lab.BSS, lab.COB) == 8                              # {2}{G} + its tap + bestow = 6
    assert start(lab.BSS, lab.COB, avail=5) is None
    assert start(lab.BSS) is None                                    # no Cobra or Nissa
    assert start(lab.COB) is None                                    # no creature land
    assert start(lab.BSS, lab.COB, hand=[lab.NAN]) is None           # nothing to trigger landfall
    assert start(lab.ARB, lab.COB) is None                           # Arbor needs both doublers
    assert start(lab.ARB, lab.COB, lab.NIS) == 8


def test_one_doubler_wins_a_turn_later_not_at_once():
    b = _board(lab.BSS, lab.COB, hand=[lab.NAN, "Bayou", lab.TOR], avail=6)
    b.drops = 1
    assert not b.try_nantuko() and b.table is None                   # the new lands are all tapped
    b.T, b.inf = 9, True
    assert b.try_unlimited() and b.table == 9


def test_REGRESSION_talent_needs_a_spell_cast_this_turn():
    """Fortune Teller's Talent level 2 works only "as long as you've cast a spell this turn"
    (2026-12-21 audit: the lab looped a Top already in play without casting anything first)."""
    def talent(spelled, *in_play, **kw):
        b = _board(lab.TOP, lab.FTT, lab.AF, lab.GEIST, *in_play, ftt=2, **kw)
        b.spelled = spelled
        return b.try_top()
    assert talent(True)
    assert not talent(False)
    assert talent(False, hand=["Veil of Summer"], avail=1)           # any castable spell switches it on
    assert not talent(False, hand=["Veil of Summer"], avail=0)
    assert talent(False, lab.FORGE)                                  # another caster has no such condition


def test_abilities_do_not_count_as_spells():
    b = _board(avail=9)
    b.spelled = False
    b.pay(4, spell=False)
    assert not b.spelled
    b.pay(1)
    assert b.spelled and b.avail == 4


def test_colour_check_is_opt_in_and_needs_enough_sources():
    b = _board()
    assert b.coloured(lab.CIT)                                       # off by default, like the roster labs
    b.colours, b.sources = {}, [{"B", "G"}, {"B", "U"}]
    assert not b.coloured(lab.CIT) and b.coloured(lab.GEIST) and not b.coloured("Glarb")
    b.sources.append({"B"})
    assert b.coloured(lab.CIT) and b.coloured("Glarb")
    b.sources = [{"B", "G"}, {"B", "G"}, {"B", "G"}]
    assert not b.coloured("Glarb")                                   # three sources, none of them blue


def test_top_exiled_pilot_loses_the_loop_not_the_game():
    b = _board(lab.TOP, lab.FORGE, lab.GEIST, lab.AF)
    b.__class__ = lab.TopExiled
    assert not b.try_top()
    assert b.top_exiled == 8 and b.table is None and lab.TOP not in b.ip and lab.FORGE in b.ip

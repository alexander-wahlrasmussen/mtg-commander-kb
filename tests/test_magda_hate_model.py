"""REGRESSION (2026-12-05): the external Magda list's hate permanents scored ZERO in every lab.

Both Magda lists were scored with the same answer suite, so Spine of Ish Sah / Disruptor Flute
(drawn), Magda tutoring an artifact answer at instant speed, and Thorn of Amethyst /
God-Pharaoh's Statue taxing the pod's combo turn were invisible. Three opt-in hooks fix that:

  * delay_lab.simulate(fetch=...)   credits Magda-fetchable answers on our turn K
  * pod_gauntlet.simulate_vs(tax=)  pushes their combo turn out by tau / POD_MANA_GROWTH
  * lock_lab.CATALOG                Thorn / Statue as MANATAX entries

These tests pin that each hook is a no-op when off (published numbers unchanged) and only ever
ADDS disruption / delay when on.
"""
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

import delay_lab as DL
import lock_lab as LL
import pod_gauntlet as PG
from helpers import rec, toy_library

SPINE = "Spine of Ish Sah"


def _lib():
    lib = toy_library(n_land=38, n_spell=60)
    lib.append((SPINE, rec(cmc=7, type_line="Artifact")))
    return lib


def _run(fetch):
    spec = {"answers": {SPINE: ({"P"}, 7, set())}, "tutors": {}}
    import contextlib
    import io
    with contextlib.redirect_stdout(io.StringIO()):
        return DL.simulate("t", _lib(), spec, 3000, random.Random(5), 0.5, fetch=fetch)


def test_fetch_off_is_identical():
    assert _run(None) == _run({"p": {}, "answers": {}})


def test_fetch_only_adds_disruption():
    base = _run(None)
    on = _run({"p": {K: 50.0 for K in DL.KS}, "answers": {SPINE: ({"R", "P"}, 0)}})
    for k in (6, 7):
        for a in DL.A_SWEEP:
            assert on[k][a][0] >= base[k][a][0]
    assert on[6][0.0][0] > base[6][0.0][0]          # instant-speed Spine is live at a=0


def test_fetch_ignores_cards_not_in_the_list():
    off = _run(None)
    ghost = _run({"p": {K: 100.0 for K in DL.KS}, "answers": {"Disruptor Flute": ({"S"}, 0)}})
    assert off == ghost


def test_thorn_and_statue_are_manatax():
    for nm in ("Thorn of Amethyst", "God-Pharaoh's Statue"):
        assert LL.CATALOG[nm][0] == LL.MANATAX and LL.CATALOG[nm][2] > 0


def _vs(tax):
    PG.set_profile(True)
    try:
        opp = PG.OPPONENTS["ur_dragon"]
        F = PG.build_cdf([5, 6, 7, 8, 9, 10, 12, 14], [5, 15, 30, 50, 65, 80, 92, 98])
        return PG.simulate_vs("magda_test", F, opp, None, 4000, random.Random(3), tax=tax)[0]
    finally:
        PG.set_profile(False)


def test_tax_none_is_identical_and_tax_only_helps():
    base = _vs(None)
    assert base == _vs(([2, 3, 4, 5, 6, 7, 8], [0.0] * 7))
    assert _vs(([2, 3, 4, 5, 6, 7, 8], [4.0] * 7)) >= base

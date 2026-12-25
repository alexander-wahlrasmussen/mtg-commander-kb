"""gd_clock_lab --mode routes credits every kill to its cause (2026-12-25). The page's main
line for The Grand Design rests on it."""
import importlib.util
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
pytestmark = pytest.mark.skipif(not (ROOT / "collection" / "oracle-cards.json").exists(),
                                reason="needs collection/oracle-cards.json")


@pytest.fixture(scope="module")
def lab():
    spec = importlib.util.spec_from_file_location("gd_clock_lab", ROOT / "scripts" / "gd_clock_lab.py")
    gd = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(gd)
    index, aliases = gd.ds.load_oracle_index(), gd.ds.load_reskin_aliases()
    library, commander = gd.slc.load_parsed(gd.LIVE, index, aliases)
    return gd, library, commander, index, gd._powmap(library, commander)


def _shares(lab, routes, trials=3000):
    gd, library, commander, index, powmap = lab
    cfg = {"routes": routes, "turns": gd.ROUTES_TURNS, "kills": []}
    res = gd._run(library, commander, index, powmap, trials, cfg)
    assert len(cfg["kills"]) == trials
    for (decap, table), kills in zip(res, cfg["kills"]):
        assert decap == (kills[0][0] if kills else None)
        assert table == (kills[2][0] if len(kills) == 3 else None)
    return gd.routes_shares(cfg["kills"])[0]


@pytest.mark.parametrize("extra", [{}, {"blockers": 2}, {"hold": 1}])
def test_plain_attacks_make_most_kills(lab, extra):
    shares = _shares(lab, {"find": 1, "bodies": 1, "defense": 5, **extra})
    assert abs(sum(s[1] for s in shares.values()) - 100) < 0.01
    assert shares["combat"][1] > 55 > shares["Craterhoof"][1]
    assert shares["Craterhoof"][2] > 45        # and yet most wins include a Craterhoof kill


def test_searching_for_craterhoof_matters(lab):
    assert _shares(lab, {"find": 1})["Craterhoof"][0] > _shares(lab, {})["Craterhoof"][0] + 20

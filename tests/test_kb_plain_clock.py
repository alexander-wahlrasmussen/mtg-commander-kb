"""Kill turns read the same everywhere the pod looks: 'Kills the table: T9' /
'Kills one player: T7', never the lab shorthand 'table T9' / 'decap T7' (critique F14).
"""
import importlib.util
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent


def _load(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


kb = _load("kb_content")


@pytest.mark.parametrize("raw, plain", [
    ("table T9", "Kills the table: T9"),
    ("decap T7–8", "Kills one player: T7–8"),
    ("table T11 / decap T10", "Kills the table: T11 / kills one player: T10"),
    ("table (burst)", "Kills the table (burst)"),
    ("table on assembly (8% of closes)", "Kills the table on assembly (8% of closes)"),
    ("table", "Kills the table"),
    ("combo is the clock · decap T8", "Combo is the clock · kills one player: T8"),
    ("Abolisher can’t act", "Abolisher can’t act"),
    ("", ""),
])
def test_plain_clock(raw, plain):
    assert kb.plain_clock(raw) == plain


def test_no_lab_shorthand_in_page_clocks():
    payload = {
        "briefKills": [{"clock": "table T9"}, {"clock": "decap T7"}],
        "vitals": [{"label": "Clock", "sub": "decap T9 · table T11"}, {"label": "Win by", "sub": "x"}],
    }
    kb._plain_page_clocks(payload)
    assert [l["clock"] for l in payload["briefKills"]] == ["Kills the table: T9", "Kills one player: T7"]
    # the kill turns show once, in Tale of the Tape: the repeated "Clock" vital is dropped (F13)
    assert payload["vitals"] == [{"label": "Win by", "sub": "x"}]


def test_main_line_is_the_route_that_wins_most():
    """REGRESSION (design review 2026-12-25): the page tags its first kill line "main line", and
    three decks tagged a combo behind 8 to 23% of their wins. Where the lab splits the closes,
    the first line must have the biggest share among those stated."""
    reg = kb.deck_registry
    first = {sp["reg_slug"]: sp["lines"][0][0] for sp in reg.KILL_TREES.values()}
    assert first["radiation_sickness"] == "combat"
    assert first["creative_destruction"] == "drain"
    assert first["bumbleflower"] == "jolrael"
    assert first["grand_design"] == "combat"        # gd_clock_lab --mode routes, 2026-12-25
    for sp in reg.KILL_TREES.values():
        shares = [int(m.group(1)) if (m := kb._LAB_SHARE.search(l[3])) else None for l in sp["lines"]]
        if shares[0] is not None:
            assert shares[0] == max(x for x in shares if x is not None), sp["reg_slug"]

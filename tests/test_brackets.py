"""Tier-1 tests for the Bracket 3 / Bracket 4 limits (brackets.py), the Game Changers list
they read, and each deck's target bracket."""
import re

import pytest

import brackets
import deck_registry as reg
import find_combos as fc
import validate

FAST = ["Chrome Mox", "Mox Opal", "Mox Amber", "Mana Vault"]


def test_bracket_3_limits():
    assert brackets.gc_problems(3, ["A", "B", "C"], []) == []
    assert len(brackets.gc_problems(3, ["A", "B", "C", "D"], [])) == 1
    assert "none allowed" in brackets.gc_problems(3, ["Chrome Mox"], ["Chrome Mox"])[0]


def test_bracket_4_limits():
    six = FAST[:3] + ["A", "B", "C"]
    assert brackets.gc_problems(4, six, FAST[:3]) == []
    assert len(brackets.gc_problems(4, six + ["D"], FAST[:3])) == 1
    assert len(brackets.gc_problems(4, FAST, FAST)) == 1      # four fast mana, under six GCs


@pytest.mark.parametrize("args, fits", [
    ((0, 0), 2), ((3, 0), 3), ((1, 1), 4), ((4, 0), 4), ((6, 3), 4), ((7, 0), 5), ((4, 4), 5),
    ((0, 0, True), 4),            # a two-card combo needs Bracket 4 even with no GCs
    ((0, 0, False, True), 5),     # mass land denial
])
def test_lowest_fit(args, fits):
    assert brackets.lowest_fit(*args) == fits


def test_gc_list_categories_partition_the_full_list():
    # The fast-mana limit is read from the category section, the total from the numbered
    # list: a card missing from either would slip past one of the two checks.
    full = validate.load_game_changers()
    text = validate.GC_DOC.read_text(encoding="utf-8")
    cats = text.split("## By Category")[1].split("\n## ")[0]
    listed = [m.lower() for m in re.findall(r"^- (.+?)\s*$", cats, re.M)]
    assert len(listed) == len(set(listed))
    assert set(listed) == set(full)
    assert f"*{len(full)} cards total*" in text


def test_fast_mana_category():
    fast = validate.load_fast_mana()
    assert {"chrome mox", "gemstone caverns", "ancient tomb"} <= fast
    assert fast <= set(validate.load_game_changers())
    assert "sol ring" not in fast and "jeska's will" not in fast


def test_every_active_deck_has_a_target_bracket():
    assert set(reg.BRACKET_TARGETS) == set(reg.DECKS)
    assert set(reg.BRACKET_TARGETS.values()) <= set(brackets.LIMITS)


def test_bracket_for_resolves_versions_and_defaults_for_candidates():
    assert reg.bracket_for("mass-production-owned-20260717") == 3
    assert reg.bracket_for("lightning-war-20260706") == 4
    assert reg.bracket_for("afterlife-insurance-20261225") == 3
    assert reg.bracket_for("some-new-brew-20270101") == brackets.DEFAULT


def _combo(n_cards, feature, n_templates=0):
    return {"uses": [{"card": {"name": f"C{i}"}} for i in range(n_cards)],
            "requires": [{"template": {"name": "T"}}] * n_templates,
            "produces": [{"feature": {"name": feature}}]}


def test_two_card_combo_detection():
    assert fc.is_two_card(_combo(2, "Infinite mana"))
    assert fc.is_two_card(_combo(2, "Win the game"))
    assert fc.is_two_card(_combo(2, "Target opponent loses the game"))
    assert not fc.is_two_card(_combo(3, "Infinite mana"))
    assert not fc.is_two_card(_combo(2, "Infinite mana", n_templates=1))
    assert not fc.is_two_card(_combo(2, "Draw two cards"))

"""REGRESSION tests for ash_fair_lab, from the 2026-12-30 audit. Each rules error below made
Ashling's clock too fast (together: owned table T8 instead of T9). No Scryfall bulk needed."""
import random

import pytest

import ash_fair_lab as F

A = F.A
D = A.D
ISLAND = ("Island", {"type_line": "Basic Land — Island", "cmc": 0, "land": True, "pure_land": True, "color_identity": ["U"]})


@pytest.fixture
def game(monkeypatch):
    mv = {"Big Dragon": 5, "Big Sorcery": 7, "Manaform Hellkite": 4, "Renegade Bull": 5, "Ovika, Enigma Goliath": 7,
          "Relm's Sketching": 4, "Big Score": 4}
    ty = {"Big Dragon": "Creature — Dragon", "Big Sorcery": "Sorcery", "Relm's Sketching": "Sorcery", "Big Score": "Instant",
          "Ovika, Enigma Goliath": "Legendary Creature — Phyrexian Nightmare", "Manaform Hellkite": "Creature — Dragon",
          "Renegade Bull": "Creature — Ox"}
    monkeypatch.setattr(A, "MV", mv); monkeypatch.setattr(A, "TYPE", ty)
    monkeypatch.setattr(A, "LANDS", {"Island": A.U})
    monkeypatch.setattr(F, "CRE", {"Big Dragon", "Manaform Hellkite", "Ovika, Enigma Goliath", "Renegade Bull"})
    monkeypatch.setattr(F, "COST", {"Big Dragon": (5, 0, 0), "Big Sorcery": (7, 0, 0)})
    monkeypatch.setattr(F, "POWER", {"Ovika, Enigma Goliath": 6})
    g = F.Fair([ISLAND] * 60, random.Random(1))
    g.drum = g.vault = False; g.saga = None; g.multi_used = g.extra_now = False
    g.pool = (0, 0, 0, 0); g.s = g.t_made = g.power = g.spent = g.x = 0; g.T = 5; g.used = set(); g.bull = 0
    return g


def test_creature_spells_do_not_trigger_noncreature_payoffs(game):
    game.eng = ["Manaform Hellkite"]; game.pool = (0, 0, 20, 0)
    assert game.castable("Big Dragon") and game.board == []
    assert game.castable("Big Sorcery") and [b[0] for b in game.board] == [7]


def test_renegade_bull_has_no_haste(game):
    game.eng = ["Renegade Bull"]; game.yard = ["Big Sorcery"]; game.best_yard = lambda cap=99: "Big Sorcery"
    seen = []; game.again = lambda c: seen.append(c)
    game.turn(5); assert seen == []
    game.turn(6); assert seen == ["Big Sorcery"]


def test_free_big_score_treasures_are_spent_once(game):
    game.pool = (0, 0, 0, 0)
    A.Game.resolve_free(game, "Big Score")
    assert game.pool[D] == 2
    game.pool = (0, 0, 0, 0)          # both spent this turn: none may be left for the next one
    assert game.treasure + game.leftover_treasure() == 0


def test_legend_rule_stops_a_second_ovika(game):
    game.eng = ["Ovika, Enigma Goliath"]
    game.effect("Relm's Sketching")
    assert game.eng == ["Ovika, Enigma Goliath"]


def test_one_with_the_multiverse_is_one_free_cast_a_turn(game):
    game.multi = True; game.act = lambda: False
    game.turn(6)
    assert game.multi_used            # the parent lab's own free cast is switched off


def test_answers_roll_once_a_turn_on_the_first_big_spell(game):
    rolls = []; game.answered = lambda: rolls.append(1) or False; game.go = lambda c: False
    game.hand = ["Big Sorcery", "Big Dragon"]; game.rolled = False
    game.mine("Big Sorcery"); game.mine("Big Dragon")
    assert len(rolls) == 1


def test_intellectual_offering_only_untaps_tapped_rocks(game):
    game.rocks = [A.C, A.C, A.C]; game.pool = (0, 0, 0, 1)
    game.effect("Intellectual Offering")
    assert game.pool[A.C] == 3


def test_twinflame_travelers_doubles_ashlings_triggers(game):
    assert game.trig() == 1
    game.eng = ["Twinflame Travelers"]
    assert game.trig() == 2


def test_flash_photography_can_copy_an_enchantment(game, monkeypatch):
    monkeypatch.setattr(F, "CRE", set())
    game.eng = ["Sunbird's Invocation"]
    game.effect("Flash Photography")
    assert game.eng.count("Sunbird's Invocation") == 2


def test_hopes_beacon_makes_mana_every_turn(game):
    game.effect("Chandra, Hope's Beacon")
    assert game.rocks.count(D) == 2


def test_torch_of_defiance_switches_from_mana_to_cards(game):
    game.effect("Chandra, Torch of Defiance")
    assert game.rocks.count(A.R) == 2
    game.T = 7; game.power = 12; life = sum(game.life)
    game.walker("Chandra, Torch of Defiance")              # library is all lands: two damage each
    assert game.rocks.count(A.R) == 0 and sum(game.life) == life - 6

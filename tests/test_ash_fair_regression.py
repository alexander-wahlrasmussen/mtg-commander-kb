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


# 2027-01-01: three errors that flattered or undersold the v4 lists, and the Dualcaster kill added for v5
def test_empty_library_loses(game):
    game.lib = []; game.turn(6)
    assert game.lost == 6 and not game.dead()
    game.lost = None; game.lib = ["Island"] * 2; game.eng = ["Struggle for Project Purity"]
    game.turn(7); assert game.lost == 7                    # its three draws are not optional


def test_optional_draws_stop_before_the_library_runs_out(game):
    game.lib = ["Island"] * (F.DIG_FLOOR + 1); game.draw(5)
    assert len(game.lib) == F.DIG_FLOOR and game.lost is None


def test_copied_insurrection_swings_once(game):
    game.T = 5
    game.effect("Insurrection"); left = sum(game.life)
    game.effect("Insurrection"); assert sum(game.life) == left


@pytest.fixture
def mage(game):
    game.ash = 1; game.hand = ["Dualcaster Mage", "Twinflame"]; game.pool = (0, 3, 0, 2)
    return game


def test_dualcaster_kills_the_table(mage):
    assert mage.dualcast() and mage.dead() and mage.via == "combo" and mage.decap == 5


def test_dualcaster_needs_real_mana_and_a_creature(mage):
    mage.pool = (0, 2, 0, 1); mage.s = 4                   # Ashling's mana only casts mana value 4+
    assert not mage.dualcast()
    mage.pool = (0, 3, 0, 2); mage.ash = 0
    assert not mage.dualcast() and len(mage.hand) == 2


def test_dualcaster_respects_mana_kept_up(mage):
    mage.KEEP, mage.KEEP_FROM = 2, 5
    assert not mage.dualcast()


def test_answered_dualcaster_loses_both_cards(mage):
    mage.answered = lambda: True
    assert mage.dualcast() and not mage.dead() and mage.hand == []


def test_solve_the_equation_finds_the_missing_half(game, monkeypatch):
    monkeypatch.setattr(A, "TYPE", {**A.TYPE, "Twinflame": "Sorcery", "Dualcaster Mage": "Creature"})
    game.hand = ["Dualcaster Mage"]; game.lib = ["Island", "Twinflame", "Big Sorcery"]
    game.tutor("Solve the Equation")
    assert "Twinflame" in game.hand
    game.hand = ["Twinflame"]; game.lib = ["Island", "Dualcaster Mage"]
    game.tutor("Solve the Equation")
    assert game.hand == ["Twinflame"]                      # Dualcaster is a creature: it can't be found


def test_ashlings_mana_pays_for_kindle_but_not_for_dualcaster(mage):
    mage.hand = ["Dualcaster Mage", F.KINDLE]; mage.pool = (0, 2, 0, 3); mage.s = 2
    assert mage.dualcast() and mage.dead() and mage.s == 0
    mage.life = [40, 40, 40]; mage.hand = ["Dualcaster Mage", F.KINDLE]; mage.pool = (0, 1, 0, 1); mage.s = 5
    assert not mage.dualcast() and len(mage.hand) == 2


def test_sakashima_copies_only_a_flipped_ashling(game):
    game.hand = [F.SAKASHIMA]; game.pool = (1, 0, 0, 3); game.ash = 1
    assert not game.copy_ashling()
    game.ash = 2
    assert game.copy_ashling() and game.trig() == 2
    assert game.doubled() == 1                             # she doesn't double Tanufel Rimespeaker
    game.eng = ["Twinflame Travelers"]
    assert game.trig() == 4 and game.doubled() == 2


def test_flare_of_denial_can_sacrifice_flipped_ashling(game):
    game.P = 1.0; game.hand = ["Flare of Denial"]; game.ash = 1
    assert game.answered()                                 # the red side isn't blue
    game.ash = 2
    assert not game.answered() and game.ash == 0 and game.tax == 2


def test_commandeer_needs_two_other_blue_cards(game, monkeypatch):
    monkeypatch.setattr(A, "BLUE", {"Commandeer", "Blue A", "Blue B"}); game.P = 1.0
    game.hand = ["Commandeer", "Blue A"]
    assert game.answered()
    game.hand = ["Commandeer", "Blue A", "Blue B"]
    assert not game.answered() and game.hand == []


# 2027-01-01, v7: Step Through finds Dualcaster, and only with real mana
def test_step_through_finds_dualcaster(mage):
    mage.hand = ["Step Through", "Twinflame"]; mage.lib = ["Island", "Dualcaster Mage"]; mage.pool = (0, 0, 0, 2)
    assert mage.cycle_step() and "Dualcaster Mage" in mage.hand and mage.yard == ["Step Through"]
    assert sum(mage.pool) == 0 and mage.nspell == 0        # cycling isn't casting


def test_step_through_cannot_use_ashlings_mana(mage):
    mage.hand = ["Step Through"]; mage.lib = ["Dualcaster Mage"]; mage.pool = (0, 0, 0, 1); mage.s = 4
    assert not mage.cycle_step() and mage.hand == ["Step Through"]


def test_solve_the_equation_can_find_step_through(game, monkeypatch):
    monkeypatch.setattr(A, "TYPE", {**A.TYPE, "Step Through": "Sorcery", "Dualcaster Mage": "Creature"})
    game.hand = ["Twinflame"]; game.lib = ["Island", "Dualcaster Mage", "Step Through"]
    game.tutor("Solve the Equation")
    assert "Step Through" in game.hand

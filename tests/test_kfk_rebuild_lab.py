"""The Forced Liquidation loops, checked by hand arithmetic, and the double-faced name fix."""
import json
import random
import find_combos as fc
import kfk_rebuild_lab as k

CARD = {"type_line": "Instant", "face_types": ["Instant"], "cmc": 1}


def trial(hand, library, dmg=(0, 0, 0)):
    t = k.Trial([(f"c{i}", CARD) for i in range(99)], random.Random(1))
    t.g.hand, t.g.deck, t.g.ptr = [("x", CARD)] * hand, [("y", CARD)] * library, 0
    t.tbl.dmg, t.flipped, t.T = list(dmg), True, 7
    return t


def test_crawler_kills_from_one_draw_but_needs_40_cards():
    for library, dead in ((40, True), (39, False)):
        t = trial(5, library)
        t.bf[k.CRAWLER] = 1
        t.draw(1, "loop")
        assert (t.tbl.table == 7) is dead


def test_artillerist_needs_39_draws_from_one_discard():
    assert trial(8, 39).chain(k.ARTILLERY, 8, 39, [0, 0, 0])          # 1 + 3 + 9 + 27 = 40
    assert not trial(8, 38).chain(k.ARTILLERY, 8, 38, [0, 0, 0])


def test_glint_horn_pays_three_cards_a_point():
    assert trial(8, 117).chain(k.GLINT, 8, 117, [0, 0, 0])
    assert not trial(8, 116).chain(k.GLINT, 8, 116, [0, 0, 0])


def test_no_chain_without_a_hand_limit_or_excess_cards():
    t = trial(8, 90)
    assert not t.chain(k.ARTILLERY, 7, 90, [0, 0, 0])
    t.bf["Thought Vessel"] = 1
    assert not t.chain(k.ARTILLERY, 8, 90, [0, 0, 0])


def test_double_faced_cards_go_out_under_their_full_name(tmp_path):
    p = tmp_path / "oracle.json"
    p.write_text(json.dumps([
        {"name": "Kefka, Court Mage // Kefka, Ruler of Ruin", "layout": "transform"},
        {"name": "Sol Ring // Sol Ring", "layout": "art_series"}, {"name": "Sol Ring", "layout": "normal"}]),
        encoding="utf-8")
    assert fc.full_names(p) == {"kefka, court mage": "Kefka, Court Mage // Kefka, Ruler of Ruin"}

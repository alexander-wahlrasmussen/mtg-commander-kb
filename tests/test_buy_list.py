"""buy_list.py pools several new decks: a spare copy is claimed once, reskins fold onto the
original, basics are skipped, and an over-deployed card is a shortfall, not a buy."""
import importlib.util
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
_spec = importlib.util.spec_from_file_location("buy_list", ROOT / "scripts" / "buy_list.py")
bl = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(bl)


def _deck(tmp_path, name, lines):
    p = tmp_path / f"{name}.txt"
    p.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return p


def _dd(d):
    out = defaultdict(int)
    out.update(d)
    return out


def test_shared_spare_copy_is_claimed_once(tmp_path):
    a = _deck(tmp_path, "a", ["1 Red Elemental Blast", "10 Mountain"])
    b = _deck(tmp_path, "b", ["1 Red Elemental Blast", "1 Murderous Redcap"])
    rows, short = bl.build([a, b], {}, _dd({"red elemental blast": 1}), _dd({}))
    got = {r["card"]: (r["buy"], r["why"]) for r in rows}
    assert got == {"Red Elemental Blast": (1, "second copy"), "Murderous Redcap": (1, "unowned")}
    assert short == []


def test_reskin_folds_onto_original_ownership(tmp_path):
    a = _deck(tmp_path, "a", ["1 S.H.I.E.L.D. Spy Satellite"])
    aliases = {"s.h.i.e.l.d. spy satellite": "Fellwar Stone"}
    rows, _ = bl.build([a], aliases, _dd({"fellwar stone": 2}), _dd({"fellwar stone": 1}))
    assert rows == []


def test_overdeployed_card_is_a_shortfall_not_extra_buys(tmp_path):
    a = _deck(tmp_path, "a", ["1 Imperial Recruiter"])
    rows, short = bl.build([a], {}, _dd({"imperial recruiter": 1}),
                           _dd({"imperial recruiter": 2}))
    assert [(r["card"], r["buy"]) for r in rows] == [("Imperial Recruiter", 1)]
    assert short == [("Imperial Recruiter", 1, 2)]

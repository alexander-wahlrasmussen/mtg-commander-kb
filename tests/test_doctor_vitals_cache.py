"""deck_doctor's vitals cache: a hit returns what the sims returned, and anything that could
change the numbers misses."""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import deck_doctor as dd  # noqa: E402


def card(name, land=False, cmc=2.0):
    t = "Basic Land — Island" if land else "Creature — Bird"
    return name, {"cmc": 0.0 if land else cmc, "type_line": t, "face_types": [t],
                  "color_identity": ("U",), "produced_mana": ("U",) if land else ()}


LIB = [card(f"Island {i}", land=True) for i in range(38)] + [card(f"Bird {i}") for i in range(61)]


@pytest.fixture
def run(tmp_path, monkeypatch):
    """run(...) -> (vitals, did it simulate?), with tagging stubbed so no card data is needed."""
    tags = {"ramp": {"bird 1"}, "draw": {"bird 2", "bird 3"}}
    monkeypatch.setattr(dd, "VITALS_CACHE", tmp_path / "vitals")
    monkeypatch.setattr(dd.ds, "need_source_set", lambda lib, k: tags[k])
    monkeypatch.setattr(dd.ds, "draw_map", lambda lib: {"bird 2": (1, False)})
    monkeypatch.setattr(dd.ds, "plan_card_set", lambda slug: None)
    calls, real = [], dd._simulate_vitals
    monkeypatch.setattr(dd, "_simulate_vitals", lambda *a: calls.append(1) or real(*a))

    def go(lib=LIB, identity=("U",), slug="birds", stem="birds-20260101", trials=60):
        before = len(calls)
        return dd.deck_vitals(lib, list(identity), slug, stem, trials), len(calls) > before
    go.tags, go.dir = tags, tmp_path / "vitals"
    return go


def test_second_run_is_a_hit_with_the_same_numbers(run):
    first, simulated = run()
    assert simulated
    assert run() == (first, False)
    # a new dated decklist with the same cards is the same deck: still a hit, still one file
    assert run(stem="birds-20260202") == (first, False)
    assert [p.name for p in run.dir.iterdir()] == ["birds.json"]


def test_any_changed_input_misses(run, monkeypatch):
    run()
    assert run(trials=61)[1]
    assert run(lib=LIB[:-1] + [card("Bird 60", cmc=5.0)])[1]     # same name, new card data
    assert run(lib=LIB[1:] + LIB[:1])[1]                         # order feeds the shuffle
    assert run(identity=("U", "G"))[1]
    run()
    run.tags["ramp"] = {"bird 1", "bird 9"}
    assert run()[1]
    monkeypatch.setattr(dd.ds, "plan_card_set", lambda slug: set())   # empty plan != no plan
    assert run()[1]
    monkeypatch.setattr(dd.ds, "LONDON_MULLS", 2)
    assert run()[1]


def test_corrupt_cache_file_is_rebuilt(run):
    first, _ = run()
    (run.dir / "birds.json").write_text("{", encoding="utf-8")
    assert run() == (first, True)
    assert run() == (first, False)

"""protected_clock: the held-mana replay, checked on a toy deck (no card data needed)."""
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import deck_registry as reg  # noqa: E402
import protected_clock as pc  # noqa: E402


def toy(cost, start=0):
    """One mana source a turn; wins on the first turn it can pay `cost`."""
    def play(rng):
        lag = rng.randrange(start + 1)
        for T in range(1, 15):
            mana = max(0, T - lag)
            if mana - pc.HOLD(T, mana) >= cost:
                return T, T
        return None, None
    return play


def test_a_five_mana_win_with_two_kept_up_is_a_seven_mana_win():
    runs, _ = pc.replay(toy(5), 5)
    assert runs == {0: [(5, 5)] * 5, 1: [(6, 6)] * 5, 2: [(7, 7)] * 5}


def test_every_hold_replays_the_same_shuffle():
    runs, _ = pc.replay(toy(5, start=4), 200)
    assert len(set(runs[0])) > 1
    assert all(h[0] - g[0] == 2 for g, h in zip(runs[0], runs[2]))


def test_a_game_that_never_wins_has_nothing_to_protect():
    runs, seen = pc.replay(toy(99), 3)
    assert all(r == [(pc.NEVER, pc.NEVER)] * 3 for r in runs.values()) and seen == [[]] * 3


def test_replay_rejects_a_lab_that_drifts_between_runs():
    turns = iter([(6, 6), (5, 5)])
    with pytest.raises(RuntimeError, match="before the goldfish"):
        pc.replay(lambda rng: next(turns), 1)


def test_hold_is_off_by_default_and_never_overdraws():
    assert pc.HOLD(10, 5) == 0
    pc.HOLD.set(6, 2)
    try:
        assert [pc.HOLD(5, 9), pc.HOLD(6, 9), pc.HOLD(6, 1), pc.HOLD(7, 0)] == [0, 2, 1, 0]
    finally:
        pc.HOLD.set(pc.NEVER, 0)


def test_goldfish_hook_applies_once_and_counts_its_own_turns():
    class Goldfish:
        avail = 0

        def begin_turn(self, T):
            self.avail = 5
    slc = type("slc", (), {"Goldfish": Goldfish})
    pc.hook_goldfish(slc)
    pc.hook_goldfish(slc)
    g = Goldfish()
    pc.HOLD.set(2, 1)
    try:
        got = []
        for T in (7, 7, 7):                        # the T a lab passes is not trusted
            g.begin_turn(T)
            got.append(g.avail)
    finally:
        pc.HOLD.set(pc.NEVER, 0)
    assert got == [5, 4, 4]


def test_cover_counts_only_affordable_protection():
    runs = {h: [(5, 5)] * 4 for h in (0, 1, 2)}
    seen = [["swan song"], ["force of negation"], ["boros charm"], ["fierce guardianship"]]
    spell = {k.lower(): v for k, v in pc.PROTECT.items()}
    any_ = {**{k.lower(): v for k, v in pc.SHIELD.items()}, **spell}
    # Force of Negation is free only on someone else's turn, so it is not cover for our own kill
    assert pc.summarise(runs, seen, spell, any_)["cover"] == {
        "spell": {"free": 25, "le2": 50}, "any": {"free": 25, "le2": 75}}


def test_every_active_deck_has_an_adapter_and_a_stored_result():
    assert set(pc.ADAPTERS) == set(reg.DECKS), "add the deck's lab to protected_clock.ADAPTERS"
    decks = json.loads(pc.OUT.read_text(encoding="utf-8"))["decks"]
    assert set(decks) == set(reg.DECKS), "run: python scripts/protected_clock.py --write"
    for slug, r in decks.items():
        for a, b in (("goldfish", "hold1"), ("hold1", "hold2")):
            # holding more mana can't help beyond replay noise
            assert all(y <= x + 1 for x, y in zip(r[a]["decap"], r[b]["decap"])), slug
        assert pc.line(r).startswith("goldfish T")
    assert pc.stored("no_such_deck") is None

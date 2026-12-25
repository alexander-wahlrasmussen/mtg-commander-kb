"""The sim hot loops were inlined for speed (2026-12-25: full dashboard bake 944s -> 27s).
Every published number depends on them consuming the rng exactly as the plain versions do,
so these pin the fast form against the obvious one. If a CPython upgrade changes
Random.shuffle or Random.choices, these fail before a clock quietly moves."""
import random

import pytest

import deck_sim
import pod_gauntlet as pg

LAND = {"cmc": 0, "type_line": "Basic Land — Island", "face_types": ["Basic Land — Island"],
        "color_identity": ("U",), "produced_mana": ("U",)}
FLEX = {"cmc": 3, "type_line": "Instant // Land", "face_types": ["Instant", "Land"],
        "color_identity": ("U",), "produced_mana": ()}
SPELL = {"cmc": 2, "type_line": "Creature — Goblin", "face_types": ["Creature — Goblin"],
         "color_identity": ("R",), "produced_mana": ()}


@pytest.mark.parametrize("n", [0, 1, 2, 7, 64, 65, 99, 100])
def test_shuffle_matches_random_shuffle(n):
    for seed in range(20):
        a, b, ra, rb = list(range(n)), list(range(n)), random.Random(seed), random.Random(seed)
        ra.shuffle(a)
        deck_sim.shuffle(b, rb)
        assert a == b and ra.getstate() == rb.getstate()


def test_k_sampler_matches_choices():
    for kdist in (pg.K_DIST, *(o["kdist"] for o in pg.OPPONENTS_MEASURED.values())):
        ra, rb = random.Random(5), random.Random(5)
        ks, cum, total, hi = pg.k_sampler(kdist)
        for _ in range(3000):
            want = ra.choices(list(kdist), weights=list(kdist.values()))[0]
            assert ks[pg.bisect(cum, rb.random() * total, 0, hi)] == want
        assert ra.getstate() == rb.getstate()


def test_sample_kill_matches_linear_scan():
    F = pg.build_cdf([4, 6, 8, 12], [3, 20, 20, 71])      # a flat stretch and a never-kill tail
    ra, rb = random.Random(9), random.Random(9)
    for _ in range(5000):
        u = ra.random()
        want = next((t for t in range(1, pg.HORIZON + 1) if u <= F[t]), pg.HORIZON + 1)
        assert pg.sample_kill(F, rb) == want


def test_land_drop_prefers_a_pure_land():
    assert deck_sim.land_drop_index([("s", SPELL), ("f", FLEX), ("l", LAND)]) == 2
    assert deck_sim.land_drop_index([("s", SPELL), ("f", FLEX), ("g", FLEX)]) == 1
    assert deck_sim.land_drop_index([("s", SPELL)]) is None


def test_bps_library_cache_tracks_every_way_a_card_leaves():
    """Base.lib() caches on the undrawn count; compare it to a fresh set after each move."""
    import bps_clock_lab as bps
    lib = [(f"c{i}", SPELL) for i in range(60)] + [(f"l{i}", LAND) for i in range(39)]
    b = bps.Base(lib, random.Random(3), dict(lib))
    moves = [lambda: b.g.draw(), lambda: b.g.draw(3), lambda: b.g.mill(2),
             lambda: b.g.fetch(b.g.deck[-1][0]), lambda: b.g.fetch(b.g.deck[b.g.ptr][0]),
             lambda: b.g.deck.insert(b.g.ptr, b.g.deck.pop(b.g.ptr + 5)),      # to the top
             lambda: b.g.deck.append(b.g.deck.pop(b.g.ptr))]                    # to the bottom
    for i in range(35):
        moves[i % len(moves)]()
        assert b.lib() == {n for n, _ in b.g.deck[b.g.ptr:]}


def test_index_cache_round_trips_and_rebuilds_on_change(tmp_path, monkeypatch):
    import json
    bulk = tmp_path / "oracle-cards.json"
    card = {"name": "Island", "cmc": 0, "type_line": "Basic Land — Island", "color_identity": ["U"]}

    def load():
        deck_sim.load_oracle_index.cache_clear()
        return deck_sim.load_oracle_index()

    monkeypatch.setattr(deck_sim, "ORACLE", bulk)
    try:
        bulk.write_text(json.dumps([card]), encoding="utf-8")
        built = load()
        assert built["island"]["land"] and built["island"]["pure_land"]
        cache = tmp_path / "oracle-index.cache"
        assert cache.exists() and load() == built
        bulk.write_text(json.dumps([card, {**card, "name": "Forest Bear", "type_line": "Creature"}]),
                        encoding="utf-8")
        assert not load()["forest bear"]["land"]           # new bulk -> rebuilt
        cache.write_bytes(b"garbage")
        assert "forest bear" in load()                     # corrupt cache -> rebuilt
    finally:
        deck_sim.load_oracle_index.cache_clear()

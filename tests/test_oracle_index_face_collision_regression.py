"""REGRESSION (2026-11-28): deck_sim.load_oracle_index let a card-FACE name shadow
a real card's FULL printed name.

The index keys every card by its full name AND by each face name, and whichever
record loaded last won. Secrets of Strixhaven "prepare" cards
("Creature // Spell") name their spell face after an existing card, so
idx["brainstorm"] returned Harmonized Trio (type_line
"Creature — Merfolk Bard Wizard // Instant") instead of the real Brainstorm
instant. Found while labbing a Gray & Adira list that ran both: Brainstorm was
being deployed as a creature. Demonic Tutor, Swords to Plowshares and Lightning
Bolt were hit the same way, so 13 of the 20 roster decks held a mistyped card
(clocks moved by 2 points at most when re-run 2026-12-21). ramp_audit,
collection_by_tag, pool_search and vs_dragon_roster_lab built their own indexes
with the same flaw.

Fix: full printed names take priority. A face-name alias never overwrites a
full-name entry, and a later full-name entry replaces an earlier face alias.

`golden`-marked: needs the Scryfall bulk (collection/oracle-cards.json).
"""
import json
from pathlib import Path

import pytest

import collection_by_tag
import deck_sim
import ramp_audit
import vs_dragon_roster_lab

BULK = Path(__file__).resolve().parent.parent / "collection" / "oracle-cards.json"

pytestmark = [
    pytest.mark.golden,
    pytest.mark.skipif(not BULK.exists(),
                       reason="Scryfall bulk (collection/oracle-cards.json) absent"),
]


@pytest.fixture(scope="module")
def idx():
    return deck_sim.load_oracle_index()


def test_brainstorm_is_the_instant_not_harmonized_trio_REGRESSION(idx):
    assert idx["brainstorm"]["type_line"] == "Instant"
    assert idx["brainstorm"]["face_types"] == ["Instant"]


def test_harmonized_trio_still_resolves_to_itself(idx):
    trio = idx["harmonized trio"]
    assert trio["type_line"].startswith("Creature")
    assert trio["type_line"].endswith("// Instant")
    assert trio is not idx["brainstorm"]


def test_face_alias_still_resolves_when_no_real_card_owns_the_name(idx):
    # Face-name lookup must keep working for adventure/MDFC faces that are not
    # cards in their own right (Bonecrusher Giant's front face).
    assert idx["bonecrusher giant"]["type_line"].startswith("Creature")


# Real cards whose name is also the spell half of a "prepare" creature.
SHADOWED = {"brainstorm": "Instant", "demonic tutor": "Sorcery",
            "swords to plowshares": "Instant", "lightning bolt": "Instant"}


@pytest.mark.parametrize("name", sorted(SHADOWED))
def test_every_shadowed_spell_keeps_its_own_type(idx, name):
    assert idx[name]["type_line"] == SHADOWED[name]


def test_sibling_indexes_keep_full_names_REGRESSION():
    rich = ramp_audit.load_rich_index()
    oids = collection_by_tag.build_oid_index(json.loads(BULK.read_text(encoding="utf-8")))
    vs_dragon_roster_lab.load_oracle()
    for name, type_line in SHADOWED.items():
        assert rich[name]["type_line"] == type_line
        assert oids[name].disp.lower() == name
        assert vs_dragon_roster_lab.otext(name) == rich[name]["oracle_text"].lower()

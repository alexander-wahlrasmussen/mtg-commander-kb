"""Bake-time content checks for the deck pages (critique 2026-12-05, step 1 "content truth").

REGRESSIONS these pin:
- F1: Eldrazi's kill tree described the retired Maelstrom Wanderer build for four months.
- F2: wrapped Don't-Miss bullets were cut to their first line ("A 7-drop cascades into").
- F3: a "·"-separated wrapped decklist bucket filed 98 of Eldrazi's cards under "Other".
- F5: Home blurbs were first-sentence extracts ("…one of three drain engines:").
"""
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import kb_content as k  # noqa: E402

HAS_ORACLE = bool(k._kill_tree_name_pool())


def test_wrapped_ruling_bullets_are_joined():
    body = (
        "Intro line.\n\n"
        "- **Cascade needs MV strictly less.** A 7-drop cascades into\n"
        "  MV 6 or less only. Hits do **not** re-cascade.\n"
        "- **Plain headline** — short note.\n"
    )
    out = k._rulings({"don't-miss rulings": ("Don't-Miss Rulings", body)})
    assert out[0]["note"] == "A 7-drop cascades into MV 6 or less only. Hits do not re-cascade."
    assert out[1] == {"name": "Plain headline", "note": "short note."}


def test_dot_separated_wrapped_bucket_parses(tmp_path):
    s = tmp_path / "X_Summary.md"
    s.write_text(
        "## Decklist (100 cards)\n\n### Commander (1)\n\n- Zhulodok, Void Gorger\n\n"
        "### Payload (4)\n\n- All Is Dust · Cityscape\n  Leveler · The One Ring *(GC)* ·\n"
        "  Ulamog, the Ceaseless Hunger\n\n## Piloting Notes\n",
        encoding="utf-8")
    assert k._summary_buckets(s) == [
        ["Payload", ["All Is Dust", "Cityscape Leveler", "The One Ring", "Ulamog, the Ceaseless Hunger"]]]


@pytest.mark.parametrize("line", [
    "| **Pitch** | Does a thing; then wins. |",
    "|  **Pitch**  |  Does a thing; then wins.  |",
    "**Pitch:** Does a thing; then wins.  ",
])
def test_summary_pitch_reads_both_formats(tmp_path, line):
    s = tmp_path / "X_Summary.md"
    s.write_text(f"# X\n\n| Field | Value |\n|---|---|\n{line}\n", encoding="utf-8")
    assert k.summary_pitch(s) == "Does a thing; then wins."


def test_every_deck_has_a_pitch_and_the_page_uses_it():
    for slug, d in k.DECKS.items():
        pitch = k.summary_pitch(k._summary_path(d["name"]))
        assert pitch, slug
        assert k.deck_idea(slug) == pitch, slug


def test_live_kb_has_no_content_problems():
    """The gate the bake enforces: every deck page is publishable right now."""
    assert k.content_problems() == []


@pytest.mark.skipif(not HAS_ORACLE, reason="needs the Scryfall bulk (collection/oracle-cards.json)")
def test_kill_tree_check_catches_a_retired_build(monkeypatch):
    sp = dict(k._KILL_TREES_BY_REG["eldrazi_stampede"])
    sp["root"] = "Maelstrom Wanderer cast (5GUR)"
    sp["stall"] = "the Craterhoof Behemoth table-alpha closes"
    monkeypatch.setitem(k._KILL_TREES_BY_REG, "eldrazi_stampede", sp)
    gaps = k.kill_tree_card_gaps("eldrazi_stampede")
    assert "Maelstrom Wanderer" in gaps and "Craterhoof Behemoth" in gaps


@pytest.mark.skipif(not HAS_ORACLE, reason="needs the Scryfall bulk (collection/oracle-cards.json)")
def test_kill_tree_mentions_allow_deliberate_names():
    """Grand Abolisher is the opponent's card two kill trees are built to beat."""
    assert "Grand Abolisher" not in k.kill_tree_card_gaps("forced_liquidation")


# Step 2 "plain language" (F4/F11): the pod reads a plain How it wins, not lab notation.
def test_every_kill_tree_has_a_plain_pod_version():
    for reg in k._KILL_TREES_BY_REG:
        pod = k.deck_registry.KILL_TREE_POD.get(reg)
        assert pod and len(pod["lines"]) >= 2, reg
        assert len(pod.get("clocks", pod["lines"])) == len(pod["lines"]), reg


def test_missing_pod_text_is_a_content_problem(monkeypatch):
    reg = next(iter(k.deck_registry.KILL_TREE_POD))
    monkeypatch.delitem(k.deck_registry.KILL_TREE_POD, reg)
    assert any("plain-language How it wins" in p for p in k.content_problems())


def test_plain_clock_wording():
    assert k.plain_clock("table T9") == "Kills the table: T9"
    assert k.plain_clock("decap T7 / table T8") == "Kills one player: T7 / kills the table: T8"
    # already-plain pod wording (KILL_TREE_POD clocks) passes through unchanged
    assert k.plain_clock("Kills the table: T8 or later") == "Kills the table: T8 or later"


# Step 3 (F6): "How to beat it" is on the pod part of every deck page, and card-checked.
def test_every_deck_has_how_to_beat_it():
    for slug in k.DECKS:
        beat = k.deck_registry.HOW_TO_BEAT.get(slug)
        assert beat and len(beat) >= 2, slug


def test_missing_how_to_beat_is_a_content_problem(monkeypatch):
    monkeypatch.delitem(k.deck_registry.HOW_TO_BEAT, "genome_project")
    assert any("no How to beat it" in p for p in k.content_problems(["genome_project"]))


@pytest.mark.skipif(not HAS_ORACLE, reason="needs the Scryfall bulk (collection/oracle-cards.json)")
def test_how_to_beat_card_names_are_checked(monkeypatch):
    monkeypatch.setitem(k.deck_registry.HOW_TO_BEAT, "genome_project",
                        ["Kill Craterhoof Behemoth first.", "Then race it."])
    assert "Craterhoof Behemoth" in k.kill_tree_card_gaps("genome_project")


@pytest.mark.skipif(not HAS_ORACLE, reason="needs the Scryfall bulk (collection/oracle-cards.json)")
def test_spell_names_resolve_to_the_spell_not_a_prepare_card():
    # REGRESSION (2026-12-06 critique F1): see tests/test_card_lookup.py
    idx = k._cards_index()
    for name in ("reanimate", "exsanguinate", "sign in blood", "seething song",
                 "rampant growth", "lightning bolt", "demonic tutor"):
        assert idx[name]["name"].lower() == name, (name, idx[name]["name"])

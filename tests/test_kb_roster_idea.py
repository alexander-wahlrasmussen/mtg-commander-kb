"""The Home deck chooser shows each deck's one-line Idea from roster(); the deck page
shows deck()["idea"]. They must be the same sentence, or a pod member reads two
different summaries of one deck. Cheap: roster() and deck_idea() need no Scryfall bulk.
"""
import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def _load(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


kb = _load("kb_content")


def test_every_roster_deck_has_an_idea():
    rows = kb.roster()
    assert rows, "empty roster"
    missing = [r["slug"] for r in rows if not (r.get("idea") or "").strip()]
    assert not missing, f"decks with no Idea sentence: {missing}"


def test_roster_idea_matches_deck_page_source():
    for r in kb.roster():
        assert r["idea"] == kb.deck_idea(r["slug"])


def test_idea_order_pitch_then_override_then_first_sentence(monkeypatch):
    # The Summary's hand-written Pitch wins; an OVERRIDES idea is only the fallback for a
    # deck without one (2026-12-05: the three override ideas moved into Summary Pitch rows).
    monkeypatch.setitem(kb.OVERRIDES, "lightning_war",
                        {**kb.OVERRIDES["lightning_war"], "idea": "Override text."})
    assert kb.deck_idea("lightning_war") == kb.summary_pitch(kb._summary_path("Lightning War"))
    monkeypatch.setattr(kb, "summary_pitch", lambda _p: "")
    assert kb.deck_idea("lightning_war") == "Override text."


def test_colorless_label_is_not_read_as_red():
    # "Colorless" contains an R; picking WUBRG letters out of the word gave Zhulodok a red pip
    assert kb._label_pips("Colorless") == ["C"]
    assert kb._label_pips("Grixis") == ["U", "B", "R"]

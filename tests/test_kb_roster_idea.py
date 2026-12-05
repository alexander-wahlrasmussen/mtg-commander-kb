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


def test_override_idea_wins():
    # lightning_war has an authored Idea in OVERRIDES; the roster must use it verbatim
    assert kb.deck_idea("lightning_war") == kb.OVERRIDES["lightning_war"]["idea"]


def test_colorless_label_is_not_read_as_red():
    # "Colorless" contains an R; picking WUBRG letters out of the word gave Zhulodok a red pip
    assert kb._label_pips("Colorless") == ["C"]
    assert kb._label_pips("Grixis") == ["U", "B", "R"]

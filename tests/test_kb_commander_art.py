"""Every deck's box on the Decks page is wrapped in its commander's painting. Scryfall asks
that an art crop is shown with its artist's name, so the two must be baked together; and the
Game Changer limit must be the deck's own bracket's, not a fixed 3. The baked files are read
directly, so no Scryfall bulk is needed.
"""
import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "ui" / "public" / "data"


def _load(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


kb = _load("kb_content")


def test_art_needs_both_picture_and_artist(monkeypatch):
    art = {"image_uris": {"art_crop": "https://x/a.jpg"}, "artist": "A. Painter"}
    monkeypatch.setattr(kb, "_resolve", lambda n: art if n == "The Moth" else None)
    # the registry's short name still finds the card
    assert kb.commander_art("Moth") == {"src": "https://x/a.jpg", "artist": "A. Painter"}
    monkeypatch.setattr(kb, "_resolve", lambda n: {**art, "artist": None})
    assert kb.commander_art("Moth") is None


def test_two_faced_commander_uses_the_front(monkeypatch):
    rec = {"artist": "Card", "card_faces": [
        {"image_uris": {"art_crop": "front.jpg"}, "artist": "Front"},
        {"image_uris": {"art_crop": "back.jpg"}, "artist": "Back"}]}
    monkeypatch.setattr(kb, "_resolve", lambda n: rec)
    assert kb.commander_art("Kefka") == {"src": "front.jpg", "artist": "Front"}


def test_baked_roster_and_deck_pages_agree():
    for row in json.loads((DATA / "roster.json").read_text(encoding="utf-8"))["decks"]:
        page = json.loads((DATA / "decks" / f"{row['slug']}.json").read_text(encoding="utf-8"))
        assert row["art"] and row["art"]["artist"], row["slug"]
        assert row["art"] == page["art"], row["slug"]
        assert (row["bracket"], row["gcMax"]) == (page["bracket"], page["gcMax"]), row["slug"]


def test_a_single_colour_label_is_a_word_not_a_letter():
    """Compare showed "W" and "R" for mono-colour decks."""
    assert kb.colour_name("W") == "Mono-white"
    assert kb.colour_name("R") == "Mono-red"
    assert kb.colour_name("Rakdos") == "Rakdos"
    assert kb.colour_name("Colorless") == "Colorless"

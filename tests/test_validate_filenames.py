"""validate.py's filename check: docs cite files by bare name, so names must be unique."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import validate  # noqa: E402


def _touch(path):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("", encoding="utf-8")


def test_same_name_in_two_folders_is_a_collision(tmp_path):
    _touch(tmp_path / "decks" / "foo-20270101.txt")
    _touch(tmp_path / "decks" / "considering" / "foo-20270101.txt")
    _touch(tmp_path / "collection" / "Bar.md")
    hits = validate.name_collisions(validate.files_cited_by_name(tmp_path))
    assert list(hits) == ["foo-20270101.txt"]
    assert len(hits["foo-20270101.txt"]) == 2


def test_unique_names_and_other_file_types_pass(tmp_path):
    _touch(tmp_path / "Deck_Index.md")
    _touch(tmp_path / "decks" / "A_Summary.md")
    _touch(tmp_path / "collection" / "B_Summary.md")
    _touch(tmp_path / "decks" / "cache.json")
    _touch(tmp_path / "collection" / "cache.json")      # data, not cited by name
    files = validate.files_cited_by_name(tmp_path)
    assert len(files) == 3
    assert validate.name_collisions(files) == {}

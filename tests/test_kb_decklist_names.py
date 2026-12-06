"""Regression tests for kb_content._bare_name — Summary decklist entries reduced to card names.

Critique 2026-12-06 F3: Eldrazi's "- 10 Wastes" read as a card called "10 Wastes", so its ten
basics fell to the deck page's "Other" group and Lands looked ten short. The same pass found
Mass Production's "- Forest x6" and Creative Destruction's "- **Duals/shocks/fetches:** Badlands"
failing the same way. Each shape below is real Summary text.
"""
import importlib.util
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent


def _load(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


kb = _load("kb_content")


@pytest.mark.parametrize("entry, name", [
    ("10 Wastes", "Wastes"),
    ("3x Island", "Island"),
    ("Forest x6", "Forest"),
    ("**Duals/shocks/fetches:** Badlands", "Badlands"),
    ("Sol Ring", "Sol Ring"),
    ("Ugin, the Spirit Dragon", "Ugin, the Spirit Dragon"),
    ("Urza's Power Plant", "Urza's Power Plant"),
])
def test_bare_name(entry, name):
    assert kb._bare_name(entry) == name

"""win_reach reads tutor text; these pin the readings that are easy to get wrong."""
import pytest
import win_reach as wr


def card(name, type_line, text="", cmc=0, power=None, faces=None, colors=()):
    c = {"name": name, "type_line": type_line, "oracle_text": text, "cmc": cmc, "colors": list(colors)}
    if power is not None:
        c["power"] = str(power)
    if faces:
        c["card_faces"] = faces
    return c


def reads(tutor, target):
    return any(wr.finds(what, tutor, target) for what, _, _ in wr.tutor_rules(tutor))


ENLIGHTENED = card("Enlightened Tutor", "Instant",
                   "Search your library for an artifact or enchantment card, reveal it, then shuffle and put that card on top.")
RECRUITER = card("Imperial Recruiter", "Creature — Human Advisor",
                 "When this creature enters, search your library for a creature card with power 2 or less, reveal it, put it into your hand, then shuffle.")
SHRED = card("Shred Memory", "Instant",
             "Exile up to four target cards from a single graveyard.\nTransmute {1}{B}{B} ({1}{B}{B}, Discard this card: "
             "Search your library for a card with the same mana value as this card, reveal it, put it into your hand, then shuffle.)", cmc=2)
FARSEEK = card("Farseek", "Sorcery",
               "Search your library for a Plains, Island, Swamp, or Mountain card, put it onto the battlefield tapped, then shuffle.")


def test_back_face_is_not_searchable():
    birgi = card("Birgi // Harnfel", "Legendary Creature — God // Legendary Artifact", cmc=3, faces=[
        {"name": "Birgi", "type_line": "Legendary Creature — God"},
        {"name": "Harnfel", "type_line": "Legendary Artifact"}])
    assert not reads(ENLIGHTENED, birgi)
    assert reads(ENLIGHTENED, card("Food Chain", "Enchantment", cmc=3))


# "*" counts as a miss: the tool can't know the size, so it errs low
@pytest.mark.parametrize("power,found", [(2, True), (3, False), ("*", False)])
def test_power_limit(power, found):
    assert reads(RECRUITER, card("X", "Creature — Kavu", power=power)) is found


def test_transmute_matches_mana_value():
    assert reads(SHRED, card("Twinflame", "Sorcery", cmc=2))
    assert not reads(SHRED, card("Dualcaster Mage", "Creature — Human Wizard", cmc=3))


def test_land_search_is_not_a_tutor():
    assert wr.tutor_rules(FARSEEK) == []


def test_graveyard_only_tutor_is_flagged():
    entomb = card("Entomb", "Instant", "Search your library for a card, put that card into your graveyard, then shuffle.")
    assert [y for _, _, y in wr.tutor_rules(entomb)] == [True]

"""Hand-calculated checks of card text in cd_rebuild_lab (Creative Destruction, Hearthhull)."""
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
if not (ROOT / "collection" / "oracle-cards.json").exists():
    pytest.skip("needs the Scryfall bulk file", allow_module_level=True)
sys.path.insert(0, str(ROOT / "scripts"))
import cd_rebuild_lab as lab                                                    # noqa: E402

DECK = ROOT / "decks" / "considering" / "creative-destruction-combined-20261230.txt"


@pytest.fixture(scope="module")
def data():
    index = lab.ds.load_oracle_index()
    lib = lab.load(str(DECK), index, lab.ds.load_reskin_aliases())
    names = {n for n, _ in lib} | {
        lab.ZELL, lab.EMER, lab.SOUL, lab.BLOOD, lab.DEMON, "Hedge Shredder", "Sabotender"}
    recs = [(n, lab.with_pips(n, index[n.lower()])) for n in names | {
        lab.AWAKEN, lab.BOMB, lab.JESKA, lab.RESTORE, lab.RING, lab.SPAWN, lab.SPEAK, lab.HAZE}]
    return lib, dict(recs), lab.powers_of([lib, recs])


def table(data, lands=(), out=(), hand=(), yard=(), charge=0, scen="nocombat", mana=0):
    """A game on turn 6 with exactly these cards; the library keeps the rest of the list."""
    lib, rec, pw = data
    t = lab.Trial(list(lib), 1, pw, scen)
    g = t.g
    t.T, t.lf, t.vex, t.crewed, t.drops, t.acts, t.bent = 6, 0, [], {}, 0, 0, False
    g.hand = [(n, rec[n]) for n in hand]
    used = {*lands, *out, *hand, *yard}
    g.deck, g.ptr = [c for c in g.deck if c[0] not in used or c[0] in ("Forest", "Swamp", "Mountain")], 0
    g.yard = [(n, rec[n]) for n in yard]
    for n in lands:
        lab.info(n, rec[n])
        g.L.append([n, True, 1])
    for n in out:
        t.bf.add(n)
        if n.lower() in pw:
            t.cr.append([n, t.pw(n), False, False])
    t.ship, t.charge = charge > 0, charge
    g.avail = mana
    g.src = [99] * 8
    return t


def test_stationed_ship_drains_two_per_land(data):
    t = table(data, ["Forest", "Swamp", "Mountain"], ["Zuran Orb"], charge=8)
    t.dump()
    assert t.life == [34, 34, 34] and t.g.lands == 0 and t.yl() == 3


def test_no_drain_below_eight_counters(data):
    t = table(data, ["Forest", "Swamp"], ["Zuran Orb"], charge=7)
    t.dump()
    assert t.life == [40, 40, 40]


def test_bloodletter_doubles_life_loss(data):
    t = table(data, ["Forest", "Swamp"], ["Zuran Orb", lab.BLOOD], charge=8)
    t.dump()
    assert t.life == [32, 32, 32]                               # 2 lands x 2 x 2


def test_awaken_the_woods_lands_enter_drain_and_do_not_return(data):
    t = table(data, ["Forest"], ["Zuran Orb", "Sabotender"], charge=8)
    t.dryads(4)
    assert t.life == [36, 36, 36] and t.g.lands == 5            # four landfalls
    assert t.g.avail == 0                                       # summoning sick: no mana
    t.dump()
    assert t.life == [26, 26, 26]                               # five sacrifices x 2
    assert t.yl() == 1                                          # tokens leave no card


def test_dryads_crew_the_ship_at_once(data):
    t = table(data, ["Forest"], charge=4)
    t.dryads(4)
    t.crew(False)
    assert t.charge == 8


def test_ashaya_makes_creatures_enter_as_lands(data):
    t = table(data, ["Forest"], [lab.ASH, "Sabotender"])
    t.put("Ramunap Excavator")
    assert t.life == [39, 39, 39]
    assert t.nl() == 4 and t.power(t.cr[0]) == 4                # Forest + three creatures


def test_ashaya_creatures_feed_the_orb(data):
    t = table(data, [], [lab.ASH, "Ramunap Excavator", "Zuran Orb"], charge=8)
    t.dump_creatures()
    assert t.life == [36, 36, 36] and not t.cr


def test_gitrog_draws_once_for_milled_lands(data):
    t = table(data, [], ["The Gitrog Monster"])
    t.g.deck = [c for c in t.g.deck if c[0] in ("Forest", "Swamp")][:3] + t.g.deck
    t.mill(3)
    assert len(t.g.hand) == 1


def test_hedge_shredder_puts_milled_lands_into_play(data):
    t = table(data, [], ["Hedge Shredder", "Sabotender"])
    t.g.deck = [c for c in t.g.deck if c[0] == "Forest"][:2] + [
        c for c in t.g.deck if c[0] == "Abrade"] + t.g.deck
    t.mill(3)
    assert t.g.lands == 2 and t.life == [38, 38, 38] and t.yl() == 0


def test_speaker_and_brushrazer_and_korvold(data):
    t = table(data, ["Forest"] * 5, [lab.KORV])
    t.g.L = [["Forest", True, 1] for _ in range(5)]
    t.attacks()                                                 # Korvold: +1 counter, one card
    assert t.g.lands == 4 and t.cr[0][1] == 5 and len(t.g.hand) == 1


def test_zell_dincht_power_is_lands(data):
    t = table(data, ["Forest", "Swamp", "Mountain", "Taiga"], [lab.ZELL], charge=4)
    t.crew(True)
    assert t.charge == 8


def test_regrowth_takes_back_a_mass_return(data):
    t = table(data, ["Forest", "Swamp", "Mountain", "Taiga", "Badlands"],
              ["Zuran Orb", lab.EMER], ["Splendid Reclamation"], charge=8, mana=10)
    t.prep = True
    t.life = [28, 28, 28]
    # 5 lands x 2 = 10, returned (4 mana), 10 again, Regrowth (2) + return (4): 10 more
    assert t.burst() and t.table == 6


def test_two_waves_are_not_enough_without_regrowth(data):
    t = table(data, ["Forest", "Swamp", "Mountain", "Taiga", "Badlands"],
              ["Zuran Orb"], ["Splendid Reclamation"], charge=8, mana=10)
    t.life = [28, 28, 28]
    assert not t.burst() and t.table is None


def test_tutor_wants_outlet_then_mass_return(data):
    t = table(data, [], [], charge=2)
    assert t.wish(lambda n: True) == "Zuran Orb"
    t = table(data, [], ["Zuran Orb"], charge=2)
    assert t.wish(lambda n: True) == "Splendid Reclamation"
    assert t.wish(lambda n: n.lower() in t.P) == lab.ANALYST


def test_bombardment_turns_tokens_into_damage(data):
    t = table(data, [], [lab.BOMB])
    t.nw = {5: 3}
    t.finish()
    assert sum(t.life) == 120 - 3


def test_recovery_scenarios_remove_the_card(data):
    t = table(data, ["Forest"], ["Zuran Orb"], charge=8, scen="hull6")
    t.event(6)
    assert not t.ship and t.charge == 0 and t.tax == 2
    t = table(data, ["Forest"], ["Zuran Orb"], scen="orbgone")
    t.event(6)
    assert "Zuran Orb" not in t.bf
    t = table(data, [], [], yard=["Forest"], scen="yard6")
    t.event(6)
    assert t.yl() == 0


def test_printed_power_is_not_read_from_art_cards(data):
    assert data[2]["titania, protector of argoth"] == 5
    assert data[2]["ob nixilis, the fallen"] == 3


def test_adopting_a_played_out_copy_keeps_the_goldfish_object(data):
    t = table(data, ["Forest", "Swamp"], ["Zuran Orb"], charge=8, mana=5)
    g, d = t.g, t.clone()
    d.dump()
    d.g.avail = 1
    t.adopt(d)
    assert t.g is g and g.avail == 1 and g.lands == 0 and t.life == [36, 36, 36]


def test_swat_saves_the_ship_once(data):
    t = table(data, ["Forest"], ["Zuran Orb"], ["Deflecting Swat"], charge=8, scen="hull6")
    t.event(6)
    assert t.ship and t.charge == 8 and not t.g.hand


def test_jeskas_will_nets_two_mana_and_three_cards(data):
    t = table(data, ["Mountain"] * 3, hand=[lab.JESKA], charge=2, mana=3)
    assert t.spend()
    assert t.g.avail == lab.HANDS and len(t.g.hand) == 3 and len(t.jw) == 3


def test_jeskas_will_waits_for_the_commander(data):
    t = table(data, ["Mountain"] * 3, hand=[lab.JESKA], mana=3)
    t.spend()
    assert t.g.has(lab.JESKA) and not t.jw


def test_restore_returns_a_land_and_drains_later(data):
    t = table(data, ["Forest"], ["Sabotender"], [lab.RESTORE], ["Taiga"], mana=2)
    assert t.spend()
    assert t.g.lands == 2 and t.life == [39, 39, 39]            # one landfall


def test_precursor_makes_one_mana_per_land_sacrificed(data):
    t = table(data, ["Forest", "Swamp", "Mountain"], ["Zuran Orb", lab.SPAWN], charge=8)
    t.dump()
    assert t.g.avail == 3 and t.life == [34, 34, 34]


def test_one_ring_draws_one_then_two(data):
    t = table(data, ["Forest"] * 4, hand=[lab.RING], mana=4)
    t.cast(lab.RING, 4)
    assert t.burden == 1 and len(t.g.hand) == 1


def test_speaker_swaps_a_card_for_a_creature(data):
    t = table(data, ["Forest"] * 3, hand=[lab.SPEAK, "Swamp"], mana=3)
    t.cast(lab.SPEAK, 3)
    assert len(t.g.hand) == 1 and t.g.hand[0][0].lower() in t.P and t.g.in_yard("Swamp")


def test_demon_finds_a_card_then_discards_one(data):
    t = table(data, ["Mountain"] * 4, hand=[lab.DEMON, "Swamp"], mana=4)
    t.cast(lab.DEMON, 4)
    assert len(t.g.hand) == 1 and len(t.g.yard) == 1


# -- sixth pass: opponents who fight back -----------------------------------------------
def pod_table(data, *a, rivals=(), **k):
    t = table(data, *a, scen="pod", **k)
    t.rivals = [list(x) for x in rivals]
    return t


def test_orb_gains_two_life_per_land(data):
    t = table(data, ["Forest", "Swamp", "Mountain"], ["Zuran Orb"], charge=7)
    t.dump()
    assert t.me == 46


def test_counterspell_stops_a_mass_return(data):
    yard = ["Taiga", "Badlands", "Blood Crypt", "Forest", "Swamp"]
    t = pod_table(data, ["Mountain"] * 4, hand=["Splendid Reclamation"], yard=yard, mana=4)
    t.held = True
    assert t.stopped() and not t.stopped()                      # one counterspell, once


def test_veil_and_swat_beat_a_counterspell(data):
    t = pod_table(data, ["Forest"], hand=["Veil of Summer", "Deflecting Swat"], charge=2, mana=1)
    t.held = True
    assert not t.stopped() and t.g.avail == 0 and t.g.has("Deflecting Swat")
    t.held = True
    assert not t.stopped() and not t.g.hand


def test_rival_wins_unless_answered(data, monkeypatch):
    monkeypatch.setitem(lab.POD, "help", 0)
    for hand, eff, dead in (([], 1, 9), (["Infernal Grasp"], 9, False)):
        monkeypatch.setitem(lab.POD, "eff", eff)
        t = pod_table(data, ["Swamp"] * 4, hand=hand, rivals=[("acererak", 5, False)])
        t.pod(9)
        assert t.dead == dead and t.debt == (0 if dead else 2) and not t.g.hand


def test_the_one_ring_holds_off_a_combat_kill(data, monkeypatch):
    monkeypatch.setitem(lab.POD, "help", 0)
    t = pod_table(data, ["Swamp"] * 4, rivals=[("ur_dragon", 1, True)])
    t.ringed = 9
    t.pod(9)
    assert not t.dead


def test_safekeeper_protects_a_stationed_ship(data):
    t = pod_table(data, ["Forest"] * 5, ["Sylvan Safekeeper"], charge=8)
    t.removal(0.0)
    assert t.ship and t.g.lands == 4


def test_speaker_keeps_the_only_land_when_short(data):
    t = table(data, ["Forest"] * 3, hand=[lab.SPEAK, "Swamp", "Korvold, Fae-Cursed King"], mana=3)
    t.cast(lab.SPEAK, 3)
    assert t.g.has("Swamp") and t.g.in_yard("Korvold, Fae-Cursed King")


def test_unspent_treasure_is_kept(data):
    t = table(data, ["Forest"], ["Tireless Provisioner"])
    t.arrive(["Swamp"], True)
    assert t.treas == 1 and t.g.avail == 1


def test_haze_is_free_with_the_commander_and_only_stops_combat(data, monkeypatch):
    monkeypatch.setitem(lab.POD, "help", 0)
    for nm, dead in (("ur_dragon", False), ("acererak", 9)):
        t = pod_table(data, [], hand=[lab.HAZE], charge=2, rivals=[(nm, 1, nm == "ur_dragon")])
        t.prng.random = lambda: 0.6                             # he aims at us; the fog works
        t.pod(9)
        assert t.dead == dead and t.debt == 0

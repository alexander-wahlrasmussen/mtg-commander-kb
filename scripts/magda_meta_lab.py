#!/usr/bin/env python3
"""magda_meta_lab.py — how do the two Magda candidate builds fare against MY OWN roster?

Candidate OVERLAY on the existing self-meta oracles, without registering the decks (they
are still decks/considering/ candidates, so they stay out of deck_registry / the harvest
chain / the bake-off guards). Each candidate is dropped into the field ONE AT A TIME
(17 active decks + 1 candidate) and measured three ways, all with the roster's own
machinery, unchanged:

  1. SELF-META (self_meta_lab model, TAX=0): random 4-seat pods; earliest TABLE-close by
     T_grind wins, else the most durable seat outlasts. Pure goldfish race.
  2. INTERACTION-META (interaction_meta_lab model, TAX=0.6 default): a closing seat must push
     its close through the other seats' measured live answers (delay_lab P(hold an answer)),
     discounted by its own PROTECT. This is where a fragile fast deck pays.
  3. HEAD-TO-HEAD: the same two rules on a 2-seat race vs each roster deck in turn
     ("whose table-close lands first when both are at the table") — per-matchup view.

CANDIDATE INPUTS (all derived here, nothing hand-typed except PROTECT):
  * table/decap CDFs: harvested live from hob_clock_lab (MagdaCombo / MagdaTurbo goldfish).
  * interact: delay_lab.simulate on each list's answer suite below (oracle text read
    2026-11-24 via card_lookup), the same drawn-composed P(disrupt their T6/T7) every roster
    deck carries in analysis/delay_disruption.json.
  * defense (durability): count of R+P answers in that suite (self_meta convention).
  * PROTECT: JUDGMENT PRIOR (same footing as pod_gauntlet.PROTECT) — SWEPT by --protect-sweep.

HONESTY: inherits every self_meta / interaction_meta caveat (no rules engine, no targeting,
no politics, no blockers). Specific to Magda: the overlay taxes the CLOSE generically; it
does not model "Magda is a 2/1 that dies to every removal spell BEFORE the close" as a
separate earlier failure, so it is if anything generous to a glass commander. Read the
ordering + the TAX/PROTECT sweep direction, not the second decimal.
"""
import argparse
import importlib.util
import random
import sys
from pathlib import Path

ROOT = Path(__file__).parent.parent
for _s in (sys.stdout, sys.stderr):
    if hasattr(_s, "reconfigure"):
        try:
            _s.reconfigure(encoding="utf-8", errors="replace")
        except (ValueError, OSError):
            pass


def _load(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


im = _load("interaction_meta_lab")
pg, sm = im.pg, im.sm
dl = sm.dl
hob = _load("hob_clock_lab")
slc = hob.slc

SEED = 20261124

# answer suites — delay_lab conventions: classes {C counter, R instant removal (also P),
# P preempt-only (own turn)}, effective cost, tags. Card text read 2026-11-24.
# Deflecting Swat is free while we control a commander; Magda costs 2 and is reliably out
# -> cost 0 (delay_lab's "free behind a cheap commander" rule). Pyroblast / REB counter
# only blue spells -> credited as counters at face (delay_lab convention, W_COUNTER
# discount). Redirect / Swat / Untimely Malfunction redirect a single-target kill spell or
# ability -> R (Creative Destruction precedent for Swat).
TURBO_ANS = {
    "Lightning Bolt":       ({"R", "P"}, 1, {"ios"}),
    "Galvanic Blast":       ({"R", "P"}, 1, {"ios"}),
    "Abrade":               ({"R", "P"}, 2, {"ios"}),   # 3 dmg to creature OR destroy artifact
    "Zoyowa's Justice":     ({"R", "P"}, 2, {"ios"}),   # tuck artifact/creature (they discover)
    "Untimely Malfunction": ({"R", "P"}, 2, {"ios"}),   # destroy artifact / redirect
    "Stoke the Flames":     ({"R", "P"}, 4, {"ios"}),   # convoke understates (Dwarves pay)
    "Deflecting Swat":      ({"R", "P"}, 0, {"ios", "inst"}),
    "Redirect Lightning":   ({"R", "P"}, 1, {"ios"}),   # + 5 life or {2}
    "Pyroblast":            ({"C"}, 1, {"ios"}),
    "Red Elemental Blast":  ({"C"}, 1, {"ios"}),
}
COMBO_ANS = {
    "Lightning Bolt":   ({"R", "P"}, 1, {"ios"}),
    "Abrade":           ({"R", "P"}, 2, {"ios"}),
    "Chaos Warp":       ({"R", "P"}, 3, {"ios"}),
    "Deflecting Swat":  ({"R", "P"}, 0, {"ios", "inst"}),
    "Pyroblast":        ({"C"}, 1, {"ios"}),
    "Fury":             ({"P"}, 0, set()),           # evoke = sorcery-speed creature ETB
    "Vandalblast":      ({"P"}, 1, set()),           # sorcery
}

# External $100 budget list (2026-11-28), card text read via oracle dump this session.
# Free spells: Pyrokinesis (exile a red card), Thunderclap (sac a Mountain) -> cost 0;
# Mogg Salvage free only vs an Island -> face 3, artifacts only. Bottle-Cap Blast improvise
# (the deck is all artifacts) -> ~2. Return the Favor / Ricochet Trap redirect -> R.
EXT_ANS = {
    "Lightning Bolt":     ({"R", "P"}, 1, {"ios"}),
    "Galvanic Blast":     ({"R", "P"}, 1, {"ios"}),
    "Abrade":             ({"R", "P"}, 2, {"ios"}),
    "Zoyowa's Justice":   ({"R", "P"}, 2, {"ios"}),
    "Stoke the Flames":   ({"R", "P"}, 4, {"ios"}),
    "Bottle-Cap Blast":   ({"R", "P"}, 2, {"ios"}),
    "Pyrokinesis":        ({"R", "P"}, 0, {"ios"}),
    "Thunderclap":        ({"R", "P"}, 0, {"ios"}),
    "Mogg Salvage":       ({"R", "P"}, 3, {"ios"}),
    "Wild Magic Surge":   ({"R", "P"}, 2, {"ios"}),
    "Return the Favor":   ({"R", "P"}, 3, {"ios"}),
    "Ricochet Trap":      ({"R", "P"}, 2, {"ios"}),
    "Red Elemental Blast": ({"C"}, 1, {"ios"}),
    "Pithing Needle":     ({"P"}, 1, set()),
}

CANDS = {
    "magda_hybrid": dict(name="Magda (hybrid)", answers=EXT_ANS,   # interaction suite kept whole
                         protect=0.30),
    "magda_ext": dict(name="Magda (ext. $100)", answers=EXT_ANS,
                      # REB + Return the Favor + Ricochet Trap + Flare of Duplication; kill is
                      # an activated-ability loop (counter-immune) but Magda is a naked 2/1.
                      protect=0.30),
    "magda_combo": dict(name="Magda (combo)", answers=COMBO_ANS,
                        # Pyroblast + Swat + Greaves + Boots; kill is a trigger loop (counter-
                        # immune once assembled) but Magda/Clock are naked to instant removal.
                        protect=0.20),
    "magda_turbo": dict(name="Magda (turbo)", answers=TURBO_ANS,
                        # Pyro + REB + Swat + Redirect + Malfunction + Greaves + Cavern.
                        protect=0.30),
}
# --- Budget Pub Stomper alternatives (2026-11-28), clocks from bps_clock_lab. Card text read
# 2026-11-28 via card_lookup. Conventions as above: pitch / alt-cost spells at 0 (Daze returns
# an Island; Snapback exiles a blue card; Snap untaps two lands), conditional-free spells at a
# compromise cost (Submerge free vs a Forest -> 2; Mogg Salvage free vs an Island -> 3 face,
# artifacts only). Bounce = R (tempo, not a kill — same footing as Chaos Warp). Narrow counters
# (Minor Misstep MV<=1, Spell Snare MV2, Strix Serenade creature/artifact/PW) credited at face.
bps = _load("bps_clock_lab")
UR_COUNTERS = {
    "Counterspell": ({"C"}, 2, {"ios", "ublue"}), "Arcane Denial": ({"C"}, 2, {"ios", "ublue"}),
    "An Offer You Can't Refuse": ({"C"}, 1, {"ios", "ublue"}), "Mana Leak": ({"C"}, 2, {"ios", "ublue"}),
    "Miscast": ({"C"}, 1, {"ios", "ublue"}), "Muddle the Mixture": ({"C"}, 2, {"ios", "ublue"}),
    "Spell Pierce": ({"C"}, 1, {"ios", "ublue"}), "Spell Snare": ({"C"}, 1, {"ios", "ublue"}),
    "Dispel": ({"C"}, 1, {"ios", "ublue"}),
    "Lightning Bolt": ({"R", "P"}, 1, {"ios"}), "Abrade": ({"R", "P"}, 2, {"ios"}),
    "Snapback": ({"R", "P"}, 0, {"ios", "ublue"}), "Run Away Together": ({"R", "P"}, 2, {"ios", "ublue"}),
    "Mogg Salvage": ({"R", "P"}, 3, {"ios"}),
}
SANAR_ANS = dict(UR_COUNTERS, **{
    "Daze": ({"C"}, 0, {"ios", "ublue"}), "Delay": ({"C"}, 2, {"ios", "ublue"}),
    "Minor Misstep": ({"C"}, 1, {"ios", "ublue"}),
    "Into the Flood Maw": ({"R", "P"}, 1, {"ios", "ublue"}),
    "Rapid Hybridization": ({"R", "P"}, 1, {"ios", "ublue"}),
    "Ghostfire Slice": ({"R", "P"}, 3, {"ios"}),      # 4 dmg; {2} less vs a multicolour permanent
})
GRAY_ANS = dict(UR_COUNTERS, **{
    "Lose Focus": ({"C"}, 2, {"ios", "ublue"}), "Memory Lapse": ({"C"}, 2, {"ios", "ublue"}),
    "Negate": ({"C"}, 2, {"ios", "ublue"}), "Strix Serenade": ({"C"}, 1, {"ios", "ublue"}),
    "Snap": ({"R", "P"}, 0, {"ios", "ublue"}), "Expel from Orazca": ({"R", "P"}, 2, {"ios", "ublue"}),
    "Submerge": ({"R", "P"}, 2, {"ios", "ublue"}),
})
GOBLIN_ANS = {
    "Thrum of the Vestige": ({"R", "P"}, 1, {"ios"}),     # = Lightning Bolt (Marvel reskin)
    "Abrade": ({"R", "P"}, 2, {"ios"}), "Fatal Push": ({"R", "P"}, 1, {"ios"}),
    "Fire Covenant": ({"R", "P"}, 3, {"ios"}), "Long Goodbye": ({"R", "P"}, 2, {"ios"}),
    "Mogg Salvage": ({"R", "P"}, 3, {"ios"}),
    "Red Elemental Blast": ({"C"}, 1, {"ios"}),
    "Ricochet Trap": ({"R", "P"}, 4, {"ios"}),            # {R} if an opponent cast a blue spell
    "Goblin Cratermaker": ({"P"}, 2, set()),              # creature: own-turn preempt only
    "Gleeful Demolition": ({"P"}, 1, set()),              # sorcery, artifacts
}
# PROTECT on pod_gauntlet's roster scale (verified counter count + a bump for a counter-immune
# kill; Lightning War = 8 counters + uncounterable Banefire = 0.65, Replication Crisis = 7 +
# combat kill = 0.55, Creative Destruction = Veil + Swat + ability kill = 0.25). Re-set
# 2026-11-28 (first pass used 0.30 / 0.15 / 0.25, off-scale low for the two counter decks).
CANDS.update({
    # 12 counters (Daze free) + Shore Up; kill mixes counterable spells (Twinflame, Dragonstorm)
    # with ability loops (Marvin/Ioreth, Kitsa) and an uncounterable Niv-Mizzet, Parun
    "sanar": dict(name="Sanar (BPS UR storm)", answers=SANAR_ANS, protect=0.65, lab=bps),
    # REB + Ricochet Trap only; Redcap persist loop / Snoop pile are trigger/ability kills
    "goblin": dict(name="Great Goblin (BPS BR)", answers=GOBLIN_ANS, protect=0.25, lab=bps),
    # 12 counters + Siren Stormtamer; infinite-combat kill is a trigger loop once Celebrant lands
    "gray": dict(name="Gray & Adira (BPS UR)", answers=GRAY_ANS, protect=0.65, lab=bps),
})
# Tuned Great Goblin (2026-11-28, decks/considering/great-goblin-tuned-20261128.txt): -Mogg
# Salvage -Gleeful Demolition, +Tibalt's Trickery (hard counter) +Untimely Malfunction
# (destroy artifact / redirect). Imp's Mischief / Undying Evil protect our own kill only.
GOBLIN_TUNED_ANS = {k: v for k, v in GOBLIN_ANS.items()
                    if k not in ("Mogg Salvage", "Gleeful Demolition")}
GOBLIN_TUNED_ANS.update({
    "Tibalt's Trickery": ({"C"}, 2, {"ios"}),
    "Untimely Malfunction": ({"R", "P"}, 2, {"ios"}),
})
CANDS.update({
    # REB + Ricochet + Tibalt's + Malfunction + Imp's Mischief + Undying Evil + Conqueror's
    # Flail (opponents can't cast spells on our turn while equipped); trigger/ability kill.
    # Six pieces + an our-turn shield sits between Creative Destruction (0.25) and
    # Replication Crisis (0.55) -> 0.45. goblin_tuned_p30 holds the prior near the
    # original's to separate the list's effect from the prior's.
    "goblin_tuned": dict(name="Great Goblin (tuned)", answers=GOBLIN_TUNED_ANS, protect=0.45,
                         lab=bps),
    "goblin_tuned_p30": dict(name="Great Goblin (tuned, prior 0.30)", answers=GOBLIN_TUNED_ANS,
                             protect=0.30, lab=bps, lab_key="goblin_tuned"),
})
# --- 2026-12-05: what the hybrid gives up vs the external list (user question) -------------
# Until now both Magda lists were scored with the SAME EXT_ANS, so the external list's hate
# permanents counted for nothing. Card text read 2026-12-05 via card_lookup.
#   Spine of Ish Sah   7-mana artifact, ETB destroy target permanent: hard-cast = own-turn P.
#   Disruptor Flute    flash, name a card: its non-mana activated abilities are off, spells
#                      cost 3 more = a Revoker-class static (delay_lab: Revoker / Totem = S, 2).
#   Excluded (hand-judged, not combo-turn answers): Dwarven Miner (nonbasic lands only),
#   Unlicensed Hearse (graveyard hate; none of the measured pod's lines needs the yard to
#   win the turn), Thorn / Statue (taxes, scored as lock_lab MANATAX in the pod table instead).
HATE_DRAWN = {
    "Spine of Ish Sah": ({"P"}, 7, set()),
    "Disruptor Flute":  ({"S"}, 2, set()),
}
# MAGDA FETCH: "Sacrifice five Treasures: search your library for an artifact or Dragon card,
# put it onto the battlefield" — at instant speed, paid in Treasures (lands cost 0). Fetched,
# Spine is instant-speed removal (R), and Flute / Needle land as statics. Pyrite Spellbomb
# ({R}, sac: 2 damage to any target) is in every Magda list and is credited for all of them.
FETCHABLE = {
    "Spine of Ish Sah": ({"R", "P"}, 0),
    "Disruptor Flute":  ({"S"}, 0),
    "Pithing Needle":   ({"S"}, 0),
    "Pyrite Spellbomb": ({"R", "P"}, 1),
}
CANDS.update({
    "magda_hybrid_zhu": dict(name="Magda (hybrid, Zhulodok subs)", answers=EXT_ANS,
                             protect=0.30),
    "magda_hybrid_hate": dict(name="Magda (hybrid + Spine/Flute)",
                              answers={**EXT_ANS, **HATE_DRAWN}, protect=0.30),
    # the external list re-scored with its own hate (it runs Spine + Flute)
    "magda_ext_hate": dict(name="Magda (ext., hate credited)", answers={**EXT_ANS, **HATE_DRAWN},
                           protect=0.30, lab_key="magda_ext"),
})
# --- 2026-12-06: three more Budget Pub Stomper lists as the SECOND buy beside Magda --------
# Clocks from bps_clock_lab (dack / brago / tbw). Card text read 2026-12-06 via the oracle dump
# / card_lookup. Reskins go under the name the list prints (delay_lab checks names against the
# parsed deck): Wild Rose Rebellion = Counterspell, Shadowbringers = Dovin's Veto. Hand-judged exclusions: Rule of Law / Deafening Silence /
# Damping Sphere / Thorn / Charitable Levy / Paladin Class (spell-count and tax statics, not
# Revoker-class stoppers; same footing as Magda's Thorn), Calamity's Wake / Mandate of Peace /
# Apostle's Blessing / Restoration Magic / Surge / Veils / Ephemerate / Greaves (protect-own),
# Bronzebeak Foragers / Fiend Hunter (never hard-cast in Dack: they arrive off its ETB),
# Narset (draw lock, not a combo answer).
DACK_ANS = {
    "Swords to Plowshares": ({"R", "P"}, 1, {"ios"}), "Path to Exile": ({"R", "P"}, 1, {"ios"}),
    "Get Lost": ({"R", "P"}, 2, {"ios"}),
    "March of Otherworldly Light": ({"R", "P"}, 2, {"ios"}),   # X+W; pitch white cards
    "Unexpectedly Absent": ({"R", "P"}, 2, {"ios"}),            # X=0 tuck to the top
    "Unexplained Absence": ({"R", "P"}, 4, {"ios"}),
    "Soul Partition": ({"R", "P"}, 2, {"ios"}),
    "Disenchant": ({"R", "P"}, 2, {"ios"}), "Abolish": ({"R", "P"}, 0, {"ios"}),  # pitch Plains
    "Heliod's Intervention": ({"R", "P"}, 3, {"ios"}),
    "Seal of Cleansing": ({"R", "P"}, 2, set()),
    "Touch the Spirit Realm": ({"R", "P"}, 2, {"ios"}),        # channel: exile to end step
    "Mana Tithe": ({"C"}, 1, {"ios"}), "Reprieve": ({"C"}, 2, {"ios"}),
    "Bilbo's Gambit": ({"C"}, 2, {"ios"}),                     # bounce the spell + gift lock
    "Warping Wail": ({"C"}, 2, {"ios"}),                       # sorcery counter / x-1 exile
    "Split Up": ({"P"}, 3, set()), "Day of Judgment": ({"P"}, 4, set()),
    "Vanquish the Horde": ({"P"}, 5, set()), "Grasp of Fate": ({"P"}, 3, set()),
    "Out of Time": ({"P"}, 3, set()),
    "Cursed Totem": ({"S"}, 2, set()), "Pithing Needle": ({"S"}, 1, set()),
    "Disruptor Flute": ({"S"}, 2, set()),
}
BRAGO_ANS = dict(UR_COUNTERS, **{
    "Wild Rose Rebellion": ({"C"}, 2, {"ios", "ublue"}),       # = Counterspell
    "Shadowbringers": ({"C"}, 2, {"ios", "ublue"}),            # = Dovin's Veto
    "Delay": ({"C"}, 2, {"ios", "ublue"}), "Negate": ({"C"}, 2, {"ios", "ublue"}),
    "Strix Serenade": ({"C"}, 1, {"ios", "ublue"}),
    "Swords to Plowshares": ({"R", "P"}, 1, {"ios"}), "Path to Exile": ({"R", "P"}, 1, {"ios"}),
    "Touch the Spirit Realm": ({"R", "P"}, 2, {"ios"}),
    "Supreme Verdict": ({"P"}, 4, set()), "Grasp of Fate": ({"P"}, 3, set()),
    "Skyclave Apparition": ({"P"}, 3, set()), "Reality Acid": ({"P"}, 3, set()),
    "Out of Time": ({"P"}, 3, set()), "Volatile Stormdrake": ({"P"}, 2, set()),
    "Aether Channeler": ({"P"}, 3, set()),                     # bounce mode
    "Cursed Totem": ({"S"}, 2, set()),
})
for _k in ("Lightning Bolt", "Abrade", "Snapback", "Run Away Together", "Mogg Salvage",
           "Counterspell"):                                     # red / listed as its reskin
    BRAGO_ANS.pop(_k, None)
TBW_ANS = {
    "Abrupt Decay": ({"R", "P"}, 2, {"ios"}), "Assassin's Trophy": ({"R", "P"}, 2, {"ios"}),
    "Fatal Push": ({"R", "P"}, 1, {"ios"}), "Vendetta": ({"R", "P"}, 1, {"ios"}),
    "Duress": ({"P"}, 1, set()), "Immoral Bargain": ({"P"}, 3, set()),
    "Culling Ritual": ({"P"}, 4, set()), "Manglehorn": ({"P"}, 3, set()),
}
CANDS.update({
    # one-card kill: a 6-MV creature spell (counterable), then a trigger chain. Shields:
    # Mana Tithe, Reprieve, Bilbo's Gambit (gift: no more spells), Calamity's Wake cast first
    # (no noncreature spells), Rule of Law / Deafening Silence; recast at 8. ~ tuned Goblin.
    "dack": dict(name="Dack Fayden (BPS mono-W)", answers=DACK_ANS, protect=0.45, lab=bps),
    # 13 counters + Ephemerate + Greaves; the kill is a combat-damage trigger loop
    "brago": dict(name="Brago (BPS UW)", answers=BRAGO_ANS, protect=0.65, lab=bps),
    # Veil of Summer + Autumn's Veil + Duress; reanimation spells are counterable, the Hulk
    # pile is triggers/abilities, TBW recurs as an artifact
    "tbw": dict(name="Tom, Bert & William (BPS BG)", answers=TBW_ANS, protect=0.30, lab=bps),
})
# 2026-12-06 follow-up: owned upgrades on the full TBW / Goblin lists. Answers drop the cut
# cards; protect priors drop with the cut shields (hand-judged): TBW-max loses Autumn's Veil,
# Goblin-gc loses Conqueror's Flail, Goblin-max also Undying Evil + Long Goodbye.
_drop = lambda d, *ks: {k: v for k, v in d.items() if k not in ks}
CANDS.update({
    "tbw_owned_gc": dict(name="TBW + owned GCs", answers=_drop(TBW_ANS, "Duress"),
                         protect=0.30, lab=bps),
    "tbw_owned_max": dict(name="TBW + owned max",
                          answers=_drop(TBW_ANS, "Duress", "Immoral Bargain", "Culling Ritual"),
                          protect=0.25, lab=bps),
    # REB -> Pyroblast (owned spare; same blue-only counter), so Magda keeps the one REB
    "goblin_owned_gc": dict(name="Goblin + owned GCs",
                            answers=dict(_drop(GOBLIN_TUNED_ANS, "Thrum of the Vestige",
                                               "Red Elemental Blast"),
                                         Pyroblast=({"C"}, 1, {"ios"})),
                            protect=0.40, lab=bps),
    "goblin_owned_max": dict(name="Goblin + owned max",
                             answers=_drop(GOBLIN_TUNED_ANS, "Thrum of the Vestige",
                                           "Ricochet Trap", "Long Goodbye"),
                             protect=0.35, lab=bps),
})
FETCH_MODE = "off"          # off | floor | bank   (set by --fetch)
FETCH_BANK = 60.0           # --fetch bank: flat P(spare fetch) when the pilot banks Treasures
TAX_SCALE = 0.0             # --tax-scale: 0 = off, 1 = lock_lab's judged tau for Thorn / Statue
PROTECT_SWEEP = [0.0, 0.15, 0.30, 0.45]


def fetch_spec(key, index, aliases, trials):
    """delay_lab fetch spec for a Magda candidate, or None (FETCH_MODE off / not a Magda list)."""
    if FETCH_MODE == "off" or lab_for(key) is not hob:
        return None
    lk = CANDS[key].get("lab_key", key)
    if FETCH_MODE == "bank":
        p = {K: FETCH_BANK for K in hob.FETCH_TURNS}
    else:
        p = hob.fetch_availability(lk, index, aliases, trials)
    return {"p": p, "answers": FETCHABLE}


def tax_curve(key, index, aliases, trials):
    """(grid, tau) mana-tax by turn from lock_lab for this list, scaled by TAX_SCALE; or None."""
    if TAX_SCALE <= 0:
        return None
    ll = _load("lock_lab")
    path, _c = lab_for(key).DECKS[CANDS[key].get("lab_key", key)]
    lib, _ = ll.core.load_parsed(path, index, aliases, warn=False)
    pkg = ll.inventory(lib)
    if not pkg[ll.MANATAX]:
        return None
    _hl, tau, _on = ll.measure(lib, pkg, min(trials, 8000), random.Random(ll.SEED))
    return (ll.GRID, [TAX_SCALE * tau[t] for t in ll.GRID])


def lab_for(key):
    """The clock lab that owns a candidate: hob_clock_lab (Magda) unless CANDS names one."""
    return CANDS[key].get("lab", hob)


def harvest(key, index, aliases, trials):
    """Goldfish table/decap CDFs from the candidate's clock lab, in pod_gauntlet's clock-row shape."""
    lab = lab_for(key)
    res, _n, _why = lab.run(CANDS[key].get("lab_key", key), index, aliases, trials)
    grid = list(range(1, lab.TURNS + 1))
    table = slc.cum(res, 1, grid)
    decap = slc.cum(res, 0, grid)
    return dict(name=CANDS[key]["name"], grid=grid,
                table=[table[t] for t in grid], decap=[decap[t] for t in grid],
                med=(slc.median(res, 0), slc.median(res, 1)),
                never=(100 - decap[lab.TURNS], 100 - table[lab.TURNS]))


def measure_interact(key, index, aliases, trials):
    """delay_lab drawn composed P(disrupt their T6/T7) across the Abolisher a-grid."""
    path, _cmdr = lab_for(key).DECKS[CANDS[key].get("lab_key", key)]
    lib, _ = slc.load_parsed(path, index, aliases, warn=False)
    spec = {"answers": CANDS[key]["answers"], "tutors": {}}
    dl.check_names(key, lib, spec)
    import contextlib
    import io
    with contextlib.redirect_stdout(io.StringIO()):
        fspec = fetch_spec(key, index, aliases, trials)
    with contextlib.redirect_stdout(io.StringIO()):
        comp = dl.simulate(key, lib, spec, trials, random.Random(dl.SEED), 0.5, fetch=fspec)
    return {k: [round(100.0 * comp[k][a][0] / trials, 1) for a in dl.A_SWEEP] for k in (6, 7)}


def field(cand_key, cand_clock):
    C = pg.merged_clocks()
    C[cand_key] = cand_clock
    slugs = [s for s in dl.ROSTER if s in C and s in pg.MEASURED] + [cand_key]
    tcdf = {s: pg.build_cdf(C[s]["grid"], C[s]["table"]) for s in slugs}
    defense = sm.defense_counts()
    defense[cand_key] = sum(1 for c, _cost, _t in CANDS[cand_key]["answers"].values()
                            if c & {"R", "P"})
    dura = {s: sm.durability(s, C, defense) for s in slugs}
    return C, slugs, tcdf, dura


def pod_rank(cand_key, C, slugs, tcdf, dura, trials, tax, t_grind, seed):
    notax, inter, appear = im.simulate(slugs, C, tcdf, dura, trials, tax, t_grind,
                                       random.Random(seed))
    w0 = {s: 100.0 * notax[s] / (appear[s] or 1) for s in slugs}
    w1 = {s: 100.0 * inter[s] / (appear[s] or 1) for s in slugs}
    return w0, w1


_ORIG_EFF = im.effective_close
STRESS = [(0.6, 1), (0.9, 1), (0.9, 2), (0.9, 3)]   # (TAX, turns lost per stop) — candidate only


def glass_effective_close(key, slip):
    """interaction_meta's effective_close, but each stop costs the CANDIDATE `slip` turns
    instead of 1 (Magda is a 2/1 engine: an answer = recast + rebuild Treasures, not one
    lost turn). Roster decks keep the stock 1-turn slip. slip=1 == the stock function."""
    def eff(slug, t_raw, others, prot, tax, rng):
        if slug != key or slip == 1 or tax <= 0.0:
            return _ORIG_EFF(slug, t_raw, others, prot, tax, rng)
        p, decay, t = prot.get(slug, 0.0), 1.0, t_raw
        while t <= pg.HORIZON:
            leak = 1.0
            for o in others:
                leak *= (1.0 - im.interact_at(o, t) * decay)
            if rng.random() < min(1.0, tax * (1.0 - leak) * (1.0 - p)):
                t += slip
                decay *= pg.ANSWER_DECAY
            else:
                return t
        return pg.HORIZON + 1
    return eff


def h2h(cand_key, opp, tcdf, dura, trials, tax, t_grind, rng):
    """2-seat race: candidate vs one roster deck. Returns (P(win) goldfish, P(win) taxed)."""
    pod = [cand_key, opp]
    w0 = w1 = 0.0
    for _ in range(trials):
        raw = {s: pg.sample_kill(tcdf[s], rng) for s in pod}
        ch = im._winners(raw, pod, dura, t_grind)
        w0 += (cand_key in ch) / len(ch)
        eff = {s: im.effective_close(s, raw[s], [o for o in pod if o != s], pg.PROTECT, tax, rng)
               for s in pod}
        ch = im._winners(eff, pod, dura, t_grind)
        w1 += (cand_key in ch) / len(ch)
    return 100.0 * w0 / trials, 100.0 * w1 / trials


def pod_measured(keys, index, aliases, lab_trials, trials, seed):
    """P(win) vs the user's REAL pod (pod_gauntlet MEASURED profile: Acererak / Ur-Dragon /
    Hidetsugu&Kairi / Henzie, observed-rotation weights). pod_gauntlet.simulate_vs per opponent:
    our decap clock vs their measured kill curve; their per-attempt answer rate (reduced by our
    PROTECT) costs us a reload turn; our measured delay_lab interaction disrupts their attempts.
    Roster decks are printed alongside for scale."""
    pg.set_profile(True)
    opps = pg.OPPONENTS
    wsum = sum(o["weight"] for o in opps.values())
    print(f"\n{'=' * 96}\nVS THE MEASURED POD (pod_gauntlet --measured model; decap clock; "
          f"trials={trials})")
    print("  " + "deck".ljust(28) + "".join(f"{o['name'][:14]:>16}" for o in opps.values())
          + f"{'weighted':>10}")

    def row(slug, name, F, tax=None):
        per = []
        for o in opps.values():
            w, _g = pg.simulate_vs(slug, F, o, None, trials, random.Random(seed), tax=tax)
            per.append(w)
        tot = sum(w * o["weight"] for w, o in zip(per, opps.values())) / wsum
        print("  " + name[:28].ljust(28) + "".join(f"{100 * w:15.0f}%" for w in per)
              + f"{100 * tot:9.0f}%")
        return tot
    for key in keys:
        clock = harvest(key, index, aliases, lab_trials)
        pg.MEASURED[key] = measure_interact(key, index, aliases, lab_trials)
        pg.PROTECT[key] = CANDS[key]["protect"]
        row(key, clock["name"] + "  *", pg.build_cdf(clock["grid"], clock["decap"]),
            tax=tax_curve(key, index, aliases, lab_trials))
    C = pg.merged_clocks()
    ref = []
    for s in dl.ROSTER:
        if s in C and s in pg.MEASURED:
            F = pg.build_cdf(C[s]["grid"], C[s]["decap"])
            ref.append((s, C[s]["name"], F))
    print("  " + "-" * 40 + " roster (top 4 by weighted)")
    scored = []
    import contextlib
    import io
    with contextlib.redirect_stdout(io.StringIO()):
        for s, n, F in ref:
            scored.append((row(s, n, F), s, n, F))
    for _t, s, n, F in sorted(scored, reverse=True)[:4]:
        row(s, n, F)
    pg.set_profile(False)


def main():
    global FETCH_MODE, FETCH_BANK, TAX_SCALE
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--pod", action="store_true",
                    help="only the vs-the-measured-pod table (pod_gauntlet.simulate_vs)")
    ap.add_argument("--lab-trials", type=int, default=20000, help="hob_clock_lab goldfish trials")
    ap.add_argument("--trials", type=int, default=40000, help="pod / h2h Monte-Carlo trials")
    ap.add_argument("--tax", type=float, default=im.TAX)
    ap.add_argument("--t-grind", type=int, default=sm.T_GRIND)
    ap.add_argument("--seed", type=int, default=SEED)
    ap.add_argument("--cands", default="magda_ext,magda_hybrid")
    ap.add_argument("--fetch", choices=["off", "floor", "bank"], default="off",
                    help="credit Magda-fetchable artifact answers (FETCHABLE): floor = measured "
                         "spare-fetch rate (hob_clock_lab.fetch_availability), bank = --fetch-bank")
    ap.add_argument("--fetch-bank", type=float, default=FETCH_BANK)
    ap.add_argument("--tax-scale", type=float, default=0.0,
                    help="vs-pod table: scale lock_lab's judged mana-tax (Thorn / Statue); 0 = off")
    args = ap.parse_args()
    FETCH_MODE, FETCH_BANK, TAX_SCALE = args.fetch, args.fetch_bank, args.tax_scale
    index = slc.ds.load_oracle_index()
    aliases = slc.ds.load_reskin_aliases()
    if args.pod:
        pod_measured(args.cands.split(","), index, aliases, args.lab_trials, args.trials, args.seed)
        return

    summary = {}
    for key in args.cands.split(","):
        clock = harvest(key, index, aliases, args.lab_trials)
        pg.MEASURED[key] = measure_interact(key, index, aliases, args.lab_trials)
        pg.PROTECT[key] = CANDS[key]["protect"]
        C, slugs, tcdf, dura = field(key, clock)
        w0, w1 = pod_rank(key, C, slugs, tcdf, dura, args.trials, args.tax, args.t_grind,
                          args.seed)
        r0 = sorted(slugs, key=lambda s: -w0[s])
        r1 = sorted(slugs, key=lambda s: -w1[s])
        name = clock["name"]
        print(f"\n{'=' * 96}\n{name.upper()} dropped into the roster field "
              f"({len(slugs) - 1} decks + candidate)   [TAX={args.tax} · T_grind={args.t_grind}"
              f" · trials={args.trials}]")
        print(f"  goldfish clock {clock['med'][0]} decap / {clock['med'][1]} table "
              f"(hob_clock_lab @{args.lab_trials}) · int(T6/T7, a=0) "
              f"{pg.MEASURED[key][6][0]:.0f}%/{pg.MEASURED[key][7][0]:.0f}% · prot "
              f"{pg.PROTECT[key]:.2f} · dura {dura[key]:.2f}")
        print(f"\n  {'#':>2} {'deck':26}{'table':>7}{'int7':>6}{'prot':>6}"
              f"{'RACE':>7}{'INTER':>7}{'Δ':>6}")
        for i, s in enumerate(r1, 1):
            mark = "  <== candidate" if s == key else ""
            print(f"  {i:>2} {C[s]['name'][:26]:26}{C[s]['med'][1]:>7}"
                  f"{im.interact_at(s, 7) * 100:>5.0f}%{pg.PROTECT.get(s, 0.0) * 100:>5.0f}%"
                  f"{w0[s]:>6.0f}%{w1[s]:>6.0f}%{w1[s] - w0[s]:>+6.0f}{mark}")
        print(f"\n  RACE rank #{r0.index(key) + 1} / INTER rank #{r1.index(key) + 1} of "
              f"{len(slugs)}  (random 4-seat pod: 25% = par)")

        # head-to-head
        rng = random.Random(args.seed + 1)
        rows = []
        for o in slugs:
            if o == key:
                continue
            a, b = h2h(key, o, tcdf, dura, args.trials // 4, args.tax, args.t_grind, rng)
            rows.append((o, a, b))
        rows.sort(key=lambda r: r[2])
        print(f"\n  HEAD-TO-HEAD — P({name} closes the table first), 2-seat race")
        print(f"  {'vs':26}{'their table':>12}{'RACE':>7}{'INTER':>7}")
        for o, a, b in rows:
            print(f"  {C[o]['name'][:26]:26}{C[o]['med'][1]:>12}{a:>6.0f}%{b:>6.0f}%")
        loses = [C[o]["name"] for o, _a, b in rows if b < 50]
        print(f"  favoured in {sum(1 for r in rows if r[2] >= 50)}/{len(rows)} matchups "
              f"(INTER); underdog vs: {', '.join(loses) or 'none'}")

        # PROTECT sweep (the one judgment prior on the candidate)
        sw = []
        for p in PROTECT_SWEEP:
            pg.PROTECT[key] = p
            _w0, w1p = pod_rank(key, C, slugs, tcdf, dura, args.trials, args.tax,
                                args.t_grind, args.seed)
            rk = sorted(slugs, key=lambda s: -w1p[s]).index(key) + 1
            sw.append((p, w1p[key], rk))
        pg.PROTECT[key] = CANDS[key]["protect"]
        print("\n  PROTECT sweep (INTER P(win), rank):  " + "   ".join(
            f"prot {p:.2f} -> {w:.0f}% #{rk}" for p, w, rk in sw))

        # GLASS-COMMANDER stress: harsher tax + each answer costs the candidate 2-3 turns
        st = []
        for tax, slip in STRESS:
            im.effective_close = glass_effective_close(key, slip)
            try:
                _w0, w1s = pod_rank(key, C, slugs, tcdf, dura, args.trials, tax,
                                    args.t_grind, args.seed)
            finally:
                im.effective_close = _ORIG_EFF
            rk = sorted(slugs, key=lambda s: -w1s[s])
            st.append((tax, slip, w1s[key], rk.index(key) + 1, C[rk[0 if rk[0] != key else 1]]["name"],
                       w1s[rk[0 if rk[0] != key else 1]]))
        print("  GLASS stress (TAX, turns lost per answer -> candidate P(win), rank; best roster deck):")
        for tax, slip, w, rk, bn, bw in st:
            print(f"    TAX {tax:.1f} slip {slip}:  {w:>4.0f}%  #{rk}    (best roster: {bn} {bw:.0f}%)")
        summary[key] = (name, clock["med"], w0[key], w1[key], r0.index(key) + 1,
                        r1.index(key) + 1, len(slugs))

    print(f"\n{'=' * 96}\nSUMMARY")
    for _k, (name, med, a, b, ra, rb, n) in summary.items():
        print(f"  {name:16} {med[0]}/{med[1]}   RACE {a:.0f}% (#{ra}/{n})   "
              f"INTER {b:.0f}% (#{rb}/{n})")


if __name__ == "__main__":
    main()

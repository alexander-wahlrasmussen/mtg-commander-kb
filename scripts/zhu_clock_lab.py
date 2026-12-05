#!/usr/bin/env python3
"""zhu_clock_lab.py — Eldrazi Stampede Chaos v2 (Zhulodok, Void Gorger) KILL-TURN goldfish.

The 2026-08-08 rebuild: Maelstrom Wanderer (Temur cascade-adjacent ramp) became a
100% colorless Eldrazi deck around Zhulodok. This lab replaces esc_clock_lab.py
(kept as a historical artifact pinned to the archived Wanderer list).

KILL SHAPE (find_combos 2026-08-08 + commander text): combat overwhelm. The deck
has ONE incidental 2-card infinite (Basalt Monolith + Forsaken Monument = infinite
{C}) with no damage outlet in the 99 — it accelerates the same combat kill, so it
is NOT modelled as a separate line. No Thoracle/loop finish exists. Two clocks:

  DECAP (focus)   Titans focus-fire one opponent. A single matured titan swings
                  7-13; two titans decap in 1-2 swings.
  TABLE           Sequential focus-fire + the each-opponent chip (Glaring
                  Fleshraker pings, Ugin SD +2, Summon: Bahamut's Mega Flare =
                  total MV of other permanents to EACH opponent 3 turns after
                  cast — in a board of MV 7-13 permanents that chapter is
                  frequently table-lethal on its own).

Oracle facts encoded (card_lookup.py 2026-08-08 — every card below read this session):
  * Zhulodok {5}{C} 7/4: colorless spells cast FROM HAND with MV>=7 gain
    "Cascade, cascade." Cascade: exile from top until a nonland with LESSER MV;
    may cast it free. Cascade hits are cast from exile -> they do NOT re-cascade.
  * Payload = 26 colorless MV>=7 spells (titans, Ugins, All Is Dust, etc.).
  * It That Heralds the End: colorless MV>=7 spells cost {1} less; Urza's
    Incubator (Eldrazi named): Eldrazi creature spells {2} less; Conduit of
    Ruin: first creature spell each turn {2} less + cast-trigger tutors a 7+
    colorless creature TO TOP (the model moves the real card; a later cascade
    can legally skip past it — captured faithfully by scanning the real library).
  * Kozilek Butcher: cast -> draw 4. Kozilek GD: cast -> refill to 7.
  * Sandstone Oracle: ETB draw up to opponent-hand diff (flat 2 here — mild
    optimism early, mild pessimism late). Coveted Jewel: ETB draw 3.
  * The One Ring: escalating upkeep draw, modelled flat 2/turn from the turn
    after cast (real curve is 1,2,3.. with life loss ignored — goldfish).
  * Glaring Fleshraker: 1 damage to EACH opponent per colorless creature ETB
    (cast or cascade hit). Spawn tokens ignored (mana + Bahamut MV undercount).
  * Ugin, the Spirit Dragon (+2): 3 focus damage per turn once down.
    Ugin, Eye of the Storms (+2): draw 1 per turn once down (its cast-trigger
    exile is opponent-facing — omitted).
  * Summon: Bahamut (Saga, 9/9 flier): III draw 2 (T+2), IV Mega Flare (T+3) =
    total MV of OTHER permanents you control to each opponent. Modelled from a
    running MV sum of nonland deploys incl. rocks/commander, excl. Bahamut.
  * Haste: Lightning Greaves / Swiftfoot Boots / Crashing Drawbridge on the
    battlefield let this turn's deploys attack immediately (Greaves is
    single-creature in reality — usually one bomb lands per turn; optimism noted).

OPTIMISTIC: unblocked damage; Greaves-as-global-haste; flat One Ring/Oracle draw.
OMITTED (all pessimistic): Eldrazi Temple / Ancient Tomb / Temple of the False
God / Shrine of the Forsaken Gods / Ugin's Labyrinth / Crystal Vein extra {C}
(the Goldfish scaffold counts every land as 1 — SIX lands here tap for 2, so the
real curve is a shade FASTER); Eye of Ugin's -2 and both land-tutors (Sanctum of
Ugin, Expedition Map); Emrakul PE's card-type discount; annihilator resource
stripping; the Basalt+Monument infinite; commander damage (Zhulodok 7 power =
3-swing 21 rule); Scroll Rack / Mikokoro / Bonders' Enclave micro-draw;
Strionic/Lithoform cascade copies. Trust shape and front edge, not decimals.

Data: collection/oracle-cards.json   ·   Writeup: decks/Eldrazi_Stampede_Chaos_Summary.md
"""
import importlib.util
import random
from pathlib import Path

ROOT = Path(__file__).parent.parent
_spec = importlib.util.spec_from_file_location(
    "speed_lab_core", Path(__file__).parent / "speed_lab_core.py")
slc = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(slc)
ds = slc.ds

# --- spec ------------------------------------------------------------------
DECK = ROOT / "decks" / "eldrazi-stampede-chaos-20260808.txt"
SEED = 20260808
TURNS = 14
SHOW = [5, 6, 7, 8, 9, 10, 12, 14]

# name -> (cost, mana_output). Same-turn tap + Mana Vault untap tax ignored —
# the documented optimism every lab shares. Worn Powerstone's tapped ETB ignored.
ROCKS = {
    "Sol Ring": (1, 2), "Mana Vault": (1, 3), "Mind Stone": (2, 1),
    "Thought Vessel": (2, 1), "Everflowing Chalice": (2, 1),   # X=1 typical line
    "Worn Powerstone": (3, 2), "Basalt Monolith": (3, 3), "Palladium Myr": (3, 2),
    "Hedron Archive": (4, 2), "Thran Dynamo": (4, 3), "Gilded Lotus": (5, 3),
    "The Mightstone and Weakstone": (5, 2),
}
# land-fetchers, modelled cast+crack as one payment (conservative)
RAMP = {"Wayfarer's Bauble": (3, 1), "Solemn Simulacrum": (4, 1), "Burnished Hart": (6, 2)}

HASTE = ("Lightning Greaves", "Swiftfoot Boots", "Crashing Drawbridge")
COMMANDER = "Zhulodok, Void Gorger"


# --- bespoke kill model -----------------------------------------------------
class Trial:
    """One goldfish game. Combat focus-fire + each-opponent chip lines."""

    def __init__(self, library, rng, powmap):
        self.g = slc.Goldfish(library, rng, rocks=ROCKS)
        self.tbl = slc.Table()
        self.pw = powmap
        self.zhulodok = False
        self.board = 0            # matured attacking power
        self.new_pow = 0          # deployed this turn (sick unless haste engine)
        self.haste = False
        self.fleshraker = False
        self.ugin_sd = False      # Spirit Dragon down -> +3 focus/turn
        self.ugin_eots = False    # Eye of the Storms down -> +1 draw/turn
        self.one_ring_turn = None
        self.mv_sum = 0           # MV of nonland permanents (Bahamut Mega Flare)
        self.bahamut_cast = None  # turn Summon: Bahamut was cast
        self.heralds = False      # It That Heralds the End (payload -1)
        self.incubator = False    # Urza's Incubator on Eldrazi (creatures -2)
        self.conduit_out = False  # Conduit of Ruin (first creature -2)

    # -- helpers ------------------------------------------------------------
    def _deploy_creature(self, name, rec):
        p = self.pw.get(name.lower(), 0)
        self.new_pow += p
        self.mv_sum += rec["cmc"]
        if self.fleshraker:
            self.tbl.hit_all(1, self.T)

    def _payload_cost(self, rec):
        c = rec["cmc"]
        if self.heralds:
            c -= 1
        if "creature" in rec["type_line"].lower():
            if self.incubator and "Eldrazi" in rec["type_line"]:
                c -= 2
            if self.conduit_out and not self.cast_creature_this_turn:
                c -= 2                             # Conduit of Ruin static
        return max(1, c)

    def _cascade_hit(self, ceiling):
        """Scan the REAL library top for the first nonland with MV < ceiling and
        resolve it (free cast from exile — no re-cascade)."""
        g = self.g
        while g.ptr < len(g.deck):
            nm, rec = g.deck[g.ptr]; g.ptr += 1
            if ds.is_land(rec) or rec["cmc"] >= ceiling:
                continue          # skipped cards go to the bottom — model: just pass
            if nm in ROCKS:
                g.rock_out += ROCKS[nm][1]
                g.avail += ROCKS[nm][1]
                self.mv_sum += rec["cmc"]
            elif "creature" in rec["type_line"].lower():
                self._deploy_creature(nm, rec)
                if nm == "Glaring Fleshraker":
                    self.fleshraker = True
            elif nm == "The One Ring" and self.one_ring_turn is None:
                self.one_ring_turn = self.T
                self.mv_sum += 4
            return
        return

    def _cast_payload(self, i):
        """Cast hand index i (an MV>=7 colorless spell) with reductions + cascades."""
        g = self.g
        nm, rec = g.hand[i]
        cost = self._payload_cost(rec)
        if g.avail < cost:
            return False
        g.hand.pop(i)
        g.avail -= cost
        is_cre = "creature" in rec["type_line"].lower()
        if is_cre:
            self.cast_creature_this_turn = True
        # cast triggers (verified card text)
        if nm == "Kozilek, Butcher of Truth":
            g.draw(4)
        elif nm == "Kozilek, the Great Distortion":
            g.draw(max(0, 7 - len(g.hand)))
        elif nm == "Sandstone Oracle":
            g.draw(2)
        elif nm == "Ugin, the Spirit Dragon":
            self.ugin_sd = True
        elif nm == "Ugin, Eye of the Storms":
            self.ugin_eots = True
        elif nm == "Summon: Bahamut":
            self.bahamut_cast = self.T
            # counts as a creature on board too (9/9 flier)
        if is_cre or nm == "Summon: Bahamut":
            self._deploy_creature(nm, rec)
            if nm == "Summon: Bahamut":
                self.mv_sum -= rec["cmc"]     # Mega Flare counts OTHER permanents
        else:
            self.mv_sum += rec["cmc"]
        # Zhulodok: cascade, cascade (hits resolve before the spell — order-neutral here)
        if self.zhulodok:
            self._cascade_hit(rec["cmc"])
            self._cascade_hit(rec["cmc"])
        return True

    # -- one turn ------------------------------------------------------------
    def turn(self, T):
        self.T = T
        g = self.g
        self.cast_creature_this_turn = False
        # mature yesterday's deploys
        self.board += self.new_pow
        self.new_pow = 0
        g.begin_turn(T)
        g.deploy_rocks()
        # upkeep-ish engines
        if self.one_ring_turn is not None and T > self.one_ring_turn:
            g.draw(2)
        if self.ugin_eots:
            g.draw(1)
        if self.bahamut_cast is not None:
            if T == self.bahamut_cast + 2:
                g.draw(2)                        # chapter III
            elif T == self.bahamut_cast + 3:
                self.tbl.hit_all(self.mv_sum, T)  # IV — Mega Flare
                self.bahamut_cast = None
        # commander first — he IS the engine
        if not self.zhulodok and g.avail >= 6:
            g.avail -= 6
            self.zhulodok = True
            self.mv_sum += 6
            self._deploy_creature(COMMANDER, {"cmc": 0, "type_line": "creature"})
            self.mv_sum -= 0
        # Conduit of Ruin before generic payload (tutors next bomb to top)
        ci = g.in_hand("Conduit of Ruin")
        if ci is not None and g.avail >= 4:      # 6 -2 (its own first-creature static)
            nm, rec = g.hand[ci]
            g.hand.pop(ci); g.avail -= 4
            self.cast_creature_this_turn = True
            self.conduit_out = True
            self._deploy_creature(nm, rec)
            big = max((j for j in range(g.ptr, len(g.deck))
                       if g.deck[j][1]["cmc"] >= 7
                       and "creature" in g.deck[j][1]["type_line"].lower()),
                      key=lambda j: g.deck[j][1]["cmc"], default=None)
            if big is not None:                  # move the real card to top
                g.deck[g.ptr], g.deck[big] = g.deck[big], g.deck[g.ptr]
        # payload: biggest affordable first, repeat while mana lasts
        while True:
            cands = sorted(((i, r["cmc"]) for i, (nm, r) in enumerate(g.hand)
                            if r["cmc"] >= 7 and not ds.is_land(r)),
                           key=lambda x: -x[1])
            for i, _ in cands:
                if self._cast_payload(i):
                    break
            else:
                break
        # cheap engines with leftovers
        if not self.heralds and g.cast("It That Heralds the End", 2):
            self.heralds = True
            self.mv_sum += 2; self.new_pow += 2
        if not self.fleshraker and g.cast("Glaring Fleshraker", 3):
            self.fleshraker = True
            self.mv_sum += 3; self.new_pow += 2
        if not self.incubator and g.cast("Urza's Incubator", 3):
            self.incubator = True
            self.mv_sum += 3
        if not self.haste:
            for h in HASTE:
                if g.cast(h, 2):
                    self.haste = True
                    self.mv_sum += 2
                    break
        if self.one_ring_turn is None and g.cast("The One Ring", 4):
            self.one_ring_turn = T
            self.mv_sum += 4
        if g.cast("Coveted Jewel", 6):
            g.draw(3)
            g.rock_out += 3                       # taps for 3 (any one color)
            self.mv_sum += 6
        for rs, (cost, n) in RAMP.items():
            if g.cast(rs, cost):
                g.lands += n
                if rs == "Solemn Simulacrum":
                    self.mv_sum += 4             # stays; Bauble/Hart sac themselves
        # ---- attack: matured board (+ this turn's deploys if haste) ----------
        swing = self.board + (self.new_pow if self.haste else 0)
        if self.haste:
            self.board += self.new_pow
            self.new_pow = 0
        if swing > 0:
            self.tbl.hit_focus(swing, T)
        if self.ugin_sd:
            self.tbl.hit_focus(3, T)


def mode_clock(index, aliases, trials, deck=None):
    d = deck or DECK
    print(f"\n### CLOCK — Eldrazi Stampede v2 (Zhulodok) kill-turn goldfish   "
          f"trials={trials} seed={SEED}")
    print(f"  deck: {d.name}")
    rng = random.Random(SEED)
    library, commander = slc.load_parsed(d, index, aliases)
    names = [nm for nm, r in library if "creature" in r["type_line"].lower()]
    names.append(commander)
    raw = slc.load_powers(names)
    powmap = {k: (v if isinstance(v, int) else 0) for k, v in raw.items()}
    powmap[COMMANDER.lower()] = 7
    print(f"  library {len(library)} + commander {commander}")
    res = slc.run_goldfish(lambda: Trial(library, rng, powmap), trials, TURNS)
    slc.report_clock(res, SHOW, TURNS, trials)
    print("\n  Combat focus-fire + Fleshraker/Ugin/Bahamut chip. Decap and table"
          "\n  are different clocks; the Summary must cite both.")


if __name__ == "__main__":
    slc.run_cli(__doc__, {"clock": mode_clock}, default_trials=40000)

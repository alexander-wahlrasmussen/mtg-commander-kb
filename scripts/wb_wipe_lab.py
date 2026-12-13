#!/usr/bin/env python3
"""wb_wipe_lab.py — Zero-Sum Game under an early creature wipe: tutors vs draw, eager vs patient.

Question (2026-12-13, after two real games where an early creature sweep on
opponents' T4 knocked Zero-Sum out of the race): does the deck need more TUTORS
(the 2026-12-06 tutor-package proposal) or more CARD DRAW to refuel after a
wipe — and how much does the pilot's own fix (hold the creature loop halves
until the loop can go off) help?

Built on wb_clock_lab.Trial (same seed, same lists, same kill logic). Three
things are layered on top:

  WIPE   before our turn W, every creature we control dies: the creature loop
         halves (Bloodthirsty Conqueror, Vito, Enduring Tenacity, Defiant
         Bloodlord), igniters, dorks, tokens, payoffs, and Witherbloom (back to
         the command zone, +{2} tax). Non-creatures stay (Exquisite Blood,
         Sanguine Bond, Necropotence, Bitterblossom, rocks, outlets). Attack
         ignition is off the next turn (nothing survived to attack).
         "wipe T4" = the sweep lands on opponents' turns after OUR turn 4,
         i.e. before our turn 5 — the real 2026-12-12 games.
         PESSIMISTIC: the real sweep was 10 damage divided (Ur-Dragon), which
         kills only small creatures; this kills every creature. Graveyard
         recursion (Corpse Dance etc.) is not modelled.

  DRAW   card draw the base lab leaves out (it lists Night's Whisper / Black
         Market Connections / Skullclamp as unmodelled). Applied to EVERY list,
         so the comparison is fair. Oracle read 2026-12-13 via card_lookup.py:
           Night's Whisper   {1}{B} sorcery: draw 2, lose 2
           Read the Bones    {2}{B} sorcery: scry 2, draw 2, lose 2 (scry ignored)
           Harmonize         {2}{G}{G} sorcery: draw 3
           Phyrexian Arena   {1}{B}{B} enchantment: upkeep draw 1, lose 1
           Black Market Connections {2}{B} enchantment: first main phase,
                             Buy Information = draw 1, lose 2 (from next turn)
           Skullclamp        {1} equipment, equip {1}: equipped creature gets
                             +1/-1; when it dies draw 2 -> a 1/1 token dies on
                             equip: {1} = draw 2, repeatable
           Stinging Study    already in wb_clock_lab (draw 8, lose 8)
         Sorceries get Witherbloom's affinity on their generic part. Draw is
         cast only when a combo slot is missing and no tutor is in hand.

  HOLD   the patient pilot: a CREATURE loop half goes onto the battlefield only
         if the loop can close this turn (its partner is already down, or in
         hand and both are affordable now). Creature tutors that put a half
         straight onto the battlefield follow the same rule. Exquisite Blood /
         Sanguine Bond (non-creatures) are still played early. EAGER = the base
         lab's policy (deploy everything as soon as possible).

Not modelled: being flagged as the threat (the real reason the table aimed the
sweep at you); the HOLD pilot's smaller board would draw less attention, so its
real-game benefit is larger than this lab can show.

Usage:
    python scripts/wb_wipe_lab.py [--trials 20000]
"""
import argparse
import importlib.util
import random
from pathlib import Path

_spec = importlib.util.spec_from_file_location(
    "wb_clock_lab", Path(__file__).parent / "wb_clock_lab.py")
wb = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(wb)
slc = wb.slc

SHOW = [5, 6, 7, 8, 10, 12]
PKG_CUTS = ["Corpse Dance", "Hornet Queen", "Mirkwood Bats"]   # same as the proposal
LISTS = [
    ("current list", []),
    ("tutor pkg (Diabolic, Final Parting, Behold)",
     ["Diabolic Tutor", "Final Parting", "Behold the Beyond"]),
    ("owned draw (Arena, Harmonize, Read the Bones)",
     ["Phyrexian Arena", "Harmonize", "Read the Bones"]),
    ("draw + Stinging Study (Arena, Harmonize, Study)",
     ["Phyrexian Arena", "Harmonize", "Stinging Study"]),
]
TUTORS = {"Demonic Tutor", "Vampiric Tutor", "Diabolic Tutor", "Final Parting",
          "Beseech the Queen", "Increasing Ambition", "Dark Petition",
          "Diabolic Intent", "Behold the Beyond", "Tooth and Nail"} | wb.CREATURE_TUTORS
DRAW_SPELLS = [  # (name, generic, coloured, cards, life)
    ("Night's Whisper", 1, 1, 2, 2),
    ("Read the Bones", 2, 1, 2, 2),
    ("Harmonize", 2, 2, 3, 0),
]


class WipeTrial(wb.Trial):
    WIPE = None      # our turn number the sweep lands BEFORE
    HOLD = False
    CREATURES = frozenset()

    # ---- pilot ----
    def may_expose(self, nm):
        if not self.HOLD or nm not in wb.LOOP_CREATURES:
            return True
        g = self.g
        if nm in wb.BLOOD_HALF:
            mine, partner = wb.BLOOD_HALF, wb.VITO_HALF
        else:
            mine, partner = wb.VITO_HALF, wb.BLOOD_HALF
        if self.bf & set(partner):
            return True
        cost = mine[nm]
        return any(g.has(p) and g.avail >= cost + c for p, c in partner.items())

    # ---- the sweep ----
    def wipe(self):
        for n in [b for b in self.bf if b in self.CREATURES]:
            self.bf.discard(n)
            if n == "Tendershoot Dryad":
                self.token_rate -= 1
        self.bodies = self.tokens = 0
        self.dork_out = self.dork_new = self.elves = 0
        self.prev_creatures = 0
        if self.commander:
            self.commander = False
            self.cmd_tax += 2

    # ---- draw ----
    def turn(self, T):
        if self.WIPE == T:
            self.wipe()
        if "Phyrexian Arena" in self.bf and self.entered["Phyrexian Arena"] < T:
            self.g.draw(1)
            self.life -= 1
        if "Black Market Connections" in self.bf \
                and self.entered["Black Market Connections"] < T:
            self.g.draw(1)
            self.life -= 2
        super().turn(T)

    def ext_turn(self):
        if super().ext_turn():
            return True
        g = self.g
        if not (self.missing() and self.life > 10):
            return False
        if any(g.has(t) for t in TUTORS):
            return False                 # a tutor finds the piece; save the mana
        if "Skullclamp" in self.bf and self.tokens >= 1 and g.pay(1):
            self.tokens -= 1
            g.draw(2)
            return True
        for nm, gen, col, cards, life in DRAW_SPELLS:
            cost = col + gen - self.aff(gen)
            if g.has(nm) and g.avail >= cost and g.cast(nm, cost):
                self._note_is()
                g.draw(cards)
                self.life -= life
                return True
        for nm in ("Phyrexian Arena", "Black Market Connections", "Skullclamp"):
            c = 1 if nm == "Skullclamp" else 3
            if nm not in self.bf and g.has(nm) and g.avail >= c:
                self.deploy(nm, c)
                return True
        return False


def run(library, trials, wipe, hold):
    cls = type("T", (WipeTrial,), {"WIPE": wipe, "HOLD": hold})
    rng = random.Random(wb.SEED)
    out = []
    for _ in range(trials):
        tr = cls(library, rng)
        tr.flags = set(wb.FIXES)
        for T in range(1, wb.TURNS + 1):
            tr.turn(T)
            if tr.tbl.done:
                break
        out.append((tr.tbl.decap, tr.tbl.table))
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--trials", type=int, default=20000)
    a = ap.parse_args()
    index = wb.ds.load_oracle_index()
    aliases = wb.ds.load_reskin_aliases()
    base, _ = slc.load_parsed(wb.DECK, index, aliases, warn=False)
    names = {n for n, _ in base} | {n for _, adds in LISTS for n in adds}
    WipeTrial.CREATURES = frozenset(
        n for n in names if "Creature" in (index[n.lower()]["type_line"] or ""))

    print("=" * 78)
    print(f"WIPE LAB — Zero-Sum Game, % of games the whole table is dead by turn "
          f"({a.trials} trials, seed {wb.SEED}, paired)")
    print("=" * 78)
    for wipe, wlabel in ((None, "no wipe"), (5, "creature wipe on opponents' T4 "
                                                 "(before our T5)")):
        print(f"\n  {wlabel}")
        print("  " + " " * 52 + "".join(f"  T{t:<3d}" for t in SHOW) + "  median  never")
        for label, adds in LISTS:
            lib = slc.build_lib(base, index, PKG_CUTS[:len(adds)], adds) if adds else base
            for hold in (False, True):
                res = run(lib, a.trials, wipe, hold)
                cum = slc.cum(res, 1, SHOW)
                tag = f"{label} · {'HOLD' if hold else 'eager'}"
                print(f"  {tag:<52}" + "".join(f"{cum[t]:6.0f}" for t in SHOW)
                      + f"  {str(slc.median(res, 1)):>6}  {slc.never_pct(res, 1, a.trials):4.0f}%")


if __name__ == "__main__":
    main()

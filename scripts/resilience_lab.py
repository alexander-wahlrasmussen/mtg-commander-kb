#!/usr/bin/env python3
"""resilience_lab.py — how much does ONE piece of opponent interaction slow each candidate?

The goldfish clock labs (hob_clock_lab for Magda, bps_clock_lab for the Budget Pub Stomper
lists) assume nobody interacts. The roster/pod overlays then tax every deck with the SAME
generic "an answered kill costs a turn" rule, which can't tell a commander-dependent deck
from a redundant one. This lab re-runs each deck's OWN kill model under scripted
interaction, so the slowdown reflects that deck's redundancy and recovery:

  base     no interaction (the goldfish clock)
  cmdr1    the commander is removed ONCE, the first time it survives to our next turn
           (sorcery-speed removal on their turn); it returns to the command zone, +{2} tax
  cmdr2    the same, twice (removal-heavy table / kill-on-sight)
  combo1   our FIRST kill attempt is answered on the stack: the commander (if the line uses
           it) dies (+{2} tax), else the line's most expensive permanent dies; the turn's
           mana and the instants/sorceries used are spent. One answer, used perfectly.
  wipe6    a creature wipe on the opponents' turn 6 (all our creatures + tokens die, the
           commander goes home +{2}); artifacts/enchantments that aren't creatures stay.
  combo1+cmdr1   both (a two-answer table).

Same seeds, same lists, same kill logic as the source labs; only the scripted events differ,
so read the DELTA vs base per deck. HONESTY: an answer is always the right answer at the
right time (pessimistic for us), but our own protection (counters, Shore Up, REB) is NOT
spent to stop it (optimistic for the opponent's answer, i.e. pessimistic for protection-rich
decks: Sanar / Gray & Adira carry ~13 counters each, Magda ~3, Great Goblin ~2 -- see the
PROTECT column of the pod run for that side). Cards: no new card text encoded here.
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


hob = _load("hob_clock_lab")
bps = _load("bps_clock_lab")
slc = bps.slc

# PROTECTION — our cards that can stop the scripted answer: name -> (cost, P(it applies), kind).
# kind "counter" stops any answer that is a spell (removal, counter, wipe); "target" (hexproof /
# redirect) stops only a TARGETED answer (removal on the commander or a combo piece), never a
# wipe. P(applies) is a judgment prior on how often that card hits a typical answer: hard
# counters 1.0; soft/narrow counters lower (Mana Leak / Spell Pierce / Miscast / Dispel ~0.6,
# Spell Snare MV2 0.3, Minor Misstep MV<=1 0.2); REB/Pyroblast only vs a blue answer 0.3.
# Card text read 2026-11-28 (bps lists) / 2026-11-24 (Magda). Siren Stormtamer works from the
# battlefield. Strix Serenade (creature/artifact/PW spells only) can't stop removal: excluded.
PROTECT = {
    "Counterspell": (2, 1.0, "counter"), "Arcane Denial": (2, 1.0, "counter"),
    "Memory Lapse": (2, 1.0, "counter"), "Delay": (2, 1.0, "counter"),
    "Negate": (2, 0.9, "counter"), "An Offer You Can't Refuse": (1, 0.9, "counter"),
    "Muddle the Mixture": (2, 0.8, "counter"), "Mana Leak": (2, 0.7, "counter"),
    "Miscast": (1, 0.6, "counter"), "Spell Pierce": (1, 0.6, "counter"),
    "Dispel": (1, 0.6, "counter"), "Lose Focus": (2, 0.6, "counter"),
    "Daze": (0, 0.5, "counter"), "Spell Snare": (1, 0.3, "counter"),
    "Minor Misstep": (1, 0.2, "counter"), "Red Elemental Blast": (1, 0.3, "counter"),
    "Shore Up": (1, 0.6, "target"), "Siren Stormtamer": (1, 0.6, "target"),
    "Return the Favor": (3, 0.6, "target"), "Ricochet Trap": (4, 0.6, "target"),
    # tuned Great Goblin (text read 2026-11-28): Tibalt's Trickery is a hard counter (the
    # opponent gets a random free spell back -> 0.9); Untimely Malfunction / Imp's Mischief
    # redirect a single-target spell (or ability, Malfunction); Undying Evil returns a
    # destroyed/damaged creature (exile answers beat it -> 0.5).
    "Tibalt's Trickery": (2, 0.9, "counter"), "Untimely Malfunction": (2, 0.6, "target"),
    "Imp's Mischief": (2, 0.6, "target"), "Undying Evil": (1, 0.5, "target"),
    # Conqueror's Flail (battlefield, equip {2}): "As long as this Equipment is attached to a
    # creature, your opponents can't cast spells during your turn" -> stops the ON-STACK
    # combo answer (our turn) unless it is an ability; never their-turn removal or a wipe.
    # Not spent when used. In BOTH Goblin lists (model gap in the first resilience run).
    "Conqueror's Flail": (2, 0.8, "ownturn"),
    # 2026-12-06 Dack / Brago / Tom-Bert-William (text read via the oracle dump that day).
    # Dack: Mana Tithe is a {1} tax (0.5); Reprieve / Bilbo's Gambit bounce the answer to hand
    # (Gambit's gift also stops further spells); Calamity's Wake cast first stops every
    # noncreature answer that turn (Dack itself is a creature spell) -> counted as "counter"
    # (it only ever meets the on-stack answer: Dack never sits on the battlefield);
    # Apostle's Blessing / Restoration Magic / Surge of Salvation = protection / hexproof.
    "Mana Tithe": (1, 0.5, "counter"), "Reprieve": (2, 0.8, "counter"),
    "Bilbo's Gambit": (2, 0.9, "counter"), "Calamity's Wake": (2, 0.8, "counter"),
    "Apostle's Blessing": (2, 0.6, "target"), "Restoration Magic": (1, 0.6, "target"),
    "Surge of Salvation": (1, 0.6, "target"),
    # Brago: Ephemerate blinks the targeted creature; Greaves (battlefield) = shroud;
    # Wild Rose Rebellion = Counterspell, Shadowbringers = Dovin's Veto (noncreature only).
    "Ephemerate": (1, 0.8, "target"), "Lightning Greaves": (0, 0.9, "target"),
    "Wild Rose Rebellion": (2, 1.0, "counter"), "Shadowbringers": (2, 0.9, "counter"),
    "Dovin's Veto": (2, 0.9, "counter"),
    # TBW: the Veils stop blue/black answers only (hexproof from U/B, uncounterable)
    "Veil of Summer": (1, 0.5, "target"), "Autumn's Veil": (1, 0.5, "target"),
}


def protect(trial, mana, wipe, rng, ownturn=False):
    """Spend the cheapest protection card that applies; True if the answer is stopped.
    ownturn: the answer is cast during OUR turn (the on-stack combo answer)."""
    hand = [n for n, _ in trial.g.hand]
    bf = set(trial.bf)
    static = {"Siren Stormtamer", "Lightning Greaves"} | ({"Conqueror's Flail"} if ownturn else set())
    opts = sorted(((PROTECT[n][0], n) for n in set(hand) | (static & bf)
                   if n in PROTECT and (n in bf or PROTECT[n][2] != "ownturn")
                   and (not wipe or PROTECT[n][2] == "counter")))
    for cost, n in opts:
        if cost > mana:
            continue
        if rng.random() < PROTECT[n][1]:
            if n == "Conqueror's Flail":
                trial.g.avail = max(0, trial.g.avail - cost)    # equip; stays on the board
                return True
            if n in hand:
                trial.g.discard(n)
            else:
                trial.bf.pop(n) if isinstance(trial.bf, dict) else trial.bf.discard(n)
            trial.g.avail = max(0, trial.g.avail - cost)
            return True
        return False         # tried the best card and it didn't apply this time
    return False


def leftover(trial):
    return trial.g.avail + getattr(trial, "tre", 0)


SCEN = {
    "base": dict(),
    "cmdr1": dict(cmdr_kills=1),
    "cmdr2": dict(cmdr_kills=2),
    "combo1": dict(answers=1),
    "wipe6": dict(wipe=6),
    "combo1+cmdr1": dict(answers=1, cmdr_kills=1),
}


# ---------------------------------------------------------------- bps (Sanar/Goblin/Gray)
def bps_class(base):
    class R(base):
        CFG = {}
        PROT = True
        PRNG = None

        def __init__(self, *a):
            super().__init__(*a)
            self.tax = 0
            self.kills_left = self.CFG.get("cmdr_kills", 0)
            self.answers_left = self.CFG.get("answers", 0)
            self.last_plan = []

        def cmc(self, n):
            return super().cmc(n) + (self.tax if n == self.CMDR else 0)

        def _cmdr_home(self):
            self.bf.discard(self.CMDR); self.sick.discard(self.CMDR); self.tax += 2
            if hasattr(self, "prepared"):
                self.prepared = True     # Sanar "enters prepared" again when recast

        def turn(self, T):
            # opponents' turn T-1 happened just before our turn T
            if self.kills_left and self.CMDR in self.bf:
                self.kills_left -= 1
                if not (self.PROT and protect(self, leftover(self), False, self.PRNG)):
                    self._cmdr_home()
            if self.CFG.get("wipe") == T and not (self.PROT and protect(
                    self, leftover(self), True, self.PRNG)):
                for n in [b for b in self.bf if "Creature" in self.tl(b)]:
                    if n == self.CMDR:
                        self._cmdr_home()
                    else:
                        self.bf.discard(n); self.g.yard.append((n, self.rec[n])); self._yard(n)
            super().turn(T)

        # PATIENT PILOT (protected runs with an answer expected): go off only with the
        # cheapest reliable protection card's mana held back — the creator's stated play
        # pattern for both UR lists. Base / --no-protect runs are unchanged.
        def total(self):
            return super().total() - getattr(self, "_reserve", 0)

        def try_kill(self, T):
            self._reserve = 0
            if self.PROT and self.answers_left:
                costs = [PROTECT[n][0] for n in self.hand() if n in PROTECT and PROTECT[n][1] >= 0.6
                         and PROTECT[n][2] != "ownturn"]
                if "Conqueror's Flail" in self.bf:
                    costs.append(PROTECT["Conqueror's Flail"][0])
                self._reserve = min(costs) if costs else 0
            try:
                return super().try_kill(T)
            finally:
                self._reserve = 0

        def execute(self, plan):
            self.last_plan = list(plan)
            super().execute(plan)

        def finish(self, kind, label, T):
            if self.answers_left:
                self.answers_left -= 1
                if self.PROT and protect(self, leftover(self) + self.burst(), False, self.PRNG,
                                         ownturn=True):
                    return super().finish(kind, label, T)
                pieces = [p for p, _t in self.last_plan] or []
                if self.CMDR in pieces and self.CMDR in self.bf:
                    self._cmdr_home()
                else:
                    perms = [p for p in pieces if p in self.bf]
                    if perms:
                        p = max(perms, key=lambda x: self.rec[x]["cmc"])
                        self.bf.discard(p); self.g.yard.append((p, self.rec[p]))
                self.g.avail = 0; self.tre = 0
                return
            super().finish(kind, label, T)
    return R


def run_bps(key, cfg, index, aliases, trials):
    lib, rec = bps.load(key, index, aliases)
    cls = bps_class(bps.CLASSES[key]); cls.CFG = cfg
    cls.PROT = not NOPROT[0]; cls.PRNG = random.Random(bps.SEED + 7)
    rng = random.Random(bps.SEED)
    out = []
    for _ in range(trials):
        tr = cls(lib, rng, rec)
        for T in range(1, bps.TURNS + 1):
            tr.turn(T)
            if tr.tbl.done:
                break
        out.append((tr.tbl.decap, tr.tbl.table))
    return out


# ---------------------------------------------------------------- hob (Magda)
def hob_class(base):
    class R(base):
        CFG = {}
        PROT = True
        PRNG = None

        def __init__(self, *a):
            super().__init__(*a)
            self.CMD_COST = base.CMD_COST
            self.kills_left = self.CFG.get("cmdr_kills", 0)
            self.answers_left = self.CFG.get("answers", 0)

        def _cmdr_home(self):
            if self.CMDR in self.bf:
                del self.bf[self.CMDR]
            self.cmd_on = False
            self.CMD_COST += 2

        def turn(self, T):
            if self.kills_left and self.cmd_on and self.bf.get(self.CMDR, T) < T:
                self.kills_left -= 1
                if not (self.PROT and protect(self, leftover(self), False, self.PRNG)):
                    self._cmdr_home()
            if self.CFG.get("wipe") == T and not (self.PROT and protect(
                    self, leftover(self), True, self.PRNG)):
                for n in [b for b in self.bf if "Creature" in self.typeline.get(b, "")]:
                    if n == self.CMDR:
                        self._cmdr_home()
                    else:
                        del self.bf[n]
                self.tokens = []
            super().turn(T)

        def _answered(self):
            """True if the answer landed (the kill is stopped)."""
            self.answers_left -= 1
            if self.PROT and protect(self, leftover(self), False, self.PRNG, ownturn=True):
                return False
            self._cmdr_home()          # every Magda kill line runs through Magda
            self.tre = 0; self.g.avail = 0
            return True

        def combo(self, tag):
            if self.answers_left and self._answered():
                return
            super().combo(tag)

        def smaug_finish(self):
            if self.answers_left and self._answered():
                return False
            return super().smaug_finish()
    return R


def run_hob(key, cfg, index, aliases, trials):
    lib, powers, tl, cr = hob.load(key, index, aliases)
    cls = hob_class(hob.CLASSES[key]); cls.CFG = cfg
    cls.PROT = not NOPROT[0]; cls.PRNG = random.Random(hob.SEED + 7)
    rng = random.Random(hob.SEED)
    out = []
    for _ in range(trials):
        t = cls(lib, rng, powers)
        t.typeline, t.creature_names = tl, cr
        for T in range(1, hob.TURNS + 1):
            t.turn(T)
            if t.tbl.done:
                break
        out.append((t.tbl.decap, t.tbl.table))
    return out


NOPROT = [False]
DECKS = [("magda_hybrid", "Magda (hybrid)", run_hob), ("magda_ext", "Magda (ext $100)", run_hob),
         ("gray", "Gray & Adira", run_bps), ("sanar", "Sanar", run_bps),
         ("goblin", "Great Goblin", run_bps), ("goblin_tuned", "Great Goblin (tuned)", run_bps),
         ("dack", "Dack Fayden", run_bps), ("brago", "Brago", run_bps),
         ("tbw", "Tom, Bert & William", run_bps)]


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--trials", type=int, default=10000)
    ap.add_argument("--decks", default=",".join(k for k, _n, _f in DECKS))
    ap.add_argument("--no-protect", action="store_true",
                    help="our protection cards never fire (the bare-answer view)")
    args = ap.parse_args()
    NOPROT[0] = args.no_protect
    index = slc.ds.load_oracle_index()
    aliases = slc.ds.load_reskin_aliases()
    want = args.decks.split(",")
    grid = [5, 6, 7, 8, 9, 10, 12]
    print(f"\nTABLE-kill P(<=T) % and median, per scripted-interaction scenario  (trials={args.trials})")
    for key, name, fn in DECKS:
        if key not in want:
            continue
        print(f"\n  {name}")
        print("    " + "scenario".ljust(16) + "".join(f"  T{t:<3}" for t in grid) + "  median  never")
        base_med = None
        for sk, cfg in SCEN.items():
            res = fn(key, cfg, index, aliases, args.trials)
            c = slc.cum(res, 1, grid + [14])
            med = slc.median(res, 1)
            base_med = base_med or med
            print("    " + sk.ljust(16) + "".join(f"{c[t]:6.0f}" for t in grid) +
                  f"  {str(med):>6} {100 - c[14]:5.0f}%")


if __name__ == "__main__":
    main()

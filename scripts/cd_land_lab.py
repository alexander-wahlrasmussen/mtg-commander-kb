#!/usr/bin/env python3
"""cd_land_lab.py — land-base optimiser for Creative Destruction (Hearthhull), 2026-12-30.

Question: which lands should the deck run, given that a fetch is two landfalls, a land
sacrifice and a land in the graveyard, and that every land comes back?

Engine: cd_rebuild_lab's Trial, where lands are named objects. What that covers:
  * a fetch enters (landfall), is sacrificed (drain, Titania, Korvold), finds a real land
    that LEAVES the library (landfall); with nothing left to find it finds nothing
  * basics are shared with Harrow, Cultivate, Entish Restoration, Roiling Regrowth
  * Riveteers Overlook / Maestros Theater / Cabaretti Courtyard sacrifice themselves on
    ENTERING, so they trigger again on a mass return; other fetches come back tapped
  * coloured costs, tapped lands, conditional lands, Lotus Field, Urza's Saga, dredge
Not covered: what Boseiju, Bojuka Bog and Takenuma do for you as spells, life paid,
opponents' land hate, and mulligans for colours (hands are kept on land count).

Score = table-kill turn (15 = no kill by T14), averaged over the scenarios. Arms share
shuffles, so differences are paired: +/- is 1.96 standard errors of the difference.

Run:  python scripts/cd_land_lab.py --mode slots                 each land -> --probe
      python scripts/cd_land_lab.py --mode adds --cut "Command Beacon"
      python scripts/cd_land_lab.py --mode test --swap "A>B;C>D" --swap "A>B"
      python scripts/cd_land_lab.py --mode climb --rounds 4
"""
import argparse
import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
_s = importlib.util.spec_from_file_location("cd_rebuild_lab", ROOT / "scripts" / "cd_rebuild_lab.py")
lab = importlib.util.module_from_spec(_s)
import sys                                                      # noqa: E402
sys.modules["cd_rebuild_lab"] = lab                             # workers unpickle job() by name
sys.path.insert(0, str(ROOT / "scripts"))
_s.loader.exec_module(lab)
ds = lab.ds

DECK = "decks/considering/creative-destruction-collection-20261229.txt"
SCENS = ("blockers", "nocombat", "lifegain", "wipe")
# owned with a copy no current deck uses (moxfield_haves_2026-12-25)
POOL = ["Marsh Flats", "Misty Rainforest", "Polluted Delta", "Rocky Tar Pit", "Mountain Valley",
        "Evolving Wilds", "Terramorphic Expanse", "Escape Tunnel", "Vibrant Cityscape",
        "Hobbit Hole", "Twisted Landscape", "Forest", "Swamp", "Mountain",
        "Haunted Mire", "Festering Thicket", "Canyon Slough", "Sheltered Thicket",
        "Wooded Ridgeline", "Cinder Glade", "Smoldering Marsh", "Rootbound Crag",
        "Field of the Dead", "Dunes of the Dead", "Gods' Eye, Gate to the Reikai"]
BASICS = {"Forest", "Swamp", "Mountain"}


def swapped(base, pairs, index):
    lib = base[:]
    for cut, add in pairs:
        i = next(i for i, (n, _) in enumerate(lib) if n == cut)
        lib[i] = (add, lab.with_pips(add, index[add.lower()]))
    return lib


def measure(arms, trials, scens):
    """arms {label: lib} -> {label: per-game table turn, scenario by scenario}"""
    pw = lab.powers_of(list(arms.values()))
    res = lab.run([(la, s, lib, pw, True) for la, lib in arms.items() for s in scens], trials)
    return {la: [[r[1] or lab.TURNS + 1 for r in res[(la, s)]] for s in scens] for la in arms}


def versus(base, arm):
    """(turns faster, +/-, T8 points) of arm over base, paired by game."""
    d = [x - y for b, a in zip(base, arm) for x, y in zip(b, a)]
    m = sum(d) / len(d)
    sd = (sum((x - m) ** 2 for x in d) / len(d)) ** .5
    e = [100 * ((y <= 8) - (x <= 8)) for b, a in zip(base, arm) for x, y in zip(b, a)]
    return m, 1.96 * sd / len(d) ** .5, sum(e) / len(e)


def show(res, base="base"):
    rows = sorted(((versus(res[base], r), n) for n, r in res.items() if n != base), reverse=True)
    for (m, ci, p8), n in rows:
        print(f"    {n:62s}{m:+7.3f} +/-{ci:.3f} | {p8:+5.1f}")
    return rows


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--mode", choices=["slots", "adds", "test", "climb"], default="slots")
    ap.add_argument("--deck", default=DECK)
    ap.add_argument("--trials", type=int, default=4000, help="games per scenario")
    ap.add_argument("--scen", default=",".join(SCENS))
    ap.add_argument("--probe", default="Terramorphic Expanse", help="slots: the replacement")
    ap.add_argument("--cut", default="Command Beacon", help="adds: the land replaced")
    ap.add_argument("--pool", default="", help="semicolon list instead of the free lands")
    ap.add_argument("--swap", action="append", default=[], help='"Out>In;Out>In" (repeatable)')
    ap.add_argument("--keep", default="Boseiju, Who Endures;Bojuka Bog;Urza's Saga")
    ap.add_argument("--rounds", type=int, default=3)
    ap.add_argument("--seed", type=int, default=None)
    a = ap.parse_args()
    if a.seed:
        lab.SEED = a.seed
    index, aliases = ds.load_oracle_index(), ds.load_reskin_aliases()
    base = lab.load(a.deck, index, aliases)
    scens = a.scen.split(",")
    pool = [x for x in a.pool.split(";") if x] or POOL
    split = lambda t: [x.strip() for x in t.split(";") if x.strip()]
    lands = lambda lib: sorted({n for n, r in lib if ds.is_land(r)})
    print(f"  turns faster to kill the table (+ = better) | table by T8, points   "
          f"[{a.trials} games x {len(scens)} scenarios]")
    if a.mode == "slots":
        arms = {n: swapped(base, [(n, a.probe)], index) for n in lands(base)}
        show(measure({"base": base, **arms}, a.trials, scens))
    elif a.mode == "adds":
        have = {n for n, _ in base}
        arms = {n: swapped(base, [(a.cut, n)], index) for n in pool
                if n in BASICS or n not in have}
        show(measure({"base": base, **arms}, a.trials, scens))
    elif a.mode == "test":
        arms = {t: swapped(base, [tuple(x.split(">")) for x in split(t)], index) for t in a.swap}
        show(measure({"base": base, **arms}, a.trials, scens))
    else:
        keep, cur, log = set(split(a.keep)), base, []
        for k in range(a.rounds):
            have = {n for n, _ in cur}
            adds = [n for n in pool if n in BASICS or n not in have]
            cuts = [n for n in lands(cur) if n not in keep]
            # screen each side against a fixed partner, then cross the best of each
            r1 = measure({"base": cur, **{n: swapped(cur, [(n, "Wastes")], index) for n in cuts}},
                         a.trials, scens)
            out = [n for _, n in sorted(((versus(r1["base"], r1[n])[0], n) for n in cuts),
                                        reverse=True)[:5]]
            r2 = measure({"base": cur, **{n: swapped(cur, [(out[0], n)], index) for n in adds}},
                         a.trials, scens)
            inn = [n for _, n in sorted(((versus(r2["base"], r2[n])[0], n) for n in adds),
                                        reverse=True)[:5]]
            r3 = measure({"base": cur, **{f"{o}>{i}": swapped(cur, [(o, i)], index)
                                          for o in out for i in inn if o != i}},
                         a.trials, scens)
            print(f"  round {k + 1}: weakest {', '.join(out)} | best {', '.join(inn)}")
            (m, ci, p8), best = show(r3)[0]
            if m <= ci:
                print("  no swap beats the noise: stop")
                break
            cur, log = swapped(cur, [tuple(best.split(">"))], index), log + [best]
        lab.SEED += 1                                      # fresh games: the winner was picked
        print("  whole package on new shuffles:")
        show(measure({"base": base, ";".join(log) or "none": cur}, a.trials * 4, scens))


if __name__ == "__main__":
    main()

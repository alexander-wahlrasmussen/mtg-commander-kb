#!/usr/bin/env python3
"""protected_clock.py — the kill clock with mana kept up to protect the kill.

Every clock lab is a goldfish: it spends its last mana to win. At a real table you want a
counterspell or a redirect ready on that turn, so a 5-mana win is really a 7-mana win
(Based Deck Department, YouTube cdWDlzqrew8, 2026-12-30). This lab replays each deck's OWN
clock lab and reports the gap.

HOW. Each game is played twice from the same shuffle:
  1. goldfish: every mana is spendable. Its first lethal turn is K (one opponent dead).
  2. protected: identical until turn K, then R mana is kept unspent on K and every later
     turn until the game ends. Its kill turns are the PROTECTED clock for R = 1 and R = 2.
R = 2 is the headline, the price of most counterspells. Read it beside the goldfish clock:
the goldfish says when the deck can win, the protected clock says when it can win safely.

COVER: how often the deck has something to spend that mana on. At turn K, was a card from
PROTECT among the opening seven plus the natural draws, at a price of R or less?
  spell  it stops a counterspell aimed at the kill (counters, redirects, "can't be
         countered", "opponents can't cast spells")
  any    the same, or it saves the board from removal (SHIELD)

WHAT IT IS NOT. This is one gap between goldfish and reality, not the whole gap:
  * blockers, removal, wipes and opponents' own clocks are still absent;
  * it doesn't say what a counterspell costs you if you go for it unprotected
    (resilience_lab.py does, for the decks it covers);
  * holding R mana is assumed to be possible with lands and rocks. Treasures and rituals are
    never held, so a deck that wins off them keeps its lands open and loses little;
  * cover counts natural draws only (a floor: cantrips and tutors find more) and ignores
    colours, card conditions and discards (which flatter it).
Colours, blockers and so on are whatever each source lab models. Trust the delta.

  python scripts/protected_clock.py                       # all active decks, writes nothing
  python scripts/protected_clock.py --decks foreign_aid,collateral_damage
  python scripts/protected_clock.py --write               # refresh analysis/protected_clocks.json
Deck Doctor prints the stored result for each deck. Write-up: analysis/Protected_Clock_2026-12-30.md
"""
import argparse
import datetime
import importlib
import json
import os
import random
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT / "scripts") not in sys.path:
    sys.path.insert(0, str(ROOT / "scripts"))

import deck_registry  # noqa: E402

OUT = ROOT / "analysis" / "protected_clocks.json"
SEED = 20261230
HOLDS = (1, 2)
GRID = (4, 5, 6, 7, 8, 9, 10, 12)
NEVER = 99

# Card text read 2026-12-30 (local oracle data). Price = mana on OUR OWN turn.
# Free with a commander out (assumed by the kill turn): Fierce Guardianship, Deflecting Swat,
# Flawless Maneuver. Force of Negation is free only when it is NOT your turn, so it costs 3 here.
PROTECT = {
    # hard and soft counters
    "An Offer You Can't Refuse": 1, "Arcane Denial": 2, "Counterspell": 2, "Delay": 2,
    "Drown in the Loch": 2, "Fierce Guardianship": 0, "Force of Negation": 3, "Force of Will": 0,
    "Long River's Pull": 2, "Mana Drain": 2, "Mana Tithe": 1, "Muddle the Mixture": 2, "Negate": 2,
    "Pact of Negation": 0, "Pyroblast": 1, "Red Elemental Blast": 1, "Reprieve": 2,
    "Saruman's Trickery": 3, "Sink into Stupor": 3, "Spell Pierce": 1, "Stubborn Denial": 1,
    "Sublime Epiphany": 6, "Swan Song": 1, "Three Steps Ahead": 3, "Tibalt's Trickery": 2,
    "Unwind": 3, "Venser, Shaper Savant": 4, "Narset's Reversal": 2, "Bilbo's Gambit": 2,
    # redirects: a counterspell can be pointed at the redirect itself
    "Deflecting Swat": 0, "Imp's Mischief": 2, "Redirect Lightning": 1, "Return the Favor": 3,
    "Ricochet Trap": 1, "Untimely Malfunction": 2,
    # the kill can't be answered at all this turn
    "Veil of Summer": 1, "Overmaster": 1, "Mistrise Village": 2, "Calamity's Wake": 2,
    "Mandate of Peace": 2, "Grand Abolisher": 2, "Tidal Barracuda": 4, "Ranger-Captain of Eos": 3,
}
# Saves creatures or other permanents from removal; does nothing against a counterspell.
SHIELD = {
    "Heroic Intervention": 2, "Clever Concealment": 4, "Flawless Maneuver": 0, "Akroma's Will": 4,
    "Boros Charm": 2, "Galadriel's Dismissal": 1, "Guardian of Faith": 3, "Lazotep Plating": 2,
    "Selfless Spirit": 2, "Slip Out the Back": 1, "Surge of Salvation": 1, "Restoration Magic": 1,
    "Apostle's Blessing": 2, "Mithril Coat": 3, "Lightning Greaves": 2, "Swiftfoot Boots": 3,
    "Undying Evil": 1,
}


# ---------------------------------------------------------------------------- the mana hold
class Hold:
    """Shared switch the hooked labs read: from turn `start` on, keep `amount` unspent."""

    def __init__(self):
        self.start, self.amount = NEVER, 0

    def set(self, start, amount):
        self.start, self.amount = start, amount

    def __call__(self, T, mana):
        return max(0, min(self.amount, mana)) if T >= self.start else 0


HOLD = Hold()


def hook_goldfish(slc):
    """Hold mana inside speed_lab_core.Goldfish. Turns are counted per game, because a lab may
    pass begin_turn a different T (Genome does, to skip a draw)."""
    cls = slc.Goldfish
    if getattr(cls, "_hold_hooked", False):
        return
    orig = cls.begin_turn

    def begin_turn(self, T):
        played = orig(self, T)
        self._turns = getattr(self, "_turns", 0) + 1
        self.avail -= HOLD(self._turns, self.avail)
        return played

    cls.begin_turn, cls._hold_hooked = begin_turn, True


# ---------------------------------------------------------------------------- one game per lab
# make_<x>(lab, index, aliases) -> (decklist path, library, play(rng) -> (decap, table)).
def _play_trial(new, turns):
    def play(rng):
        t = new(rng)
        for T in range(1, turns + 1):
            t.turn(T)
            if t.tbl.done:
                break
        return t.tbl.decap, t.tbl.table
    return play


def make_gp(lab, index, aliases):
    lib, _ = lab.slc.load_parsed(lab.DECK, index, aliases)
    return lab.DECK, lib, lambda rng: lab.goldfish_kill(lib, rng, index)[:2]


def make_rs(lab, index, aliases):
    lib, cmd = lab.slc.load_parsed(lab.DECK, index, aliases)
    pw = lab._powmap(lib, cmd)
    return lab.DECK, lib, lambda rng: lab.goldfish_kill(lib, cmd, index, pw, rng)[:2]


def make_lor(lab, index, aliases):
    lib, _ = lab.slc.load_parsed(lab.DECK, index, aliases)
    return lab.DECK, lib, _play_trial(lambda rng: lab.Trial(lib, rng), lab.TURNS)


def make_wb(lab, index, aliases):
    lib, _ = lab.slc.load_parsed(lab.DECK, index, aliases)
    return lab.DECK, lib, lambda rng: lab.goldfish(lib, 1, rng)[0]


def make_cos(lab, index, aliases):
    lib, cmd = lab.slc.load_parsed(lab.DECK, index, aliases)
    pips = lab.load_black_pips([n for n, _ in lib] + [cmd])
    return lab.DECK, lib, lambda rng: lab.goldfish_kill(lib, index, pips, rng)[:2]


def make_bmf(lab, index, aliases):
    lib, cmd = lab.slc.load_parsed(lab.DECK, index, aliases)
    pw = lab._powmap(lib, cmd)
    return lab.DECK, lib, lambda rng: lab.goldfish_kill(lib, cmd, pw, rng)[:2]


def make_zhu(lab, index, aliases):
    lib, cmd = lab.slc.load_parsed(lab.DECK, index, aliases)
    raw = lab.slc.load_powers([n for n, r in lib if "creature" in r["type_line"].lower()] + [cmd])
    pw = {k: (v if isinstance(v, int) else 0) for k, v in raw.items()}
    pw[lab.COMMANDER.lower()] = 7
    return lab.DECK, lib, _play_trial(lambda rng: lab.Trial(lib, rng, pw), lab.TURNS)


def make_kfk(lab, index, aliases):
    lib, _ = lab.slc.load_parsed(lab.DECK, index, aliases)
    return lab.DECK, lib, _play_trial(lambda rng: lab.Trial(lib, rng, combo=True), lab.TURNS)


def make_cd(lab, index, aliases):
    path = ROOT / lab.LISTS[0]                     # the active list
    lib = lab.load(lab.LISTS[0], index, aliases)
    pw, untap = lab.powers_of([lib]), lab.Goldfish.untap

    def held(self, endless=False):                 # this lab has its own untap step: lands and
        untap(self, endless)                       # rocks only, so saved Treasures stay spendable
        self.turns = getattr(self, "turns", 0) + 1
        self.avail -= HOLD(self.turns, self.avail)
    lab.Goldfish.untap = held

    def play(rng):
        t = lab.Trial(lib, rng.getrandbits(48), pw, "gold")       # it seeds its own shuffle
        for T in range(1, lab.TURNS + 1):
            t.turn(T)
            if t.table:
                break
        return t.decap, t.table
    return path, lib, play


def make_mp(lab, index, aliases):
    lib, cmd = lab.slc.load_parsed(lab.DECK, index, aliases)
    return lab.DECK, lib, lambda rng: lab.goldfish_kill(lib, cmd, index, rng, use_combo=True)[:2]


def make_gd(lab, index, aliases):
    lib, cmd = lab.slc.load_parsed(lab.LIVE, index, aliases)
    pw = lab._powmap(lib, cmd)
    return lab.LIVE, lib, lambda rng: lab.goldfish_kill(
        lib, cmd, index, pw, rng, {"craterhoof": True, "kills": []})[:2]


def make_lw(lab, index, aliases):
    lib, cmd = lab.slc.load_parsed(lab.DECK, index, aliases)
    pw, rocks = lab._powmap(lib, cmd), lab.lcl.deck_rocks(lib)
    return lab.DECK, lib, lambda rng: lab.bestline_kill(lib, cmd, pw, rocks, rng)


def make_hob(lab, index, aliases, key="magda_hybrid_zhu"):
    lib, powers, tl, cr = lab.load(key, index, aliases)

    def new(rng):
        t = lab.CLASSES[key](lib, rng, powers)
        t.typeline, t.creature_names = tl, cr
        return t
    return lab.DECKS[key][0], lib, _play_trial(new, lab.TURNS)


def make_bps(lab, index, aliases, key):
    lib, rec = lab.load(key, index, aliases)
    return lab.DECKS[key][0], lib, _play_trial(lambda rng: lab.CLASSES[key](lib, rng, rec), lab.TURNS)


def make_dla(lab, index, aliases):
    _, libs = lab.load([lab.DECK])
    libs = lab.annotate(libs)
    lib, power = libs[0][1], lab.powers(libs)
    cfg = dict(block=0.0, wipe=0, spells=6, draws=4, sac=3, counter=False, recs=dict(lib))
    land_turn = lab.Game.land_turn                 # this lab plays its own land drop

    def held(self, T):
        played = land_turn(self, T)
        self.g.avail -= HOLD(T, self.g.avail)
        return played
    lab.Game.land_turn = held

    def play(rng):
        g = lab.Game(lib, rng, power, cfg)
        for T in range(1, lab.TURNS + 1):
            g.turn(T)
            if g.table:
                break
        return g.decap, g.table
    return lab.DECK, lib, play


def make_glarb(lab, index, aliases):
    lib, lands = lab.prep(lab.DECK, index, aliases)

    class Held(lab.Trial):
        def turn(self, T):                         # the lab sets avail from self.mana
            k = HOLD(T, self.mana)
            self.mana -= k
            try:
                return super().turn(T)
            finally:
                self.mana += k

    def play(rng):
        t = Held(lib, lands, rng)
        for T in range(1, lab.TURNS + 1):
            if t.turn(T):
                break
        return t.decap, t.table
    return lab.DECK, lib, play


def make_er(lab, index, aliases):
    lib, _, _ = lab.ds.parse_deck(lab.DECK, index, aliases)
    pw = lab.load_powers([n for n, _ in lib] + [lab.KIKI, lab.CELEBRANT, lab.SCOURGE, lab.RAZER,
                                                lab.MORAUG, "Avatar Roku"])
    lab.HOLD = HOLD
    return lab.DECK, lib, lambda rng: lab.kill_turns(lib, pw, rng)[:2]


def make_rc(lab, index, aliases):
    lib, _, _ = lab.ds.parse_deck(lab.DECK, index, aliases)
    pw = lab.load_powers([n for n, _ in lib] + [lab.KIKI])
    lab.HOLD = HOLD
    return lab.DECK, lib, lambda rng: lab.kill_turns(lib, pw, rng, False, with_lr=True)[:2]


def make_braids(lab, index, aliases):
    path = ROOT / lab.MEREN_DECK
    deck = []
    for line in path.read_text(encoding="utf-8").splitlines():
        q, _, n = line.strip().partition(" ")
        if q.isdigit():
            deck += [n] * int(q)
    vars(lab).update(COLOR=True, GOLDFISH=True, HATE=0, ANSWER=0)
    lab.LINES[id(deck)] = lab.lines_for(deck)
    lab.load_colors(deck)
    landdrop = lab.Game.landdrop

    def held(self):                                # "tapped" lands are the ones it can't spend
        tapped = landdrop(self)
        rocks = sum(p.fx["rock"] for p in self.bf if "rock" in p.fx)
        return tapped + HOLD(self.T, self.lands - tapped + rocks)
    lab.Game.landdrop = held

    def play(rng):
        g = lab.Game(deck, deck[-1], rng, {}, True)
        play.top = g.hand + g.lib[::-1]            # this lab shuffles for itself
        for T in range(1, lab.MAXT + 1):
            g.turn(T)
            if g.table:
                break
        return g.decap, g.table
    return path, [(n, None) for n in deck], play


ADAPTERS = {                                       # registry slug -> make(lab, index, aliases)
    "genome_project": make_gp, "radiation_sickness": make_rs, "replication_crisis": make_rc,
    "lorehold_spirits": make_lor, "exiles_return": make_er, "zero_sum_game": make_wb,
    "curse_of_the_scarab": make_cos, "bumbleflower": make_bmf, "eldrazi_stampede": make_zhu,
    "dark_lords_army": make_dla, "lightning_war": make_lw, "grand_design": make_gd,
    "croak_and_dagger": make_glarb, "forced_liquidation": make_kfk, "creative_destruction": make_cd,
    "mass_production": make_mp, "gold_standard": make_hob, "afterlife_insurance": make_braids,
    "foreign_aid": lambda *a: make_bps(*a, key="dack"),
    "collateral_damage": lambda *a: make_bps(*a, key="goblin_owned_gc"),
}


# ---------------------------------------------------------------------------- measuring
def price(names, table):
    """Cheapest protection among `names` (canonical, lowercase), or None."""
    return min((table[n] for n in names if n in table), default=None)


def median(turns):
    s = sorted(turns)
    return s[(len(s) - 1) // 2]                    # lower-middle, as in speed_lab_core.median


def replay(play, trials, seed=SEED, top=None, holds=HOLDS):
    """Play every game as a goldfish, then again holding each amount in `holds` from the first
    lethal turn. Returns ({hold: [(decap, table)]}, [cards seen by the goldfish decap])."""
    if min(holds) < 1:
        raise ValueError("holds must be 1 or more; 0 is the goldfish itself")
    runs, seen = {h: [] for h in (0,) + tuple(holds)}, []
    try:
        for i in range(trials):
            HOLD.set(NEVER, 0)
            d, t = play(random.Random(seed * 1_000_003 + i))
            base = (d or NEVER, t or NEVER)
            runs[0].append(base)
            seen.append(top()[:7 + base[0] - 1] if top and base[0] < NEVER else [])
            for h in holds:
                if base[0] == NEVER:                   # never lethal: nothing to protect
                    runs[h].append(base)
                    continue
                HOLD.set(base[0], h)
                d, t = play(random.Random(seed * 1_000_003 + i))
                if (d or NEVER) < base[0]:             # turns before K must replay exactly
                    raise RuntimeError(f"game {i}: held {h} mana but killed on T{d}, before the goldfish T{base[0]}")
                runs[h].append((d or NEVER, t or NEVER))
    finally:
        HOLD.set(NEVER, 0)
    return runs, seen


def summarise(runs, seen, spell, any_):
    n = len(runs[0])
    out = {}
    for h, res in runs.items():
        key = "goldfish" if not h else f"hold{h}"
        out[key] = {
            "median": [median([r[i] for r in res]) for i in (0, 1)],
            "decap": [round(100 * sum(r[0] <= T for r in res) / n) for T in GRID],
            "table": [round(100 * sum(r[1] <= T for r in res) / n) for T in GRID],
            "mean_delay": round(sum(min(r[0], 15) - min(b[0], 15) for r, b in zip(res, runs[0])) / n, 2),
        }
    kills = [s for s in seen if s]
    k = max(1, len(kills))
    cover = {}
    for lab, tab in (("spell", spell), ("any", any_)):
        p = [price(s, tab) for s in kills]
        cover[lab] = {"free": round(100 * sum(x == 0 for x in p) / k),
                      "le2": round(100 * sum(x is not None and x <= 2 for x in p) / k)}
    out["cover"] = cover
    return out


def measure(slug, trials, holds=HOLDS):
    """Run in its own process (see main): the hooks patch the imported lab."""
    mod, _ = deck_registry.DECKS[slug]["lab"]
    lab = importlib.import_module(mod)
    ds = getattr(lab, "ds", None) or getattr(getattr(lab, "slc", None), "ds", None)
    if ds is None:
        import deck_sim as ds
    index, aliases = ds.load_oracle_index(), ds.load_reskin_aliases()
    slc = getattr(lab, "slc", None)
    if slc is not None and hasattr(slc, "Goldfish"):
        hook_goldfish(slc)
    path, lib, play = ADAPTERS[slug](lab, index, aliases)
    canon = {n: aliases.get(n.lower(), n).split(" // ")[0].lower() for n, _ in lib}
    last = {}
    inner = ds.opening_hand

    def opening_hand(deck, rng):                   # remember the order the cards will be drawn in
        out = inner(deck, rng)
        last["top"] = [n for n, _ in deck[:7 + GRID[-1] + 4]]
        return out
    ds.opening_hand = opening_hand

    def top():
        return [canon.get(n, n.lower()) for n in (getattr(play, "top", None) or last["top"])]
    runs, seen = replay(play, trials, top=top, holds=holds)
    spell = {k.lower(): v for k, v in PROTECT.items()}
    any_ = {**{k.lower(): v for k, v in SHIELD.items()}, **spell}
    res = summarise(runs, seen, spell, any_)
    names = set(canon.values())
    res["cards"] = {"spell": sum(n in spell for n in names), "any": sum(n in any_ for n in names)}
    res["list"] = Path(path).name
    return res


def _worker(slug, trials):
    """One deck in a fresh interpreter with a fixed hash seed, so set order can't move a result."""
    p = subprocess.run([sys.executable, str(Path(__file__)), "--worker", slug, "--trials", str(trials)],
                       capture_output=True, text=True, encoding="utf-8", cwd=str(ROOT),
                       env={**os.environ, "PYTHONHASHSEED": "0", "PYTHONIOENCODING": "utf-8"})
    if p.returncode:
        raise SystemExit(f"{slug} failed:\n{p.stderr[-2000:]}")
    return json.loads(p.stdout.splitlines()[-1])


def turn(t):
    return f"T{t}" if t < NEVER else "never"


def stored(slug):
    """The saved result for one deck, or None."""
    try:
        return json.loads(OUT.read_text(encoding="utf-8"))["decks"].get(slug)
    except (OSError, ValueError, KeyError):
        return None


def line(res):
    """The one-line reading Deck Doctor prints."""
    g, h = res["goldfish"]["median"], res["hold2"]["median"]
    c = res["cover"]
    return (f"goldfish {turn(g[0])}/{turn(g[1])} -> protected {turn(h[0])}/{turn(h[1])} with 2 mana kept up; "
            f"has protection for a counterspell by then in {c['spell']['le2']}% of kills "
            f"({c['any']['le2']}% counting removal shields)")


def report(decks):
    print(f"\n{'':24}{'goldfish':>12}{'+1 mana':>12}{'+2 mana':>12}   {'kill by T7 (one opponent)':^27}"
          f"{'protection at the kill':>26}")
    print(f"{'deck':24}{'decap/table':>12}{'decap/table':>12}{'decap/table':>12}   {'gold':>7}{'+1':>9}{'+2':>9}  "
          f"{'cards':>8}{'spell':>8}{'any':>8}")
    i7 = GRID.index(7)
    for slug, r in decks.items():
        m = ["/".join(turn(x) for x in r[k]["median"]) for k in ("goldfish", "hold1", "hold2")]
        p = [r[k]["decap"][i7] for k in ("goldfish", "hold1", "hold2")]
        print(f"{slug:24}{m[0]:>12}{m[1]:>12}{m[2]:>12}   {p[0]:>6}%{p[1]:>8}%{p[2]:>8}%  "
              f"{r['cards']['spell']:>4}/{r['cards']['any']:<3}{r['cover']['spell']['le2']:>7}%{r['cover']['any']['le2']:>7}%")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--decks", default="", help="comma-separated registry slugs (default: all active decks)")
    ap.add_argument("--trials", type=int, default=3000)
    ap.add_argument("--jobs", type=int, default=max(1, min(10, (os.cpu_count() or 4) - 4)))
    ap.add_argument("--write", action="store_true", help=f"store the result in {OUT.relative_to(ROOT)}")
    ap.add_argument("--worker", help=argparse.SUPPRESS)              # one deck, JSON to stdout
    ap.add_argument("--holds", default="1,2", help=argparse.SUPPRESS)   # worker only (the tests starve a lab)
    a = ap.parse_args()
    for s in (sys.stdout, sys.stderr):
        if hasattr(s, "reconfigure"):
            s.reconfigure(encoding="utf-8", errors="replace")
    if a.worker:
        print(json.dumps(measure(a.worker, a.trials, tuple(map(int, a.holds.split(","))))))
        return
    slugs = [s for s in a.decks.split(",") if s] or list(deck_registry.DECKS)
    bad = [s for s in slugs if s not in ADAPTERS]
    if bad:
        raise SystemExit(f"no adapter for {', '.join(bad)} (add one to ADAPTERS)")
    with ThreadPoolExecutor(a.jobs) as ex:
        decks = dict(zip(slugs, ex.map(lambda s: _worker(s, a.trials), slugs)))
    report(decks)
    if a.write:
        old = json.loads(OUT.read_text(encoding="utf-8"))["decks"] if OUT.exists() else {}
        old.update({s: dict(r, trials=a.trials, date=datetime.date.today().isoformat()) for s, r in decks.items()})
        OUT.write_text(json.dumps({"grid": GRID, "seed": SEED, "decks": {
            s: old[s] for s in deck_registry.DECKS if s in old}}, indent=1) + "\n", encoding="utf-8")
        print(f"\nwrote {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()

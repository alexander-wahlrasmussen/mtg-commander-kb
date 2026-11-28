#!/usr/bin/env python3
"""magda_play_lab.py — PLAY-EXPERIENCE comparison of the two Magda builds kept on 2026-11-28:

  ext     decks/considering/dwarven-hoard-magda-external-20261128.txt   (Budget Pub Stomper $100)
  hybrid  decks/considering/dwarven-hoard-magda-hybrid-free-20261128.txt (ext shell + turbo speed)

User question: "which is simpler to play and which is more engaging?" This is NOT another clock
lab — it re-runs the same goldfish engines (hob_clock_lab.MagdaExt / MagdaHybrid, same seed) with
instrumentation and reports PILOT-LOAD and ENGAGEMENT proxies:

  SIMPLICITY  * kill execution: which finisher the pilot actually has to run once the loop is live,
                how many Magda fetches and cards it takes, and the rules gotchas on the way
              * decisions per game: library searches (each one = "know the combo map"), and
                decision-carrying cards cast (hand-judged table DECISION below, card text read
                2026-11-28)
              * kill-turn spread (a tight spread = a deck you can plan around)
  ENGAGEMENT  * line variety: Shannon entropy of (engine, finisher) over kills
              * interaction held on OPPONENTS' turns (instants / flash cards in hand, averaged over
                your turns before the kill) and table-facing permanents deployed
              * game length (turns of real play before the table dies)

The two lists share 90 of 100 cards; every difference comes from 10 swaps:
  ext only     Thorn of Amethyst, God-Pharaoh's Statue, Disruptor Flute, Dwarven Miner, Spine of
               Ish Sah, Unlicensed Hearse, Chiss-Goria, Gadrak, Prophetic Ravings, War Room
  hybrid only  Urza's Saga, Inventors' Fair, Goblin Engineer, Reckless Handling, Reckless Impulse,
               Rite of Flame, Arcane Signet, Firdoch Core, Roaming Throne, Grinding Station

Goldfish caveats (inherited): no opponents act, instants are never cast (so "held" = drawn and
kept), Thorn of Amethyst's tax on our OWN noncreature spells is NOT modelled (ext clock mildly
optimistic), stax effects on opponents are not modelled. The decision weights are hand-judged and
labelled as such; the counts are measured.
"""
import argparse
import importlib.util
import math
import random
import statistics as st
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).parent.parent
_spec = importlib.util.spec_from_file_location("hob_clock_lab", Path(__file__).parent / "hob_clock_lab.py")
hob = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(hob)
slc, ds = hob.slc, hob.ds

CONS = ROOT / "decks" / "considering"
BUILDS = {
    "ext": ("External $100", CONS / "dwarven-hoard-magda-external-20261128.txt", hob.MagdaExt),
    "hybrid": ("Hybrid (contention-free)", CONS / "dwarven-hoard-magda-hybrid-free-20261128.txt",
               hob.MagdaHybrid),
}
SEED = hob.SEED

# Decision-carrying cards: name -> (kind, why). Hand-judged from card text read 2026-11-28.
#   search  = choose from your library (needs the combo map; own turn)
#   read    = choose a name / target among OPPONENTS' cards (table read; often their turn)
#   seq     = sequencing / timing puzzle on your own turn
#   choose  = a one-off "as this enters, choose" (trivial once learned)
DECISION = {
    # --- hybrid-only
    "Urza's Saga":         ("search", "III: fetch a {0}/{1} artifact; II: when to make Constructs"),
    "Inventors' Fair":     ("search", "tutor once 3+ artifacts; when to cash the land in"),
    "Goblin Engineer":     ("search", "bin which artifact, then {R},T,sac to reanimate it"),
    "Reckless Handling":   ("search", "tutor an artifact, then RANDOM discard (can bin the piece)"),
    "Reckless Impulse":    ("seq", "two exiled cards playable until end of next turn"),
    "Rite of Flame":       ("seq", "ritual: only worth it the turn it completes something"),
    "Roaming Throne":      ("choose", "name Dwarf (doubles Magda's trigger)"),
    # --- ext-only
    "Disruptor Flute":     ("read", "flash, NAME a card: the highest-skill read in either list"),
    "Dwarven Miner":       ("read", "which nonbasic to kill, and when"),
    "Spine of Ish Sah":    ("read", "destroy target permanent (7 mana — when is it worth it)"),
    "Unlicensed Hearse":   ("read", "which graveyard, which two cards"),
    "Thorn of Amethyst":   ("seq", "taxes YOUR noncreature spells too: cast your rocks first"),
    "Chiss-Goria, Forge Tyrant": ("seq", "attack: cast an artifact from the top five this turn"),
    "Prophetic Ravings":   ("seq", "loot every turn: what to pitch"),
    "War Room":            ("seq", "{3},T, pay 1 life: draw — mana vs cards each turn"),
    # --- shared (count in both)
    "Pithing Needle":      ("read", "name a card"),
    "Blast Zone":          ("read", "choose X to wipe a mana value"),
    "Wild Magic Surge":    ("read", "kill a permanent, but they get a replacement"),
    "Zoyowa's Justice":    ("read", "tuck, but they discover"),
    "Return the Favor":    ("read", "spree: copy or redirect a spell/ability"),
    "Ricochet Trap":       ("read", "redirect a single-target spell"),
    "Flare of Duplication": ("read", "copy an instant/sorcery (often theirs)"),
    "Glóin, Dwarf Emissary": ("read", "goad which creature"),
    "Plundering Barbarian": ("read", "kill an artifact or take a Treasure"),
    "Sculpting Steel":     ("choose", "copy which artifact"),
    "Proteus Machine":     ("choose", "morph, choose Dwarf"),
    "Adaptive Automaton":  ("choose", "choose Dwarf"),
    "Metallic Mimic":      ("choose", "choose Dwarf"),
    "Bloodline Pretender": ("choose", "choose Dwarf"),
    "Mirror of the Forebears": ("choose", "choose Dwarf; {1}: copy a Dwarf"),
    "Clown Car":           ("seq", "choose X"),
    "Dermotaxi":           ("choose", "imprint which creature"),
    "Great Train Heist":   ("seq", "spree: extra combat / pump / Treasures"),
    "Gogo, Mysterious Mime": ("choose", "copy which creature"),
}
# cards live on opponents' turns (instant or flash) — measured "held" in hand
OPP_TURN = {"Lightning Bolt", "Galvanic Blast", "Abrade", "Zoyowa's Justice", "Stoke the Flames",
            "Bottle-Cap Blast", "Pyrokinesis", "Thunderclap", "Mogg Salvage", "Wild Magic Surge",
            "Return the Favor", "Ricochet Trap", "Red Elemental Blast", "Flare of Duplication",
            "Disruptor Flute", "High-Speed Hoverbike", "Great Train Heist"}
# permanents that act on the table (taxes / targeted hate) — measured when deployed
TABLE_PERMS = {"Thorn of Amethyst", "God-Pharaoh's Statue", "Disruptor Flute", "Pithing Needle",
               "Dwarven Miner", "Spine of Ish Sah", "Unlicensed Hearse", "Plundering Barbarian",
               "Glóin, Dwarf Emissary"}

# Finishers once the loop is live. cards = extra cards beyond the engine; gotcha = what a pilot
# can get wrong. Traced from card text (Magda, Clock of Omens, Maskwood Nexus, Xorn, Battered
# Golem, Skarrgan Hellkite, Grinding Station, Magda the Hoardmaster, Barkform Harvester, Pyrite
# Spellbomb), all read 2026-11-28.
FIN_NOTES = {
    "Grinding Station": "each loop Treasure ENTERS -> untap Station -> T, sac a tapped Treasure: "
                        "mill 3. One fetch; no colour or untapped mana needed. Wins on their draw.",
    "Hellkite (Xorn)": "Xorn is an Elemental: Magda can only fetch it AFTER Maskwood Nexus makes it "
                       "a Dragon. Xorn turns each loop into +1 UNTAPPED Treasure. Fetch Hellkite, "
                       "riot = +1/+1 COUNTER (not haste), then {3}{R}: 2 dmg x60.",
    "Hellkite (Golem)": "Nexus makes Battered Golem a Dwarf; crew a Vehicle with it -> Treasure "
                        "enters -> Golem untaps -> infinite untapped Treasures -> Hellkite as above.",
    "Hoardmaster tokens": "Hoardmaster on board: sac 3 (tapped ok) Treasures per 4/4 flying haste "
                          "Dragon, sorcery speed -> attack. A COMBAT kill: fogs / flyers matter.",
    "Harvester + Spellbomb": "needs untapped mana: Spellbomb {R} 2 dmg -> Harvester {2} bottoms it "
                             "-> Magda refetches. The longest line.",
}


def entropy(counter):
    tot = sum(counter.values())
    return -sum(v / tot * math.log2(v / tot) for v in counter.values() if v)


def make_instrumented(cls, deck_names):
    has_station = "Grinding Station" in deck_names

    class Instr(cls):
        def __init__(self, *a, **k):
            super().__init__(*a, **k)
            self.n_cast = 0
            self.n_search = 0
            self.dec = Counter()
            self.held = []
            self.fin = None
            self.cast_log = []
            self.searched = set()
            self.path = None
            self.snaps = []                 # per-turn snapshots (turn-by-turn report)
            self.flog = []
            self._putting = False
            self._land = None
            fetch0 = self.g.fetch

            def fetch(nm, _f=fetch0):
                ok = _f(nm)
                if ok:
                    self.n_search += 1
                    self.searched.add(nm)
                    self.flog.append((self.T, nm, "onto battlefield" if self._putting else "to hand"))
                return ok
            self.g.fetch = fetch

        def put(self, nm):
            self._putting = True
            try:
                return super().put(nm)
            finally:
                self._putting = False

        def begin(self, T):
            self._land = None
            super().begin(T)
            self.m0 = self.mana()

        def cast(self, nm, cost=None):
            ok = super().cast(nm, cost)
            if ok:
                self.n_cast += 1
                self.cast_log.append(nm)
                if nm in DECISION:
                    self.dec[DECISION[nm][0]] += 1
            return ok

        def on_land(self, played):
            self._land = played
            super().on_land(played)
            if played in DECISION:
                self.dec[DECISION[played][0]] += 1

        def turn(self, T):
            n0 = len(self.cast_log)
            super().turn(T)
            bf = self.bf
            self.snaps.append(dict(
                T=T, land=self._land, mana=self.m0, tre=self.tre, cast=self.cast_log[n0:],
                fetched=[(n, v) for t, n, v in self.flog if t == T],
                magda="Magda, Brazen Outlaw" in bf, clock="Clock of Omens" in bf,
                enabler=any(e in bf for e in self.ENABLERS), hand=len(self.g.hand),
                done=self.tbl.done, perms=sum(1 for n in bf if n in TABLE_PERMS)))
            if not self.tbl.done:
                self.held.append(sum(1 for n, _ in self.g.hand if n in OPP_TURN))

        # ---------------------------------------------------------------- finisher choice
        def combo(self, tag):
            if self.fin is None:
                self.fin = self.pick_finisher(tag)
                key = "Battered Golem" if "Battered Golem" in tag else "Clock of Omens"
                src = "searched" if key in self.searched else "drawn"
                en = next((e for e in self.ENABLERS if e in self.bf), "Golem+Nexus")
                if "Battered Golem" in tag:
                    en = "Golem+Nexus"
                self.path = (key, src, en)
            super().combo(tag)

        def pick_finisher(self, tag):
            lib, bf = self.lib(), self.bf
            here = lambda n: n in bf or self.g.has(n) or n in lib
            golem = "Battered Golem" in tag
            eng = "Golem loop" if golem else "Clock loop"
            opts = []                                   # (label, fetches, extra cards)
            if has_station and here("Grinding Station"):
                opts.append(("Grinding Station", 0 if "Grinding Station" in bf or
                             self.g.has("Grinding Station") else 1, 1))
            if "Magda, the Hoardmaster" in bf:
                opts.append(("Hoardmaster tokens", 0, 1))
            if here("Skarrgan Hellkite"):
                hk = 0 if "Skarrgan Hellkite" in bf else 1
                if golem:
                    opts.append(("Hellkite (Golem)", hk, 1))
                elif "Xorn" in bf:
                    opts.append(("Hellkite (Xorn)", hk, 2))
                elif here("Xorn") and here("Maskwood Nexus"):
                    nx = 0 if "Maskwood Nexus" in bf else 1
                    opts.append(("Hellkite (Xorn)", nx + 1 + hk, 3))
                elif here("Battered Golem") and here("Maskwood Nexus"):
                    nx = 0 if "Maskwood Nexus" in bf else 1
                    opts.append(("Hellkite (Golem)", nx + 1 + hk, 4))
            if here("Magda, the Hoardmaster") and "Magda, the Hoardmaster" not in bf \
                    and here("Maskwood Nexus"):
                nx = 0 if "Maskwood Nexus" in bf else 1
                opts.append(("Hoardmaster tokens", nx + 1, 2))
            if here("Barkform Harvester") and here("Pyrite Spellbomb"):
                opts.append(("Harvester + Spellbomb", 3, 4))
            if not opts:
                return (eng, "other", 0, 0, "other", 0, 0)
            # With infinite Treasures a fetch costs nothing but table time, so the ROBUST pilot
            # prefers the instant-speed, non-combat kill (fog- and blocker-proof) and only then
            # the fewest fetches. SHORTEST = fewest fetches regardless (what a lazy pilot does).
            combat = lambda o: o[0] == "Hoardmaster tokens"
            lab, f, c = min(opts, key=lambda o: (combat(o), o[1], o[2]))
            s_lab, s_f, s_c = min(opts, key=lambda o: (o[1], o[2], combat(o)))
            return (eng, lab, f, c, s_lab, s_f, s_c)

    return Instr


def run_build(key, index, aliases, trials):
    label, path, cls = BUILDS[key]
    lib, powers, tl, cr = hob.load("magda_ext", index, aliases, deck=path)
    names = {n for n, _ in lib}
    Instr = make_instrumented(cls, names)
    rng = random.Random(SEED)
    G = []
    for _ in range(trials):
        t = Instr(lib, rng, powers)
        t.typeline, t.creature_names = tl, cr
        for T in range(1, hob.TURNS + 1):
            t.turn(T)
            if t.tbl.done:
                break
        perms = sum(1 for n in t.bf if n in TABLE_PERMS)
        G.append(dict(table=t.tbl.table, decap=t.tbl.decap, cast=t.n_cast, search=t.n_search,
                      dec=dict(t.dec), held=(st.mean(t.held) if t.held else 0.0),
                      held4=(t.held[3] if len(t.held) >= 4 else (t.held[-1] if t.held else 0)),
                      perms=perms, fin=t.fin, turns=t.T, why=t.why, path=t.path,
                      snaps=t.snaps))
    return label, names, G


def pct(x, n):
    return 100.0 * x / n if n else 0.0


def report(key, label, names, G):
    n = len(G)
    won = [g for g in G if g["table"]]
    kt = sorted(g["table"] for g in won)
    q = st.quantiles(kt, n=4)
    print(f"\n=== {label}  ({n} games, seed {SEED})")
    print(f"  table kill: median T{st.median(kt):.0f}, IQR T{q[0]:.0f}-T{q[2]:.0f}, "
          f"sd {st.pstdev(kt):.2f} turns; no kill by T{hob.TURNS}: {pct(n - len(won), n):.1f}%")
    print(f"  turns of play before the kill (mean): {st.mean(g['turns'] for g in won):.2f}")
    fins = Counter((g["fin"][0], g["fin"][1]) if g["fin"] else ("no combo", g["why"] or "combat")
                   for g in won)
    print("  how the kill is executed (share of kills):")
    for (eng, f), v in fins.most_common():
        print(f"    {eng:11s} -> {f:24s} {pct(v, len(won)):5.1f}%")
    cf = [g["fin"] for g in won if g["fin"]]
    if cf:
        print(f"  robust finisher (instant-speed, non-combat first): {st.mean(c[2] for c in cf):.2f} "
              f"Magda fetches, {st.mean(c[3] for c in cf):.2f} extra cards beyond the engine")
        per = {}
        for c in cf:
            per.setdefault(c[1], []).append(c[2])
        for k, v in sorted(per.items(), key=lambda x: -len(x[1])):
            print(f"    {k:24s} {pct(len(v), len(cf)):5.1f}% of combo kills, "
                  f"{st.mean(v):.2f} fetches")
        sh = Counter(c[4] for c in cf)
        print(f"  shortest line instead (fewest fetches, combat allowed): " + ", ".join(
            f"{k} {pct(v, len(cf)):.0f}%" for k, v in sh.most_common()) +
            f"  -> {st.mean(c[5] for c in cf):.2f} fetches")
    print(f"  line variety (entropy over engine x finisher): {entropy(fins):.2f} bits "
          f"({sum(1 for v in fins.values() if v / len(won) >= 0.02)} lines >= 2% of kills)")
    paths = [g["path"] for g in won if g["path"]]
    src = Counter(p[1] for p in paths)
    en = Counter(p[2] for p in paths)
    print(f"  engine assembly: Clock/Golem {pct(src['drawn'], len(paths)):.0f}% drawn naturally, "
          f"{pct(src['searched'], len(paths)):.0f}% searched for")
    print("    enabler used: " + ", ".join(f"{k} {pct(v, len(paths)):.0f}%" for k, v in en.most_common(6)))
    pv = Counter((p[1], p[2], g["table"]) for p, g in ((g["path"], g) for g in won if g["path"]))
    print(f"  game-to-game variety (entropy over clock source x enabler x kill turn): "
          f"{entropy(pv):.2f} bits; most common single game shape = "
          f"{pct(pv.most_common(1)[0][1], len(paths)):.1f}% of kills")
    print(f"  spells/permanents cast per game: {st.mean(g['cast'] for g in G):.1f}   "
          f"library searches per game: {st.mean(g['search'] for g in G):.2f}")
    for kind in ("search", "read", "seq", "choose"):
        print(f"    decision cards cast — {kind:6s}: {st.mean(g['dec'].get(kind, 0) for g in G):.2f} / game")
    print(f"  interaction held on opponents' turns (mean per turn cycle): "
          f"{st.mean(g['held'] for g in G):.2f}   at T4: {st.mean(g['held4'] for g in G):.2f}   "
          f"P(>=2 at T4): {pct(sum(1 for g in G if g['held4'] >= 2), n):.0f}%")
    print(f"  table-facing permanents deployed by the kill: {st.mean(g['perms'] for g in G):.2f} / game")
    inv = Counter(DECISION[nm][0] for nm in names if nm in DECISION)
    print("  decklist decision cards (hand-judged kinds): " +
          ", ".join(f"{k} {inv.get(k, 0)}" for k in ("search", "read", "seq", "choose")))


def turn_report(label, G, upto=8):
    n = len(G)
    print(f"\n=== TURN BY TURN — {label}  ({n} games; % of ALL games, state at end of your turn)")
    print("  T   mana  Magda  Clock  enabler  table dead   hand   most-cast cards this turn")
    for T in range(1, upto + 1):
        rows = [g["snaps"][T - 1] for g in G if len(g["snaps"]) >= T]
        def by_T(key):                     # state persists after the kill
            return pct(sum(1 for g in G if (g["snaps"][min(T, len(g["snaps"])) - 1][key])), n)
        cast = Counter(c for r in rows for c in r["cast"] if c not in ("Mountain",))
        fet = Counter(f for r in rows for f, _ in r["fetched"])
        top = ", ".join(f"{k} {pct(v, len(rows)):.0f}%" for k, v in cast.most_common(4))
        mana = st.mean(r["mana"] for r in rows) if rows else 0
        hand = st.mean(r["hand"] for r in rows) if rows else 0
        print(f"  {T:<3} {mana:4.1f}  {by_T('magda'):4.0f}%  {by_T('clock'):4.0f}%  {by_T('enabler'):5.0f}%"
              f"   {pct(sum(1 for g in G if g['table'] and g['table'] <= T), n):6.0f}%   {hand:4.1f}   {top}")
        if fet:
            print("        searched for: " + ", ".join(f"{k} {pct(v, len(rows)):.0f}%"
                                                     for k, v in fet.most_common(4)))


def sample_game(label, G, kill=6):
    g = next(g for g in G if g["table"] == kill and g["fin"] and g["fin"][1] in
             ("Grinding Station", "Hellkite (Xorn)"))
    print(f"\n--- sample T{kill} game — {label} (first such game in the seed)")
    for r in g["snaps"]:
        bits = []
        if r["land"]:
            bits.append(f"land: {r['land']}")
        if r["cast"]:
            bits.append("cast: " + ", ".join(r["cast"]))
        if r["fetched"]:
            bits.append("searched: " + ", ".join(f"{n} ({v})" for n, v in r["fetched"]))
        bits.append(f"Treasures left {r['tre']}")
        print(f"  T{r['T']}: " + " | ".join(bits) + ("  => TABLE DEAD" if r["done"] else ""))
    print(f"  finish: {g['fin'][0]} -> {g['fin'][1]} ({g['fin'][2]} Magda fetches)")


# ---------------------------------------------------------------------------------- mulligans
# Budget Pub Stomper's mulligan/goldfish guide (YouTube l-C0QXRWx7k, 2026-05-25), as stated on
# camera: the keep is "lands + a Dwarf / artifact Dwarf + a way to tap guys (Drum, a Vehicle)";
# he ships a 1-lander even when the rest is great, ships a Nexus hand with too few Dwarves, and
# goes to 6 rarely ("second time in like 30 goldfish hands"). Mulligans are London (he went to 5).
TAPPERS = set(hob.VEHICLES) | {"Springleaf Drum", "Holdout Settlement", "Survivors' Encampment",
                                "Dwarven Bloodboiler", "Clock of Omens"}
HARD_RED = {"Mountain", "Barbarian Ring", "Arcane Signet", "Simian Spirit Guide"}
SOFT_RED = {"Holdout Settlement", "Survivors' Encampment", "Springleaf Drum", "Three Tree Mascot",
            "Firdoch Core", "Flywheel Racer"}       # need a creature / an activation first


def creator_keep(hand):
    lands = sum(1 for _, r in hand if ds.is_land(r))
    if not 2 <= lands <= 5:
        return False
    names = {n for n, _ in hand}
    body = any("Dwarf" in r["type_line"] or "Changeling" in (r.get("oracle_text") or "")
               or n in hob.MagdaExt.ENABLERS for n, r in hand if not ds.is_land(r))
    return body and bool(names & TAPPERS)


def mull_arm(key, index, aliases, trials, rule, london):
    label, path, cls = BUILDS[key]
    lib, powers, tl, cr = hob.load("magda_ext", index, aliases, deck=path)
    keep0, lon0 = ds.keep_hand, ds.LONDON_MULLS
    if rule == "creator":
        ds.keep_hand = creator_keep
    ds.LONDON_MULLS = london
    rng = random.Random(SEED)
    out, mulls, red2, red_none2 = [], 0, 0, 0
    try:
        for _ in range(trials):
            t = cls(lib, rng, powers)
            t.typeline, t.creature_names = tl, cr
            hand7 = len(t.g.hand)
            mulls += 7 - hand7 if london else 0
            seen = {n for n, _ in t.g.hand} | {n for n, _ in t.g.deck[t.g.ptr:t.g.ptr + 2]}
            red2 += bool(seen & HARD_RED)
            red_none2 += not (seen & (HARD_RED | SOFT_RED))
            for T in range(1, hob.TURNS + 1):
                t.turn(T)
                if t.tbl.done:
                    break
            out.append((t.tbl.decap, t.tbl.table))
    finally:
        ds.keep_hand, ds.LONDON_MULLS = keep0, lon0
    return out, mulls / trials, pct(red2, trials), pct(red_none2, trials)


def mull_report(index, aliases, trials):
    arms = [("free mulligans, 2-5 lands (lab default)", "lands", 0),
            ("London (max 2), 2-5 lands", "lands", 2),
            ("London (max 2), creator's keep rule", "creator", 2)]
    print(f"\n=== MULLIGAN ARMS  ({trials} games each, seed {SEED})")
    for key in BUILDS:
        print(f"  {BUILDS[key][0]}")
        print("    " + "arm".ljust(42) + "decap/table  P(tbl<=T4)  <=T5  <=T6  <=T7  cards mulled/game")
        for lab, rule, lon in arms:
            out, m, red2, none2 = mull_arm(key, index, aliases, trials, rule, lon)
            c = slc.cum(out, 1, [4, 5, 6, 7])
            print("    " + lab.ljust(42) + f"T{slc.median(out, 0)}/T{slc.median(out, 1)}".ljust(13)
                  + f"{c[4]:6.0f}%  {c[5]:4.0f}%  {c[6]:4.0f}%  {c[7]:4.0f}%   {m:.2f}")
        print(f"    red mana (default keep): a hard red source (Mountain / Barbarian Ring / Signet / "
              f"Spirit Guide) by T2 in {red2:.1f}% of games; no red source at all by T2 in {none2:.1f}%")


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--trials", type=int, default=20000)
    ap.add_argument("--notes", action="store_true", help="print the finisher walk-throughs")
    ap.add_argument("--turns", action="store_true", help="turn-by-turn table + a sample game")
    ap.add_argument("--mull", action="store_true", help="only the mulligan arms (London / creator rule)")
    a = ap.parse_args()
    index, aliases = ds.load_oracle_index(), ds.load_reskin_aliases()
    if a.mull:
        mull_report(index, aliases, a.trials)
        return
    for key in BUILDS:
        label, names, G = run_build(key, index, aliases, a.trials)
        report(key, label, names, G)
        if a.turns:
            turn_report(label, G)
            sample_game(label, G)
    if a.notes:
        print("\nFinisher walk-throughs (card text 2026-11-28):")
        for k, v in FIN_NOTES.items():
            print(f"  {k}: {v}")


if __name__ == "__main__":
    main()

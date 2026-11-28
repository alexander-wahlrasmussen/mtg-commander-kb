#!/usr/bin/env python3
"""bps_clock_lab.py — kill-turn goldfish for three Budget Pub Stomper $100 lists (2026-11-28).

The user found three more lists from the creator behind the Magda external list and asked
whether one should be bought instead of Magda. The lists are all ~$100, 0 GC, by
Budget Pub Stomper (YouTube):
  sanar   Sanar, Unfinished Genius   "Sanar Underfunded Genius" (I2ttCeqwV-0)   UR control-storm
  goblin  The Great Goblin           "The Great Goblin Budget deck" (f3B-1IG10sI) BR goblin aristocrats-combo
  gray    Gray and Adira             "Gray and Adira forever Broke" (LsKSTkjO49Y) UR ritual tempo-combo
Transcripts read in full 2026-11-28. Card text for every piece below read 2026-11-28 via the
oracle dump / card_lookup.py (Marvel flavor names resolved via REF_Reskin_Aliases).

KILL LINES MODELLED (all infinite -> decap == table, except the Niv draw-out):
  sanar  * Sanar + Marvin, Murderous Mimic + Ioreth of the Healing House: Ioreth "{T}: untap
           two other target legendary creatures"; Marvin copies it -> Sanar/Marvin/Ioreth untap
           each other forever; Sanar "{T}: Treasure (if you cast an instant/sorcery this turn)"
           -> infinite Treasures. All three need to be UNSICK (tap abilities).
         * Sanar + Kitsa, Otterball Elite + Dramatic Reversal: Kitsa "{2},{T}: copy target
           instant/sorcery you control, power>=3" (prowess: needs 2 noncreature spells cast);
           each DR copy untaps Sanar + rocks + Kitsa. Net-positive needs >=1 rock mana or
           Xorn / Storm-Kiln Artist (magecraft sees the copy).
         * Dualcaster Mage + Twinflame / Electroduplicate: infinite hasty copies.
         * Niv-Mizzet, Parun + Curiosity / Niv-Mizzet, Visionary / Tandem Lookout: draw-ping
           loop that DRAWS THE LIBRARY (1 dmg per card) — the creator says it "rarely wins on
           the spot". Modelled as library-size focus damage now + kill_all next turn.
         * Dragonstorm (9, storm>=1) -> both Nivs -> as above.
         Infinite-Treasure lines need a FINISHER ACCESS (Wild Idea prepared / Skycoach
         Waypoint / an instant-sorcery tutor / a finisher in hand) — infinite mana into
         Wild Idea -> Dragonstorm is the creator's line.
  goblin * The Great Goblin + Murderous Redcap + a +1/+1-counter source (Metallic Mimic naming
           Goblin / Thran Vigil / Gev): Redcap ETB targets ITSELF (2 dmg to a 2/2), persist
           returns it, the counters cancel, and every return puts counters on a Goblin ->
           Great Goblin "deals 2 damage to target opponent". No sac outlet needed.
         * GG + Putrid Goblin + sac outlet (Skirk / Sling-Gang / Chirurgeon) + counter source.
         * Redcap + outlet + counter source (commander-independent, 3 cards).
         * Goblin Recruiter pile (GG on board + a goblin to sac to crack it): Recruiter stacks
           Snoop / Torch Courier / Kiki-Jiki; GG's death trigger exiles Snoop, cast it, it casts
           Courier off the top (haste), borrows Kiki's ability -> infinite hasty Snoops.
           Needs Kiki in the LIBRARY. ~5 mana.
         * Doomsday (BBB) + GG + sac: same pile. ~6 mana.
         * Dualcaster + Twinflame / Electroduplicate.
  gray   * Gray and Adira + Combat Celebrant (or FOMO with delirium, or Port Razer): G&A's
           beginning-of-combat trigger copies the extra-combat creature every combat ->
           infinite combats. G&A needs only to have resolved this turn (it's a trigger) and a
           noncreature spell cast this turn. Celebrant/Port Razer tokens have haste.
         * Rionya, Fire Dancer + the same three (no noncreature-spell condition).
         * Dualcaster + Twinflame / Electroduplicate.

OPTIMISTIC: generic mana (colours / pips ignored); goldfish (no blockers, no removal, no
counters — the roster overlay taxes that); combat-dependent lines (Port Razer, infinite
hasty tokens, infinite combats) count as kills; Gev's "opponent lost life this turn" is
assumed met; cantrip selection takes the best card among those seen.
PESSIMISTIC / OMITTED: no combat chip damage before the combo (Goblin / Gray beatdown, Niv
pings); Expedite haste, Twiddle-style extra untaps beyond +1 Treasure, Goblin Electromancer /
Geist cost reduction, storage lands, High Tide + Frantic Search double-ups, Gogo copies,
Imperial Recruiter copies beyond one tutor per turn.
Read the shape and the between-deck deltas, not the second decimal.
"""
import importlib.util
import random
from pathlib import Path

ROOT = Path(__file__).parent.parent
_spec = importlib.util.spec_from_file_location(
    "speed_lab_core", Path(__file__).parent / "speed_lab_core.py")
slc = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(slc)
ds = slc.ds

SEED = 20261128
TURNS = 14
SHOW = [3, 4, 5, 6, 7, 8, 9, 10, 12, 14]
CONS = ROOT / "decks" / "considering"
DECKS = {
    "sanar": (CONS / "sanar-izzet-storm-ext-20261128.txt", "Sanar, Unfinished Genius"),
    "goblin": (CONS / "great-goblin-ext-20261128.txt", "The Great Goblin"),
    "goblin_tuned": (CONS / "great-goblin-tuned-20261128.txt", "The Great Goblin"),
    "gray": (CONS / "gray-adira-ext-20261128.txt", "Gray and Adira, Forever Joined"),
}
INF = 99

ROCKS = {"Sol Ring": (1, 2), "Arcane Signet": (2, 1), "Izzet Signet": (2, 1),
         "Rakdos Signet": (2, 1), "Mind Stone": (2, 1), "Talisman of Creativity": (2, 1),
         "Talisman of Indulgence": (2, 1), "Fellwar Stone": (2, 1),
         "S.H.I.E.L.D. Spy Satellite": (2, 1), "Everflowing Chalice": (2, 1),
         "Springleaf Drum": (1, 1)}
# one-shot rituals: name -> net mana THIS turn (card is spent). Cast rituals count as
# instant/sorcery (Sanar) and noncreature (G&A) spells. Simian Spirit Guide is exiled, not cast.
RITUALS = {"Rite of Flame": 1, "Desperate Ritual": 1, "Pyretic Ritual": 1, "Dark Ritual": 2,
           "Simian Spirit Guide": 1, "Infernal Plunge": 2, "Jeweled Amulet": 1,
           "Brightstone Ritual": 0, "Battle Hymn": 0, "Songs of the Damned": 0}   # dynamic
NOT_CAST = {"Simian Spirit Guide"}
# cantrips: name -> (cost, seen, taken). Taken includes replacing itself.
CANTRIPS = {"Brainstorm": (1, 3, 1), "Ponder": (1, 3, 1), "Preordain": (1, 3, 1),
            "Consider": (1, 2, 1), "Opt": (1, 2, 1), "Gitaxian Probe": (0, 1, 1),
            "Expressive Iteration": (2, 3, 2), "Frantic Search": (0, 3, 1),
            "Cerulean Wisps": (1, 1, 1), "Chart a Course": (2, 2, 1),
            "Faithless Looting": (1, 2, 1), "Deadly Dispute": (2, 2, 2),
            "Strike It Rich": (1, 0, 0)}

# tutors: name -> (cost, filter(name, rec) -> bool)
def _ios(n, r):
    t = r["type_line"].split("//")[0]
    return "Instant" in t or "Sorcery" in t


def _mv(k):
    return lambda n, r: r["cmc"] == k and not ds.is_land(r)


def _type(word):
    return lambda n, r: word in r["type_line"]


def _goblin(n, r):
    return "Goblin" in r["type_line"] or n in ("Taurean Mauler",)


SANAR_TUT = {"Solve the Equation": (3, _ios), "Muddle the Mixture": (3, _mv(2)),
             "Drift of Phantasms": (3, _mv(3)), "Dizzy Spell": (3, _mv(1)),
             "Step Through": (2, _type("Wizard")), "Vedalken Aethermage": (3, _type("Wizard"))}
GOB_TUT = {"Goblin Matron": (3, _goblin), "Wishclaw Talisman": (3, lambda n, r: True),
           "Lively Dirge": (5, lambda n, r: "Creature" in r["type_line"] and r["cmc"] <= 4),
           "Mausoleum Secrets": (2, None),         # filter built live (undergrowth)
           # transmute {1}{B}{B} (discard, sorcery speed): same-MV card. In the original list
           # but missed by the first (2026-11-28) run — model fix, applies to both builds.
           "Shred Memory": (3, _mv(2)), "Dimir Machinations": (3, _mv(3)),
           # tuned-build tutors (text read 2026-11-28): Imperial Recruiter ETB power<=2
           # creature; Grim Tutor / Diabolic Tutor any card; Diabolic Intent any card but
           # needs a creature to sacrifice (filter built live)
           "Imperial Recruiter": (3, lambda n, r: "Creature" in r["type_line"] and _pow(r) <= 2),
           "Grim Tutor": (3, lambda n, r: True), "Diabolic Tutor": (4, lambda n, r: True),
           "Diabolic Intent": (2, None)}
# Boggart Harbinger (ETB: a Goblin card to the TOP) is modelled as a top-stack on ETB, and
# Moggcatcher ({3},{T}: a Goblin PERMANENT card onto the battlefield) as a board tutor "MOGG".
GRAY_TUT = {"Imperial Recruiter": (3, None),       # power <= 2 creature (filter built live)
            "Muddle the Mixture": (3, _mv(2)), "Drift of Phantasms": (3, _mv(3)),
            "Solve the Equation": (3, _ios), "Curse-Marred Demon": (4, lambda n, r: True)}


class Base:
    CMDR = None
    LINES = []          # (label, [alternatives...], needs_ready set, kind)
    TUT = {}
    READY = set()       # pieces with tap abilities (must be unsick)
    ENGINES = ()        # permanents worth deploying first when idle
    HOLD = ()           # permanents only cast on the turn they win

    def __init__(self, lib, rng, rec):
        self.g = slc.Goldfish(lib, rng, rocks=ROCKS)
        self.tbl = slc.Table()
        self.rec = rec
        self.bf, self.sick = set(), set()
        self.tre = 0
        self.why = None
        self.cast_ios = False     # an instant/sorcery was cast this turn
        self.cast_nc = False      # a noncreature spell was cast this turn
        self.pending_kill = None
        self.yard_types = set()

    # ---------------------------------------------------------------- helpers
    def cmc(self, n):
        return int(self.rec[n]["cmc"]) if n in self.rec else 0

    def tl(self, n):
        return self.rec[n]["type_line"].split("//")[0] if n in self.rec else ""

    def lib(self):
        return {n for n, _ in self.g.deck[self.g.ptr:]}

    def hand(self):
        return [n for n, _ in self.g.hand]

    def total(self):
        return self.g.avail + self.tre + self.burst()

    def burst(self):
        return sum(self.ritual_net(n) for n in self.hand() if n in RITUALS)

    def ritual_net(self, n):
        crit = sum(1 for b in self.bf if "Creature" in self.tl(b))
        if n == "Infernal Plunge" and not crit:
            return 0
        if n == "Brightstone Ritual":      # {R}: R per Goblin on the battlefield (own only)
            return sum(1 for b in self.bf if "Goblin" in self.tl(b)) - 1
        if n == "Battle Hymn":             # {1}{R}: R per creature you control
            return crit - 2
        if n == "Songs of the Damned":     # {B}: B per creature card in your graveyard
            return sum(1 for _n, r in self.g.yard if "Creature" in r["type_line"]) - 1
        return RITUALS[n]

    def spend(self, c):
        """Pay c from lands/rocks, then Treasures, then rituals in hand (consumed)."""
        if c <= 0:
            return True
        if c > self.total():
            return False
        a = min(c, self.g.avail); self.g.avail -= a; c -= a
        t = min(c, self.tre); self.tre -= t; c -= t
        for n in sorted((h for h in self.hand() if h in RITUALS), key=lambda x: -self.ritual_net(x)):
            if c <= 0:
                break
            net = self.ritual_net(n)
            if net <= 0:
                continue
            self.g.discard(n); self._yard(n)
            if n not in NOT_CAST:
                self.cast_nc = True
                if _ios(n, self.rec[n]):
                    self.cast_ios = True
            c -= net
            if c < 0:
                self.g.avail += -c; c = 0
        return True

    def _yard(self, n):
        t = self.tl(n)
        for w in ("Land", "Creature", "Instant", "Sorcery", "Artifact", "Enchantment"):
            if w in t:
                self.yard_types.add(w)

    def put(self, n):
        """Resolve a permanent from hand onto the battlefield (already paid)."""
        self.g.discard(n)
        self.g.yard.pop()
        self.bf.add(n)
        self.sick.add(n)
        if "Creature" not in self.tl(n):
            self.cast_nc = True

    def cast_perm(self, n):
        if self.g.has(n) and self.spend(self.cmc(n)):
            self.put(n)
            return True
        return False

    def tutor_filter(self, t):
        return self.TUT[t][1]

    def tutor_cost(self, t):
        chain = t if isinstance(t, tuple) else (t,)
        return sum(5 if tt == "WILD" else self.TUT[tt][0] for tt in chain)

    def acquire(self, piece, used, ready, this_turn=True):
        """Cheapest cost to have `piece` usable now. Returns (cost, tutor_used|None)."""
        if piece in self.bf:
            if ready and piece in self.sick:
                return INF, None
            return 0, None
        if ready:
            return INF, None
        best = (INF, None)
        if self.g.has(piece) and piece not in used:
            best = (self.cmc(piece), None)
        lib = self.lib()
        if piece in lib:
            for t, tc, f in self.tutor_sources(used):
                if f is None:
                    continue
                if f(piece, self.rec[piece]):
                    # Lively Dirge (both modes, {1}{B}+{1}+{2}) puts the creature straight
                    # onto the battlefield: its 5 is the whole cost
                    c = 5 if t == "Lively Dirge" else tc + self.cmc(piece)
                    if c < best[0]:
                        best = (c, t)
                # one-hop chain: the tutor finds ANOTHER tutor in the library that finds the
                # piece (Wild Idea -> Muddle -> Kitsa; Drift -> Imperial Recruiter -> FOMO)
                for t2 in self.TUT:
                    if t2 in lib and t2 not in used and t2 != piece and f(t2, self.rec[t2]):
                        f2 = self.tutor_filter(t2)
                        if f2 and f2(piece, self.rec[piece]):
                            c = tc + self.TUT[t2][0] + self.cmc(piece)
                            if c < best[0]:
                                best = (c, (t, t2))
        return best

    def tutor_sources(self, used):
        for t in self.hand():
            if t in self.TUT and t not in used:
                yield t, self.TUT[t][0], self.tutor_filter(t)

    def run_tutor(self, t, piece):
        """Pay for and resolve tutor t (or a (t1, t2) chain) fetching piece."""
        chain = t if isinstance(t, tuple) else (t,)
        for i, tt in enumerate(chain):
            if tt == "WILD":
                self.spend(5); self.prepared = False; self.cast_ios = self.cast_nc = True
            else:
                self.spend(self.TUT[tt][0])
                if i > 0:
                    self.g.fetch(tt)
                self.g.discard(tt); self._yard(tt)
                if "Creature" not in self.tl(tt):
                    self.cast_nc = True
                    if _ios(tt, self.rec[tt]):
                        self.cast_ios = True
        self.g.fetch(piece)
        if chain[-1] == "Lively Dirge":   # reanimated, not cast: pre-refund the cast cost the
            self.g.add_mana(self.cmc(piece))   # caller pays next, so Dirge totals its real 5

    def line_cost(self, alts_list, ready=frozenset(), used=None):
        """alts_list: list of tuples of alternative card names. Min total cost, honest
        one-use-per-tutor assignment (small recursion)."""
        used = set(used or ())
        if not alts_list:
            return 0, []
        head, rest = alts_list[0], alts_list[1:]
        best = (INF, [])
        for alt in head:
            c, t = self.acquire(alt, used, alt in ready)
            if c >= INF:
                continue
            u2 = used | {alt} | (set(t) if isinstance(t, tuple) else {t} if t else set())
            c2, plan = self.line_cost(rest, ready, u2)
            if c + c2 < best[0]:
                best = (c + c2, [(alt, t)] + plan)
        return best

    def execute(self, plan):
        for piece, t in plan:
            if piece in self.bf:
                continue
            if t:
                self.run_tutor(t, piece)
            if self.spend(self.cmc(piece)):
                self.g.discard(piece); self.g.yard.pop()
                if "Creature" in self.tl(piece) or "Enchantment" in self.tl(piece) or \
                        "Artifact" in self.tl(piece):
                    self.bf.add(piece); self.sick.add(piece)
                else:
                    self._yard(piece); self.cast_ios = True
                if "Creature" not in self.tl(piece):
                    self.cast_nc = True

    def cheapest(self, pred, exclude=()):
        """Net cost of the cheapest card in hand satisfying pred (rituals are free)."""
        best = INF
        for n in self.hand():
            if n in exclude or n not in self.rec or ds.is_land(self.rec[n]):
                continue
            if not pred(n, self.rec[n]):
                continue
            if n in RITUALS and n not in NOT_CAST:
                return 0
            c = CANTRIPS[n][0] if n in CANTRIPS else self.cmc(n)
            best = min(best, c)
        return best

    def dig(self, seen, take):
        lib = self.g.deck
        top = list(range(self.g.ptr, min(self.g.ptr + seen, len(lib))))
        if not top:
            return
        want = self.wanted()
        top.sort(key=lambda i: (0 if lib[i][0] in want else
                                1 if (ds.is_land(lib[i][1]) and self.g.lands < 5) else 2))
        chosen = top[:take]
        for i in sorted(chosen, reverse=True):
            card = lib.pop(i)
            self.g.hand.append(card)
        # unchosen seen cards go to the bottom (approximation of scry / shuffle)
        for _ in range(len(top) - len(chosen)):
            if self.g.ptr < len(lib):
                lib.append(lib.pop(self.g.ptr))

    def wanted(self):
        w = set(self.TUT)
        for _lab, alts, _ready, _kind in self.LINES:
            for alt in alts:
                for n in alt:
                    if n not in self.bf and not self.g.has(n):
                        w.add(n)
        if self.CMDR not in self.bf:
            pass
        return w

    def cantrip_out(self, reserve=0):
        for n in sorted((h for h in self.hand() if h in CANTRIPS), key=lambda x: CANTRIPS[x][0]):
            c, seen, take = CANTRIPS[n]
            if n == "Frantic Search" and self.g.avail < 3:
                continue
            if self.g.avail + self.tre - reserve < c:
                continue
            self.spend(c); self.g.discard(n); self._yard(n)
            self.cast_ios = self.cast_ios or _ios(n, self.rec[n])
            self.cast_nc = True
            if n == "Strike It Rich":
                self.tre += 1
            elif n == "Deadly Dispute" and not any("Creature" in self.tl(b) or b in ROCKS
                                                   for b in self.bf):
                self.g.hand.append((n, self.rec[n])); self.g.yard.pop(); self.tre += 0
                continue
            else:
                if n == "Deadly Dispute":
                    self.tre += 1
                self.dig(seen, take)

    # ---------------------------------------------------------------- turn
    def turn(self, T):
        g = self.g
        self.sick.clear() if T > 1 else None
        self.cast_ios = self.cast_nc = False
        if self.pending_kill:
            self.tbl.kill_all(T); self.why = self.pending_kill
            return
        g.begin_turn(T)
        before = g.rock_out
        g.deploy_rocks()
        if g.rock_out > before:
            self.cast_nc = True
        self.upkeep(T)
        if self.try_kill(T):
            return
        self.develop(T)

    def upkeep(self, T):
        pass

    def finisher_ok(self):
        return True

    def try_kill(self, T):
        for label, alts, ready, kind in self.LINES:
            cost, plan = self.line_cost(alts, ready)
            if cost >= INF:
                continue
            extra = self.extra_cost(kind, {p for p, _ in plan} | {t for _, t in plan if t})
            if extra >= INF or cost + extra > self.total():
                continue
            if not self.line_ok(kind, plan):
                continue
            self.execute(plan)
            self.spend(extra)
            self.finish(kind, label, T)
            return True
        return False

    def extra_cost(self, kind, used):
        return 0

    def line_ok(self, kind, plan):
        return True

    def finish(self, kind, label, T):
        self.tbl.kill_all(T); self.why = label

    def develop(self, T):
        # 1. commander
        if self.CMDR not in self.bf:
            c = self.cmc(self.CMDR)
            if self.total() >= c:
                self.spend(c); self.bf.add(self.CMDR); self.sick.add(self.CMDR)
        # 2. closest line: deploy its permanents, tutor its missing pieces
        best = None
        for label, alts, ready, kind in self.LINES:
            cost, plan = self.line_cost(alts, frozenset())
            if cost < INF and (best is None or cost < best[0]):
                best = (cost, plan, label)
        reserve = 0
        if best:
            for piece, t in best[1]:
                if piece in self.bf:
                    continue
                isperm = any(w in self.tl(piece) for w in ("Creature", "Enchantment", "Artifact"))
                if piece in self.HOLD:
                    continue
                if t is None and self.g.has(piece) and isperm:
                    self.cast_perm(piece)
                elif t and self.g.avail + self.tre >= self.tutor_cost(t):
                    self.run_tutor(t, piece)
                    if isperm:
                        self.cast_perm(piece)
        # 3. engines, then the rest of the board (cheapest permanents first; kill-only cards
        #    such as Goblin Recruiter are held for the turn they win)
        for e in self.ENGINES:
            if self.g.has(e) and e not in self.bf and self.g.avail + self.tre >= self.cmc(e):
                self.cast_perm(e)
        for n in sorted(set(self.hand()), key=self.cmc):
            if n in self.HOLD or n in RITUALS or n in ROCKS or n in self.TUT or n in self.bf:
                continue
            r = self.rec.get(n)
            if r is None or ds.is_land(r) or _ios(n, r):
                continue
            if self.g.avail + self.tre >= self.cmc(n):
                self.cast_perm(n)
        self.engine_tick(T)
        # 4. cantrips with what is left (never spend rituals on them)
        self.cantrip_out(reserve)

    def engine_tick(self, T):
        pass


# =============================================================================
class Sanar(Base):
    CMDR = "Sanar, Unfinished Genius"
    TUT = SANAR_TUT
    LINES = [
        ("Sanar + Marvin + Ioreth (inf. Treasure)",
         [("Sanar, Unfinished Genius",), ("Marvin, Murderous Mimic",),
          ("Ioreth of the Healing House",)],
         frozenset({"Sanar, Unfinished Genius", "Marvin, Murderous Mimic",
                    "Ioreth of the Healing House"}), "treasure"),
        ("Sanar + Kitsa + Dramatic Reversal (inf. Treasure)",
         [("Sanar, Unfinished Genius",), ("Kitsa, Otterball Elite",), ("Dramatic Reversal",)],
         frozenset({"Sanar, Unfinished Genius", "Kitsa, Otterball Elite"}), "kitsa"),
        ("Dualcaster + Twinflame/Electroduplicate",
         [("Dualcaster Mage",), ("Twinflame", "Electroduplicate")], frozenset(), "inf"),
        ("Niv-Mizzet draw-out",
         [("Niv-Mizzet, Parun",), ("Curiosity", "Niv-Mizzet, Visionary", "Tandem Lookout")],
         frozenset(), "niv"),
        ("Dragonstorm -> Nivs", [("Dragonstorm",)], frozenset(), "storm"),
    ]
    READY = {"Sanar, Unfinished Genius", "Marvin, Murderous Mimic",
             "Ioreth of the Healing House", "Kitsa, Otterball Elite"}
    ENGINES = ("Xorn", "Storm-Kiln Artist", "Goblin Electromancer", "Wavebreak Hippocamp",
               "Marvin, Murderous Mimic", "Ioreth of the Healing House", "Kitsa, Otterball Elite")
    UNTAPPERS = ("Twiddle", "Cerulean Wisps", "Hidden Strings")

    def __init__(self, *a):
        super().__init__(*a)
        self.prepared = True
        self.waypoint = False

    def tutor_sources(self, used):
        yield from super().tutor_sources(used)
        # Wild Idea, the prepared copy in exile: 5, any instant/sorcery (once per prepare)
        if self.prepared and "WILD" not in used and self.CMDR in self.bf:
            yield "WILD", 5, _ios

    def ios_enabler(self, used):
        if self.cast_ios:
            return 0
        return self.cheapest(lambda n, r: _ios(n, r), used)

    def finisher_access(self, used):
        h = set(self.hand()) - set(used)
        return (self.prepared or self.waypoint or any(t in h for t in ("Solve the Equation",
                "Muddle the Mixture", "Dizzy Spell", "Step Through", "Drift of Phantasms",
                "Vedalken Aethermage", "Dragonstorm")) or
                ("Dualcaster Mage" in h and ("Twinflame" in h or "Electroduplicate" in h)))

    def extra_cost(self, kind, used):
        if kind == "treasure":
            return self.ios_enabler(used) if self.finisher_access(used) else INF
        if kind == "kitsa":
            # DR (counted in pieces) + one more noncreature spell for prowess -> power 3,
            # Kitsa's {2}; net-positive needs rock mana or Xorn / Storm-Kiln.
            pos = self.g.rock_out >= 1 or "Xorn" in self.bf or "Storm-Kiln Artist" in self.bf
            if not pos:
                return INF
            nc = 0 if self.cast_nc else self.cheapest(
                lambda n, r: "Creature" not in r["type_line"], used)
            if not self.finisher_access(used):
                return INF
            return 2 + nc
        if kind == "storm":
            return 0 if self.cast_ios else self.ios_enabler(used)
        return 0

    def finish(self, kind, label, T):
        if kind == "niv" or kind == "storm":
            n = len(self.g.deck) - self.g.ptr
            for _ in range(n):
                self.tbl.hit_focus(1, T)
            self.why = label
            if not self.tbl.done:
                self.pending_kill = label + " (next turn)"
            return
        super().finish(kind, label, T)

    def upkeep(self, T):
        self.waypoint = self.waypoint or any(n == "Skycoach Waypoint" for n, _ in self.g.yard)

    def engine_tick(self, T):
        # Sanar's Treasure: needs an instant/sorcery cast this turn and an unsick Sanar.
        if self.CMDR in self.bf and self.CMDR not in self.sick:
            if not self.cast_ios:
                c = self.cheapest(lambda n, r: _ios(n, r) and n in CANTRIPS)
                if c <= self.g.avail + self.tre:
                    self.cantrip_out()
            if self.cast_ios:
                per = 2 if "Xorn" in self.bf else 1
                self.tre += per
                for u in self.UNTAPPERS:
                    if self.g.has(u) and self.g.avail + self.tre >= self.cmc(u) + 1:
                        self.spend(self.cmc(u)); self.g.discard(u); self._yard(u)
                        self.tre += per
                        if u == "Cerulean Wisps":
                            self.g.draw()
        # re-prepare with Skycoach Waypoint ({3},{T})
        if not self.prepared and self.waypoint and self.g.avail + self.tre >= 3:
            self.spend(3); self.prepared = True

    def begin_land_hook(self):
        pass


# =============================================================================
COUNTER_SRC = ("Metallic Mimic", "Thran Vigil", "Gev, Scaled Scorch")
# free sac outlets (Bombardment / Viscera Seer / Ashnod's Altar: any creature; tuned build)
OUTLETS = ("Skirk Prospector", "Sling-Gang Lieutenant", "Goblin Chirurgeon",
           "Goblin Bombardment", "Viscera Seer", "Ashnod's Altar")
SELF_SAC = ("Skirk Prospector", "Mogg Fanatic", "Goblin Cratermaker", "Sling-Gang Lieutenant",
            "Goblin Chirurgeon", "Torch Courier", "Reckless Barbarian")


class Goblin(Base):
    CMDR = "The Great Goblin"
    TUT = GOB_TUT
    LINES = [
        ("GG + Redcap + counter source",
         [("The Great Goblin",), ("Murderous Redcap",), COUNTER_SRC], frozenset(), "inf"),
        ("Redcap + outlet + counter source",
         [("Murderous Redcap",), OUTLETS, COUNTER_SRC], frozenset(), "inf"),
        ("GG + Putrid + outlet + counter source",
         [("The Great Goblin",), ("Putrid Goblin",), OUTLETS, COUNTER_SRC], frozenset(), "inf"),
        ("GG + Goblin Recruiter Snoop/Kiki pile",
         [("The Great Goblin",), ("Goblin Recruiter",)], frozenset(), "recruit"),
        ("GG + Doomsday Snoop/Kiki pile",
         [("The Great Goblin",), ("Doomsday",)], frozenset(), "doom"),
        ("Dualcaster + Twinflame/Electroduplicate",
         [("Dualcaster Mage",), ("Twinflame", "Electroduplicate", "Heat Shimmer")],
         frozenset(), "inf"),
        # tuned: Kiki (haste, taps itself) + Zealous Conscripts (ETB untaps target permanent)
        ("Kiki-Jiki + Zealous Conscripts",
         [("Kiki-Jiki, Mirror Breaker",), ("Zealous Conscripts",)], frozenset(), "inf"),
    ]
    TOKENS = ("Mogg War Marshal", "Bothersome Noisemaker", "Sling-Gang Lieutenant",
              "Goblin Instigator", "Boggart Mischief")
    ENGINES = ("Skullclamp", "Mogg War Marshal", "Goblin Instigator", "Bothersome Noisemaker",
               "Skirk Prospector", "Gorbag of Minas Morgul", "Grenzo, Havoc Raiser",
               "Mayhem Devil", "Goblin Warchief", "Metallic Mimic", "Thran Vigil",
               "Braids, Arisen Nightmare", "Conspicuous Snoop")
    HOLD = ("Goblin Recruiter", "Kiki-Jiki, Mirror Breaker", "Torch Courier")

    def tutor_filter(self, t):
        if t == "Mausoleum Secrets":
            k = sum(1 for n, r in self.g.yard if "Creature" in r["type_line"])
            return lambda n, r: ("B" in (r.get("colors") or r.get("color_identity") or [])
                                 and r["cmc"] <= k)
        if t == "Diabolic Intent":       # additional cost: sacrifice a creature
            fodder = any("Creature" in self.tl(b) for b in self.bf if b != self.CMDR)
            return (lambda n, r: True) if fodder else None
        if t == "MOGG":
            return lambda n, r: "Goblin" in r["type_line"] and not _ios(n, r)
        return super().tutor_filter(t)

    # Moggcatcher on the battlefield, unsick: {3},{T} -> Goblin permanent onto the battlefield
    def tutor_sources(self, used):
        yield from super().tutor_sources(used)
        if "Moggcatcher" in self.bf and "Moggcatcher" not in self.sick and "MOGG" not in used:
            yield "MOGG", 3, self.tutor_filter("MOGG")

    def tutor_cost(self, t):
        chain = t if isinstance(t, tuple) else (t,)
        return sum(3 if tt == "MOGG" else self.TUT[tt][0] for tt in chain)

    def acquire(self, piece, used, ready, this_turn=True):
        best = super().acquire(piece, used, ready, this_turn)
        # MOGG puts the piece onto the battlefield: its 3 is the whole cost (the base adds
        # the piece's cmc, and chains through MOGG are not modelled)
        if (not ready and piece in self.lib() and "MOGG" not in used and
                "Moggcatcher" in self.bf and "Moggcatcher" not in self.sick and
                self.tutor_filter("MOGG")(piece, self.rec[piece]) and 3 < best[0]):
            return 3, "MOGG"
        return best

    def run_tutor(self, t, piece):
        if t == "MOGG":
            self.spend(3); self.sick.add("Moggcatcher")      # tapped
            self.g.fetch(piece); self.g.add_mana(self.cmc(piece))   # caller "pays" cmc
            return
        super().run_tutor(t, piece)

    def cast_perm(self, n):
        ok = super().cast_perm(n)
        if ok and n == "Boggart Harbinger":
            self._harbinger()
        return ok

    def _harbinger(self):
        """ETB: search for a Goblin card, shuffle, put it on top -> the most-wanted missing
        Goblin piece of the first line that still lacks one."""
        lib = self.lib()
        for _lab, alts, _ready, _kind in self.LINES:
            for alt in alts:
                if any(n in self.bf or self.g.has(n) for n in alt):
                    continue
                for n in alt:
                    if n in lib and "Goblin" in self.tl(n):
                        d = self.g.deck
                        i = next(i for i in range(self.g.ptr, len(d)) if d[i][0] == n)
                        d.insert(self.g.ptr, d.pop(i))
                        return

    def sac_ready(self, used):
        if any(s in self.bf for s in SELF_SAC):
            return 0
        if any(s in self.bf for s in OUTLETS) and any("Goblin" in self.tl(b) for b in self.bf
                                                       if b != self.CMDR):
            return 0
        return self.cheapest(lambda n, r: n in ("Skirk Prospector", "Mogg Fanatic",
                                                "Goblin Cratermaker", "Torch Courier"), used)

    def extra_cost(self, kind, used):
        lib = self.lib()
        if kind == "recruit":
            if "Kiki-Jiki, Mirror Breaker" not in lib:
                return INF
            if "Conspicuous Snoop" not in lib and not (self.g.has("Conspicuous Snoop") or
                                                       "Conspicuous Snoop" in self.bf):
                return INF
            haste = ("Torch Courier" in lib or self.g.has("Torch Courier") or
                     "Goblin Warchief" in self.bf)
            if not haste:
                return INF
            return 3 + self.sac_ready(used)       # Snoop 2 + Courier 1
        if kind == "doom":
            if not ({"Kiki-Jiki, Mirror Breaker", "Conspicuous Snoop"} <= lib):
                return INF
            return 3 + self.sac_ready(used)
        return 0

    def engine_tick(self, T):
        # Skullclamp on an x/1 Goblin token: +2 cards (+1 GG exile-to-play) per turn
        if "Skullclamp" in self.bf and any(t in self.bf for t in self.TOKENS):
            if self.g.avail + self.tre >= 1:
                self.spend(1)
                self.g.draw(2 + (1 if self.CMDR in self.bf else 0))
        # Gorbag: an unblocked goblin sacrificed for a card (goldfish: one per turn)
        if "Gorbag of Minas Morgul" in self.bf and "Gorbag of Minas Morgul" not in self.sick:
            self.g.draw(1)
        # GG's death trigger: one expendable goblin (token / Fanatic / Cratermaker / an outlet
        # eating a token) per turn -> exile the top card, playable (modelled as a draw)
        if self.CMDR in self.bf and (any(t in self.bf for t in self.TOKENS) or
                                     any(s in self.bf for s in ("Mogg Fanatic",
                                                                "Goblin Cratermaker"))):
            self.g.draw(1)


# =============================================================================
EXTRA = ("Combat Celebrant", "Port Razer")


class Gray(Base):
    CMDR = "Gray and Adira, Forever Joined"
    TUT = GRAY_TUT
    LINES = [
        ("G&A + Combat Celebrant / Port Razer",
         [("Gray and Adira, Forever Joined",), EXTRA], frozenset(), "gna"),
        ("G&A + Fear of Missing Out (delirium)",
         [("Gray and Adira, Forever Joined",), ("Fear of Missing Out",)], frozenset(), "fomo"),
        ("Rionya + Celebrant / Port Razer",
         [("Rionya, Fire Dancer",), EXTRA], frozenset(), "inf"),
        ("Rionya + FOMO (delirium)",
         [("Rionya, Fire Dancer",), ("Fear of Missing Out",)], frozenset(), "rfomo"),
        ("Dualcaster + Twinflame/Electroduplicate",
         [("Dualcaster Mage",), ("Twinflame", "Electroduplicate")], frozenset(), "inf"),
    ]
    ENGINES = ("Yusri, Fortune's Flame", "Imperial Recruiter", "Professional Face-Breaker",
               "Humble Defector", "Geist of Saint Thalia", "Reckless Barbarian",
               "Skirk Prospector", "Goldhound")

    def tutor_filter(self, t):
        if t == "Imperial Recruiter":
            return lambda n, r: "Creature" in r["type_line"] and _pow(r) <= 2
        return super().tutor_filter(t)

    def nc_cost(self, used):
        if self.cast_nc:
            return 0
        return self.cheapest(lambda n, r: "Creature" not in r["type_line"], used)

    def delirium(self, extra_discard=True):
        """Card types reachable in the yard ON the combo turn. The goldfish never casts its
        26 counters/removal on opponents' turns, so the yard under-fills; credit what the
        combo turn itself can bin: sac a battery (Skirk / Barbarian: creature; Goldhound:
        artifact creature), cast one castable ritual/cantrip (instant or sorcery), plus
        FOMO's ETB discard. Interaction cast on earlier turns stays uncredited (pessimistic)."""
        types = set(self.yard_types)
        if any(b in self.bf for b in ("Skirk Prospector", "Reckless Barbarian", "Goldhound")):
            types.add("Creature")
        if "Goldhound" in self.bf:
            types.add("Artifact")
        for n in self.hand():
            if (n in RITUALS and n not in NOT_CAST) or n in CANTRIPS:
                types.add("Sorcery" if "Sorcery" in self.tl(n) else "Instant")
                break
        if extra_discard:     # FOMO's ETB discard picks the best missing type from hand
            for n in self.hand():
                for w in ("Land", "Creature", "Instant", "Sorcery", "Artifact", "Enchantment"):
                    if w in self.tl(n) and w not in types:
                        types.add(w)
                        break
                if len(types) >= 4:
                    break
        return len(types) >= 4

    def extra_cost(self, kind, used):
        if kind == "gna":
            return self.nc_cost(used)
        if kind == "fomo":
            return self.nc_cost(used) if self.delirium() else INF
        if kind == "rfomo":
            return 0 if self.delirium() else INF
        return 0

    def upkeep(self, T):
        # Fabled Passage cracks / Ash Barrens basic-landcycles: a LAND in the yard for delirium
        # (the creator's stated reason for both). Batteries (Barbarian / Skirk / Goldhound)
        # stay on board and are credited in total().
        if any(n in ("Fabled Passage", "Ash Barrens") for n in self.hand()) or \
                any(n in ("Fabled Passage", "Ash Barrens") for n, _ in self.g.yard):
            self.yard_types.add("Land")

    def total(self):
        return super().total() + sum(m for b, m in (("Reckless Barbarian", 2),
                                     ("Skirk Prospector", 1), ("Goldhound", 1)) if b in self.bf)

    def spend(self, c):
        if c > self.total():
            return False
        base = super().total()
        if c > base:
            short = c - base
            for b, m in (("Skirk Prospector", 1), ("Goldhound", 1), ("Reckless Barbarian", 2)):
                if short <= 0:
                    break
                if b in self.bf:
                    self.bf.discard(b); self.g.yard.append((b, self.rec[b])); self._yard(b)
                    self.g.avail += m; short -= m
        return super().spend(c)

    def engine_tick(self, T):
        g = self.g
        live = self.CMDR in self.bf and (self.cast_nc or self.nc_cost(()) <= g.avail + self.tre)
        if "Yusri, Fortune's Flame" in self.bf and "Yusri, Fortune's Flame" not in self.sick:
            g.draw(2 + (2 if live else 0))
        if live and "Humble Defector" in self.bf:
            g.draw(2)
        # G&A copying Imperial Recruiter at combat -> one more power<=2 tutor per turn
        if live and "Imperial Recruiter" in self.bf:
            for want in ("Fear of Missing Out", "Dualcaster Mage"):
                if want in self.lib() and not g.has(want):
                    g.fetch(want)
                    break


def _pow(r):
    try:
        return int(r.get("power") or 0)
    except ValueError:
        return 0


CLASSES = {"sanar": Sanar, "goblin": Goblin, "goblin_tuned": Goblin, "gray": Gray}


def load(key, index, aliases, deck=None):
    path, cmdr = DECKS[key]
    lib, _ = slc.load_parsed(deck or path, index, aliases, warn=False)
    lib = [t for t in lib if t[0] != cmdr]
    rec = {n: r for n, r in lib}
    rec[cmdr] = index[cmdr.lower()]
    return lib, rec


def run(key, index, aliases, trials, deck=None):
    lib, rec = load(key, index, aliases, deck)
    cls = CLASSES[key]
    rng = random.Random(SEED)
    out, why = [], {}
    for _ in range(trials):
        tr = cls(lib, rng, rec)
        for T in range(1, TURNS + 1):
            tr.turn(T)
            if tr.tbl.done:
                break
        out.append((tr.tbl.decap, tr.tbl.table))
        if tr.tbl.done:
            k = (tr.why or "?").replace(" (next turn)", "")
            why[k] = why.get(k, 0) + 1
    return out, len(lib), why


def _mode(key, label):
    def fn(index, aliases, trials, deck=None):
        res, n, why = run(key, index, aliases, trials, deck)
        print(f"\n### {label}   library {n} + commander   trials={trials} seed={SEED}")
        slc.report_clock(res, SHOW, TURNS, trials)
        tot = sum(why.values()) or 1
        print("  kill delivered by: " + "  |  ".join(
            "%s %.0f%%" % (k, 100 * v / tot) for k, v in sorted(why.items(), key=lambda x: -x[1])))
    return fn


MODES = {"sanar": _mode("sanar", "SANAR (UR control-storm)"),
         "goblin": _mode("goblin", "THE GREAT GOBLIN (BR)"),
         "goblin_tuned": _mode("goblin_tuned", "THE GREAT GOBLIN — TUNED (BR)"),
         "gray": _mode("gray", "GRAY AND ADIRA (UR)")}

if __name__ == "__main__":
    slc.run_cli(__doc__, MODES, default_trials=20000)

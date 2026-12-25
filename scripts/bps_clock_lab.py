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
         "Springleaf Drum": (1, 1), "Thought Vessel": (2, 1),
         # Chrome Mox: free rock; the imprinted card it exiles is NOT charged (optimistic)
         "Chrome Mox": (0, 1)}
# one-shot rituals: name -> net mana THIS turn (card is spent). Cast rituals count as
# instant/sorcery (Sanar) and noncreature (G&A) spells. Simian Spirit Guide is exiled, not cast.
RITUALS = {"Rite of Flame": 1, "Desperate Ritual": 1, "Pyretic Ritual": 1, "Dark Ritual": 2,
           "Simian Spirit Guide": 1, "Infernal Plunge": 2, "Jeweled Amulet": 1,
           "Brightstone Ritual": 0, "Battle Hymn": 0, "Songs of the Damned": 0,   # dynamic
           # GC fast mana as one-shots (their {4} untaps are never worth it in a goldfish)
           "Mana Vault": 2, "Grim Monolith": 1}
NOT_CAST = {"Simian Spirit Guide"}
# cantrips: name -> (cost, seen, taken). Taken includes replacing itself.
CANTRIPS = {"Brainstorm": (1, 3, 1), "Ponder": (1, 3, 1), "Preordain": (1, 3, 1),
            "Consider": (1, 2, 1), "Opt": (1, 2, 1), "Gitaxian Probe": (0, 1, 1),
            "Expressive Iteration": (2, 3, 2), "Frantic Search": (0, 3, 1),
            "Cerulean Wisps": (1, 1, 1), "Chart a Course": (2, 2, 1),
            "Faithless Looting": (1, 2, 1), "Deadly Dispute": (2, 2, 2),
            "Strike It Rich": (1, 0, 0),
            # 2026-12-06 Goblin surplus: {1}{B} instant, sac an artifact/creature: draw two
            "Eviscerator's Insight": (2, 2, 2)}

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
           "Diabolic Intent": (2, None),
           # 2026-12-06 surplus subs (text read): Increasing Ambition {4}{B} any card;
           # Grim Servant {3}{B} ETB card with MV <= devotion to black (filter built live)
           "Increasing Ambition": (5, lambda n, r: True), "Grim Servant": (4, None)}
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
        self._lib = None          # (undrawn count, names) — see lib()

    # ---------------------------------------------------------------- helpers
    def cmc(self, n):
        return int(self.rec[n]["cmc"]) if n in self.rec else 0

    def tl(self, n):
        return self.rec[n]["type_line"].split("//")[0] if n in self.rec else ""

    def lib(self):
        """Names still in the undrawn library. Cached on the undrawn count: cards only ever
        leave it here (draw, fetch, pop) or change places inside it, so the same count means
        the same names. A line that puts a card BACK must clear self._lib."""
        left = len(self.g.deck) - self.g.ptr
        if self._lib is None or self._lib[0] != left:
            self._lib = (left, frozenset(n for n, _ in self.g.deck[self.g.ptr:]))
        return self._lib[1]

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
            elif n in ("Deadly Dispute", "Eviscerator's Insight") and not any(
                    "Creature" in self.tl(b) or b in ROCKS for b in self.bf):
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
        for n in sorted(set(self.hand()), key=lambda n: (self.cmc(n), n)):  # name breaks ties: set order is hash-seeded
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
           "Goblin Bombardment", "Viscera Seer", "Ashnod's Altar",
           "Altar of Dementia", "Carrion Feeder")          # surplus subs, any creature, free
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
        # surplus sub (2026-12-06, text read): a Kiki copy of Infernal Captor exploits ITSELF
        # (a creature with exploit may sacrifice itself; its "when exploits" still triggers),
        # takes Kiki, untaps it -> loop. Each loop is a sacrifice -> Mayhem Devil pings 1.
        ("Kiki-Jiki + Infernal Captor + Mayhem Devil",
         [("Kiki-Jiki, Mirror Breaker",), ("Infernal Captor",), ("Mayhem Devil",)],
         frozenset(), "inf"),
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
        if t == "Grim Servant":          # devotion counts the Servant's own {B} (+ hybrids)
            dev = 1 + sum(self.rec[b].get("mana_cost", "").count("B")
                          for b in self.bf if b in self.rec)
            return lambda n, r: r["cmc"] <= dev and not ds.is_land(r)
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

# =============================================================================
# 2026-12-06 — three more Budget Pub Stomper $100 lists, weighed as the SECOND buy beside
# Magda (alternatives to the tuned Great Goblin). Transcripts read in full 2026-12-06
# (8Dt0vm1hSkA Dack, ILg79DR_q20 Brago, xeTaX_8F_f8 Tom/Bert/William + Moxfield
# NDyw3DTC_kSfRz_UXRim0Q). Every card below read 2026-12-06 via the oracle dump /
# card_lookup.py; Vibranium Dynamo = Thran Dynamo and Shadowbringers = Dovin's Veto
# (Scryfall flavor_name, added to REF_Reskin_Aliases the same day).
#
#   dack   Dack Fayden, Helping Hand (mono-W stax). ETB: reveal until X creatures (X = #opps),
#          put them onto the battlefield, they go to opponents goaded. The ETB TRIGGERS of
#          those creatures are OURS (we controlled them as they entered) and every
#          exile-and-return effect returns cards under their OWNER's control (us). The deck's
#          9 creatures are only blinkers / exile-until-leaves creatures + Radiant Solar
#          ("this or another nontoken creature you control enters: venture"), so each reveal
#          either re-blinks Dack (Felidar / Resto / Flickerwisp) or routes pieces back to us;
#          Resto+Felidar (or Fiend Hunter+Werefox+All-Fates) loops + Solar = infinite venture.
#          Abdel + a blinker = infinite tokens AND infinite mana (blinked rocks return
#          untapped) — the backup when Solar is in hand (hard-cast it off the infinite mana).
#          MODEL: the kill is "Dack resolves" (6 mana, 5 with Pearl Medallion). The trace is
#          plausible but NOT verified card-by-card for every reveal order; creator reports
#          cEDH event wins (unverified). Solar in hand with Abdel gone -> cast Solar first.
#   brago  Brago, King Eternal (UW blink-control). Brago connects -> blink any of our nonland
#          permanents; Strionic Resonator / Peter Parker's Camera ({2},{T}: copy a trigger)
#          copies the trigger, the blink untaps the copier and the rocks, so >=2 mana from
#          NONLAND permanents (Sol Ring; two 1-rocks; Basalt Monolith; Gold Pan's Treasure;
#          Cloud of Faeries / Peregrine Drake untapping lands) loops forever. Codex Shredder in
#          the loop = infinite mill (decap = table at their draw; counted on our turn).
#          Without Shredder: >=3 loop mana + an ETB-draw permanent draws the deck -> Borne
#          Upon a Wind -> flash Shredder (modelled as a kill).
#          HOUSE RULE: the creator's extra-turn loop (Invasion of Arcavios / Archaeomancer +
#          Temporal Manipulation / Walk the Aeons) is a repeatable extra-turn chain — OUT in
#          this pod (REF_Bracket_3_House_Rules). Not modelled; Walk the Aeons + Temporal
#          Manipulation should be cut if built.
#          OPTIMISTIC: Brago always connects (2/4 flyer, no blockers, no removal).
#   tbw    Tom, Bert, and William (BG Hulk). {1}, sac another creature: draw its power,
#          discard one; on death it returns as an artifact (keeps the ability). Kill lines:
#          * Protean Hulk dies (TBW {1} / Viscera Seer) -> Melira + Viscera Seer + Lesser
#            Masticore + Disciple of the Vault (MV 2+1+2+1 = 6): Masticore persists forever
#            under Melira, Disciple drains per artifact death. Hulk reaches the battlefield via
#            entomb + reanimate, Final Parting, Pattern of Rebirth, Eldritch Evolution off a
#            5-drop (TBW itself — it comes back as the artifact outlet), or hard-cast.
#          * Witherbloom Apprentice + Chain of Smog (target self, copy forever: magecraft).
#          TBW engine: sac fatties (Slumbering Trudge X=0, Lupine, Relic Golem, Hunted Horror,
#          Hammerskull, Shakedown, Bygone Colossus warp, Wall of Blood paying life) to draw;
#          the discard bins Hulk.
#          OMITTED: Devoted Druid + Hazel's Brewmaster infinite G (no outlet in the list),
#          Culling Ritual, Selvala's draw, Peat Bog / Twilight Mire extras.
# =============================================================================
DECKS.update({
    "dack": (ROOT / "decks" / "foreign-aid-20261220.txt", "Dack Fayden, Helping Hand"),  # promoted 2026-12-20 as Foreign Aid; was considering/dack-fayden-ext-20261206.txt
    "brago": (CONS / "brago-ext-20261206.txt", "Brago, King Eternal"),
    "tbw": (CONS / "tom-bert-william-ext-20261206.txt", "Tom, Bert, and William"),
})


def _art(n, r):
    return "Artifact" in r["type_line"]


def _crt(n, r):
    return "Creature" in r["type_line"]


class _NamedRocks(Base):
    """Base + per-deck rock table, rock NAMES tracked on the battlefield."""
    ROCKS = ROCKS

    def __init__(self, lib, rng, rec):
        super().__init__(lib, rng, rec)
        self.g.rocks = self.ROCKS
        self.rng = rng

    def deploy(self):
        before = [n for n, _ in self.g.hand if n in self.ROCKS]
        self.g.deploy_rocks()
        after = [n for n, _ in self.g.hand if n in self.ROCKS]
        for n in before:
            if n in after:
                after.remove(n)
            else:
                self.bf.add(n)
                self.cast_nc = True

    def burst(self):            # these lists run no RITUALS-table cards (Amulet handled below)
        return 0


# ----------------------------------------------------------------------------- Dack
DACK_TAPPED = {"Remote Farm", "Ruins of Trokair", "Untaidake, the Cloud Keeper"}
DACK_CRITTERS = ("Abdel Adrian, Gorion's Ward", "All-Fates Stalker", "Bronzebeak Foragers",
                 "Felidar Guardian", "Fiend Hunter", "Flickerwisp", "Radiant Solar",
                 "Restoration Angel", "Werefox Bodyguard")


class Dack(_NamedRocks):
    CMDR = "Dack Fayden, Helping Hand"
    ROCKS = dict(ROCKS, **{"Coalition Relic": (3, 1), "Thran Dynamo": (4, 3),
                           "Vibranium Dynamo": (4, 3), "Serum Powder": (3, 1),
                           "Tooth of Ramos": (3, 1), "Component Pouch": (3, 1),
                           "Liquimetal Torque": (2, 1)})

    def __init__(self, lib, rng, rec):
        super().__init__(lib, rng, rec)
        self.lands_bf = []
        self.oneshot = []        # [amount, first usable turn, tag] — consumed by the kill
        self.powerstones = []    # turns Worn Powerstone was cast (online the turn after)
        self.farm = 0            # Remote Farm WW taps left (+1 each over a basic)
        self.untai = 0           # turn Untaidake was played (enters tapped)
        self.T = 0

    def turn(self, T):
        g = self.g
        self.T = T
        if self.pending_kill:
            self.tbl.kill_all(T); self.why = self.pending_kill
            return
        self.sick.clear()
        played = g.begin_turn(T)
        if played:
            self.lands_bf.append(played)
            if played in DACK_TAPPED:
                g.avail -= 1
            if played == "Remote Farm":
                self.farm = 2
            if played == "Untaidake, the Cloud Keeper":
                self.untai = T
            if played == "Crystal Vein":
                self.oneshot.append([1, T, played])
            if played == "Ruins of Trokair":
                self.oneshot.append([1, T + 1, played])
        if self.farm and played != "Remote Farm" and "Remote Farm" in self.lands_bf:
            g.avail += 1; self.farm -= 1
        g.avail += 2 * sum(1 for t in self.powerstones if t < T)
        self.deploy()
        if self.try_kill(T):
            return
        self.develop(T)

    def dack_mana(self):
        T = self.T
        m = self.total() + sum(a for a, t, _ in self.oneshot if t <= T)
        # Untaidake ({T}, 2 life: CC for legendary spells) = +1 over a basic once untapped.
        # Great Hall ({1},{T}: two) nets the same as tapping it for {C}: a fixer, no bonus.
        # Tooth of Ramos can also be sacrificed for one more {W}.
        m += 1 if "Tooth of Ramos" in self.bf else 0
        if self.untai and self.untai < T:
            m += 1
        return m

    def dack_cost(self):
        return self.cmc(self.CMDR) - (1 if "Pearl Medallion" in self.bf else 0)

    def chain_ok(self):
        lib = self.lib()
        if "Radiant Solar" in lib or "Radiant Solar" in self.bf:
            return True
        # Solar in hand: Abdel + a blinker = infinite mana -> hard-cast Solar mid-chain
        return "Abdel Adrian, Gorion's Ward" in lib and \
            sum(1 for c in ("Felidar Guardian", "Restoration Angel", "Fiend Hunter",
                            "Werefox Bodyguard", "All-Fates Stalker") if c in lib) >= 1

    def try_kill(self, T):
        if self.CMDR in self.bf:
            return False
        if self.dack_mana() >= self.dack_cost() and self.chain_ok():
            label = "Dack resolves -> blink chain + Radiant Solar" if \
                "Radiant Solar" in self.lib() or "Radiant Solar" in self.bf else \
                "Dack resolves -> Abdel infinite mana -> hard-cast Solar"
            # cast: the turn's mana and ready one-shots are spent (matters only if answered)
            self.oneshot = [o for o in self.oneshot if o[1] > T]
            self.g.avail = 0; self.tre = 0
            self.bf.add(self.CMDR); self.sick.add(self.CMDR)
            self.last_plan = [(self.CMDR, None)]
            self.finish("dack", label, T)
            return True
        return False

    def develop(self, T):
        g = self.g
        T1 = T + 1

        def pay(c):
            if g.avail + self.tre >= c:
                a = min(c, g.avail); g.avail -= a; self.tre -= c - a
                return True
            return False
        # Solar stuck in hand with no Abdel route: cast Solar so Dack's reveals see it
        if g.has("Radiant Solar") and not self.chain_ok() and pay(6):
            self.put("Radiant Solar")
        for n, c in (("Pearl Medallion", 2), ("Worn Powerstone", 3), ("Basalt Monolith", 3),
                     ("Bucknard's Everfull Purse", 2)):
            if g.has(n) and pay(c):
                self.put(n)
                if n == "Worn Powerstone":
                    self.powerstones.append(T)
                elif n == "Basalt Monolith":         # cast, leave untapped: +3 on a later turn
                    self.oneshot.append([3, T1, n])
                elif n == "Bucknard's Everfull Purse":  # later: {1},{T} -> d4 Treasures
                    self.oneshot.append([self.rng.randint(1, 4) - 1, T1, n])
        if g.has("Lotus Bloom"):                     # suspend 3 for {0}
            g.discard("Lotus Bloom"); g.yard.pop()
            self.oneshot.append([3, T + 3, "Lotus Bloom"])
        if g.has("Jeweled Amulet"):
            g.discard("Jeweled Amulet"); g.yard.pop(); self.bf.add("Jeweled Amulet")
        if "Jeweled Amulet" in self.bf and not any(t == "Jeweled Amulet" for *_x, t in
                                                   self.oneshot) and pay(1):
            self.oneshot.append([1, T1, "Jeweled Amulet"])


# ----------------------------------------------------------------------------- Brago
BRAGO_ENGINE = ("Strionic Resonator", "Peter Parker's Camera")
BRAGO_DRAW = {"Prophetic Prism": 1, "Ichor Wellspring": 1, "Wall of Omens": 1,
              "Aether Channeler": 1}
BRAGO_DRAWERS = ("Prophetic Prism", "Ichor Wellspring", "Wall of Omens", "Aether Channeler",
                 "Candlekeep Sage", "Plagon, Lord of the Beach")
BRAGO_TUT = {"Whir of Invention": (3, _art), "Scour for Scrap": (4, _art),
             "Muddle the Mixture": (3, _mv(2)),          # transmute {1}{U}{U}
             "Trinket Mage": (3, lambda n, r: _art(n, r) and r["cmc"] <= 1),
             "Tribute Mage": (3, lambda n, r: _art(n, r) and r["cmc"] == 2),
             "Reshape": (2, None)}                       # sac an artifact (filter built live)


class Brago(_NamedRocks):
    CMDR = "Brago, King Eternal"
    TUT = BRAGO_TUT
    ROCKS = {"Sol Ring": (1, 2), "Arcane Signet": (2, 1), "Azorius Signet": (2, 1),
             "Fellwar Stone": (2, 1), "Mind Stone": (2, 1), "Talisman of Progress": (2, 1),
             "Thought Vessel": (2, 1), "Liquimetal Torque": (2, 1)}
    LINES = [
        ("Brago + Resonator/Camera + Codex Shredder (infinite mill)",
         [("Brago, King Eternal",), BRAGO_ENGINE, ("Codex Shredder",)],
         frozenset({"Brago, King Eternal"}), "mill"),
        ("Brago + Resonator/Camera draw-out -> Borne -> Shredder",
         [("Brago, King Eternal",), BRAGO_ENGINE, BRAGO_DRAWERS],
         frozenset({"Brago, King Eternal"}), "draw"),
    ]
    ENGINES = ("Lightning Greaves", "Trinket Mage", "Tribute Mage", "Plagon, Lord of the Beach",
               "Candlekeep Sage", "Prophetic Prism", "Ichor Wellspring")
    HOLD = ("Phyrexian Metamorph", "Invasion of Arcavios")

    def turn(self, T):
        g = self.g
        if T > 1:
            self.sick.clear()
        self.cast_ios = self.cast_nc = False
        g.begin_turn(T)
        self.deploy()
        if self.try_kill(T):
            return
        self.develop(T)

    def tutor_filter(self, t):
        if t == "Reshape":
            return _art if any(_art(b, self.rec[b]) for b in self.bf if b in self.rec) else None
        return super().tutor_filter(t)

    def run_tutor(self, t, piece):
        super().run_tutor(t, piece)
        for m in ("Trinket Mage", "Tribute Mage"):       # the tutor is a creature: it stays
            if (t == m or (isinstance(t, tuple) and m in t)) and self.g.take_yard(m):
                self.bf.add(m); self.sick.add(m)

    def brago_ready(self):
        return self.CMDR in self.bf and (self.CMDR not in self.sick or
                                         "Lightning Greaves" in self.bf)

    def develop(self, T):
        # plan the line as if Brago were online, so pieces are deployed / tutored on the
        # turns before Brago can attack (the kill check itself still requires it ready)
        self.planning = True
        try:
            super().develop(T)
        finally:
            self.planning = False

    def acquire(self, piece, used, ready, this_turn=True):
        if piece == self.CMDR:
            if self.brago_ready() or getattr(self, "planning", False):
                return 0, None
            if self.CMDR not in self.bf and "Lightning Greaves" in self.bf:
                return self.cmc(piece), None              # cast, equip {0}: haste
            if self.CMDR not in self.bf and self.g.has("Lightning Greaves"):
                return self.cmc(piece) + 2, None
            return INF, None
        return super().acquire(piece, used, ready, this_turn)

    def loop_mana(self, extra=()):
        bf = self.bf | set(extra)
        m = sum(self.ROCKS[n][1] for n in bf if n in self.ROCKS)
        m += 3 * ("Basalt Monolith" in bf) + ("Gold Pan" in bf)
        m += min(2, self.g.lands) * ("Cloud of Faeries" in bf)
        m += min(5, self.g.lands) * ("Peregrine Drake" in bf)
        if "Phyrexian Metamorph" in bf:
            m += max([3 * ("Basalt Monolith" in bf)] +
                     [self.ROCKS[n][1] for n in bf if n in self.ROCKS])
        return m

    def try_kill(self, T):
        for label, alts, ready, kind in self.LINES:
            cost, plan = self.line_cost(alts, ready)
            if cost >= INF:
                continue
            pieces = {p for p, _ in plan}
            lm = self.loop_mana(pieces)
            if lm < 2:
                continue
            if kind == "draw" and lm < 3:
                continue
            if cost + 2 > self.total():                  # first copy's {2}
                continue
            self.last_plan = list(plan)
            for p, _t in plan:                            # pieces land (for a scripted answer)
                if p != self.CMDR and self.g.has(p):
                    self.g.discard(p); self.g.yard.pop()
                self.bf.add(p)
            self.finish(kind, label, T)
            return True
        return False

    def wanted_artifact(self, f):
        lib = self.lib()
        for want in ("Peter Parker's Camera", "Strionic Resonator", "Codex Shredder",
                     "Sol Ring", "Gold Pan", "Lightning Greaves", "Talisman of Progress",
                     "Azorius Signet", "Arcane Signet"):
            if want in lib and f(want, self.rec[want]) and not self.g.has(want) and \
                    want not in self.bf:
                if want in BRAGO_ENGINE and any(e in self.bf or self.g.has(e)
                                                for e in BRAGO_ENGINE):
                    continue
                return want
        return None

    def cast_perm(self, n):
        ok = super().cast_perm(n)
        if ok and n in ("Trinket Mage", "Tribute Mage"):
            w = self.wanted_artifact(self.TUT[n][1])
            if w:
                self.g.fetch(w)
        if ok and n in BRAGO_DRAW:
            self.g.draw(BRAGO_DRAW[n])
        if ok and n == "Plagon, Lord of the Beach":
            self.g.draw(self.plagon())
        return ok

    def plagon(self):
        k = 0
        for b in self.bf:
            r = self.rec.get(b)
            if r and "Creature" in r["type_line"]:
                try:
                    if int(r.get("toughness") or 0) > int(r.get("power") or 0):
                        k += 1
                except ValueError:
                    pass
        return k

    def engine_tick(self, T):
        # Brago connects (goldfish): blink every ETB-value permanent once
        if not self.brago_ready():
            return
        g = self.g
        for n in list(self.bf):
            if n in ("Trinket Mage", "Tribute Mage"):
                w = self.wanted_artifact(self.TUT[n][1])
                if w:
                    g.fetch(w)
            elif n in BRAGO_DRAW:
                g.draw(BRAGO_DRAW[n])
            elif n == "Plagon, Lord of the Beach":
                g.draw(self.plagon())
            elif n == "Gold Pan":
                self.tre += 1
        if "Candlekeep Sage" in self.bf:                 # blink Brago too: LTB + ETB draws
            g.draw(2)
        if "Welcoming Vampire" in self.bf:
            g.draw(1)


# ----------------------------------------------------------------------------- TBW
TBW_DORKS = {"Llanowar Elves": 1, "Elvish Mystic": 1, "Fyndhorn Elves": 1, "Arbor Elf": 1,
             "Elves of Deep Shadow": 1, "Joraga Treespeaker": 1, "Devoted Druid": 1,
             # 2026-12-06 surplus variants (owned, undeployed)
             "Birds of Paradise": 1, "Delighted Halfling": 1, "Llanowar Loamspeaker": 1,
             "Skull Prophet": 1, "Nightshade Dryad": 1}
TBW_PKG = ("Melira, Sylvok Outcast", "Viscera Seer", "Lesser Masticore",
           "Disciple of the Vault")
# free sac-outlet creatures the Hulk can fetch in the Seer's slot (both MV 1, so the pile
# still totals 6): Carrion Feeder "Sacrifice a creature: put a +1/+1 counter on this".
TBW_OUTLETS = ("Viscera Seer", "Carrion Feeder")
TBW_REAN = {"Animate Dead": 2, "Persist": 2, "Life // Death": 2, "Footsteps of the Goryo": 3,
            "Phyrexian Delver": 5,
            # surplus variants: Necromancy {2}{B}, Zombify {3}{B}, Dread Return {2}{B}{B},
            # Cauldron of Essence {1}{B}{G} + {1}{B}{G},{T},sac a creature (3 once it is down)
            "Necromancy": 3, "Zombify": 4, "Dread Return": 4, "Cauldron of Essence": 6}
TBW_ENTOMB = {"Unmarked Grave": 2, "Buried Alive": 3, "Lively Dirge": 3, "Dina's Guidance": 3}
TBW_PUMP = {"Invigorate": (0, 4), "Might of Old Krosa": (1, 4), "Phytoburst": (2, 5)}
TBW_TUT = {"Wishclaw Talisman": (3, lambda n, r: True), "Splinter's Technique": (4, lambda n, r: True),
           "Increasing Ambition": (5, lambda n, r: True),
           "Final Parting": (5, lambda n, r: True), "Shred Memory": (3, _mv(2)),
           "Dina's Guidance": (3, _crt), "Jarad's Orders": (4, _crt)}
HULK = "Protean Hulk"
TBW_COST = {"Bygone Colossus": 3, "Slumbering Trudge": 1}     # warp / X=0


class TBW(_NamedRocks):
    CMDR = "Tom, Bert, and William"
    TUT = TBW_TUT
    ROCKS = dict(ROCKS, **{"Utopia Sprawl": (1, 1), "Wild Growth": (1, 1),
                           "Talisman of Resilience": (2, 1)})
    LINES = [("Witherbloom Apprentice + Chain of Smog",
              [("Witherbloom Apprentice",), ("Chain of Smog",)], frozenset(), "inf")]
    ENGINES = ("Viscera Seer", "Fauna Shaman", "Selvala, Heart of the Wilds",
               "Priest of Titania")
    HOLD = ("Animate Dead", "Lesser Masticore", "Bygone Colossus", "Hazel's Brewmaster",
            "Chrome Mox", "Mana Vault", "Grim Monolith")   # surplus_ramp / ONESHOT handle these

    def __init__(self, lib, rng, rec):
        super().__init__(lib, rng, rec)
        self.life = 40
        names = {n for n, _ in lib}
        seer = next((o for o in TBW_OUTLETS if o in names), "Viscera Seer")
        self.pkg = tuple(seer if p == "Viscera Seer" else p for p in TBW_PKG)
        self.seer = seer

    def cmc(self, n):
        return TBW_COST.get(n, super().cmc(n))

    # one-shot fast mana: net mana THIS turn, card spent. Mana Vault {1} -> {C}{C}{C} once
    # (its {4} untap is never worth it in a goldfish), so it is a +2 ritual.
    ONESHOT = (("Dark Ritual", 2), ("Mana Vault", 2), ("Grim Monolith", 1),
               ("Elvish Spirit Guide", 1))

    def burst(self):
        return sum(net for n, net in self.ONESHOT if self.g.has(n))

    def spend(self, c):
        if c <= 0:
            return True
        if c > self.total():
            return False
        base = self.g.avail + self.tre
        if c > base:                          # fire rituals only when short
            for n, net in self.ONESHOT:
                if c > self.g.avail + self.tre and self.g.has(n):
                    self.g.discard(n); self.g.avail += net
        a = min(c, self.g.avail); self.g.avail -= a; c -= a
        self.tre -= c
        return True

    def power(self, n):
        try:
            return int(self.rec[n].get("power") or 0)
        except (ValueError, KeyError):
            return 0

    def dork_mana(self):
        m = 0
        for b in self.bf:
            if b in self.sick:
                continue
            if b in TBW_DORKS:
                m += TBW_DORKS[b]
            elif b == "Priest of Titania":
                m += sum(1 for e in self.bf if "Elf" in self.tl(e))
            elif b == "Selvala, Heart of the Wilds":
                m += max([self.power(c) for c in self.bf if _crt(c, self.rec[c])] + [0]) - 1
        return max(m, 0)

    def turn(self, T):
        g = self.g
        if T > 1:
            self.sick.clear()
        self.cast_ios = self.cast_nc = False
        g.begin_turn(T)
        g.avail += self.dork_mana()
        self.deploy()
        self.surplus_ramp()
        if self.try_kill(T):
            return
        self.develop(T)
        self.try_kill(T)                       # second main: after the TBW draws

    def surplus_ramp(self):
        """Surplus-variant ramp the rock table can't express."""
        g = self.g
        # Chrome Mox: free rock, but imprinting exiles a nonartifact nonland card
        if g.has("Chrome Mox"):
            keep = (set(TBW_REAN) | set(self.pkg) | set(TBW_ENTOMB) | set(self.TUT) |
                    {HULK, "Worldly Tutor", "Greater Good", "Fierce Empath", "Pattern of Rebirth",
                     "Chain of Smog", "Witherbloom Apprentice", "Eldritch Evolution"})
            fod = [n for n in self.hand() if n != "Chrome Mox" and n in self.rec and
                   not ds.is_land(self.rec[n]) and not _art(n, self.rec[n]) and n not in keep]
            if fod:
                g.discard("Chrome Mox"); g.yard.pop(); self.bf.add("Chrome Mox")
                x = max(fod, key=self.cmc)
                g.discard(x); g.yard.pop()                      # exiled, not binned
                g.rock_out += 1; g.avail += 1
        # Sakura-Tribe Elder: {1}{G}, sac -> basic onto the battlefield TAPPED (mana next turn)
        if g.has("Sakura-Tribe Elder") and g.avail + self.tre >= 2:
            self.spend(2); g.discard("Sakura-Tribe Elder")
            g.lands += 1                                       # counted from next begin_turn

    # -- Hulk line ------------------------------------------------------------
    def outlet(self):
        if self.seer in self.bf or self.g.has(self.seer) or "Greater Good" in self.bf:
            return 0                            # (a Seer in hand is paid inside pkg_cost)
        return 1 if self.CMDR in self.bf else INF

    def pkg_cost(self):
        lib, c = self.lib(), 0
        for p in self.pkg:
            if p in self.bf or p in lib:
                continue
            if self.g.has(p):
                c += self.cmc(p)
            else:
                return INF
        return c

    def rean(self):
        best = min([v for k, v in TBW_REAN.items() if self.g.has(k)] + [INF])
        if "Apprentice Necromancer" in self.bf and "Apprentice Necromancer" not in self.sick:
            best = min(best, 1)
        if "Cauldron of Essence" in self.bf and any(_crt(b, self.rec[b]) for b in self.bf
                                                   if b in self.rec):
            best = min(best, 3)                  # {1}{B}{G},{T}, sac a creature (sorcery)
        return best

    def hand_hulk(self):
        """Cost to put a Hulk IN HAND onto the battlefield."""
        r = self.rean()
        opts = [7]
        if self.g.has("Chain of Smog"):
            opts.append(2 + r)
        if self.CMDR in self.bf and any(_crt(b, self.rec[b]) for b in self.bf
                                        if b != self.CMDR and b in self.rec):
            opts.append(1 + r)                   # sac-draw, discard the Hulk
        if "Fauna Shaman" in self.bf and "Fauna Shaman" not in self.sick:
            opts.append(1 + r)
            if "Phyrexian Delver" in self.lib():
                opts.append(1 + 5)               # discard Hulk, fetch + cast Delver
        if "Greater Good" in self.bf and any(_crt(b, self.rec[b]) for b in self.bf
                                            if b in self.rec):
            opts.append(0 + r)                   # sac anything, discard 3 incl. the Hulk
        return min(opts)

    def lib_hulk(self):
        """Cost to put a Hulk still in the LIBRARY onto the battlefield."""
        r, lib, opts = self.rean(), self.lib(), []
        for k, v in TBW_ENTOMB.items():
            if self.g.has(k):
                opts.append(v + r)
        if self.g.has("Final Parting"):
            opts.append(5 + min(r, 2 if {"Persist", "Animate Dead"} & lib else INF))
        if self.g.has("Jarad's Orders"):
            opts.append(4 + min(r, 5 if "Phyrexian Delver" in lib else INF))
        big = any(b in self.bf and _crt(b, self.rec[b]) and self.rec[b]["cmc"] >= 5
                  for b in self.bf if b in self.rec)
        if self.g.has("Eldritch Evolution") and big:
            opts.append(3)
        if "Pattern of Rebirth" in self.bf:
            opts.append(0)                       # sac the enchanted creature (outlet below)
        elif self.g.has("Pattern of Rebirth") and any(_crt(b, self.rec[b]) for b in self.bf
                                                     if b in self.rec):
            opts.append(4)
        for t in ("Wishclaw Talisman", "Splinter's Technique", "Increasing Ambition"):
            if self.g.has(t):
                opts.append(self.TUT[t][0] + self.hand_hulk())
        if self.g.has("Fierce Empath"):
            # ETB: creature card MV>=6 to hand; the Empath itself is then sac fodder for the
            # TBW / Greater Good discard routes
            disc = [self.hand_hulk() - r] if r < INF else []
            if self.CMDR in self.bf:
                disc.append(1)
            if "Greater Good" in self.bf:
                disc.append(0)
            if r < INF and disc:
                opts.append(3 + min(disc) + r)
            opts.append(3 + 7)                   # or hard-cast the Hulk
        return min(opts + [INF])

    def hulk_cost(self):
        if HULK in self.bf:
            hb = 0
        elif self.g.in_yard(HULK):
            hb = self.rean()
        elif self.g.has(HULK):
            hb = self.hand_hulk()
        elif HULK in self.lib():
            hb = self.lib_hulk()
        else:
            return INF
        o = self.outlet()
        if "Pattern of Rebirth" in self.bf and HULK in self.lib() and hb == 0:
            o = o + o                            # sac the enchanted creature, then the Hulk
        return hb + o + self.pkg_cost()

    def try_kill(self, T):
        if self.tbl.done:
            return True
        c = self.hulk_cost()
        if c < INF and c <= self.total():
            # an answer (counter the reanimation / exile the yard) costs the enabler card
            en = [k for k in list(TBW_REAN) + list(TBW_ENTOMB) +
                  ["Final Parting", "Jarad's Orders", "Eldritch Evolution"] if self.g.has(k)]
            if en:
                self.g.discard(min(en, key=self.cmc))
            elif "Pattern of Rebirth" in self.bf:
                self.bf.discard("Pattern of Rebirth")
            self.last_plan = []
            self.finish("hulk", "Protean Hulk -> Melira/Seer/Masticore/Disciple", T)
            return True
        return super().try_kill(T)

    def execute(self, plan):
        pass                                     # every line ends the game

    # -- development ------------------------------------------------------------
    def discard_one(self):
        h = self.hand()
        keep = set(TBW_REAN) | set(self.pkg) | {"Chain of Smog", "Witherbloom Apprentice"}
        if HULK in h:
            pick = HULK
        else:
            lands = [n for n in h if ds.is_land(self.rec[n])]
            if lands and (len(lands) >= 2 or self.g.lands >= 5):
                pick = lands[0]
            else:
                rest = [n for n in h if n not in keep] or h
                pick = max(rest, key=lambda n: self.cmc(n)) if rest else None
        if pick:
            self.g.discard(pick); self._yard(pick)

    def sac_draw(self, n, power):
        self.bf.discard(n); self.sick.discard(n)
        self.g.yard.append((n, self.rec[n]))
        self.g.draw(max(power, 0))
        self.discard_one()

    def cast_perm(self, n):
        ok = super().cast_perm(n)
        if ok and n == "Ruthless Technomancer":
            fod = [b for b in self.bf if b not in (n, self.CMDR) and b in self.rec and
                   _crt(b, self.rec[b]) and b not in self.pkg and b not in TBW_DORKS]
            if fod:
                b = max(fod, key=self.power)
                self.tre += self.power(b)
                self.bf.discard(b); self.g.yard.append((b, self.rec[b]))
        if ok and n == "Hunted Horror":
            pass                                 # opponent's 3/3s: goldfish ignores
        return ok

    def engine_tick(self, T):
        g = self.g
        self.surplus_tick(T)
        if self.CMDR not in self.bf:
            return
        # warp Bygone Colossus straight into the outlet
        if g.has("Bygone Colossus") and self.total() >= 4:
            self.spend(3); g.discard("Bygone Colossus"); g.yard.pop()
            self.bf.add("Bygone Colossus")
        for _ in range(4):
            if self.total() < 1:
                break
            fod = [b for b in self.bf if b != self.CMDR and b in self.rec and
                   _crt(b, self.rec[b]) and b not in self.pkg and
                   b not in ("Witherbloom Apprentice", "Apprentice Necromancer")]
            if not fod:
                break
            if "Wall of Blood" in fod and self.life > 15:
                pay = self.life - 15
                self.life -= pay; self.spend(1); self.sac_draw("Wall of Blood", pay)
                continue
            b = max(fod, key=self.power)
            p = self.power(b)
            if p < 3:
                pump = [k for k in TBW_PUMP if g.has(k) and self.total() >= 1 + TBW_PUMP[k][0]]
                if not pump:
                    # spare mana late: loot with a spent dork / x-1 rather than idle
                    if p >= 1 and self.total() >= 4 and b not in self.sick:
                        self.spend(1); self.sac_draw(b, p)
                        continue
                    break
                k = pump[0]
                self.spend(TBW_PUMP[k][0]); g.discard(k); self._yard(k)
                p += TBW_PUMP[k][1]
            self.spend(1); self.sac_draw(b, p)
        # Fauna Shaman: discard a creature -> search a creature
        if "Fauna Shaman" in self.bf and "Fauna Shaman" not in self.sick and self.total() >= 1:
            fodder = HULK if g.has(HULK) else next((n for n in self.hand() if n in self.rec and
                     _crt(n, self.rec[n]) and n not in self.pkg and n != "Witherbloom Apprentice"),
                     None)
            lib = self.lib()
            want = None
            if fodder == HULK:
                want = next((w for w in ("Phyrexian Delver", "Witherbloom Apprentice")
                             if w in lib), None)
            elif HULK in lib:
                want = HULK
            if fodder and want:
                self.spend(1); g.discard(fodder); self._yard(fodder); g.fetch(want)
        # entomb the Hulk early when a reanimator is already in hand
        if HULK in self.lib() and self.rean() < INF:
            for k, v in sorted(TBW_ENTOMB.items(), key=lambda x: x[1]):
                if g.has(k) and self.total() >= v:
                    self.spend(v); g.discard(k); self._yard(k)
                    for i in range(g.ptr, len(g.deck)):
                        if g.deck[i][0] == HULK:
                            g.yard.append(g.deck.pop(i))
                            break
                    break


    def surplus_tick(self, T):
        g = self.g
        # Greater Good: free sac -> draw power, discard 3. Only for a big body (power >= 4)
        # or to bin a Hulk stuck in hand when a reanimator is ready.
        if "Greater Good" in self.bf:
            fod = [b for b in self.bf if b != self.CMDR and b in self.rec and
                   _crt(b, self.rec[b]) and b not in self.pkg and b not in TBW_DORKS]
            if fod:
                b = max(fod, key=self.power)
                p = self.power(b)
                if p >= 4 or (g.has(HULK) and self.rean() < INF):
                    self.bf.discard(b); self.sick.discard(b)
                    g.yard.append((b, self.rec[b])); g.draw(max(p, 0))
                    for _ in range(3):
                        self.discard_one()
        # Worldly Tutor (instant): at the opponent's end step put the Hulk on top -> drawn next turn
        if g.has("Worldly Tutor") and HULK in self.lib() and not g.has(HULK) \
                and not g.in_yard(HULK) and self.total() >= 1:
            self.spend(1); g.discard("Worldly Tutor")
            d = g.deck
            i = next(i for i in range(g.ptr, len(d)) if d[i][0] == HULK)
            d.insert(g.ptr, d.pop(i))


CLASSES.update({"dack": Dack, "brago": Brago, "tbw": TBW})

# 2026-12-06 follow-up: "can cards I already own make TBW / the Goblin stronger?" Owned,
# undeployed upgrades on top of the full lists. -gc = the 3 free Game Changers (fast mana /
# Worldly); -max = + the other owned adds, at the cost of some interaction (see the write-up).
DECKS.update({
    "tbw_owned_gc": (CONS / "tom-bert-william-owned-gc-20261206.txt", "Tom, Bert, and William"),
    "tbw_owned_max": (CONS / "tom-bert-william-owned-max-20261206.txt", "Tom, Bert, and William"),
    "goblin_owned_gc": (ROOT / "decks" / "collateral-damage-20261220.txt", "The Great Goblin"),  # promoted 2026-12-20 as Collateral Damage; was considering/great-goblin-owned-gc-20261206.txt
    "goblin_owned_max": (CONS / "great-goblin-owned-max-20261206.txt", "The Great Goblin"),
})
CLASSES.update({"tbw_owned_gc": TBW, "tbw_owned_max": TBW,
                "goblin_owned_gc": Goblin, "goblin_owned_max": Goblin})
MODES.update({"dack": _mode("dack", "DACK FAYDEN, HELPING HAND (mono-W)"),
              "brago": _mode("brago", "BRAGO, KING ETERNAL (UW)"),
              "tbw": _mode("tbw", "TOM, BERT, AND WILLIAM (BG Hulk)"),
              "tbw_owned_gc": _mode("tbw_owned_gc", "TBW + OWNED GCs"),
              "tbw_owned_max": _mode("tbw_owned_max", "TBW + OWNED MAX"),
              "goblin_owned_gc": _mode("goblin_owned_gc", "GREAT GOBLIN + OWNED GCs"),
              "goblin_owned_max": _mode("goblin_owned_max", "GREAT GOBLIN + OWNED MAX")})


if __name__ == "__main__":
    slc.run_cli(__doc__, MODES, default_trials=20000)

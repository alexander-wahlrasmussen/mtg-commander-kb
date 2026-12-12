#!/usr/bin/env python3
"""bm_clock_lab.py — kill-turn goldfish + opponent-facing stress for "Bear Market"
(Beorn the Fierce, mono-G). Built 2026-12-07, REVIEWED + REWRITTEN 2026-12-07 (stress test).

Lists (decks/considering/):
  free       bear-market-free-20261207.txt       every card free per free_pool --check
  upgraded   bear-market-upgraded-20261207.txt   free list + the 8-card buy package
  (any other list: --deck <path|stem>)

KILL SHAPE (verified first): find_combos over the free green pool found NO combo using Beorn,
so this is a COMBAT deck: Beorn anthem + go-wide, closed by Craterhoof / a mass pump /
Triumph of the Hordes (infect).

CARD TEXT (card_lookup 2026-12-07, re-read in the stress test):
  Beorn the Fierce   3GG 6/6 trample. Other Bears +2/+2. Beginning of combat on your turn:
                     trample counter on up to one creature you control, it becomes a Bear
                     (permanent, ruling); then if you control 3+ Bears, draw two.
  Maskwood Nexus     4: creatures you control are every creature type (all Bears).
  Craterhoof         5GGG haste; ETB: creatures you control (at resolution) gain trample and
                     +X/+X, X = creatures you control.
  Kalonian Hydra     enters with four +1/+1 counters, trample; attacks: double the +1/+1
                     counters on each creature you control.
  Goreclaw           creature spells with printed power>=4 cost {2} less; WHEN GORECLAW
                     ATTACKS, power>=4 creatures get +1/+1 and trample.
  Selvala            {G},{T}: add X = greatest power (net X-1).
  Great Henge        costs X less (X = greatest power); {T}: GG; nontoken creature ETB:
                     +1/+1 counter and draw.
  Garruk's Uprising  your creatures have trample; ETB draw if power>=4; whenever a creature
                     with power>=4 enters (TOKENS INCLUDED, counters it enters with count), draw.
  Earthcraft         "Tap an untapped creature you control: untap target basic land." The cost
                     has no {T} symbol, so SUMMONING-SICK creatures can pay it — but a creature
                     tapped for it can't attack (no double use).
  Triumph of Hordes  2GG: creatures you control get +1/+1, trample, INFECT until EOT.
  Overwhelming Stmp  3GG: +X/+X and trample, X = greatest power.  Overrun 2GGG +3/+3 trample.
  Predatory Rampage  3GG +3/+3 (no trample).  Return of the Wildspeaker 4G instant: non-Humans
                     +3/+3, OR draw = greatest power among non-Humans.
  The One Ring       {T}: burden counter, draw that many. An artifact — taps the turn it lands.
  Ayula              another Bear enters: two +1/+1 counters on target Bear (or a fight).
  Swiftfoot Boots    equip {1}, hexproof+haste.  Lightning Greaves equip {0}, shroud+haste.
                     One equipment hastes ONE creature per turn (ruling).
  Studious First-Year / Vastlands Scavenger enter "prepared": cast a copy of Rampant Growth /
                     Bind to Life (4G: mill 7, put a creature from among them onto the bf).
  The Earth King     ETB 4/4 Bear token; power>=4 creatures attack -> that many basics, tapped.

BUGS FIXED IN THE 2026-12-07 REVIEW (original numbers: free decap 21/59% by T6/T7, upgraded
36/72%; see analysis/Bear_Market_Stress_Test_2026-12-07.md):
  1. Split-card names: the library carries "Studious First-Year // Rampant Growth" and
     "Vastlands Scavenger // Bind to Life"; the lab matched the bare front name, so neither
     prepared spell ever fired. Names are now normalised to the front face.
  2. Earthcraft: was min(2, creatures-1) mana from creatures that then ALSO attacked. Now each
     creature that won't attack (summoning-sick, 0-power Plants, post-combat non-attackers)
     is tapped for one mana, and a tapped creature can't attack.
  3. Haste equipment: one Boots/Greaves gave haste to two creatures a turn and the equip cost
     was skipped. Now each equipment hastes one creature per turn and pays its equip cost.
  4. Craterhoof / pump spells: the bonus went to creatures cast AFTER the spell resolved, and
     pumps were cast before the turn's creatures were developed. Bonuses now attach only to
     the creatures on the battlefield at resolution; the finisher check runs before and after
     development.
  5. Plants: 0/1 Plants were skipped as attackers even under Craterhoof/Overrun.
  6. Goreclaw's attack trigger applied even when Goreclaw couldn't attack.
  7. Garruk's Uprising ignored tokens and Kalonian Hydra's entering counters.
  8. The One Ring first drew a turn late; Utopia Sprawl / Wild Growth a turn late.
  9. Triumph's kill check counted the whole poison total against each opponent separately.
  Trample is now tracked per creature (innate, Beorn's counter, Uprising, Surrak, Rancor,
  Goreclaw, Craterhoof, Triumph, Stampede, Overrun), which the blocker scenarios need.

RESULTS 2026-12-07 (corrected model, 20k): free T7/T9 (18/57% decap by T6/T7, race 44%);
upgraded T7/T9 (34/71%, race 56%); free-v2 T7/T9 (22/60%, race 47%); upgraded-v2 T7/T9
(38/74%, race 58%). Stress: vs blockers upgraded decap<=T7 71->40%; one answer to Beorn ->42%.

OPTIMISTIC: generic mana (colours/pips ignored); damage spills between opponents at full
efficiency; Selvala/dorks tap at the start of the turn. PESSIMISTIC / OMITTED: commander
damage, Rishkar's "creatures with counters tap for G" (Rishkar is a 1-mana dork here), Augur,
Evercoat hideaway, Little Bear untap, Till and Tend, Nykthos devotion, Mosswort Bridge, Rogue's
Passage, Selvala's draw, The One Ring's protection, Maskwood's token ability.

STRESS SCENARIOS (--mode stress), opponents' interaction on THEIR turn before our turn T:
  cmdr1/cmdr2  Beorn removed the first one/two times he starts our turn on the battlefield
               (+{2} tax each). Stopped by: equipment parked on Beorn (0.85), Snakeskin Veil
               ({G}, 0.8) or Heroic Intervention ({1}{G}, 0.8) with mana left from our turn.
  wipe6/wipe7  a creature wipe before our turn 6/7: every creature dies, Beorn goes home +{2}.
               Heroic Intervention with {1}{G} up saves the board 60% of the time (indestructible
               beats Wrath/Damnation, not Deluge/exile/-X/-X).
  blk-*        opponents hold ground BLOCKERS: n(T) = min(cap, round(rate*(T-3))) across the
               table (scaled by opponents alive), toughness t. Each blocker chumps the biggest
               NON-trampler; once only tramplers are left it soaks t damage from the biggest.
               light (0.5/3/2), base (1/6/3), heavy (1.5/9/4). Finishers are chosen against
               the blocked projection, so the pilot plays around them.
Read the shape and the deltas, not the second decimal.
"""
import importlib.util
import json
import random
from pathlib import Path

ROOT = Path(__file__).parent.parent
_spec = importlib.util.spec_from_file_location(
    "speed_lab_core", Path(__file__).parent / "speed_lab_core.py")
slc = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(slc)
ds = slc.ds

CONS = ROOT / "decks" / "considering"
DECK = CONS / "bear-market-free-20261207.txt"
DECKS = {"free": DECK, "upgraded": CONS / "bear-market-upgraded-20261207.txt",
         # stress-test revisions 2026-12-07: + the free Unnatural Growth + Delighted Halfling
         "free-v2": CONS / "bear-market-free-v2-20261207.txt",
         "upgraded-v2": CONS / "bear-market-upgraded-v2-20261207.txt"}
SEED = 20261207
TURNS = 14
SHOW = [4, 5, 6, 7, 8, 9, 10, 12, 14]
COMMANDER = "Beorn the Fierce"

ROCKS = {"Sol Ring": (1, 2), "Arcane Signet": (2, 1), "Thran Dynamo": (4, 3)}
ONE_SHOT = {"Mana Vault": (1, 3), "Grim Monolith": (2, 3)}           # cost, mana once
DORKS = {"Birds of Paradise": 1, "Delighted Halfling": 1, "Werebear": 1, "Elvish Mystic": 1, "Llanowar Elves": 1,
         "Fyndhorn Elves": 1, "Arbor Elf": 1, "Rishkar, Peema Renegade": 1}
NO_ATTACK = set(DORKS) | {"Selvala, Heart of the Wilds", "Circle of Dreams Druid"}
# ramp spells: name -> (cost, lands to battlefield untapped, tapped, lands to hand)
RAMP = {"Rampant Growth": (2, 0, 1, 0), "Nature's Lore": (2, 1, 0, 0),
        "Harrow": (3, 1, 0, 0),                        # sac one, two untapped: net +1 untapped
        "Cultivate": (3, 0, 1, 1), "Kodama's Reach": (3, 0, 1, 1),
        "Skyshroud Claim": (4, 2, 0, 0), "Utopia Sprawl": (1, 0, 1, 0),
        "Wild Growth": (1, 0, 1, 0)}
DRAW_SPELLS = {"Harmonize": (4, 3)}
EQUIP = {"Swiftfoot Boots": 1, "Lightning Greaves": 0}                # equip cost
INF = 99


def front(nm):
    return nm.split(" // ")[0]


def _oracle():
    d = json.load(open(ROOT / "collection" / "oracle-cards.json", encoding="utf-8"))
    by = {}
    for c in d:
        if c.get("layout") in {"art_series", "token", "double_faced_token", "emblem"}:
            continue
        f = (c.get("card_faces") or [c])[0]
        rec = {"power": f.get("power"), "type": f.get("type_line", ""),
               "cost": f.get("mana_cost", "") or c.get("mana_cost", ""),
               "trample": "Trample" in (f.get("keywords") or c.get("keywords") or [])
               and "trample" in (f.get("oracle_text") or c.get("oracle_text") or "").split("\n")[0].lower()}
        by.setdefault(c["name"], rec)
        if "//" in c["name"]:
            by.setdefault(front(c["name"]), rec)
    return by


ORA = _oracle()


def _pow(nm):
    p = ORA.get(nm, {}).get("power")
    try:
        return int(p)
    except (TypeError, ValueError):
        return 0


def _is_bear(nm):
    t = ORA.get(nm, {}).get("type", "")
    return "Bear" in t.split("—")[-1].split() or nm in ("Three Tree Mascot", "Barkform Harvester")


def _is_creature(rec):
    return "Creature" in rec["type_line"].split("//")[0]


class Crit:
    __slots__ = ("nm", "base", "ctr", "bear", "sick", "token", "human", "plant", "haste_eot",
                 "tr", "ec", "atk")

    def __init__(self, nm, base, bear, token=False, human=False, plant=False):
        self.nm, self.base, self.ctr, self.bear = nm, base, 0, bear
        self.sick, self.token, self.human, self.plant = True, token, human, plant
        self.haste_eot = False
        self.tr = ORA.get(nm, {}).get("trample", False)
        self.ec = False              # tapped for Earthcraft this turn
        self.atk = False             # attacked this turn


BLOCK = {"blk-light": (0.5, 3, 2), "blk": (1.0, 6, 3), "blk-heavy": (1.5, 9, 4)}
SCEN = {
    "base": {}, "cmdr1": dict(cmdr_kills=1), "cmdr2": dict(cmdr_kills=2),
    "wipe6": dict(wipe=6), "wipe7": dict(wipe=7),
    "blk-light": dict(blk=BLOCK["blk-light"]), "blk": dict(blk=BLOCK["blk"]),
    "blk-heavy": dict(blk=BLOCK["blk-heavy"]),
    "blk+cmdr1+wipe7": dict(blk=BLOCK["blk"], cmdr_kills=1, wipe=7),
}


class Trial:
    def __init__(self, library, rng, opts=None, prng=None, trace=False):
        self.g = slc.Goldfish(library, rng, rocks=ROCKS)
        self.tbl = slc.Table()
        self.poison = [0, 0, 0]
        self.o = opts or {}
        self.prng = prng or random.Random(1)
        self.board = []
        self.perm = set()
        self.beorn = None
        self.beorn_cost = 5
        self.aura_mana = 0
        self.equips = []
        self.lands_hand = 0
        self.ring = 0
        self.clues = 0
        self.rancor = False
        self.umbra = False
        self.quest = 0
        self.bind_used = False
        self.bonus = {}
        self.leftover = 0
        self.kills_left = self.o.get("cmdr_kills", 0)
        self.log = [] if trace else None
        self.T = 0

    def L(self, s):
        if self.log is not None:
            self.log.append(f"    T{self.T}: {s}")

    # ---------------------------------------------------------------- helpers
    @property
    def mw(self):
        return "Maskwood Nexus" in self.perm

    def is_bear(self, c):
        return c.bear or self.mw

    def bears(self):
        return sum(1 for c in self.board if self.is_bear(c))

    def power(self, c):
        p = c.base + c.ctr + self.bonus.get(id(c), (0, False, False))[0]
        if self.beorn is not None and c is not self.beorn and self.is_bear(c):
            p += 2
        return int(max(p, 0))

    def maxpow(self):
        return max((self.power(c) for c in self.board), default=0)

    def has_creature(self, nm):
        return any(c.nm == nm for c in self.board)

    def lib_take(self, pred):
        g = self.g
        for i in range(g.ptr, len(g.deck)):
            if pred(front(g.deck[i][0]), g.deck[i][1]):
                card = g.deck[i]
                g.deck[i] = g.deck[-1]
                g.deck.pop()
                return card
        return None

    def has(self, nm):
        return any(front(h) == nm for h, _ in self.g.hand)

    def hand_rec(self, nm):
        return next(r for h, r in self.g.hand if front(h) == nm)

    def hand_pop(self, nm):
        i = next(i for i, (h, _) in enumerate(self.g.hand) if front(h) == nm)
        return self.g.hand.pop(i)

    def fetch_basic(self):
        return self.lib_take(lambda n, r: n == "Forest") is not None

    def landfall(self, n):
        for _ in range(n):
            if self.has_creature("Lotus Cobra"):
                self.g.add_mana(1)
            if self.has_creature("Rampaging Baloths"):
                self.add_crit("Beast token", 4, False, token=True)
            if self.has_creature("Avenger of Zendikar"):
                for c in self.board:
                    if c.plant:
                        c.ctr += 1
            if "Beorn's Hospitality" in self.perm and self.board:
                max(self.board, key=self.power).ctr += 1
            if "Necklace of Girion" in self.perm and self.board:     # Forests only in this deck
                max(self.board, key=self.power).ctr += 1
            if "Dancing from Dark to Dawn" in self.perm:
                self.add_crit("Bear token", 2, True, token=True)
            if self.has_creature("Tireless Tracker"):
                self.clues += 1
            if self.has_creature("Territory Culler"):
                g = self.g
                if g.ptr < len(g.deck) and _is_creature(g.deck[g.ptr][1]):
                    g.draw()

    def land_to_bf(self, untapped, tapped):
        got = 0
        for _ in range(untapped + tapped):
            if self.fetch_basic():
                got += 1
                self.g.lands += 1
                if got <= untapped:
                    self.g.add_mana(1)
        self.landfall(got)

    def free_equips(self):
        """Equipment not parked on Beorn for protection this turn."""
        if self.beorn is not None and not self.beorn.sick and self.equips:
            return self.equips[1:]
        return list(self.equips)

    def add_crit(self, nm, base, bear, token=False, human=False, plant=False, ctr0=0):
        c = Crit(nm, base, bear, token=token, human=human, plant=plant)
        c.ctr = ctr0
        self.board.append(c)
        if not token and "The Great Henge" in self.perm:
            c.ctr += 1
            self.g.draw()
        if not token and self.has_creature("Surrak and Goreclaw") and nm != "Surrak and Goreclaw":
            c.ctr += 1
            c.haste_eot = True
        if self.is_bear(c) and self.has_creature("Ayula, Queen Among Bears") \
                and nm != "Ayula, Queen Among Bears":
            tgt = max((x for x in self.board if self.is_bear(x)), key=self.power)
            tgt.ctr += 2
        if "Garruk's Uprising" in self.perm and self.power(c) >= 4:
            self.g.draw()
        # Earthcraft: a creature that can't attack this turn taps for a basic untap. Keep the
        # biggest sick creature untapped if a haste equipment is free to pick it up.
        if "Earthcraft" in self.perm and not c.haste_eot and nm not in ("Craterhoof Behemoth",
                                                                         "Gigantic Big Bear"):
            keep = (self.free_equips() and self.power(c) >= 4
                    and "Concordant Crossroads" not in self.perm)
            if not keep:
                c.ec = True
                self.g.add_mana(1)
        return c

    def cost_of(self, nm, rec):
        c = rec["cmc"]
        if self.has_creature("Goreclaw, Terror of Qal Sisma") and _is_creature(rec) and _pow(nm) >= 4:
            c = max(c - 2, 0)
        if nm == "Ghalta, Primal Hunger":
            c = max(12 - sum(self.power(x) for x in self.board), 2)
        if nm == "The Great Henge":
            c = max(9 - self.maxpow(), 2)
        if nm == COMMANDER:
            c = self.beorn_cost
        return c

    def cast_creature(self, nm, rec):
        human = "Human" in ORA.get(nm, {}).get("type", "")
        base = _pow(nm)
        self.L(f"cast {nm}")
        if nm == "Kalonian Hydra":
            c = self.add_crit(nm, 0, False, ctr0=4)
        elif nm == "Rampaging Yao Guai":
            x = int(max(self.g.avail, 0))
            self.g.avail = 0
            c = self.add_crit(nm, 2, True, ctr0=x)
        else:
            c = self.add_crit(nm, base, _is_bear(nm), human=human)
        if nm == "Gigantic Big Bear":
            c.haste_eot = True
        if nm == "The Earth King":
            self.add_crit("Bear token", 4, True, token=True)
        if nm == "Avenger of Zendikar":
            for _ in range(self.g.lands):
                self.add_crit("Plant", 0, False, token=True, plant=True)
        if nm == "Fierce Empath":
            hit = self.lib_take(lambda n, r: n == "Craterhoof Behemoth") or \
                self.lib_take(lambda n, r: _is_creature(r) and r["cmc"] >= 6)
            if hit:
                self.g.hand.append(hit)
        if nm == "Owlbear":
            self.g.draw()
        if nm == "Studious First-Year" and self.g.pay(2):   # prepared Rampant Growth copy
            self.land_to_bf(0, 1)
        if nm == "Sakura-Tribe Elder":
            self.board.remove(c)
            self.land_to_bf(0, 1)
        if nm == "Rishkar, Peema Renegade":
            c.ctr += 1
        return c

    def try_cast(self, nm, rec):
        g = self.g
        cost = self.cost_of(nm, rec)
        if g.avail < cost:
            return False
        g.avail -= cost
        self.hand_pop(nm)
        if _is_creature(rec):
            self.cast_creature(nm, rec)
        else:
            self.resolve_noncreature(nm, rec)
        self.on_cast(nm, rec)
        return True

    def on_cast(self, nm, rec):
        """'Whenever you cast' triggers (resolve after the spell here: same counters)."""
        if not self.board:
            return
        if "Necklace of Girion" in self.perm and nm != "Necklace of Girion" \
                and "G" in rec.get("color_identity", ()):
            max(self.board, key=self.power).ctr += 1
        if "Dancing from Dark to Dawn" in self.perm and _is_creature(rec):
            max(self.board, key=self.power).ctr += int(rec["cmc"])

    def resolve_noncreature(self, nm, rec=None):
        g = self.g
        self.L(f"cast {nm}")
        if nm in RAMP:
            _, un, tp, hand = RAMP[nm]
            if nm in ("Utopia Sprawl", "Wild Growth"):
                self.aura_mana += 1
                if g.lands >= 2:          # enchant an untapped Forest, tap it this turn
                    g.add_mana(1)
                return
            self.land_to_bf(un, tp)
            for _ in range(hand):
                if self.fetch_basic():
                    self.lands_hand += 1
            return
        if nm in DRAW_SPELLS:
            g.draw(DRAW_SPELLS[nm][1])
            return
        if nm == "Titania's Command":
            self.add_crit("Bear token", 2, True, token=True)
            self.add_crit("Bear token", 2, True, token=True)
            for c in self.board:
                c.ctr += 2
            return
        if nm in EQUIP:
            self.equips.append(nm)
            return
        if nm == "Rancor":
            self.rancor = True
            self.rancor_rec = rec
            return
        if nm == "Bear Umbra":
            self.umbra = True
            return
        if nm == "Worldly Tutor":
            hit = self.lib_take(lambda n, r: n == "Craterhoof Behemoth")
            if hit:
                g.deck.insert(g.ptr, hit)
            return
        self.perm.add(nm)
        if nm == "Garruk's Uprising" and self.maxpow() >= 4:
            g.draw()
        if nm == "The One Ring":                   # artifact: taps the turn it lands
            self.ring += 1
            g.draw(self.ring)

    # ------------------------------------------------- opponents' interaction
    def protect(self, opts):
        """opts = [(card, cost, p)]; spend the cheapest card we hold with mana up."""
        for nm, cost, p in sorted(opts, key=lambda x: x[1]):
            if nm == "_equip":
                return self.prng.random() < p
            if self.has(nm) and self.leftover >= cost:
                if self.prng.random() < p:
                    self.g.yard.append(self.hand_pop(nm))
                    self.leftover -= cost
                    return True
                return False
        return False

    def beorn_home(self):
        if self.beorn in self.board:
            self.board.remove(self.beorn)
        self.beorn = None
        self.beorn_cost += 2

    def opp_turn(self, T):
        if self.o.get("wipe") == T and self.board:
            if self.protect([("Heroic Intervention", 2, 0.6)]):
                self.L("WIPE stopped by Heroic Intervention")
            else:
                self.L(f"WIPE: {len(self.board)} creatures die")
                if self.beorn is not None:
                    self.beorn_home()
                self.board = []
                if self.rancor:
                    self.rancor = False
                    self.g.hand.append(("Rancor", self.rancor_rec))
        if self.kills_left and self.beorn is not None:
            self.kills_left -= 1
            opts = [("Snakeskin Veil", 1, 0.8), ("Heroic Intervention", 2, 0.8)]
            if self.equips:
                opts.append(("_equip", -1, 0.85))
            if self.protect(opts):
                self.L("removal on Beorn stopped")
            else:
                self.L("Beorn removed (+2 tax)")
                self.beorn_home()

    # ---------------------------------------------------------------- turn
    def turn(self, T):
        g = self.g
        self.T = T
        self.bonus = {}
        self.opp_turn(T)
        played = g.begin_turn(T)
        if played is None and self.lands_hand > 0:
            self.lands_hand -= 1
            g.lands += 1
            g.avail += 1
            played = "Forest"
        for c in self.board:
            c.sick = c.haste_eot = c.ec = c.atk = False
        if played:
            self.landfall(1)
        g.deploy_rocks()
        g.add_mana(self.aura_mana)
        for nm, (cost, out) in ONE_SHOT.items():
            if g.has(nm) and g.avail >= cost:
                g.hand.pop(g.in_hand(nm))
                g.avail += out - cost
        for c in self.board:
            if c.nm in DORKS:
                g.add_mana(DORKS[c.nm])
            elif c.nm == "Selvala, Heart of the Wilds":
                g.add_mana(max(self.maxpow() - 1, 0))
            elif c.nm == "Circle of Dreams Druid":
                g.add_mana(sum(1 for x in self.board if not x.plant))
        if "The Great Henge" in self.perm:
            g.add_mana(2)
        if "Necklace of Girion" in self.perm:
            g.add_mana(1)
        if "The One Ring" in self.perm:
            self.ring += 1
            g.draw(self.ring)
        if "Earthcraft" in self.perm:            # 0-power Plants won't attack: tap them now
            for c in self.board:
                if c.plant and self.power(c) == 0:
                    c.ec = True
                    g.add_mana(1)

        self.cast_ramp()
        self.cast_commander()
        self.finishers(T)
        self.develop()
        self.finishers(T)
        self.combat(T)
        if self.tbl.done:
            return
        self.develop(post=True)
        if "Earthcraft" in self.perm:            # untapped non-attackers -> mana for clues etc.
            for c in self.board:
                if not c.atk and not c.ec and c.nm not in NO_ATTACK \
                        and c.nm != "Rampaging Yao Guai":
                    c.ec = True
                    g.add_mana(1)
            self.develop(post=True)
        while self.clues and g.avail >= 2:
            g.avail -= 2
            self.clues -= 1
            g.draw()
        if self.has("Worldly Tutor") and g.avail >= 1 and not self.has("Craterhoof Behemoth") \
                and not self.has_creature("Craterhoof Behemoth"):
            g.avail -= 1
            self.hand_pop("Worldly Tutor")
            self.resolve_noncreature("Worldly Tutor")
        if self.has_creature("Vastlands Scavenger") and not self.bind_used and g.avail >= 5:
            g.avail -= 5
            self.bind_used = True
            milled = []
            for _ in range(7):
                if g.ptr < len(g.deck):
                    milled.append(g.deck[g.ptr])
                    g.ptr += 1
            cre = [m for m in milled if _is_creature(m[1])]
            if cre:
                best = max(cre, key=lambda m: _pow(front(m[0])))
                milled.remove(best)
                self.L("Bind to Life ->")
                self.cast_creature(front(best[0]), best[1])
            g.yard.extend(milled)
        self.leftover = g.avail

    def cast_ramp(self):
        g = self.g
        for nm in sorted(RAMP, key=lambda n: RAMP[n][0]):
            while self.has(nm) and self.try_cast(nm, self.hand_rec(nm)):
                pass
        for nm in ("Birds of Paradise", "Delighted Halfling", "Elvish Mystic", "Llanowar Elves", "Fyndhorn Elves", "Arbor Elf",
                   "Werebear", "Circle of Dreams Druid", "Lotus Cobra", "Studious First-Year",
                   "Sakura-Tribe Elder", "Earthcraft"):
            if self.has(nm):
                self.try_cast(nm, self.hand_rec(nm))

    def cast_commander(self):
        g = self.g
        if self.beorn is None and g.avail >= self.beorn_cost:
            g.avail -= self.beorn_cost
            self.L(f"cast BEORN ({self.beorn_cost})")
            self.beorn = self.add_crit(COMMANDER, 6, True)

    def develop(self, post=False):
        g = self.g
        for nm in ("The One Ring", "Necklace of Girion", "Concordant Crossroads", "Maskwood Nexus",
                   "Unnatural Growth", "Dancing from Dark to Dawn", "The Great Henge",
                   "Garruk's Uprising", "Beastmaster Ascension", "Beorn's Hospitality",
                   "Swiftfoot Boots", "Lightning Greaves", "Rancor", "Bear Umbra"):
            if self.has(nm):
                self.try_cast(nm, self.hand_rec(nm))
        changed = True
        while changed:
            changed = False
            cands = [(front(nm), rec) for nm, rec in g.hand
                     if _is_creature(rec) and front(nm) != "Craterhoof Behemoth"]
            cands.sort(key=lambda x: (-_pow(x[0]), x[1]["cmc"]))
            for nm, rec in cands:
                if self.try_cast(nm, rec):
                    changed = True
                    break
        for nm in ("Harmonize", "Titania's Command"):
            if self.has(nm):
                self.try_cast(nm, self.hand_rec(nm))
        if post and self.has("Return of the Wildspeaker") and g.avail >= 5:
            g.avail -= 5
            self.hand_pop("Return of the Wildspeaker")
            g.draw(min(max((self.power(c) for c in self.board if not c.human), default=0), 8))

    # ---------------------------------------------------------------- combat model
    def eligible(self, c):
        if c.nm in NO_ATTACK or c.ec:
            return False
        return (not c.sick) or c.haste_eot or "Concordant Crossroads" in self.perm

    def beorn_choice(self):
        if self.beorn is None or self.mw:
            return None
        non = [c for c in self.board if not c.bear]
        if not non:
            return None
        return max(non, key=lambda c: (self.eligible(c), self.power(c)))

    def attack_list(self, hyp=None, tgt="auto"):
        """[(power, trample, infect)] for a full attack. hyp = (pump, trample, infect, hoof_x)
        applied to every creature now on the battlefield (projection of a finisher)."""
        if tgt == "auto":
            tgt = self.beorn_choice()
        pump_h, tr_h, inf_h, hoof_x = hyp or (0, False, False, 0)
        hydra = any(c.nm == "Kalonian Hydra" and self.eligible(c) for c in self.board)
        gore = any(c.nm == "Goreclaw, Terror of Qal Sisma" and self.eligible(c) for c in self.board)
        allt = "Garruk's Uprising" in self.perm or self.has_creature("Surrak and Goreclaw")
        out = []
        for c in self.board:
            if not self.eligible(c):
                continue
            b = self.bonus.get(id(c), (0, False, False))
            bear = self.is_bear(c) or c is tgt
            p = c.base + c.ctr * (2 if hydra else 1) + b[0] + pump_h
            if self.beorn is not None and c is not self.beorn and bear:
                p += 2
            tr = c.tr or allt or b[1] or tr_h or c is tgt
            if gore and p >= 4:
                p += 1
                tr = True
            if p > 0:
                out.append([p, tr, b[2] or inf_h])
        if hoof_x:
            out.append([5 + hoof_x + (2 if self.mw and self.beorn else 0), True, inf_h])
        if self.rancor and out:
            best = max(out, key=lambda a: a[0])
            best[0] += 2
            best[1] = True
        if self.umbra and out:
            max(out, key=lambda a: a[0])[0] += 2
        if "Beastmaster Ascension" in self.perm and self.quest + len(out) >= 7:
            for a in out:
                a[0] += 5
        if "Unnatural Growth" in self.perm:          # beginning of combat: double power
            for a in out:
                a[0] *= 2
        return out

    def block(self, atk, T):
        blk = self.o.get("blk")
        if not blk or not atk:
            return atk
        rate, cap, tough = blk
        alive = sum(1 for d in self.tbl.dmg if d < 40)
        n = int(min(cap, round(rate * max(0, T - 3))) * alive / 3 + 0.5)
        atk = sorted((list(a) for a in atk), key=lambda a: -a[0])
        for _ in range(n):
            non = [a for a in atk if not a[1] and a[0] > 0]
            if non:
                non[0][0] = 0
            else:
                tr = [a for a in atk if a[0] > 0]
                if not tr:
                    break
                tr[0][0] = max(0, tr[0][0] - tough)
        return [a for a in atk if a[0] > 0]

    def apply(self, atk, dmg, poison):
        dmg, poison = list(dmg), list(poison)
        pz = sum(a[0] for a in atk if a[2])
        reg = sum(a[0] for a in atk if not a[2])
        for i in range(3):
            if dmg[i] >= 40 or pz <= 0:
                continue
            use = min(10 - poison[i], pz)
            poison[i] += use
            pz -= use
            if poison[i] >= 10:
                dmg[i] = 40
        for i in range(3):
            if dmg[i] >= 40 or reg <= 0:
                continue
            use = min(40 - dmg[i], reg)
            dmg[i] += use
            reg -= use
        return dmg, poison

    def proj_kills(self, T, hyp=None):
        atk = self.block(self.attack_list(hyp), T)
        dmg, _ = self.apply(atk, self.tbl.dmg, self.poison)
        return sum(1 for d in dmg if d >= 40)

    def finishers(self, T):
        g = self.g
        while True:
            base = self.proj_kills(T)
            opts = []
            if self.has("Craterhoof Behemoth"):
                c = self.cost_of("Craterhoof Behemoth", self.hand_rec("Craterhoof Behemoth"))
                opts.append(("Craterhoof Behemoth", c, "hoof"))
            for nm, c in (("Green Sun's Zenith", 9), ("Finale of Devastation", 10)):
                if self.has(nm) and not self.has("Craterhoof Behemoth"):
                    opts.append((nm, c, "hoof"))
            if self.has("Natural Order") and not self.has("Craterhoof Behemoth") \
                    and any(c is not self.beorn and not c.token for c in self.board):
                opts.append(("Natural Order", 4, "hoof"))
            for nm, c in (("Overwhelming Stampede", 5), ("Overrun", 5), ("Predatory Rampage", 5),
                          ("Return of the Wildspeaker", 5), ("Triumph of the Hordes", 4)):
                if self.has(nm):
                    opts.append((nm, c, nm))
            best = None
            for nm, cost, kind in opts:
                if g.avail < cost:
                    continue
                if kind == "hoof":
                    x = len(self.board) + (0 if nm == "Natural Order" else 1)
                    hyp = (x, True, False, x)
                elif nm == "Overwhelming Stampede":
                    hyp = (self.maxpow(), True, False, 0)
                elif nm == "Overrun":
                    hyp = (3, True, False, 0)
                elif nm == "Triumph of the Hordes":
                    hyp = (1, True, True, 0)
                else:
                    hyp = (3, False, False, 0)
                k = self.proj_kills(T, hyp)
                if k > base and (best is None or (k, -cost) > (best[0], -best[2])):
                    best = (k, nm, cost, kind, hyp)
            if best is None:
                return
            k, nm, cost, kind, hyp = best
            if kind == "hoof":
                if nm != "Craterhoof Behemoth":
                    hit = self.lib_take(lambda n, r: n == "Craterhoof Behemoth")
                    if hit is None:
                        self.hand_pop(nm)            # whiffed (Hoof gone): discard the tutor
                        continue
                    g.avail -= cost
                    self.hand_pop(nm)
                    rec = hit[1]
                    if nm == "Natural Order":        # sacrifice the least useful green creature
                        sac = min((c for c in self.board if c is not self.beorn and not c.token),
                                  key=lambda c: (c.nm not in NO_ATTACK, self.power(c)))
                        self.board.remove(sac)
                else:
                    g.avail -= cost
                    rec = self.hand_pop(nm)[1]
                    self.on_cast(nm, rec)
                x = len(self.board) + 1
                hoof = self.cast_creature("Craterhoof Behemoth", rec)
                hoof.haste_eot = True
                hoof.ec = False
                for c in self.board:
                    b = list(self.bonus.get(id(c), (0, False, False)))
                    self.bonus[id(c)] = (b[0] + x, True, b[2])
                self.L(f"  CRATERHOOF x={x} (proj kills {k})")
            else:
                g.avail -= cost
                self.hand_pop(nm)
                pump, tr, inf, _ = hyp
                for c in self.board:
                    if nm == "Return of the Wildspeaker" and c.human:
                        continue
                    b = self.bonus.get(id(c), (0, False, False))
                    self.bonus[id(c)] = (b[0] + pump, b[1] or tr, b[2] or inf)
                self.L(f"  {nm} +{pump} (proj kills {k})")

    def combat(self, T):
        g = self.g
        if self.beorn is not None:
            tgt = self.beorn_choice()
            if tgt is not None:
                tgt.bear = True
                tgt.tr = True
            if self.bears() >= 3:
                g.draw(2)
        for e in self.free_equips():
            cands = [c for c in self.board if c.sick and not c.haste_eot and not c.ec
                     and c.nm not in NO_ATTACK]
            if cands and g.avail >= EQUIP[e]:
                g.avail -= EQUIP[e]
                max(cands, key=self.power).haste_eot = True
        atk = self.attack_list(tgt=None)
        for c in self.board:
            if self.eligible(c) and self.power(c) > 0:
                c.atk = True
        if "Beastmaster Ascension" in self.perm:
            self.quest += len(atk)
        if self.umbra and atk:                       # Bear Umbra: untap all lands
            g.add_mana(g.lands)
        if self.has("Hunter's Insight") and g.avail >= 3 and atk:
            g.avail -= 3
            self.hand_pop("Hunter's Insight")
            g.draw(min(self.maxpow(), 8))
        if self.has_creature("The Earth King"):
            n = sum(1 for c in self.board if c.atk and self.power(c) >= 4)
            for _ in range(n):
                if self.fetch_basic():
                    g.lands += 1
                    self.landfall(1)
        blocked = self.block(atk, T)
        if blocked:
            before = self.alive()
            self.tbl.dmg, self.poison = self.apply(blocked, self.tbl.dmg, self.poison)
            self.tbl._update(T)
            self.L(f"ATTACK {len(atk)} creatures, {sum(a[0] for a in atk)} power "
                   f"-> {sum(a[0] for a in blocked)} through; opp dmg {self.tbl.dmg} "
                   f"poison {self.poison}; killed {before - self.alive()}")
        if any(c.nm == "Kalonian Hydra" and c.atk for c in self.board):
            for c in self.board:
                c.ctr *= 2

    def alive(self):
        return sum(1 for d in self.tbl.dmg if d < 40)


# ---------------------------------------------------------------- runners
def run(library, trials, opts=None, seed=SEED):
    rng = random.Random(seed)
    prng = random.Random(seed + 7)
    return slc.run_goldfish(lambda: Trial(library, rng, opts, prng), trials, TURNS)


def curve(res, which=0, grid=SHOW):
    return [100.0 * sum(1 for r in res if r[which] is not None and r[which] <= t) / len(res)
            for t in grid]


def mode_clock(index, aliases, trials, deck=None):
    paths = [deck] if deck else list(DECKS.values())
    for p in paths:
        print(f"\n### CLOCK — Bear Market ({Path(p).name})   trials={trials} seed={SEED}")
        library, commander = slc.load_parsed(Path(p), index, aliases)
        print(f"  library {len(library)} + commander {commander}")
        slc.report_clock(run(library, trials), SHOW, TURNS, trials)


def mode_trace(index, aliases, trials, deck=None):
    """Print turn-by-turn logs for a handful of games (trials = number of games, max 8)."""
    p = deck or DECKS["upgraded"]
    library, _ = slc.load_parsed(Path(p), index, aliases)
    rng = random.Random(SEED)
    for gi in range(min(trials, 8)):
        tr = Trial(library, rng, {}, trace=True)
        print(f"\n--- game {gi + 1} ({Path(p).name}); opening hand: "
              f"{', '.join(front(h) for h, _ in tr.g.hand)}")
        for T in range(1, TURNS + 1):
            tr.turn(T)
            tr.L(f"end: lands {tr.g.lands}, board "
                 + ", ".join(f"{c.nm.split(',')[0]}{'(B)' if tr.is_bear(c) else ''}"
                             f" {tr.power(c)}" for c in tr.board))
            if tr.tbl.done:
                break
        print("\n".join(tr.log))
        print(f"  => decap T{tr.tbl.decap} table T{tr.tbl.table}")


def _load(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def full_cdf(res, which, horizon=16):
    """Per-turn cumulative P(kill <= t) for t = 0..horizon (flat after TURNS)."""
    n = len(res)
    return [sum(1 for r in res if r[which] is not None and r[which] <= min(t, TURNS)) / n
            for t in range(horizon + 1)]


# PROTECT prior for the gauntlet's on-stack answer term: combat kill (counters can't stop the
# attack itself, but Craterhoof/Triumph/Stampede are counterable) + Heroic Intervention / Snakeskin
# / Boots. Same band as Mass Production (0.15) and Eldrazi Stampede (0.10).
BM_PROTECT = 0.15


def mode_stress(index, aliases, trials, deck=None):
    """Clock under scripted interaction + the gauntlet / Ur-Dragon races on the fixed clock."""
    PG = _load("pod_gauntlet")
    paths = dict(DECKS)
    if deck:
        paths = {Path(deck).stem: Path(deck)}
    curves = {}
    print(f"\n### STRESS — Bear Market, trials={trials} per scenario (same seeds; read the deltas)")
    print(f"  {'list':10}{'scenario':18}{'dec<=6':>8}{'dec<=7':>8}{'dec<=8':>8}{'tab<=9':>8}"
          f"{'tab<=11':>8}{'med dec':>9}{'med tab':>9}{'race':>7}")
    for key, p in paths.items():
        library, _ = slc.load_parsed(Path(p), index, aliases)
        for sc, opts in SCEN.items():
            res = run(library, trials, opts)
            d = curve(res, 0, [6, 7, 8])
            t = curve(res, 1, [9, 11])
            F = full_cdf(res, 0)
            race = PG.pure_race(F, PG.K_DIST)
            curves[(key, sc)] = (res, F)
            print(f"  {key:10}{sc:18}{d[0]:8.0f}{d[1]:8.0f}{d[2]:8.0f}{t[0]:8.0f}{t[1]:8.0f}"
                  f"{slc.median(res, 0):>9}{slc.median(res, 1):>9}{race * 100:6.0f}%")
        print()

    # ---- pod gauntlet: generic Abolisher model + measured stable, base vs blocked clock
    PG.PROTECT["bear_market"] = BM_PROTECT
    print("### POD GAUNTLET (disrupt_class 'none': no counters/static hate; fight spells are own-turn)")
    print(f"  {'list':10}{'clock':18}{'pure race':>10}{'P(win) a=.30':>14}{'measured blend':>16}")
    for key in paths:
        for sc in ("base", "blk", "blk+cmdr1+wipe7"):
            res, F = curves[(key, sc)]
            pr = PG.pure_race(F, PG.K_DIST)
            w = PG.simulate("bear_market", F, PG.A_BASE, PG.K_DIST, 40000, random.Random(20260614))[0]
            PG.set_profile(True)
            blend = sum(o["weight"] * PG.simulate_vs("bear_market", F, o, PG.K_DIST, 40000,
                                                     random.Random(20260614))[0]
                        for o in PG.OPPONENTS.values())
            PG.set_profile(False)
            print(f"  {key:10}{sc:18}{pr * 100:9.0f}%{w * 100:13.0f}%{blend * 100:15.0f}%")
    # comparators from the harvested roster clocks, same functions
    C = PG.merged_clocks()
    print("  roster comparators (harvested decap clocks, same model):")
    for slug in ("genome_project", "radiation_sickness", "replication_crisis", "mass_production",
                 "eldrazi_stampede", "zero_sum_game"):
        if slug not in C:
            continue
        F = PG.build_cdf(C[slug]["grid"], C[slug]["decap"])
        pr = PG.pure_race(F, PG.K_DIST)
        w = PG.simulate(slug, F, PG.A_BASE, PG.K_DIST, 40000, random.Random(20260614))[0]
        PG.set_profile(True)
        blend = sum(o["weight"] * PG.simulate_vs(slug, F, o, PG.K_DIST, 40000,
                                                 random.Random(20260614))[0]
                    for o in PG.OPPONENTS.values())
        PG.set_profile(False)
        print(f"    {C[slug]['name'][:26]:26}{pr * 100:9.0f}%{w * 100:13.0f}%{blend * 100:15.0f}%")

    # ---- Ur-Dragon fair-board deck (vs_dragon_roster_lab model, combat axis = walled)
    import argparse
    VD = _load("vs_dragon_roster_lab")
    VD.load_oracle()
    args = argparse.Namespace(trials=40000, dmg_base=16, dmg_step=7, rebuild=1, reset_mult=0.70,
                              kill_disrupt=0.15, maze_block=8, maze_online=0.55, removal_block=7,
                              draw=0.58, p_act=0.70, p_connect=0.22, connect_decay=0.5,
                              tax_block=0.25, life_per_gain=2, life_cap=12, race_delay=0)
    print("\n### VS UR-DRAGON (vs_dragon_roster_lab model; axis=combat, i.e. walled by fliers)")
    for key, p in paths.items():
        library, _ = slc.load_parsed(Path(p), index, aliases, warn=False)
        tk = VD.classify([nm for nm, _ in library])
        d = dict(axis="combat", race=False, protect=BM_PROTECT, **VD.cap_counts(tk))
        F = curves[(key, "base")][1]
        cells = []
        for label, ov in (("baseline", {}), ("p_connect .45", dict(p_connect=0.45)),
                          ("p_connect .15", dict(p_connect=0.15)), ("go-live slow", "slow")):
            kd = dict(VD.G_DIST)
            P = VD.params(args)
            if ov == "slow":
                kd = {7: 0.25, 8: 0.35, 9: 0.25, 10: 0.15}
            else:
                for k, v in ov.items():
                    setattr(P, k, v)
            cells.append(f"{label} {VD.simulate(d, F, kd, P, random.Random(VD.SEED)) * 100:.0f}%")
        print(f"  {key:10} " + " · ".join(cells))
        print(f"             toolkit: wraths {tk['wraths']} fogs {tk['fogs']} taxes {tk['taxes']} "
              f"spot {len(tk['spot'])} maze {tk['maze']}")
    jp = ROOT / "analysis" / "vs_dragon_roster.json"
    if jp.exists():
        J = json.loads(jp.read_text(encoding="utf-8"))
        top = sorted(J.values(), key=lambda r: -r["p_win"])
        print("  roster (analysis/vs_dragon_roster.json): "
              + ", ".join(f"{r['name']} {r['p_win'] * 100:.0f}%" for r in top))


def mode_buys(index, aliases, trials, deck=None):
    """Leave-one-out on the buy package + add-tests of the 'flat' candidates and the
    external-benchmark cards. Every variant is measured against the SAME seeds."""
    base_path = Path(deck) if deck else DECKS["upgraded"]
    base, _ = slc.load_parsed(base_path, index, aliases)

    def row(label, lib, ref=None):
        res = run(lib, trials)
        d = curve(res, 0, [6, 7])
        t = curve(res, 1, [8, 9])
        race = _load_pg().pure_race(full_cdf(res, 0), _load_pg().K_DIST) * 100
        cells = [d[0], d[1], t[0], t[1], race]
        delta = "" if ref is None else "".join(f"{c - r:+7.1f}" for c, r in zip(cells, ref))
        print(f"  {label:44}" + "".join(f"{c:7.1f}" for c in cells) + "   " + delta)
        return cells

    print(f"\n### BUYS — {base_path.name}, trials={trials} (cells: decap<=6, <=7, table<=8, <=9, race)")
    print(f"  {'variant':44}{'d<=6':>7}{'d<=7':>7}{'t<=8':>7}{'t<=9':>7}{'race':>7}   deltas vs base")
    ref = row("BASE", base)
    FILL = "Augur of Autumn"           # a free filler the model gives no text to (a blank slot)
    for nm in BUY_LOO:
        row(f"-{nm} +{FILL}", slc.build_lib(base, index, [nm], [FILL]), ref)
    row("-5 core buys (Triumph, Mystic, Llanowar, Ayula, Werebear) +5 free",
        slc.build_lib(base, index, BUY_LOO[:5], ["Augur of Autumn", "Barkform Harvester", "Ghalta, Primal Hunger",
                                                  "Harrow", "Hunter's Insight"]), ref)
    print("  add-tests (replace Collective Resistance, a card the goldfish gives no value):")
    for nm in ADD_TESTS:
        if index.get(nm.lower()) is None:
            print(f"    (skip {nm}: not in oracle)")
            continue
        row(f"+{nm}", slc.build_lib(base, index, ["Collective Resistance"], [nm]), ref)


_PG = []


def _load_pg():
    if not _PG:
        _PG.append(_load("pod_gauntlet"))
    return _PG[0]


BUY_LOO = ["Triumph of the Hordes", "Elvish Mystic", "Llanowar Elves", "Ayula, Queen Among Bears",
           "Werebear", "Fyndhorn Elves", "Arbor Elf", "Overwhelming Stampede"]
ADD_TESTS = ["Surrak and Goreclaw", "Finale of Devastation", "Green Sun's Zenith", "Owlbear",
             "Beorn's Hospitality", "Concordant Crossroads", "Overrun",
             # external-benchmark cards (Archidekt bracket-4 lists + EDHREC, 2026-12-07)
             "Unnatural Growth", "Delighted Halfling", "Natural Order", "Bear Umbra",
             "Beastmaster Ascension", "Dancing from Dark to Dawn", "Necklace of Girion"]


if __name__ == "__main__":
    import sys
    _modes = {"clock": mode_clock, "stress": mode_stress, "buys": mode_buys}
    if "trace" in sys.argv:                   # explicit only: `--mode trace --trials 5`
        _modes["trace"] = mode_trace
    if "--mode" not in sys.argv:              # default run = the clock only
        sys.argv += ["--mode", "clock"]
    slc.run_cli(__doc__, _modes, default_trials=20000)

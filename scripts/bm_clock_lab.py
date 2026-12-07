#!/usr/bin/env python3
"""bm_clock_lab.py — kill-turn goldfish for "Bear Market" (Beorn the Fierce, mono-G), 2026-12-07.

The user picked up Beorn the Fierce and asked for (a) the strongest build from FREE cards only
and (b) the 5-10 buys that make it stronger. Both lists live in decks/considering/:
  free      bear-market-free-20261207.txt      every card free per free_pool --check
  upgraded  bear-market-upgraded-20261207.txt  free list + the buy package

KILL SHAPE (verified first, per the lab rule): find_combos over the whole free green pool found
NO combo that uses Beorn. The owned loops (Nim Deathmantle + Ashnod's Altar + ETB creature,
Springheart Nantuko landfall) are 3-4-card value loops with no payoff in mono-G, so this is a
COMBAT deck: Beorn anthem + go-wide, closed by Craterhoof / mass pump. Modelled as combat.

CARD TEXT (all read 2026-12-07 from collection/oracle-cards.json via card_lookup/peek):
  Beorn the Fierce   3GG 6/6 trample. Other Bears +2/+2. Beginning of combat on your turn:
                     trample counter on up to one creature you control, it becomes a Bear
                     (permanent); then if you control 3+ Bears, draw two.
  Maskwood Nexus     4: creatures you control are every creature type (all Bears); {3},{T}:
                     2/2 changeling token.
  Craterhoof         5GGG haste; ETB creatures get +X/+X trample, X = creatures you control.
  Goreclaw           creature spells with power>=4 cost {2} less; on attack power>=4 get +1/+1.
  Selvala            {G},{T}: add X = greatest power among your creatures.
  Great Henge        costs X less (X = greatest power); {T}: GG; nontoken creature ETB: +1/+1
                     counter and draw.
  Kalonian Hydra     enters with four +1/+1 counters; attacks: double +1/+1 counters on each
                     creature you control.
  Earthcraft         tap an untapped creature (no {T} — sick creatures work): untap a basic.
  Avenger            ETB 0/1 Plant per land; landfall +1/+1 on each Plant.
  Rampaging Baloths  landfall: 4/4 Beast.   The Earth King: ETB 4/4 Bear token; attack with
                     power>=4 creatures -> that many basics tapped.
  Titania's Command  (modes used) two 2/2 Bears + two +1/+1 counters on each creature.
  Predatory Rampage  +3/+3 all.   Return of the Wildspeaker: +3/+3 non-Humans OR draw X.
  Fierce Empath      ETB tutor a creature with MV>=6 (Craterhoof).
  Worldly Tutor      creature to top.   Vastlands Scavenger: prepared Bind to Life (4G) mills
                     seven, puts a creature from among them onto the battlefield.
  Buy-package (upgraded list only): Surrak and Goreclaw (4GG 6/5: other creatures trample;
  another nontoken creature enters -> +1/+1 counter and haste), Ayula (1G: another Bear enters
  -> two +1/+1 counters on a Bear), Werebear (1G dork Bear), Owlbear (3GG 4/4 Bear, draw 1),
  Beorn's Hospitality (1G landfall +1/+1 counter), Elvish Mystic / Llanowar Elves (G dorks),
  Finale of Devastation (XGG: creature MV<=X onto battlefield), Concordant Crossroads (G: all
  creatures have haste), Triumph of the Hordes (2GG: +1/+1, trample, INFECT). Sweep-only
  candidates: Overwhelming Stampede (3GG: +X/+X trample, X = greatest power), Overrun (2GGG
  +3/+3 trample), Arbor Elf / Fyndhorn Elves (dorks), Circle of Dreams Druid (GGG: {T} add G
  per creature you control).

OPTIMISTIC: generic mana (colours/pips ignored); goldfish (no blockers, removal, counters, fogs);
attack damage spills between opponents at full efficiency (real splitting is per-creature);
Mana Vault/Grim Monolith are one-shot +2/+1 the turn they land (untaps ignored, as in bps lab).
The One Ring draws 1,2,3... from the turn after it lands; burden life loss and its protection
are ignored. Both committed lists run The One Ring + Thran Dynamo, not Mana Vault + Grim
Monolith: the decided Great Goblin owned-GC build takes the only free Vault/Monolith/Chrome
Mox. A/B 2026-12-07 (30k): Vault+Monolith instead is worth ~+2pp decap-by-T7, ~+2pp pure race.
RESULTS 2026-12-07 (40k): free T7 decap / T9 table (21% by T6, 59% by T7; table 29% by T8);
upgraded T7 / T9 (36% by T6, 72% by T7; table 43% by T8). Pure race vs the pod combo
player (pod_gauntlet K_DIST): free 46%, upgraded 57%.
PESSIMISTIC / OMITTED: interaction (Beast Within, fight spells) is dead weight here; Augur of
Autumn, Evercoat hideaway, Tireless Tracker clue +1/+1s, Little Bear untap tricks, Till and
Tend's extra land, Nykthos beyond a simple devotion count, Mosswort Bridge, Rogue's Passage.
Read the shape and the free-vs-upgraded delta, not the second decimal.
"""
import importlib.util
import json
import random
import re
from pathlib import Path

ROOT = Path(__file__).parent.parent
_spec = importlib.util.spec_from_file_location(
    "speed_lab_core", Path(__file__).parent / "speed_lab_core.py")
slc = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(slc)
ds = slc.ds

CONS = ROOT / "decks" / "considering"
DECK = CONS / "bear-market-free-20261207.txt"
DECKS = {"free": DECK, "upgraded": CONS / "bear-market-upgraded-20261207.txt"}
SEED = 20261207
TURNS = 14
SHOW = [4, 5, 6, 7, 8, 9, 10, 12, 14]
COMMANDER = "Beorn the Fierce"

ROCKS = {"Sol Ring": (1, 2), "Arcane Signet": (2, 1), "Thran Dynamo": (4, 3)}
ONE_SHOT = {"Mana Vault": (1, 3), "Grim Monolith": (2, 3)}           # cost, mana once
DORKS = {"Birds of Paradise": 1, "Werebear": 1, "Elvish Mystic": 1, "Llanowar Elves": 1,
         "Fyndhorn Elves": 1, "Arbor Elf": 1, "Rishkar, Peema Renegade": 1}
NO_ATTACK = set(DORKS) | {"Selvala, Heart of the Wilds", "Circle of Dreams Druid"}
# ramp spells: name -> (cost, lands to battlefield untapped, tapped, lands to hand)
RAMP = {"Rampant Growth": (2, 0, 1, 0), "Nature's Lore": (2, 1, 0, 0),
        "Harrow": (3, 1, 0, 0),                        # sac one, two untapped: net +1 untapped
        "Cultivate": (3, 0, 1, 1), "Kodama's Reach": (3, 0, 1, 1),
        "Skyshroud Claim": (4, 2, 0, 0), "Utopia Sprawl": (1, 0, 1, 0),
        "Wild Growth": (1, 0, 1, 0)}                   # auras: +1 mana from next turn
DRAW_SPELLS = {"Harmonize": (4, 3)}
EQUIP_HASTE = {"Swiftfoot Boots": (2, 1), "Lightning Greaves": (2, 0)}
INF = 99


def _oracle():
    d = json.load(open(ROOT / "collection" / "oracle-cards.json", encoding="utf-8"))
    by = {}
    for c in d:
        if c.get("layout") in {"art_series", "token", "double_faced_token", "emblem"}:
            continue
        f = (c.get("card_faces") or [c])[0]
        rec = {"power": f.get("power"), "type": f.get("type_line", ""),
               "cost": f.get("mana_cost", "") or c.get("mana_cost", "")}
        by.setdefault(c["name"], rec)
        if "//" in c["name"]:
            by.setdefault(c["name"].split("//")[0].strip(), rec)
    return by


ORA = _oracle()


def _pow(nm):
    p = ORA.get(nm, {}).get("power")
    try:
        return int(p)
    except (TypeError, ValueError):
        return 0


def _gpips(nm):
    return ORA.get(nm, {}).get("cost", "").count("{G}")


def _is_bear(nm):
    t = ORA.get(nm, {}).get("type", "")
    return "Bear" in t or nm in ("Three Tree Mascot", "Barkform Harvester")


def _is_creature(rec):
    return "Creature" in rec["type_line"].split("//")[0]


class Crit:
    __slots__ = ("nm", "base", "ctr", "bear", "sick", "token", "human", "plant", "haste_eot")

    def __init__(self, nm, base, bear, token=False, human=False, plant=False):
        self.nm, self.base, self.ctr, self.bear = nm, base, 0, bear
        self.sick, self.token, self.human, self.plant = True, token, human, plant
        self.haste_eot = False


class Trial:
    def __init__(self, library, rng, opts):
        self.g = slc.Goldfish(library, rng, rocks=ROCKS)
        self.tbl = slc.Table()
        self.poison = [0, 0, 0]
        self.o = opts
        self.board = []                 # Crit list
        self.perm = set()               # noncreature permanents in play
        self.beorn = None
        self.beorn_cost = 5
        self.aura_mana = 0
        self.equip = None               # haste equipment in play
        self.lands_hand = 0
        self.pending_lands_tapped = 0
        self.ring = 0

    # ---------------------------------------------------------------- helpers
    def bears(self):
        mw = "Maskwood Nexus" in self.perm
        return sum(1 for c in self.board if c.bear or mw)

    def power(self, c, pump=0):
        p = c.base + c.ctr + pump
        mw = "Maskwood Nexus" in self.perm
        if self.beorn is not None and c is not self.beorn and (c.bear or mw):
            p += 2
        return int(max(p, 0))

    def maxpow(self):
        return max((self.power(c) for c in self.board), default=0)

    def has_creature(self, nm):
        return any(c.nm == nm for c in self.board)

    def lib_take(self, pred):
        g = self.g
        for i in range(g.ptr, len(g.deck)):
            if pred(g.deck[i][0], g.deck[i][1]):
                card = g.deck[i]
                g.deck[i] = g.deck[-1]
                g.deck.pop()
                return card
        return None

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

    def add_crit(self, nm, base, bear, token=False, human=False, plant=False):
        c = Crit(nm, base, bear, token=token, human=human, plant=plant)
        self.board.append(c)
        # ETB-on-battlefield statics
        if not token and "The Great Henge" in self.perm:
            c.ctr += 1
            self.g.draw()
        if not token and self.has_creature("Surrak and Goreclaw") and nm != "Surrak and Goreclaw":
            c.ctr += 1
            c.haste_eot = True
        if (bear or "Maskwood Nexus" in self.perm) and self.has_creature("Ayula, Queen Among Bears") \
                and nm != "Ayula, Queen Among Bears":
            tgt = max((x for x in self.board if x.bear or "Maskwood Nexus" in self.perm),
                      key=self.power)
            tgt.ctr += 2
        if "Garruk's Uprising" in self.perm and self.power(c) >= 4 and not token:
            self.g.draw()
        return c

    def cost_of(self, nm, rec):
        c = rec["cmc"]
        if self.has_creature("Goreclaw, Terror of Qal Sisma") and _is_creature(rec) and _pow(nm) >= 4:
            c = max(c - 2, 0)
        if nm == "Ghalta, Primal Hunger":
            c = max(12 - sum(self.power(x) for x in self.board), 2)
        if nm == "The Great Henge":
            c = max(9 - self.maxpow(), 2)
        return c

    def cast_creature(self, nm, rec):
        """Put a creature spell onto the battlefield and resolve its ETB."""
        human = "Human" in ORA.get(nm, {}).get("type", "")
        base = _pow(nm)
        if nm == "Kalonian Hydra":
            c = self.add_crit(nm, 0, False)
            c.ctr += 4
        elif nm == "Rampaging Yao Guai":
            x = int(max(self.g.avail, 0))
            self.g.avail = 0
            c = self.add_crit(nm, 2, True)
            c.ctr += x
        elif nm == "Mirkwood Pathmaker":
            c = self.add_crit(nm, self.g.lands, False)
        else:
            c = self.add_crit(nm, base, _is_bear(nm), human=human)
        if nm in ("Gigantic Big Bear", "Craterhoof Behemoth"):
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
        if nm == "Craterhoof Behemoth":
            self.hoof_bonus = len(self.board)
        return c

    def try_cast(self, nm, rec, allow_creature=True):
        g = self.g
        cost = self.cost_of(nm, rec)
        if g.avail < cost:
            return False
        if _is_creature(rec) and not allow_creature:
            return False
        g.avail -= cost
        i = g.in_hand(nm)
        g.hand.pop(i)
        if _is_creature(rec):
            self.cast_creature(nm, rec)
        else:
            self.resolve_noncreature(nm)
        return True

    def resolve_noncreature(self, nm):
        g = self.g
        if nm in RAMP:
            _, un, tp, hand = RAMP[nm]
            if nm in ("Utopia Sprawl", "Wild Growth"):
                self.aura_mana += 1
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
        if nm in EQUIP_HASTE:
            self.equip = nm
            return
        if nm == "Rancor":
            self.rancor = True
            return
        if nm == "Worldly Tutor":
            hit = self.lib_take(lambda n, r: n == "Craterhoof Behemoth")
            if hit:
                g.deck.insert(g.ptr, hit)
            return
        self.perm.add(nm)
        if nm == "Garruk's Uprising" and self.maxpow() >= 4:
            g.draw()

    # ---------------------------------------------------------------- turn
    def turn(self, T):
        g = self.g
        self.hoof_bonus = 0
        self.rancor = getattr(self, "rancor", False)
        self.clues = getattr(self, "clues", 0)
        played = g.begin_turn(T)
        if played is None and self.lands_hand > 0:
            self.lands_hand -= 1
            g.lands += 1
            g.avail += 1
            played = "Forest"
        for c in self.board:
            c.sick = False
            c.haste_eot = False
        if played:
            self.landfall(1)
        g.deploy_rocks()
        g.add_mana(self.aura_mana)
        # one-shot fast mana
        for nm, (cost, out) in ONE_SHOT.items():
            if g.has(nm) and g.avail >= cost:
                g.hand.pop(g.in_hand(nm))
                g.avail += out - cost
        # dork mana (non-sick)
        for c in self.board:
            if c.sick:
                continue
            if c.nm in DORKS:
                g.add_mana(DORKS[c.nm])
            elif c.nm == "Selvala, Heart of the Wilds":
                g.add_mana(max(self.maxpow() - 1, 0))
            elif c.nm == "Circle of Dreams Druid":
                g.add_mana(sum(1 for x in self.board if not x.plant))
        if "The Great Henge" in self.perm:
            g.add_mana(2)
        if "The One Ring" in self.perm:          # tap: burden +1, draw that many
            self.ring += 1
            g.draw(self.ring)
        if "Earthcraft" in self.perm:
            g.add_mana(min(2, max(len(self.board) - 1, 0)))

        # main phase 1: ramp first, then commander, then everything else
        self.cast_ramp()
        self.cast_commander()
        self.main_cast(T, precombat=True)
        self.combat(T)
        if self.tbl.done:
            return
        self.main_cast(T, precombat=False)
        # end of turn: crack clues, Worldly Tutor
        while self.clues and g.avail >= 2:
            g.avail -= 2
            self.clues -= 1
            g.draw()
        if g.has("Worldly Tutor") and g.avail >= 1 and not g.has("Craterhoof Behemoth") \
                and not self.has_creature("Craterhoof Behemoth"):
            g.avail -= 1
            g.hand.pop(g.in_hand("Worldly Tutor"))
            self.resolve_noncreature("Worldly Tutor")
        # Bind to Life (prepared copy of Vastlands Scavenger): mill 7, best creature in
        if self.has_creature("Vastlands Scavenger") and not getattr(self, "bind_used", False) \
                and g.avail >= 5:
            g.avail -= 5
            self.bind_used = True
            milled = []
            for _ in range(7):
                if g.ptr < len(g.deck):
                    milled.append(g.deck[g.ptr])
                    g.ptr += 1
            cre = [m for m in milled if _is_creature(m[1])]
            if cre:
                best = max(cre, key=lambda m: _pow(m[0]))
                milled.remove(best)
                self.cast_creature(best[0], best[1])
            g.yard.extend(milled)

    def cast_ramp(self):
        g = self.g
        for nm in sorted(RAMP, key=lambda n: RAMP[n][0]):
            if g.has(nm):
                rec = g.hand[g.in_hand(nm)][1]
                self.try_cast(nm, rec)
        for nm in ("Birds of Paradise", "Elvish Mystic", "Llanowar Elves", "Fyndhorn Elves", "Arbor Elf",
                   "Werebear", "Circle of Dreams Druid", "Lotus Cobra", "Studious First-Year", "Sakura-Tribe Elder",
                   "Utopia Sprawl", "Wild Growth", "Earthcraft"):
            if g.has(nm):
                self.try_cast(nm, g.hand[g.in_hand(nm)][1])

    def cast_commander(self):
        g = self.g
        if self.beorn is None and g.avail >= self.beorn_cost:
            g.avail -= self.beorn_cost
            self.beorn = self.add_crit(COMMANDER, 6, True)
            if self.equip:
                self.beorn.haste_eot = True
                g.pay(EQUIP_HASTE[self.equip][1])

    def kill_damage(self, extra_pump=0, infect=False):
        """Total damage of a full attack this turn (Beorn trigger not yet counted)."""
        tot = 0
        mw = "Maskwood Nexus" in self.perm
        conc = "Concordant Crossroads" in self.perm
        gore = self.has_creature("Goreclaw, Terror of Qal Sisma")
        hydra = any(c.nm == "Kalonian Hydra" and (not c.sick or c.haste_eot or conc)
                    for c in self.board)
        for c in self.board:
            if c.nm in NO_ATTACK or c.plant and self.power(c) == 0:
                continue
            if c.sick and not c.haste_eot and not conc:
                continue
            ctr = c.ctr * (2 if hydra else 1)
            p = self.power(c) - c.ctr + ctr + self.hoof_bonus + extra_pump
            if gore and p >= 4:
                p += 1
            if infect:
                p += 1
            tot += p
        if self.rancor and tot:
            tot += 2
        return tot

    def deal(self, dmg, T, infect=False):
        if infect:
            for i in range(3):
                if self.tbl.dmg[i] >= 40:
                    continue
                need = 10 - self.poison[i]
                use = min(need, dmg)
                self.poison[i] += use
                dmg -= use
                if self.poison[i] >= 10:
                    self.tbl.dmg[i] = 40
            self.tbl._update(T)
            return
        for i in range(3):
            if self.tbl.dmg[i] >= 40:
                continue
            use = min(40 - self.tbl.dmg[i], dmg)
            self.tbl.dmg[i] += use
            dmg -= use
        self.tbl._update(T)

    def alive(self):
        return sum(1 for d in self.tbl.dmg if d < 40)

    def life_left(self):
        return sum(40 - d for d in self.tbl.dmg if d < 40)

    def main_cast(self, T, precombat):
        g = self.g
        # finishers first if they convert to a kill
        if precombat:
            if g.has("Craterhoof Behemoth"):
                cost = self.cost_of("Craterhoof Behemoth", g.hand[g.in_hand("Craterhoof Behemoth")][1])
                if g.avail >= cost and len(self.board) >= 3:
                    self.try_cast("Craterhoof Behemoth", g.hand[g.in_hand("Craterhoof Behemoth")][1])
            for nm in ("Finale of Devastation", "Green Sun's Zenith"):
                if g.has(nm) and not self.has_creature("Craterhoof Behemoth"):
                    need = 8 + (2 if nm == "Finale of Devastation" else 1)
                    if g.avail >= need and len(self.board) >= 3:
                        hit = self.lib_take(lambda n, r: n == "Craterhoof Behemoth")
                        if hit:
                            g.avail -= need
                            g.hand.pop(g.in_hand(nm))
                            self.cast_creature(hit[0], hit[1])
            for nm, pump, cost in (("Overwhelming Stampede", self.maxpow(), 5), ("Overrun", 3, 5),
                                   ("Predatory Rampage", 3, 5), ("Return of the Wildspeaker", 3, 5),
                                   ("Triumph of the Hordes", 1, 4)):
                if g.has(nm) and g.avail >= cost:
                    inf = nm == "Triumph of the Hordes"
                    base = self.kill_damage()
                    with_p = self.kill_damage(extra_pump=0 if inf else pump, infect=inf)
                    kills = self._kills(with_p, inf) > self._kills(base, False)
                    if kills:
                        g.avail -= cost
                        g.hand.pop(g.in_hand(nm))
                        self.pump = getattr(self, "pump", 0) + (0 if inf else pump)
                        if inf:
                            self.infect = True
        # then develop: creatures by power desc, engines
        order = ["The One Ring", "Concordant Crossroads", "Maskwood Nexus", "The Great Henge", "Garruk's Uprising",
                 "Beorn's Hospitality", "Swiftfoot Boots", "Lightning Greaves", "Rancor"]
        for nm in order:
            if g.has(nm):
                self.try_cast(nm, g.hand[g.in_hand(nm)][1])
        changed = True
        while changed:
            changed = False
            cands = [(nm, rec) for nm, rec in g.hand
                     if _is_creature(rec) and nm != "Craterhoof Behemoth"]
            cands.sort(key=lambda x: (-_pow(x[0]), x[1]["cmc"]))
            for nm, rec in cands:
                if self.try_cast(nm, rec):
                    changed = True
                    break
        for nm in ("Harmonize", "Titania's Command"):
            if g.has(nm):
                self.try_cast(nm, g.hand[g.in_hand(nm)][1])
        if not precombat and g.has("Return of the Wildspeaker") and g.avail >= 5:
            g.avail -= 5
            g.hand.pop(g.in_hand("Return of the Wildspeaker"))
            g.draw(min(self.maxpow(), 8))
        if not precombat and g.has("Hunter's Insight"):
            pass   # cast precombat in combat() instead

    def _kills(self, dmg, infect):
        if infect:
            return sum(1 for i in range(3) if self.tbl.dmg[i] < 40
                       and self.poison[i] + dmg >= 10) if dmg else 0
        k, left = 0, dmg
        for d in sorted(40 - x for x in self.tbl.dmg if x < 40):
            if left >= d:
                k += 1
                left -= d
        return k

    def combat(self, T):
        g = self.g
        # Beorn's beginning-of-combat trigger
        if self.beorn is not None:
            mw = "Maskwood Nexus" in self.perm
            non = [c for c in self.board if not c.bear and not mw]
            if non:
                max(non, key=lambda c: c.base + c.ctr).bear = True
            if self.bears() >= 3:
                g.draw(2)
        # haste equipment onto the best sick creature if Beorn already untapped
        if self.equip:
            sick = [c for c in self.board if c.sick and not c.haste_eot]
            if sick:
                max(sick, key=self.power).haste_eot = True
        pump = getattr(self, "pump", 0)
        infect = getattr(self, "infect", False)
        dmg = self.kill_damage(extra_pump=pump, infect=infect)
        if g.has("Hunter's Insight") and g.avail >= 3 and dmg:
            g.avail -= 3
            g.hand.pop(g.in_hand("Hunter's Insight"))
            g.draw(min(self.maxpow(), 8))
        if self.has_creature("The Earth King"):
            n = sum(1 for c in self.board if self.power(c) >= 4 and (not c.sick or c.haste_eot)
                    and c.nm not in NO_ATTACK)
            for _ in range(n):
                if self.fetch_basic():
                    g.lands += 1
                    self.landfall(1)
        if self.has_creature("Kalonian Hydra"):
            for c in self.board:
                if not c.sick or c.haste_eot:
                    pass
        if dmg:
            self.deal(dmg, T, infect=infect)
            if any(c.nm == "Kalonian Hydra" and (not c.sick or c.haste_eot) for c in self.board):
                for c in self.board:
                    c.ctr *= 2
        self.pump = 0
        self.infect = False


def mode_clock(index, aliases, trials, deck=None):
    path = slc.resolve_deck_arg(deck) if deck else None
    paths = [path] if path else list(DECKS.values())
    for p in paths:
        if not Path(p).exists():
            print(f"  (skip {Path(p).name}: not found)")
            continue
        print(f"\n### CLOCK — Bear Market ({Path(p).name})   trials={trials} seed={SEED}")
        rng = random.Random(SEED)
        library, commander = slc.load_parsed(Path(p), index, aliases)
        print(f"  library {len(library)} + commander {commander}")
        res = slc.run_goldfish(lambda: Trial(library, rng, {}), trials, TURNS)
        slc.report_clock(res, SHOW, TURNS, trials)


if __name__ == "__main__":
    slc.run_cli(__doc__, {"clock": mode_clock}, default_trials=20000)

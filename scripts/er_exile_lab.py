#!/usr/bin/env python3
"""er_exile_lab.py — The Exile's Return as a cast-from-exile deck.

er_speed_lab.py counts impulse draw as a flat "+1 exile event". That cannot
compare Zuko's blink half with a cast-from-exile build, so this lab plays the
cards: impulse draw really exiles cards off the library, they expire, and they
cost mana to cast. Both lists run through the SAME engine.

Fire Lord Zuko: a spell cast from exile, or a permanent entering from exile,
puts a +1/+1 counter on EACH creature you control.

Turn: upkeep impulse, draw, main 1, combat (attack impulse, firebending), main 2,
end step (Prosper, blink engines). Greedy: exiled cards first, soonest to expire
first; then engines and payoffs; impulse spells while mana is left to use them.

HEURISTIC, NOT a rules engine. Colour-blind. Nothing is blocked. Interaction in
hand is held, never cast; proactive removal turned over by impulse draw is cast
if mana is left (assumes a target); reactive spells and wipes are not. No combo is modelled in
either list. --wipe T kills every creature at the end of that turn; Zuko is
recast with tax. Trust the comparison, not the decimals.
Windbrisk Heights and Fire Nation Palace use their combat abilities; other lands only tap
for mana. The Legend of Yangchen and Monk Gyatso are blanks here (removal, a group draw and
airbend protection): never use this lab to cut them. Colours: see er_mana_lab.py.
Card text checked via card_lookup 2026-12-25.

  python scripts/er_exile_lab.py --trials 20000 [--wipe 5] [--deck PATH ...]
"""
import argparse
import json
import random
import re
from pathlib import Path

import speed_lab_core as slc

ds = slc.ds
ROOT = Path(__file__).parent.parent
CURRENT = ROOT / "decks" / "the-exiles-return-20260710.txt"
SEED, TURNS = 12345, 12
SHOW = [4, 5, 6, 7, 8, 9, 10, 12]

ROCKS = {"Sol Ring": (1, 2), "Arcane Signet": (2, 1), "Boros Signet": (2, 1), "Rakdos Signet": (2, 1),
         "Fellwar Stone": (2, 1), "Talisman of Conviction": (2, 1), "Talisman of Indulgence": (2, 1),
         "Ruby Medallion": (2, 1)}
# impulse spells: (cost, cards exiled, last turn offset they stay playable)
IMPULSE = {"Light Up the Stage": (3, 2, 1), "Reckless Impulse": (2, 2, 1), "Wrenn's Resolve": (2, 2, 1),
           "Opera Love Song": (2, 2, 0), "Glimpse the Impossible": (3, 3, 0), "Burning Curiosity": (3, 2, 1),
           "Ignite the Future": (4, 3, 1), "Showdown of the Skalds": (4, 4, 1), "The Legend of Roku": (4, 3, 1),
           "Experimental Synthesizer": (1, 1, 0)}
UPKEEP = {"Outpost Siege", "Urabrask, Heretic Praetor"}
HASTE = {"Laelia, the Blade Reforged", "Hellkite Charger", "Urabrask, Heretic Praetor"}
NONATTACK = {"Norin the Wary", "Purphoros, God of the Forge", "Party Thrasher"}
# proactive removal: cast off the top when there is mana, never from hand
REMOVAL = {"Swords to Plowshares", "Path to Exile", "Chaos Warp", "Generous Gift", "Abrade",
           "Feed the Swarm", "Deadly Rollick", "Delayed Blast Fireball"}
# reactive or symmetrical: dead when turned over
DEAD = {"Imp's Mischief", "Deflecting Swat", "Redirect Lightning", "Flawless Maneuver", "Aang's Shelter",
        "Teferi's Protection", "Toxic Deluge", "Blasphemous Act", "Avatar's Wrath", "Malakir Rebirth",
        "Eerie Interlude", "Semester's End", "Sozin's Comet", "Dark Ritual", "Reconnaissance", "Diabolic Intent"}
# Prepared creatures (Secrets of Strixhaven): the prepare spell is a copy IN EXILE and is
# cast from there (WotC release notes), so Zuko sees it. name -> (generic, coloured, effect, when)
PREP = {"Stingerquill Voxmancer": (0, 1, "ping", "upkeep"), "Goblin Glasswright": (0, 1, "treasure", "enter"),
        "Hallway Heckler": (0, 1, "ping", "enter"), "Scathing Shadelock": (0, 1, "pump", "upkeep"),
        "Elite Interceptor": (1, 1, "draw", "enter"), "Blazing Firesinger": (2, 1, "song", "enter"),
        "Quill-Blade Laureate": (1, 1, "double", "enter"), "Spiritcall Enthusiast": (1, 1, "pump2", "token"),
        "Adventurous Eater": (0, 1, "counter", "enter"), "Honorbound Page": (0, 1, "none", "enter"),
        "Pigment Wrangler": (0, 1, "none", "enter"), "Strife Scholar": (5, 1, "spirits", "enter")}
# adventure half cast from hand, creature later from exile: name -> cost of the adventure
ADVENTURE = {"Murderous Rider": 3, "Gollum, Silent Slinker": 1, "Ondu Knotmaster": 2, "Glóin the Mighty": 3,
             "Great Ugly-Looking Goblin": 2}
BLINK_ETB = {"Charming Prince", "Flickerwisp", "Restoration Angel", "Felidar Guardian"}
FIRST = ["Passionate Archaeologist", "Birgi, God of Storytelling", "Laelia, the Blade Reforged", "Norin the Wary",
         "Party Thrasher", "Prosper, Tome-Bound", "Unstable Amulet", "Quintorius Kand", "Commander Liara Portyr",
         "Kami of Celebration", "Panharmonicon", "Teleportation Circle", "Airbender Ascension", "Outpost Siege"]


def generic_part():
    """{name: generic mana in its cost}: what a {X}-less discount can remove."""
    out = {}
    for c in json.load(open(ROOT / "collection" / "oracle-cards.json", encoding="utf-8")):
        mc = c.get("mana_cost") or (c.get("card_faces") or [{}])[0].get("mana_cost") or ""
        out.setdefault(c["name"].split(" // ")[0], sum(int(x) for x in re.findall(r"\{(\d+)\}", mc)))
    return out


GENERIC = generic_part()


class Game:
    def __init__(self, lib, powers, rng, wipe=None):
        self.deck = lib[:]
        hand, _ = ds.opening_hand(self.deck, rng)
        self.hand, self.ptr, self.pw, self.wipe = list(hand), 7, powers, wipe
        self.ex = []                       # (name, rec, last playable turn)
        self.lands = self.rocks = self.treasure = self.avail = 0
        self.rock_names, self.perm = [], set()
        self.cr = []                       # [name, power, turn, counters]
        self.zuko = None; self.tax = 0
        self.dmg, self.cmd = [0] * 3, [0] * 3
        self.first = None; self.table = None
        self.landset = set(); self.hidden = None
        self.prep = set(); self.paradigm = False; self.boost = 0; self.dbl = False
        self.casts = {}; self.disc = 0; self.quest = 0; self.roku = None; self.cascaded = False

    # -- events --------------------------------------------------------------
    def counters(self, n=1):
        if self.zuko:
            for c in self.cr:
                c[3] += n

    def enters(self, name, power, T, token=False):
        self.cr.append([name, power, T, 0])
        if token and "Spiritcall Enthusiast" in self.perm:
            self.prep.add("Spiritcall Enthusiast")
        self.quest += 1
        if "Purphoros, God of the Forge" in self.perm and name != "Purphoros, God of the Forge":
            self.hit_all(2, T)

    def blink(self, n, T):
        """n permanents enter from exile."""
        n *= 2 if "Panharmonicon" in self.perm else 1
        self.counters(n)
        self.quest += n
        if "Purphoros, God of the Forge" in self.perm:
            self.hit_all(2 * n, T)

    def hit_all(self, x, T):
        self.dmg = [d + x for d in self.dmg]; self.check(T)

    def hit_one(self, x, T):
        i = self.focus()
        if i is not None:
            self.dmg[i] += x; self.check(T)

    def focus(self):
        alive = [i for i in range(3) if self.dmg[i] < 40 and self.cmd[i] < 21]
        return max(alive, key=lambda i: self.dmg[i]) if alive else None

    def check(self, T):
        dead = sum(self.dmg[i] >= 40 or self.cmd[i] >= 21 for i in range(3))
        if dead and self.first is None:
            self.first = T
        if dead == 3 and self.table is None:
            self.table = T

    def exile_top(self, n, last):
        for _ in range(n):
            if self.ptr < len(self.deck):
                nm, rec = self.deck[self.ptr]; self.ptr += 1
                self.ex.append((nm, rec, last))
                if "Laelia, the Blade Reforged" in self.perm:
                    for c in self.cr:
                        if c[0] == "Laelia, the Blade Reforged":
                            c[3] += 1

    def cast_from_exile(self, mv, T, noncreature):
        self.casts[T] = self.casts.get(T, 0) + 1
        self.counters()
        P = self.perm
        if "Kami of Celebration" in P and self.cr:
            max(self.cr, key=lambda c: (c[2] < T, c[1] + c[3]))[3] += 1
        if "Passionate Archaeologist" in P and self.zuko:
            self.hit_one(mv, T)
        if "Quintorius Kand" in P:
            self.hit_all(2, T)
        if "Unstable Amulet" in P:
            self.hit_all(1, T)
        if "Appa, Steadfast Guardian" in P:
            self.enters("Ally", 1, T, True)
        if "Iraxxa, Empress of Mars" in P:
            self.enters("Warrior", 2, T, True)
        if "Pia Nalaar, Consul of Revival" in P:
            self.enters("Thopter", 1, T, True)
        if "Prosper, Tome-Bound" in P:
            self.treasure += 1
        if "Wild-Magic Sorcerer" in P and not self.cascaded and mv > 0:
            self.cascaded = True
            while self.ptr < len(self.deck):
                nm, rec = self.deck[self.ptr]; self.ptr += 1
                if not ds.is_land(rec) and rec["cmc"] < mv:
                    if nm not in DEAD:
                        self.on_cast(nm, rec, T, True)
                    break

    # -- casting -------------------------------------------------------------
    def cost(self, nm, rec, exiled):
        c = IMPULSE[nm][0] if nm in IMPULSE else rec["cmc"]
        if exiled:
            c = max(0, c - min(self.disc, GENERIC.get(nm.split(" // ")[0], 0)))
            if "Party Thrasher" in self.perm and "Creature" not in rec.get("type_line", ""):
                c = max(0, c - self.fresh())
        return int(c)

    def money(self):
        return self.avail + self.treasure

    def pay(self, c):
        use = min(self.avail, c)
        self.avail -= use; self.treasure -= c - use

    def on_cast(self, nm, rec, T, exiled):
        tl = rec.get("type_line", "").split(" // ")[0]
        creature = "Creature" in tl
        if "Birgi, God of Storytelling" in self.perm:
            self.avail += 1
        if not creature and "Monastery Mentor" in self.perm:
            self.enters("Monk", 1, T, True)
        if exiled:
            self.cast_from_exile(int(rec["cmc"]), T, not creature)
        if "Instant" not in tl and "Sorcery" not in tl:
            self.perm.add(nm)
        if creature:
            self.enters(nm, self.pw.get(nm.lower()) or 0, T)
        if nm in ROCKS:
            self.rocks += ROCKS[nm][1]; self.avail += ROCKS[nm][1]; self.rock_names.append(nm)
        if PREP.get(nm, (0, 0, 0, 0))[3] == "enter":
            self.prep.add(nm)
        if nm == "Improvisation Capstone":
            self.capstone(T); self.paradigm = True
        elif nm == "Painter's Studio":
            self.exile_top(2, T + 1)
        elif nm == "Amped Raptor" and not exiled:
            while self.ptr < len(self.deck):
                n2, r2 = self.deck[self.ptr]; self.ptr += 1
                if not ds.is_land(r2):
                    if r2["cmc"] <= 2 and n2 not in DEAD:
                        self.on_cast(n2, r2, T, True)
                    break
        if "Harnesser of Storms" in self.perm and not creature and self.harness != T:
            self.harness = T; self.exile_top(1, T)
        if nm in IMPULSE:
            self.exile_top(IMPULSE[nm][1], T + IMPULSE[nm][2])
            if nm == "The Legend of Roku":
                self.roku = T
        elif nm == "Jeska's Will":
            self.avail += 4 if self.zuko else 0
            self.exile_top(3, T)
        elif nm == "Night's Whisper":
            self.draw(2)
        elif nm == "Unstable Amulet":
            self.exile_top(1, 99)
        elif nm == "Kulrath Zealot":
            self.exile_top(1, T + 1)
        elif nm == "Ephemerate" and self.cr:
            self.blink(1, T); self.rebound = T + 1
        elif nm in BLINK_ETB and len(self.cr) > 1:
            self.blink(1, T)
        elif nm == "Appa, Steadfast Guardian":
            for r in sorted(self.rock_names, key=lambda r: -ROCKS[r][1]):   # airbend rocks, recast for {2}
                if self.money() >= max(0, 2 - self.disc):
                    self.pay(max(0, 2 - self.disc)); self.avail += ROCKS[r][1]
                    self.cast_from_exile(1 if r == "Sol Ring" else 2, T, True)
        elif nm in ("Imperial Recruiter", "Recruiter of the Guard"):
            self.fetch("Laelia, the Blade Reforged") or self.fetch("Norin the Wary")
        elif nm == "Enlightened Tutor":
            for w in ("Passionate Archaeologist", "Panharmonicon", "Outpost Siege", "Teleportation Circle"):
                if w not in self.perm and self.to_top(w):
                    break

    def capstone(self, T):
        total, got = 0, []
        while total < 4 and self.ptr < len(self.deck):
            nm, rec = self.deck[self.ptr]; self.ptr += 1
            total += rec["cmc"]; got.append((nm, rec))
        for nm, rec in got:
            if not ds.is_land(rec) and nm not in DEAD:
                self.on_cast(nm, rec, T, True)

    def prep_cost(self, nm):
        g, c, _, _ = PREP[nm]
        c += max(0, g - self.disc)
        if "Party Thrasher" in self.perm:
            c = max(0, c - self.fresh())
        return c

    def fresh(self):
        """Creatures that can still be tapped for convoke: arrived this turn, not yet tapped."""
        return max(0, sum(1 for x in self.cr if x[2] == self.T) - self.tapped)

    def convoke(self, full):
        """Mark the creatures tapped for a spell whose cost before convoke is `full`."""
        if "Party Thrasher" in self.perm:
            self.tapped += min(self.fresh(), full)

    def cast_prep(self, nm, T):
        g, c, fx, _ = PREP[nm]
        cst = self.prep_cost(nm); self.convoke(c + max(0, g - self.disc))
        self.pay(cst); self.prep.discard(nm)
        if "Birgi, God of Storytelling" in self.perm:
            self.avail += 1
        if "Monastery Mentor" in self.perm:
            self.enters("Monk", 1, T, True)
        self.cast_from_exile(g + c, T, True)
        if fx == "ping":
            self.hit_one(1, T)
        elif fx == "treasure":
            self.treasure += 1
        elif fx == "draw":
            self.draw()
        elif fx == "song":
            self.avail += 5
        elif fx in ("pump", "pump2"):
            self.boost += 2 if fx == "pump" else 4
        elif fx == "counter" and self.cr:
            max(self.cr, key=lambda c: (c[2] < T, c[1] + c[3]))[3] += 1
        elif fx == "double":
            self.dbl = True
        elif fx == "spirits":
            self.enters("Spirit", 2, T, True); self.enters("Spirit", 2, T, True)

    def fetch(self, nm):
        for i in range(self.ptr, len(self.deck)):
            if self.deck[i][0] == nm:
                self.hand.append(self.deck.pop(i)); return True
        return False

    def to_top(self, nm):
        for i in range(self.ptr, len(self.deck)):
            if self.deck[i][0] == nm:
                self.deck.insert(self.ptr, self.deck.pop(i)); return True
        return False

    def draw(self, k=1):
        for _ in range(k):
            if self.ptr < len(self.deck):
                self.hand.append(self.deck[self.ptr]); self.ptr += 1

    def play_land(self, T):
        for zone in (self.ex, self.hand):
            i = next((i for i, c in enumerate(zone) if ds.is_pure_land(c[1])), None)
            if i is not None:
                nm = zone.pop(i)[0]; self.lands += 1; self.landed = True
                self.landset.add(nm); self.avail += nm != "Windbrisk Heights"      # enters tapped
                if nm == "Windbrisk Heights":               # hideaway 4: keep the best hit
                    top = self.deck[self.ptr:self.ptr + 4]; self.ptr += 4
                    hits = [c for c in top if not ds.is_land(c[1]) and c[0] not in DEAD]
                    self.hidden = (T, max(hits, key=lambda c: c[1]["cmc"])) if hits else None
                if zone is self.ex:
                    if "Prosper, Tome-Bound" in self.perm:
                        self.treasure += 1
                    if "Pia Nalaar, Consul of Revival" in self.perm:
                        self.enters("Thopter", 1, T, True)
                return

    def main(self, T):
        while self.table is None:
            if not self.landed:
                self.play_land(T)
            if not self.zuko and self.money() >= 3 + self.tax:
                self.pay(3 + self.tax); self.zuko = T
                self.enters("Fire Lord Zuko", 2, T)
                if "Birgi, God of Storytelling" in self.perm:
                    self.avail += 1
                continue
            i = next((i for i, c in enumerate(self.hand) if c[0] == "Dark Ritual"), None)
            if i is not None and self.money() >= 1 and T >= 2:
                self.hand.pop(i); self.pay(1); self.avail += 3; continue
            if self.zuko and self.prep:
                live = [(self.prep_cost(n), n) for n in self.prep
                        if self.prep_cost(n) <= self.money() and self.casts.get(T, 0) < 40
                        and not (PREP[n][2] in ("double", "pump", "pump2") and self.main2)]
                if live:
                    self.cast_prep(min(live)[1], T); continue
            if self.zuko and T >= 2:
                opts = [(c[2], -self.cost(c[0], c[1], True), k) for k, c in enumerate(self.ex)
                        if not ds.is_land(c[1]) and c[0] not in DEAD
                        and self.cost(c[0], c[1], True) <= self.money()
                        and (c[0] not in REMOVAL or c[2] <= T)]
                if opts:
                    k = min(opts)[2]; nm, rec, _ = self.ex.pop(k)
                    cst = self.cost(nm, rec, True)
                    if "Creature" not in rec.get("type_line", ""):
                        self.convoke(max(0, int(rec["cmc"]) - min(self.disc, GENERIC.get(nm.split(" // ")[0], 0))))
                    self.pay(cst); self.on_cast(nm, rec, T, True); continue
            adv = [(ADVENTURE[c[0]], k) for k, c in enumerate(self.hand)
                   if c[0] in ADVENTURE and ADVENTURE[c[0]] <= self.money() and self.zuko]
            if adv:
                cst, k = min(adv); nm, rec = self.hand.pop(k); self.pay(cst)
                if nm == "Great Ugly-Looking Goblin":
                    self.enters("Army", 2, T, True)
                self.ex.append((nm, rec, 99)); continue
            def rank(c):
                nm = c[0]
                if nm in ROCKS:
                    return 0
                if nm in FIRST:
                    return 1 + FIRST.index(nm) / 100
                if nm in IMPULSE or nm == "Jeska's Will":
                    return 2 if self.zuko else 9
                return 3 - rec_power(self, c) / 100
            opts = []
            for k, c in enumerate(self.hand):
                nm, rec = c
                if ds.is_pure_land(rec) or nm in DEAD or nm in REMOVAL or nm == "Solitude":
                    continue
                cst = self.cost(nm, rec, False)
                spare = 2 if (nm in IMPULSE or nm == "Jeska's Will") and IMPULSE.get(nm, (0, 0, 0))[2] == 0 else 0
                if nm == "Jeska's Will":
                    spare = 0
                if nm == "Ephemerate" and not self.cr:
                    continue
                if cst + spare <= self.money() and not (nm in IMPULSE and not self.zuko and T < 6):
                    opts.append((rank(c), k))
            if not opts:
                return
            k = min(opts)[1]; nm, rec = self.hand.pop(k)
            self.pay(self.cost(nm, rec, False)); self.on_cast(nm, rec, T, False)

    # -- the turn ------------------------------------------------------------
    def play(self):
        self.rebound = None; self.harness = 0
        for T in range(1, TURNS + 1):
            self.T, self.landed, self.disc, self.cascaded, self.tapped = T, False, 0, False, 0
            self.avail = self.lands + self.rocks
            P = self.perm
            for u in UPKEEP & P:
                self.exile_top(1, T)
            if self.rebound == T and self.cr:
                self.cast_from_exile(1, T, True); self.blink(1, T)
            if T > 1:
                self.draw()
            if "Black Market Connections" in P:
                self.draw(); self.treasure += 1
            if "Chandra, Torch of Defiance" in P:
                self.exile_top(1, T)
            if "Quintorius Kand" in P:                      # +1: a 3/2 Spirit
                self.enters("Spirit", 3, T, True)
            if "Party Thrasher" in P and len(self.hand) > 2:
                junk = next((i for i, c in enumerate(self.hand) if c[0] in DEAD or ds.is_land(c[1]) and self.lands > 5), None)
                if junk is not None:
                    self.hand.pop(junk); self.exile_top(1, T)
            if self.roku and T == self.roku + 1:
                self.avail += 1
            if self.roku and T == self.roku + 2:
                self.enters("Avatar Roku", 4, T); self.blink(1, T)
            for n in ("Stingerquill Voxmancer", "Scathing Shadelock"):
                if n in P:
                    self.prep.add(n)
            self.prep = {n for n in self.prep if n in P}
            self.boost, self.dbl, self.main2 = 0, False, False
            if "Glóin the Mighty" in P:
                self.avail += 2
            if self.paradigm:                               # free copy from exile, every turn
                self.cast_from_exile(7, T, True); self.capstone(T)
            # hold mana for the utility lands' combat abilities
            ready = [c for c in self.cr if (c[2] < T or c[0] in HASTE) and c[0] not in NONATTACK]
            heights = self.hidden and self.hidden[0] < T and len(ready) >= 3 and self.avail >= 2
            z = max((c[1] + c[3] for c in ready if c[0] == "Fire Lord Zuko"), default=0)
            palace = ("Fire Nation Palace" in self.landset and 3 <= z < 7 and self.avail >= 3 + 2 * bool(heights)
                      and any(c[0] == "Hellkite Charger" for c in ready))
            hold = 2 * bool(heights) + 3 * bool(palace)
            self.avail -= hold
            self.main(T)
            self.fire4 = 4 * bool(palace)                   # {1}{R},T: firebending 4, every combat
            if heights and self.table is None:              # {W},T: play the hidden card free, from exile
                (nm, rec), self.hidden = self.hidden[1], None
                self.on_cast(nm, rec, T, True)
            self.combat(T)
            self.main2 = True
            self.main(T)
            self.end(T)
            if self.table is not None:
                break
        return self

    def combat(self, T):
        if self.table is not None:
            return
        g = "Lightning Greaves" in self.perm
        atk = [c for c in self.cr if (c[2] < T or c[0] in HASTE) and c[0] not in NONATTACK]
        if g:
            z = next((c for c in self.cr if c[0] == "Fire Lord Zuko"), None)
            if z and z not in atk:
                atk.append(z)
        if not atk:
            return
        names = {c[0] for c in atk}
        if "Laelia, the Blade Reforged" in names:
            self.exile_top(1, T)
        if "Kami of Celebration" in self.perm:
            self.exile_top(sum(1 for c in atk if c[3] > 0), T)
        if "Commander Liara Portyr" in self.perm:
            x = min(3, len(atk)); self.disc = x; self.exile_top(x, T)
        fire = sum(c[1] + c[3] for c in atk if c[0] == "Fire Lord Zuko")
        fire += 4 * ("Avatar Roku" in names) + 3 * ("Zuko, Exiled Prince" in names)
        fire += self.fire4
        rounds = 1
        if "Hellkite Charger" in names:
            pool = self.avail
            while fire + pool >= 7 and rounds < 12:
                pool -= max(0, 7 - fire); rounds += 1
            self.avail = pool
        elif "Zuko, Exiled Prince" in self.perm:
            self.exile_top(fire // 3, T)                    # {3}: impulse at instant speed
        for _ in range(rounds):
            i = self.focus()
            if i is None:
                return
            i = self.focus()
            if self.boost and i is not None:
                self.dmg[i] += self.boost; self.check(T)
            for c in sorted(atk, key=lambda c: -(c[1] + c[3])) + (
                    [max(atk, key=lambda c: c[1] + c[3])] if self.dbl else []):
                j = self.focus()
                if j is None:
                    break
                self.dmg[j] += c[1] + c[3]
                if c[0] == "Fire Lord Zuko":
                    self.cmd[j] += c[1] + c[3]
                self.check(T)
            if "Professional Face-Breaker" in self.perm:
                self.treasure += 1

    def end(self, T):
        P = self.perm
        if "Prosper, Tome-Bound" in P:
            self.exile_top(1, T + 1)
        if "Furious Rise" in P and any(c[1] + c[3] >= 4 for c in self.cr):
            self.ex = [c for c in self.ex if c[2] != 98]
            self.exile_top(1, 98)
        n = ("Norin the Wary" in P) + ("Teleportation Circle" in P and bool(self.cr))
        n += "Airbender Ascension" in P and self.quest >= 4 and bool(self.cr)
        if n:
            self.blink(n, T)
        for nm, c in (("Eerie Interlude", 3), ("Semester's End", 4)):   # spend leftover mana
            k = next((k for k, h in enumerate(self.hand) if h[0] == nm), None)
            if k is not None and self.avail >= c and len(self.cr) >= 4:
                self.hand.pop(k); self.avail -= c; self.blink(len(self.cr) - 1, T)
        self.ex = [c for c in self.ex if c[2] > T]
        while len(self.hand) > 7:
            self.hand.pop(0)
        if self.wipe == T:
            dead = {c[0] for c in self.cr} - {"Purphoros, God of the Forge", "Norin the Wary"}
            self.cr = [c for c in self.cr if c[0] not in dead]
            self.perm -= dead
            if self.zuko:
                self.zuko = None; self.tax += 2


def rec_power(g, c):
    return g.pw.get(c[0].lower()) or 0


def run(path, trials, wipe, index, aliases):
    lib, _, _ = ds.parse_deck(Path(path), index, aliases)
    pw = slc.load_powers([n for n, _ in lib] + ["Avatar Roku"])
    for n, _ in lib:                                        # key on the front face
        pw.setdefault(n.split(" // ")[0].lower(), pw.get(n.lower()))
    lib = [(n.split(" // ")[0], r) for n, r in lib]
    rng = random.Random(SEED)
    return [Game(lib, pw, rng, wipe).play() for _ in range(trials)]


def report(label, gs):
    n = len(gs)
    cum = lambda f: "".join(f"{100 * sum(1 for g in gs if f(g) and f(g) <= t) / n:6.0f}" for t in SHOW)
    med = lambda f: sorted(f(g) or 99 for g in gs)[(n - 1) // 2]
    print(f"\n  {label}")
    print("    first player dead   " + cum(lambda g: g.first) + f"   med T{med(lambda g: g.first)}")
    print("    table dead          " + cum(lambda g: g.table) + f"   med T{med(lambda g: g.table)}")
    live = lambda t: [g for g in gs if g.table is None or g.table >= t]
    print("    exile casts a turn  " + "".join(f"{sum(g.casts.get(t, 0) for g in live(t)) / max(1, len(live(t))):6.1f}" for t in SHOW))
    print("    turns with one, %   " + "".join(f"{100 * sum(g.casts.get(t, 0) > 0 for g in live(t)) / max(1, len(live(t))):6.0f}" for t in SHOW))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--trials", type=int, default=20000)
    ap.add_argument("--wipe", type=int, default=None)
    ap.add_argument("--deck", nargs="*", default=[])
    a = ap.parse_args()
    index, aliases = ds.load_oracle_index(), ds.load_reskin_aliases()
    print(f"trials={a.trials} seed={SEED} wipe={a.wipe or 'none'}")
    print(" " * 24 + "".join(f"{'T%d' % t:>6}" for t in SHOW))
    for p in [CURRENT] + a.deck:
        report(Path(p).stem, run(p, a.trials, a.wipe, index, aliases))


if __name__ == "__main__":
    main()

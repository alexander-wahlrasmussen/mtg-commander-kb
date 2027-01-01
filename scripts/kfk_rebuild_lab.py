#!/usr/bin/env python3
"""kfk_rebuild_lab.py — Forced Liquidation rebuilt around the win in its command zone.

THE LOOP (card text read 2027-01-01). Kefka, Court Mage has "{8}: Each opponent sacrifices a
permanent. Transform Kefka" (sorcery speed, no tap). Flipped, he reads "whenever an opponent
loses life during your turn, you draw that many cards". Psychosis Crawler reads "whenever you
draw a card, each opponent loses 1 life". Together, one draw or one point of damage on your
turn kills the table in at most 40 draws. Niv-Mizzet, Parun is a partial second copy: 1 damage
per card, so it is capped by the library (Bloodletter of Aclazotz doubles it).

ONE PILOT PLAYS EVERY LIST, so a difference is the list and not the play. It differs from
kfk_clock_lab.py, whose tutors never look for Crawler and which has no flip:
  * flip and loop modelled; tutors fetch Crawler first, and narrow ones find only what they can
  * Mana Vault and Seething Song are one-shot, Ruby Medallion only discounts red spells
  * Magus and Archivist wait a turn to tap; Kefka attacks only with haste or a turn later
  * cantrips and looting are played; Kefka makes you discard too
  * drawing from an empty library before the table is dead is a LOSS
THE SECOND COPY. Magmakin Artillerist: "whenever you discard one or more cards, this deals that
much damage to each opponent". With Kefka flipped, discarding down to seven at end of turn deals
x, draws 3x, and repeats: 1 + 3 + 9 + 27 = 40 for 39 cards. Glint-Horn Buccaneer triggers card by
card, so it pays 3 cards per point and only finishes a hurt table. Both need a maximum hand size
(no Thought Vessel, no Reliquary Tower). The pilot casts them only when the chain wins, because
once started it cannot be stopped. Commander Spellbook: 2384-6574 (Crawler), 6428-6574, 4869-6574.

A start for the Crawler loop: Commander's Sphere or Mind Stone in play, a castable cantrip or wheel,
Kefka connecting in the air, or simply your next draw step.

OPTIMISTIC: colour-blind mana, nobody interacts, attacks connect (--blocked turns that off, and
then no attack ever deals damage). Colour-blindness flatters the OLD list more: {8} is generic,
Underworld Dreams, Bloodletter and Niv-Mizzet are not. Trust deltas.

  python scripts/kfk_rebuild_lab.py                     # current list against the rebuild
  python scripts/kfk_rebuild_lab.py --blocked
  python scripts/kfk_rebuild_lab.py --hold 2            # 2 mana kept up on the winning turn
  python scripts/kfk_rebuild_lab.py --answer payoff     # opponents have one removal spell
  python scripts/kfk_rebuild_lab.py --slots             # what each rebuild card is worth
"""
import argparse
import random
import sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT / "scripts") not in sys.path:
    sys.path.insert(0, str(ROOT / "scripts"))

import speed_lab_core as slc  # noqa: E402

CURRENT = ROOT / "decks" / "forced-liquidation-20260707.txt"
REBUILD = ROOT / "decks" / "considering" / "forced-liquidation-rebuild-20270101.txt"
RESERVE = 15                               # cards left in the library unless the draw wins
BLANK = "Cursed Totem"                     # the pilot never casts it: a dead card
SEED, TURNS, SHOW = 20270101, 14, (5, 6, 7, 8, 9, 10, 12)

CRAWLER, NIV, NOTION, BLOOD = ("Psychosis Crawler", "Niv-Mizzet, Parun", "Notion Thief",
                               "Bloodletter of Aclazotz")
FIREMIND = "Niv-Mizzet, the Firemind"
NIVS = {NIV, FIREMIND}
ARTILLERY = "Magmakin Artillerist"
SHOES = {"Lightning Greaves", "Swiftfoot Boots"}              # haste, and no killing Kefka in response
SHEO, GLINT = "Sheoldred, the Apocalypse", "Glint-Horn Buccaneer"
DISCARDERS = {ARTILLERY: 3, GLINT: 3}
NO_LIMIT = {"Thought Vessel", "Reliquary Tower"}
ROCKS = {"Sol Ring": (1, 2), "Arcane Signet": (2, 1), "Dimir Signet": (2, 1), "Rakdos Signet": (2, 1),
         "Izzet Signet": (2, 1), "Talisman of Dominance": (2, 1), "Mind Stone": (2, 1),
         "Thought Vessel": (2, 1), "Fellwar Stone": (2, 1), "Coldsteel Heart": (2, 1), "Prismatic Lens": (2, 1), "Liquimetal Torque": (2, 1),
         "Commander's Sphere": (3, 1), "Thran Dynamo": (4, 3), "Hedron Archive": (4, 2)}
BURST = {"Mana Vault": (1, 3), "Seething Song": (3, 5)}
ARTIFACTS = set(ROCKS) | {"Mana Vault", CRAWLER, "Ruby Medallion", "Lightning Greaves", "Swiftfoot Boots"}
OPP_DRAW = {"Underworld Dreams": 3, "Fate Unraveler": 4, "Ob Nixilis, the Hate-Twisted": 5,
            "Kederekt Parasite": 1, SHEO: 4}
OPP_DISCARD = {"Megrim": 3, "Liliana's Caress": 2}
BODIES = {**OPP_DRAW, **OPP_DISCARD, CRAWLER: 5, NIV: 6, FIREMIND: 6, BLOOD: 4, NOTION: 4}
RED = {"Kefka", GLINT, ARTILLERY, NIV, FIREMIND, "Reforge the Soul", "Molten Psyche", "Magus of the Wheel"}
WHEELS = {"Windfall": 3, "Dark Deal": 3, "Molten Psyche": 3, "Reforge the Soul": 5, "Echo of Eons": 6}
CANTRIPS = {"Ponder": 1, "Preordain": 1, "Faithless Looting": 1, "Thrill of Possibility": 2,
            "Frantic Search": 3}
# name -> (cost, what it finds). Brainspoil is its transmute (mana value 5).
TUTORS = {"Demonic Tutor": (2, "any"), "Reckless Handling": (2, "artifact"), "Grim Tutor": (3, "any"),
          "Demonic Bargain": (3, "any"), "Transit Mage": (3, "artifact 4-5"), "Fabricate": (3, "artifact"),
          "Brainspoil": (3, "mv5"), "Diabolic Tutor": (4, "any"), "Scour for Scrap": (4, "artifact"), "Final Parting": (5, "any")}
FINDS = {"artifact": ARTIFACTS, "artifact 4-5": {CRAWLER, "Thran Dynamo", "Hedron Archive"},
         "mv5": {CRAWLER, "Reforge the Soul", "Ob Nixilis, the Hate-Twisted"}}


class Trial:
    def __init__(self, library, rng, blocked=False, hold=0, loop=True, answer=None):
        self.g, self.tbl, self.rng = slc.Goldfish(library, rng, rocks=ROCKS), slc.Table(), rng
        self.blocked, self.hold, self.loop = blocked, hold, loop
        self.bf, self.kefka, self.flipped = {}, None, False      # bf: name -> turn it landed
        self.opp, self.how, self.lost, self.echo, self.T = 7, None, False, False, 0
        self.exiled, self.answer, self.tax = [], answer, 0
        self.targets = {CRAWLER, ARTILLERY, GLINT} | (set() if loop else {SHEO, BLOOD})

    # -- life and cards: every draw and every loss goes through these two ----------------
    def mult(self):
        return 2 if BLOOD in self.bf else 1

    def lose(self, per, why):
        """Each opponent loses `per` on our turn."""
        if per <= 0 or self.tbl.done:
            return
        alive = sum(d < 40 for d in self.tbl.dmg)
        self.tbl.hit_all(per * self.mult(), self.T)
        self.note(why)
        if self.flipped and not self.tbl.done:
            self.draw(per * self.mult() * alive, why)

    def draw(self, n, why):
        if n <= 0 or self.tbl.done:
            return
        g, left = self.g, len(self.g.deck) - self.g.ptr
        if self.flipped and CRAWLER in self.bf and left >= 40:
            self.tbl.kill_all(self.T)
            return self.note("loop")
        if self.flipped and NIVS & self.bf.keys() and left > 12:         # each card: 1 damage, 1 card
            budget, used = (left - 2) * self.mult(), 0
            needs = sorted(40 - d for d in self.tbl.dmg if d < 40)
            if sum(needs) > budget:                              # can't finish: kill who we can, keep 10 cards
                budget = (left - 10) * self.mult()
            for need in needs:
                if used + need <= budget:
                    used += need
                    i = min((j for j, d in enumerate(self.tbl.dmg) if d < 40), key=lambda j: 40 - self.tbl.dmg[j])
                    self.tbl.dmg[i] = 40
            self.tbl.hit_all(0, self.T)
            g.draw(max(n, -(-used // self.mult())))              # then aim at a creature to stop
            return self.note("loop")
        if n > left:
            self.lost = CRAWLER not in self.bf or left < 40 - min(self.tbl.dmg)
        g.draw(n)
        if CRAWLER in self.bf:
            self.tbl.hit_all(min(n, left) * self.mult(), self.T)
            self.note(why)
        nivs = len(NIVS & self.bf.keys())
        if nivs and not self.tbl.done:
            self.tbl.hit_focus(min(n, left) * self.mult() * nivs, self.T)
            self.note(why)

    def note(self, why):
        if self.tbl.done and self.how is None:
            self.how = why

    # -- mana ----------------------------------------------------------------------------
    def cost(self, nm, c):
        return c - (1 if nm in RED and "Ruby Medallion" in self.bf else 0)

    def jeska(self):
        return self.opp - 3 if self.kefka and self.g.has("Jeska's Will") else 0

    def reach(self, need):
        """Get `need` mana using one-shot sources only if that is enough."""
        g = self.g
        if g.avail >= need:
            return True
        plan, pool = [], g.avail
        for nm, (c, out) in BURST.items():
            if g.has(nm) and pool >= c:
                pool += out - c
                plan.append((nm, out - c))
        if self.jeska() > 0 and pool >= 3:
            pool += self.jeska()
            plan.append(("Jeska's Will", self.jeska()))
        if pool < need:
            return False
        for nm, net in plan:
            if g.avail >= need:
                break
            g.discard(nm)
            g.avail += net
            if nm == "Jeska's Will":
                n = len(g.hand)
                g.draw(3)                                        # exiled: playable this turn only
                self.exiled += g.hand[n:]
        return True

    def put(self, nm, c):
        c = self.cost(nm, c)
        if self.g.has(nm) and nm not in self.bf and self.reach(c):
            card = self.g.hand[self.g.in_hand(nm)]
            self.g.cast(nm, c)
            if nm in self.targets and self.answer == "payoff":   # destroyed on arrival, once
                self.answer = None
                self.g.yard.append(card)
                return True
            self.bf[nm] = self.T
            return True
        return False

    # -- choices -------------------------------------------------------------------------
    def library(self, nm):
        return any(self.g.deck[i][0] == nm for i in range(self.g.ptr, len(self.g.deck)))

    def wants(self):
        out = []
        if self.loop and CRAWLER not in self.bf and not self.g.has(CRAWLER):
            out.append(CRAWLER)
            if not self.library(CRAWLER) and not NO_LIMIT & self.bf.keys() and not self.g.has(ARTILLERY):
                out.append(ARTILLERY)
        if not self.loop and not any(p in self.bf or self.g.has(p) for p in OPP_DRAW):
            out += [SHEO, "Underworld Dreams"]
        if self.g.avail < 8 and self.loop:
            out += ["Thran Dynamo", "Sol Ring", "Mana Vault"]
        if not any(self.g.has(w) for w in WHEELS):
            out += ["Windfall", "Reforge the Soul"]
        return out + [NIV, FIREMIND, "Jeska's Will"]

    def tutor(self):
        g = self.g
        for nm, (c, kind) in sorted(TUTORS.items(), key=lambda x: x[1][0]):
            if not g.has(nm) or g.avail < c:
                continue
            ok = FINDS.get(kind)
            tgt = next((w for w in self.wants() if (ok is None or w in ok) and self.library(w)), None)
            if nm == "Scour for Scrap" and g.in_yard(CRAWLER):   # both modes: rebuy Crawler, find another
                g.hand.append(g.take_yard(CRAWLER))
                tgt = next((w for w in self.wants() if w in ok and self.library(w)), None)
                g.cast(nm, c)
                if tgt:
                    g.fetch(tgt)
                return True
            if tgt is None or (kind != "any" and tgt == "Ruby Medallion"):
                continue
            g.cast(nm, c)
            if nm == "Demonic Bargain":
                for _ in range(13):
                    if g.ptr < len(g.deck):
                        g.deck.pop(g.ptr)
                if not self.library(tgt):
                    tgt = next((w for w in self.wants() if self.library(w)), None)
            if tgt:
                g.fetch(tgt)
            if nm == "Reckless Handling" and g.hand:
                g.yard.append(g.hand.pop(self.rng.randrange(len(g.hand))))
            if nm == "Final Parting" and self.library("Echo of Eons"):
                g.fetch("Echo of Eons")
                g.discard("Echo of Eons")
                self.echo = True
            return True
        return False

    def junk(self, n):
        """Discard n: spare lands first, then whatever the plan needs least."""
        keep = {CRAWLER: 9, ARTILLERY: 7, GLINT: 5, NIV: 5, NOTION: 5, "Jeska's Will": 6}
        for _ in range(min(n, len(self.g.hand))):
            hand = self.g.hand
            lands = sum("land" in r["type_line"].lower() for _, r in hand)

            def worth(i):
                nm, r = hand[i]
                if "land" in r["type_line"].lower():
                    return 1 if lands > 2 or self.g.lands >= 8 else 7
                known = nm in ROCKS or nm in TUTORS or nm in BURST or nm in WHEELS or nm in BODIES
                return keep.get(nm, 7 if nm in TUTORS and CRAWLER not in self.bf else 4 if known else 2)
            i = min(range(len(hand)), key=worth)
            if hand[i][0] == "Echo of Eons":
                self.echo = True
            self.g.yard.append(hand.pop(i))
            self.lose(len(DISCARDERS.keys() & self.bf.keys()), "burn")

    def cantrip(self):
        g = self.g
        for nm, c in CANTRIPS.items():
            if g.has(nm) and g.avail >= c:
                g.cast(nm, c)
                if nm in ("Ponder", "Preordain"):                # look at 3, keep the best
                    top = list(range(g.ptr, min(g.ptr + 3, len(g.deck))))
                    w = self.wants()
                    best = min(top, default=None, key=lambda i: w.index(g.deck[i][0]) if g.deck[i][0] in w
                               else 50 if g.deck[i][0] in TUTORS or g.deck[i][0] in BODIES else 99)
                    if best is not None:
                        g.deck[g.ptr], g.deck[best] = g.deck[best], g.deck[g.ptr]
                    self.draw(1, "burn")
                else:
                    if nm == "Thrill of Possibility":
                        self.junk(1)
                    self.draw(2, "burn")
                    if nm != "Thrill of Possibility":
                        self.junk(2)
                    if nm == "Frantic Search":
                        g.avail += 3
                return True
        return False

    # -- wheels --------------------------------------------------------------------------
    def wheel_hit(self, nm):
        """(loss per opponent from their side, cards we draw)"""
        h, notion = len(self.g.hand), NOTION in self.bf
        theirs = {"Molten Psyche": self.opp, "Dark Deal": max(0, self.opp - 1),
                  "Windfall": max(self.opp, h - 1), "Archivist": max(self.opp, h)}.get(nm, 7)
        mine = {"Molten Psyche": h - 1, "Dark Deal": h - 2, "Windfall": theirs, "Archivist": theirs}.get(nm, 7)
        per = 0 if nm in ("Molten Psyche", "Echo of Eons") else \
            2 * sum(p in self.bf for p in OPP_DISCARD) * self.opp + h * len(DISCARDERS.keys() & self.bf.keys())
        if not notion:
            per += theirs * sum(2 if p == SHEO else 1 for p in OPP_DRAW if p in self.bf)
            if nm == "Molten Psyche" and self.g.rock_out >= 3:
                per += theirs
        return per, max(mine, 0) + (3 * theirs if notion else 0), theirs

    def worth(self, nm):
        per, mine, _ = self.wheel_hit(nm)
        return (per + (mine if CRAWLER in self.bf else 0) + mine / 3 * len(NIVS & self.bf.keys())) * self.mult()

    def wheel(self, nm, src, c):
        g = self.g
        per, mine, theirs = self.wheel_hit(nm)
        g.avail -= c
        g.discard(src) if src else None
        if nm in ("Molten Psyche", "Echo of Eons"):
            back = g.hand + (g.yard if nm == "Echo of Eons" else [])
            g.deck = g.deck[:g.ptr] + g.deck[g.ptr:] + [x for x in back if x[0] != "Echo of Eons"]
            tail = g.deck[g.ptr:]
            self.rng.shuffle(tail)
            g.deck[g.ptr:] = tail
            g.yard = [] if nm == "Echo of Eons" else g.yard
        else:
            self.echo |= any(x[0] == "Echo of Eons" for x in g.hand)
            g.yard += g.hand
        g.hand = []
        why = "notion" if NOTION in self.bf and CRAWLER in self.bf else "burn"
        self.opp = 0 if NOTION in self.bf else theirs
        self.lose(per, why)
        self.draw(mine, why)

    def try_wheel(self):
        g, opts = self.g, []
        for nm, c in WHEELS.items():
            if g.has(nm) and g.avail >= self.cost(nm, c):
                opts.append((nm, nm, self.cost(nm, c)))
        if self.echo and g.avail >= 3:
            opts.append(("Echo of Eons", None, 3))
        if self.bf.get("Jace's Archivist", 99) < self.T and g.avail >= 1:
            opts.append(("Archivist", None, 1))
        if self.bf.get("Magus of the Wheel", 99) < self.T and g.avail >= 2:
            opts.append(("Magus", None, 2))
        if not opts:
            return False
        nm, src, c = max(opts, key=lambda o: (self.worth(o[0]), -o[2]))
        need = min(40 - d for d in self.tbl.dmg if d < 40)
        per, mine, _ = self.wheel_hit(nm)
        cards = mine + (per * self.mult() * sum(d < 40 for d in self.tbl.dmg) if self.flipped else 0)
        if cards > len(g.deck) - g.ptr - RESERVE and CRAWLER not in self.bf and \
                per * self.mult() < max(40 - d for d in self.tbl.dmg):
            return False                                         # it would deck us before it kills
        if not (self.worth(nm) >= min(12, need) or (self.flipped and self.worth(nm) > 0)):
            return False                                         # lethal or bust: don't refuel the pod
        if nm == "Archivist":
            self.bf["Jace's Archivist"] = self.T                 # tapped until next turn
        elif nm == "Magus":
            del self.bf["Magus of the Wheel"]
        elif nm == "Echo of Eons" and src is None:
            self.echo = False
        self.wheel(nm, src, c)
        return True

    # -- the discard chain -----------------------------------------------------------------
    def chain(self, nm, hand, left, dmg):
        """Would `nm` win at end of turn from this hand, library and damage? (no side effects)"""
        alive, x = [40 - d for d in dmg if d < 40], hand - 7
        if NO_LIMIT & self.bf.keys() or x <= 0:
            return False
        while alive:
            hits = [x] if nm == ARTILLERY else [1] * x           # one batch, or one card at a time
            nxt = 0
            for h in hits:
                alive = [a - h * self.mult() for a in alive]
                alive = [a for a in alive if a > 0]
                if not alive:
                    return True
                drew = h * self.mult() * len(alive)              # only the living trigger a draw
                left, nxt = left - drew, nxt + drew
                if left < 0:
                    return False
            x = nxt
        return True

    def discard_win(self):
        """Cast a discard payoff if the end-of-turn chain then wins, attacking or staying home."""
        g, nm = self.g, None
        air = self.kefka < self.T and not self.blocked
        for cand, c in DISCARDERS.items():
            if not g.has(cand) or g.avail < self.cost(cand, c):
                continue
            hand, left = len(g.hand) - 1, len(g.deck) - g.ptr
            dmg = list(self.tbl.dmg)
            if self.chain(cand, hand, left, dmg):
                nm = cand
            elif air:
                i = next(j for j, d in enumerate(dmg) if d < 40)
                dmg[i] += 5 * self.mult()
                if self.chain(cand, hand + 5 * self.mult(), left - 5 * self.mult(), dmg):
                    nm = cand
            if nm:
                break
        if nm is None:
            return False
        self.put(nm, DISCARDERS[nm])
        if nm in self.bf:
            self.tbl.kill_all(self.T)
            self.note("discard chain")
        return True

    # -- one turn ------------------------------------------------------------------------
    def kefka_trigger(self, k):
        self.opp = max(0, self.opp - 1)
        self.junk(1)
        self.lose(2 * sum(p in self.bf for p in OPP_DISCARD), "burn")
        self.draw(k, "burn")

    def flip_cost(self):
        return 6 if "Training Grounds" in self.bf else 8

    def turn(self, T):
        g, self.T = self.g, T
        chip = sum(2 if p == SHEO else 1 for p in OPP_DRAW if p in self.bf)
        if chip:
            self.tbl.hit_all(chip, T)                            # their own draw steps
            self.note("burn")
        self.opp = min(self.opp + 1, 7)
        if self.tbl.done:
            return
        if self.flipped and ({CRAWLER} | NIVS) & self.bf.keys():
            self.draw(1, "loop")                                 # the draw step starts the loop
            if self.tbl.done:
                return
        if g.begin_turn(T) == "Reliquary Tower":
            self.bf["Reliquary Tower"] = T
        if T > 1 and CRAWLER in self.bf:
            self.tbl.hit_all(self.mult(), T)
            self.note("burn")
        ready = self.bf.keys() & ({CRAWLER} | NIVS) or g.has(CRAWLER)
        if self.hold and self.kefka and ready:
            g.avail -= self.hold                                 # a win is near: keep protection up
        for _ in range(60):
            if self.tbl.done or self.lost:
                return
            before = {n for n in ROCKS if g.has(n)}
            g.deploy_rocks()
            self.bf.update({n: T for n in before if not g.has(n)})
            if self.loop and self.kefka and not self.flipped and self.reach(self.flip_cost()):
                g.avail -= self.flip_cost()
                if self.answer == "flip" and not SHOES & self.bf.keys():
                    self.answer, self.kefka, self.tax = None, None, 2   # Kefka killed in response
                    continue
                self.flipped = True
                continue
            if self.flipped and CRAWLER in self.bf:              # start it
                if "Commander's Sphere" in self.bf or ("Mind Stone" in self.bf and g.avail >= 2):
                    self.draw(1, "loop")
                    continue
            if self.kefka is None and self.reach(self.cost("Kefka", 5 + self.tax)):
                g.avail -= self.cost("Kefka", 5 + self.tax)
                self.kefka = T
                self.kefka_trigger(3)
                continue
            if self.put(CRAWLER, 5) or (self.flipped and self.discard_win()) or (self.loop and self.put("Training Grounds", 1)):
                continue
            if self.tutor() or self.cantrip() or self.try_wheel():
                continue
            if g.has("Peer into the Abyss") and self.worth("Reforge the Soul") >= 7 and self.reach(7):
                g.cast("Peer into the Abyss", 7)
                n = (len(g.deck) - g.ptr) // 2
                if NOTION in self.bf and CRAWLER in self.bf:
                    self.lose(0, "")
                    self.draw(n, "peer")
                else:
                    self.tbl.hit_focus(40, T)
                    self.note("peer")
                continue
            if not self.loop and (self.put(GLINT, 3) or self.put(ARTILLERY, 3)):
                continue
            spare = [n for n in BODIES if g.has(n) and n not in self.bf and g.avail >= self.cost(n, BODIES[n])]
            if spare and self.put(min(spare, key=BODIES.get), BODIES[min(spare, key=BODIES.get)]):
                continue
            if self.put("Jace's Archivist", 3) or self.put("Magus of the Wheel", 3) or \
                    self.put("Lightning Greaves", 2) or self.put("Swiftfoot Boots", 3) or self.put("Ruby Medallion", 2):
                continue
            if g.has("Nicol Bolas, the Ravager") and g.avail >= 4:
                g.cast("Nicol Bolas, the Ravager", 4)
                self.opp = max(0, self.opp - 1)
                self.lose(2 * sum(p in self.bf for p in OPP_DISCARD), "burn")
                continue
            break
        g.hand = [c for c in g.hand if not any(c is e for e in self.exiled)]
        self.exiled = []
        if self.kefka and (self.kefka < T or SHOES & self.bf.keys()):
            if not self.flipped:
                self.kefka_trigger(2)
            if not self.blocked and not self.tbl.done and not self.lost:
                hit = (5 if self.flipped else 4) * self.mult()
                if self.flipped and CRAWLER not in self.bf and hit > len(g.deck) - g.ptr - RESERVE:
                    return                                       # stay home rather than deck
                self.tbl.hit_focus(hit, T)
                self.note("burn")
                if self.flipped:
                    self.draw(hit, "burn")


def swap(lib, index, out, new):
    rest = slc.build_lib(lib, index, list(out), list(new))
    return rest


def play(job):
    """One chunk of games: (decap, table, how) each."""
    path, out, new, trials, seed, kw = job
    index, aliases = slc.ds.load_oracle_index(), slc.ds.load_reskin_aliases()
    lib, _ = slc.load_parsed(Path(path), index, aliases, warn=False)
    lib = swap(lib, index, out, new) if out else lib
    rng, res = random.Random(seed), []
    for _ in range(trials):
        t = Trial(lib, rng, **kw)
        for T in range(1, TURNS + 1):
            t.turn(T)
            if t.tbl.done or t.lost:
                break
        res.append((t.tbl.decap, t.tbl.table, "decked" if t.lost and not t.tbl.done else t.how))
    return res


def run(jobs, trials, workers):
    """jobs: {label: (path, out, new, kwargs)} -> {label: results}. Same seeds for every label."""
    chunk = max(1, workers // 2)
    work = [(lab, (str(p), o, n, trials // chunk, SEED + k, kw))
            for lab, (p, o, n, kw) in jobs.items() for k in range(chunk)]
    out = {lab: [] for lab in jobs}
    with ProcessPoolExecutor(workers) as ex:
        for (lab, _), r in zip(work, ex.map(play, [w for _, w in work])):
            out[lab] += r
    return out


def report(label, res):
    n = len(res)
    d, t = slc.cum(res, 0, SHOW), slc.cum(res, 1, SHOW)
    how = Counter(h for _, tb, h in res if tb and tb <= 9 or h == "decked")
    wins = sum(v for k, v in how.items() if k != "decked") or 1
    print(f"\n{label}: median decap {slc.median(res, 0)}, table {slc.median(res, 1)}")
    print("   decap " + "".join(f"  T{k} {d[k]:3.0f}" for k in SHOW))
    print("   table " + "".join(f"  T{k} {t[k]:3.0f}" for k in SHOW))
    print("   table kills by T9: " + ", ".join(f"{k} {100 * v / wins:.0f}%" for k, v in how.most_common()
                                             if k != "decked") + f" | decked ourselves {100 * how['decked'] / n:.1f}%")


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--trials", type=int, default=8000)
    ap.add_argument("--workers", type=int, default=6)
    ap.add_argument("--blocked", action="store_true")
    ap.add_argument("--hold", type=int, default=0)
    ap.add_argument("--answer", choices=["payoff", "flip"],
                    help="one answer: the first payoff destroyed on arrival, or Kefka killed in response to the flip")
    ap.add_argument("--slots", action="store_true")
    ap.add_argument("--list", type=Path, default=REBUILD, help="the list --slots tests")
    a = ap.parse_args()
    kw = {"blocked": a.blocked, "hold": a.hold, "answer": a.answer}
    if a.slots:
        index, aliases = slc.ds.load_oracle_index(), slc.ds.load_reskin_aliases()
        names = sorted({n for n, r in slc.load_parsed(a.list, index, aliases, warn=False)[0]
                        if "land" not in r["type_line"].lower()})
        jobs = {"rebuild": (a.list, [], [], kw)}
        jobs.update({n: (a.list, [n], [BLANK], kw) for n in names if n != BLANK})
        res = run(jobs, a.trials, a.workers)
        base = slc.cum(res["rebuild"], 1, (8,))[8]
        print(f"table dead by T8: {base:.1f}%. Each card replaced by a blank:")
        for n, v in sorted(((n, slc.cum(r, 1, (8,))[8] - base) for n, r in res.items() if n != "rebuild"),
                           key=lambda x: x[1]):
            print(f"   {v:+5.1f}  {n}")
        return
    jobs = {"current list, no flip": (CURRENT, [], [], {**kw, "loop": False}),
            "current list, flip and loop": (CURRENT, [], [], kw)}
    if REBUILD.exists():
        jobs["rebuild"] = (REBUILD, [], [], kw)
    for lab, r in run(jobs, a.trials, a.workers).items():
        report(lab, r)


if __name__ == "__main__":
    main()

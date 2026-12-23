#!/usr/bin/env python3
"""scarab_build_lab.py - The Scarab God, played out against blockers, removal and wipes.

  python scripts/scarab_build_lab.py LIST                       # the list, four kinds of table
  python scripts/scarab_build_lab.py LIST --slots               # every nonland card swapped for a blank
  python scripts/scarab_build_lab.py LIST --swap "Out=In;A=B"   # named packages against the base
  ... --walkers 0.5                                             # chance a round that each planeswalker is attacked for 1-4

Why a second Scarab lab: cos_clock_lab.py swings into empty boards, never lets the deck use a tutor, and
does not let The Scarab God copy a loop piece out of the graveyard. This one does all three, with the same
opponents as braids_lab.py (blockers, removal at HATE per round, a loop answered with chance ANSWER).

Not modelled: colours and tapped lands, combat losses, graveyard hate, and any use of counterspells or
removal other than protecting a loop turn (counterspells) or clearing blockers (Cyclonic Rift at 7 mana).
Judge interaction slots by hand.
"""
import argparse
import random
import sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

MAXT = 14
WALK = 0.0                                              # --walkers; 0 = nobody ever attacks a planeswalker
HH, DN, LH = "Liliana, Heretical Healer", "Liliana, Defiant Necromancer", "Liliana, the Last Hope"
SG, WT, GR, RS, CF, PB = "The Scarab God", "Warren Soultrader", "Gravecrawler", "Rooftop Storm", "Carrion Feeder", "Plague Belcher"
VS, YA, PP, MK, ND, RH = "Viscera Seer", "Yahenni, Undying Partisan", "Pitiless Plunderer", "Mikaeus, the Unhallowed", "Necroduality", "Rot Hulk"
GM, GT, AD, AA = "Gray Merchant of Asphodel", "Grave Titan", "Altar of Dementia", "Ashnod's Altar"
OUT = (CF, VS, YA, AD, AA)                              # free outlets (Soultrader costs life, handled apart)
# payoff: (each opponent, one opponent, life gained) per creature death
PAY = {PB: (1, 0, 0), "Zulaport Cutthroat": (1, 0, 1), "Bastion of Remembrance": (1, 0, 1),
       "Vengeful Bloodwitch": (0, 1, 1), "Blood Artist": (0, 1, 1), "Falkenrath Noble": (0, 1, 1),
       "Al Bhed Salvagers": (0, 1, 1), "Diregraf Captain": (0, 1, 0)}
LEGEND = {MK, YA, "Wilhelt, the Rotcleaver", "Narfi, Betrayer King", "Ghoulcaller Gisa", "Hancock, Ghoulish Mayor",
          "Sidisi, Undead Vizier", HH}
HUMAN = {PP, "Zulaport Cutthroat", "Al Bhed Salvagers", "Ghoulcaller Gisa", HH}

# name: (value when nothing special applies, effects). Cost, type, power and pips come from oracle data.
FX = {
    "Sol Ring": (0, dict(rock=2)), "Arcane Signet": (0, dict(rock=1)), "Dimir Signet": (0, dict(rock=1)),
    "Fellwar Stone": (0, dict(rock=1)), "Mind Stone": (0, dict(rock=1)), "Talisman of Dominance": (0, dict(rock=1)),
    "Thought Vessel": (0, dict(rock=1)), "Crowded Crypt": (0, dict(rock=1, crypt=1)),
    "Black Market Connections": (66, dict(bmc=1)), "Kindred Discovery": (70, dict(kin=1)),
    ND: (58, dict(necro=1)), RS: (56, {}), "Endless Ranks of the Dead": (57, dict(ranks=1)),
    "Bontu's Monument": (52, dict(bontu=1)), "Cursecloth Wrappings": (44, dict(lord=1)),
    "Skullclamp": (55, dict(clamp=1)), "Dreadhorde Invasion": (40, dict(inv=1)),
    "Death Baron": (48, dict(lord=1)), "Lord of the Accursed": (47, dict(lord=1)),
    "Undead Warchief": (54, dict(lord=2, cheap=1)), "Cemetery Reaper": (49, dict(lord=1, reap=1)),
    "Narfi, Betrayer King": (45, dict(lord=1)), "Diregraf Captain": (50, dict(lord=1)),
    "Bladestitched Skaab": (43, dict(lord=1)), "Hancock, Ghoulish Mayor": (40, {}),
    "Zombie Master": (42, dict(walk=1)), "Hordewing Skaab": (46, dict(fly=1)), "Lost Monarch of Ifnir": (46, dict(afflict=1)),
    MK: (55, dict(mik=1)), "Diregraf Colossus": (64, dict(colo=1)), "Wilhelt, the Rotcleaver": (60, dict(wil=1)),
    "Headless Rider": (55, dict(rider=1)), "Champion of the Perished": (50, dict(champ=1)),
    "Cryptbreaker": (53, dict(crypb=1)), "Graveborn Muse": (59, dict(muse=1)), "Undead Augur": (50, dict(augur=1)),
    "Midnight Reaper": (48, dict(reaper=1)), "Shepherd of Rot": (56, dict(shep=1)), "Ghoulcaller Gisa": (57, dict(gisa=1)),
    "Noxious Ghoul": (45, dict(ghoul=1)), "Bone Miser": (38, {}), "Corpse Augur": (38, dict(caug=1)),
    "Stitcher's Supplier": (52, dict(mill=3, dmill=3)), CF: (50, {}), GR: (45, {}), WT: (55, {}), PB: (47, {}),
    VS: (35, {}), YA: (34, {}), PP: (44, dict(plund=1)), AD: (20, {}), AA: (20, {}),
    "Zulaport Cutthroat": (45, {}), "Bastion of Remembrance": (48, dict(tok=1)), "Vengeful Bloodwitch": (43, {}),
    "Blood Artist": (43, {}), "Falkenrath Noble": (36, {}), "Al Bhed Salvagers": (40, {}),
    "Loyal Subordinate": (55, dict(sub=1)), "Prophet of the Scarab": (62, dict(prophet=1)),
    GM: (63, dict(gary=1)), GT: (64, dict(titan=1)), RH: (62, dict(hulk=1)), "Kokusho, the Evening Star": (55, dict(koku=1)),
    "Liliana, Death's Majesty": (61, dict(lilm=1)), "Liliana, Dreadhorde General": (60, dict(lilg=1)),
    "Gleaming Overseer": (51, dict(amass=1, tmen=1)), "Eternal Skylord": (52, dict(amass=2, tfly=1)),
    "Postmortem Professor": (44, dict(prof=1)), "Mindless Conscription": (45, dict(amass=3)),
    LH: (57, dict(lilh=1)), HH: (50, dict(heal=1)),
    "Demonic Tutor": (0, dict(tutor="hand")), "Diabolic Tutor": (0, dict(tutor="hand")),
    "Diabolic Intent": (0, dict(tutor="hand", sac=1)), "Increasing Ambition": (0, dict(tutor="hand")),
    "Grim Servant": (0, dict(tutor="hand", dev=1)), "Rune-Scarred Demon": (0, dict(tutor="hand")),
    "Sidisi, Undead Vizier": (0, dict(tutor="hand", sac=1)),
    "Entomb": (0, dict(tutor="yard")), "Unmarked Grave": (0, dict(tutor="yard", nonleg=1)),
    "Vile Entomber": (0, dict(tutor="yard")), "Buried Alive": (0, dict(tutor="yard", n=3)),
    "Final Parting": (0, dict(tutor="both")),
    "Reanimate": (0, dict(rean=1, life=1)), "Necromancy": (0, dict(rean=1)), "Dread Return": (0, dict(rean=1)),
    "Victimize": (0, dict(rean=2, sac=1)), "Living Death": (0, dict(ld=1)), "Zombie Apocalypse": (0, dict(apoc=1)),
    "Gempalm Polluter": (0, dict(gemp=1)), "Dread Summons": (0, dict(summons=1)),
    "Cyclonic Rift": (0, dict(rift=1)), "Wonder": (0, dict(wonder=1)),
    "Fierce Guardianship": (0, dict(ctr=0)), "Counterspell": (0, dict(ctr=2)), "Arcane Denial": (0, dict(ctr=2)),
    "An Offer You Can't Refuse": (0, dict(ctr=1)),
}
LANDY = {"Agadeem's Awakening"}                         # land in practice
CARD = {}                                               # name -> (cost, kind, power, zombie, black pips)


def load(names):
    import grave_pool as gp
    for n in set(names) | {SG}:
        if n in CARD or n == "BLANK":
            continue
        c = gp.oracle()[gp.fp.norm(n)]
        tl = c["type_line"]
        if n in LANDY or "Land" in tl and "Creature" not in tl:
            CARD[n] = (0, "L", 0, False, 0)
            continue
        cost = c.get("mana_cost") or c["card_faces"][0]["mana_cost"]
        kind = "C" if "Creature" in tl else "P" if "Planeswalker" in tl else "E" if "Enchantment" in tl else "A" if "Artifact" in tl else "S"
        p = str(c.get("power") or (c.get("card_faces") or [{}])[0].get("power") or 0)
        CARD[n] = (int(c["cmc"]), kind, int(p) if p.isdigit() else 0, "Zombie" in tl, cost.count("B"))
    CARD["BLANK"] = (99, "S", 0, False, 0)
    CARD[DN] = (3, "P", 0, False, 0)


class P:
    __slots__ = ("n", "kind", "pw", "z", "tok", "new", "fx", "dec", "und", "loy", "tapd", "act")

    def __init__(self, n, kind, pw, z, fx, tok=False, dec=False):
        self.n, self.kind, self.pw, self.z, self.fx, self.tok, self.dec = n, kind, pw, z, fx, tok, dec
        self.new, self.und, self.tapd, self.act = True, False, False, 0
        self.loy = {LH: 3, "Liliana, Dreadhorde General": 6}.get(n, 5)


class Opp:
    def __init__(self, r):
        self.life, self.crea, self.tok, self.swamp = 40, [], 0, r.random() < .4


class Game:
    def __init__(self, deck, rng, hate, ans, wipe):
        self.r, self.hate, self.ans, self.wipe = rng, hate, ans, wipe
        self.lib = [c for c in deck if c != SG]
        self.allcards = set(self.lib)
        self.goals = goals(self.allcards)
        size = 7
        for size in (7, 7, 6, 5):                       # first mulligan free, same keep rule as braids_lab
            rng.shuffle(self.lib)
            h = self.lib[:7]
            n = sum(CARD[c][1] == "L" for c in h)
            early = any("rock" in FX.get(c, (0, {}))[1] and CARD[c][0] <= 2 for c in h)
            if n in (3, 4) or n == 2 and early or n == 5 and size < 7:
                break
        h.sort(key=lambda c: CARD[c][0])
        self.hand, self.lib = h[:size], h[size:] + self.lib[7:]
        self.bf, self.gy, self.lands, self.tre, self.life = [], [], 0, 0, 40
        self.opps = [Opp(rng) for _ in range(3)]
        self.czone, self.shand, self.tax = True, False, 0
        self.decap = self.table = self.how = None
        self.fizz = self.drained = self.combat_dmg = self.dead = 0
        self.first, self.sizes, self.corpse = {}, {}, 0
        self.emb = self.emb2 = self.flips = 0           # Last Hope emblem, Necromancer emblem
        self.ret = []

    # -- helpers
    def on(self, n):
        return any(p.n == n for p in self.bf)

    def has(self, k):
        return [p for p in self.bf if k in p.fx]

    def zs(self):
        return [p for p in self.bf if p.z]

    def alive(self):
        return [o for o in self.opps if o.life > 0]

    def hurt(self, o, n):
        o.life -= n
        if o.life <= 0 and self.decap is None:
            self.decap = self.T
        if not self.alive() and self.table is None:
            self.table = self.T

    def each(self, n):
        self.drained += n
        for o in self.alive():
            self.hurt(o, n)

    def draw(self, n):
        for _ in range(int(n)):
            if len(self.lib) > 3:
                self.hand.append(self.lib.pop())

    def mill(self, n):
        for _ in range(n):
            if self.lib:
                self.gy.append(self.lib.pop())

    def devotion(self):
        return sum(CARD[p.n][4] for p in self.bf if p.n in CARD)

    # -- what the closest loop still needs
    def reach(self):
        acc = {p.n for p in self.bf} | set(self.hand)
        acc |= {n for n in self.gy if n == GR}
        if self.on(SG) or any("rean" in FX[n][1] or "ld" in FX[n][1] for n in self.hand if n in FX):
            acc |= {n for n in self.gy if CARD[n][1] == "C"}
        return acc

    def missing(self):
        acc = self.reach()
        best = min(self.goals, key=lambda g: (len(g - acc), sum(CARD[n][0] for n in g - {p.n for p in self.bf})), default=frozenset())
        return best - acc, best

    # -- permanents
    def token(self, n=1, dec=False, tapd=False):
        for _ in range(n):
            t = P("token", "C", 2, True, {}, True, dec)
            t.tapd = tapd
            self.bf.append(t)
            self.zin(t)

    def zin(self, p):
        """A Zombie entered."""
        self.draw(len(self.has("kin")))
        for q in self.has("champ"):
            if q is not p:
                q.pw += 1
        if self.has("ghoul"):
            self.gh += len(self.has("ghoul"))
            for o in self.opps:
                o.crea, o.tok = [c for c in o.crea if c > self.gh], 0

    def enter(self, n, tok=False, dup=True, pw=None):
        cost, kind, power, z, _ = CARD[n]
        fx = FX.get(n, (0, {}))[1]
        p = P(n, kind, power if pw is None else pw, z or pw is not None, fx, tok)
        if n in LEGEND and self.on(n):                  # legend rule: keep the old one
            return p
        self.bf.append(p)
        self.first.setdefault(n, self.T)
        if p.z:
            self.zin(p)
        if n == "Diregraf Colossus":
            p.pw += sum(CARD[c][3] for c in self.gy)
        if "tok" in fx:
            self.bf.append(P("soldier", "C", 1, False, {}, True))
        if "amass" in fx:
            a = next((q for q in self.bf if q.n == "army"), None)
            if a:
                a.pw += fx["amass"]
            else:
                a = P("army", "C", fx["amass"], True, {}, True)
                self.bf.append(a)
                self.zin(a)
        self.mill(fx.get("mill", 0))
        if "gary" in fx:
            d = self.devotion()
            self.life += d * len(self.alive())
            self.each(d)
        if "titan" in fx:
            self.token(2)
        if "hulk" in fx:
            for _ in range(3):
                c = [x for x in self.gy if CARD[x][3] and CARD[x][1] == "C" and x != RH]
                if c:
                    x = max(c, key=self.worth)
                    self.gy.remove(x)
                    self.enter(x)
        if "prophet" in fx:
            self.draw(max(len(self.zs()), sum(CARD[c][3] for c in self.gy)))
        if n == PB and not tok:                         # two -1/-1 counters: feed them to a token if there is one
            t = next((q for q in self.bf if q.tok and q.pw <= 2), None)
            if t:
                self.dies(t)
            else:
                p.pw -= 2
        if "tutor" in fx and kind == "C":
            if "sac" in fx:
                f = self.fodder()
                if f:
                    self.dies(f[0])
                else:
                    return p
            self.tutor(fx)
        if z and dup and not tok and self.has("necro"):
            if n not in LEGEND:
                self.enter(n, tok=True, dup=False)
        return p

    def dies(self, p):
        if p not in self.bf:
            return
        self.bf.remove(p)
        if p.n == SG:
            self.shand = True                           # back to hand at end step
        elif not p.tok:
            self.gy.append(HH if p.n == DN else p.n)
        if p.kind != "C":
            return
        self.corpse += 1
        if not p.tok and p.n != SG and self.emb2:
            self.ret.append(p.n)
        for q in self.has("heal"):                      # another nontoken creature died: flip, make a Zombie
            if not p.tok and not q.tok:
                q.n, q.kind, q.pw, q.z, q.fx, q.loy, q.act = DN, "P", 0, False, dict(necr=1), 3, 0
                self.flips += 1
                self.token()
        for q in list(self.bf):
            pay = PAY.get(q.n)
            if pay and (p.z or q.n not in (PB, "Diregraf Captain")):
                self.each(pay[0])
                if pay[1] and self.alive():
                    self.hurt(min(self.alive(), key=lambda o: o.life), pay[1])
                self.life += pay[2]
        self.tre += len(self.has("plund"))
        if p.z:
            self.draw(len(self.has("augur")) + (p.n == "Undead Augur"))
            if not p.dec:
                self.token(len(self.has("wil")), dec=True)
            if not p.tok:
                self.token(len(self.has("rider")) + (p.n == "Headless Rider"))
        self.draw(len(self.has("lilg")))
        if not p.tok:
            self.draw(len(self.has("reaper")))
        if "koku" in p.fx:
            self.each(5)
            self.life += 15
        if "caug" in p.fx:
            self.draw(min(5, sum(CARD[c][1] == "C" for c in self.gy)))
        self.mill(p.fx.get("dmill", 0))
        if self.has("mik") and not p.tok and not p.und and p.n not in HUMAN and p.n in self.gy and p.n != MK:
            self.gy.remove(p.n)
            q = self.enter(p.n)
            q.und = True

    def fodder(self):
        """Creatures we are happy to lose, cheapest first."""
        keep = self.missing()[1]
        c = [p for p in self.bf if p.kind == "C" and p.n not in keep and (p.tok and CARD.get(p.n, (0,))[0] <= 3 or p.n in ("Stitcher's Supplier",))]
        if self.on(GR):
            c += [p for p in self.bf if p.n == GR]
        return sorted(c, key=lambda p: (p.n != "Stitcher's Supplier", not p.dec, p.pw))

    def worth(self, n):
        miss, goal = self.missing()
        if n in goal and not self.on(n):
            return 200
        return {GM: 90 + self.devotion(), GT: 95, RH: 92, "Kokusho, the Evening Star": 70, MK: 75}.get(n, CARD[n][0] * 10 + 10 * CARD[n][3])

    def best_dead(self):
        c = [n for n in self.gy if CARD[n][1] == "C" and n != GR]
        n = max(c, key=self.worth, default=None)
        return n if n and self.worth(n) >= 40 else None

    def tutor(self, fx):
        for i in range(fx.get("n", 1)):
            for mode in (("hand", "yard") if fx["tutor"] == "both" else (fx["tutor"],)):
                miss, goal = self.missing()
                ok = [n for n in self.lib if CARD[n][1] != "L" and n != "BLANK"]
                if "dev" in fx:
                    d = self.devotion()
                    ok = [n for n in ok if CARD[n][0] <= d]
                if mode == "yard":
                    back = self.on(SG) or self.czone and self.lands >= 4 or any("rean" in FX[n][1] or "ld" in FX[n][1] for n in self.hand if n in FX)
                    ok = [n for n in ok if CARD[n][1] == "C" and (n == GR or back) and not ("nonleg" in fx and n in LEGEND)]
                if not ok:
                    continue
                want = [n for n in ok if n in goal and n not in self.reach()]
                if want:
                    n = max(want, key=lambda n: (n == GR and mode == "yard", CARD[n][0]))
                else:
                    pref = (GT, GM, RH, WT, PB) if mode == "yard" else ("Kindred Discovery", GM, "Diregraf Colossus")
                    n = next((x for x in pref if x in ok), None)
                    if n is None:
                        continue
                self.lib.remove(n)
                (self.hand if mode == "hand" else self.gy).append(n)
        self.r.shuffle(self.lib)

    # -- loops
    def loop(self):
        on = {p.n for p in self.bf}
        z2 = [p for p in self.bf if p.z and p.n != GR]
        crawl = (GR in on or GR in self.gy or GR in self.hand) and z2
        free = [o for o in OUT if o in on]
        pays = [PAY[p.n] for p in self.bf if p.n in PAY]
        any_out = free or WT in on
        eng = None
        if crawl and (RS in on or PP in on) and any_out:
            eng = "Rooftop" if RS in on else "Plunderer"
        elif crawl and WT in on:
            eng = "Soultrader"
        elif ND in on and any_out and (RH in on):
            eng = "Rot Hulk"
        elif MK in on and PB in on and any_out:
            eng = "Mikaeus"
            pays = [PAY[p.n] for p in self.bf if p.n in PAY and p.n != PB]
        if not eng:
            return None
        if eng == "Rot Hulk" and GM in (on | set(self.gy)):
            return eng, None
        if AD in on and eng != "Soultrader":
            return eng, None
        if not pays:
            return None
        # Kindred Discovery and Liliana draw on every loop and cannot be declined (Undead Augur and
        # Midnight Reaper can: sacrifice them first). The library is then the limit.
        per = len(self.has("kin")) * (1 + len(self.has("colo"))) + len(self.has("lilg"))
        if per:
            n = len(self.lib) // per - 1
            e, o = sum(x[0] for x in pays), sum(x[1] for x in pays)
            if sum(max(0, q.life - e * n) for q in self.alive()) > o * n:
                return None
        paid = eng == "Soultrader" or not free          # Soultrader is the outlet: 1 life a loop
        if paid and not sum(x[2] for x in pays):
            need = 0
            e, o = sum(x[0] for x in pays), sum(x[1] for x in pays)
            lives = sorted(p.life for p in self.alive())
            if e and max(lives) <= (self.life - 1) * e:
                return eng, None
            return eng, (self.life - 2, e, o, need)     # life runs out first: drain what we can
        return eng, None

    # -- a turn
    def cost(self, n):
        c, kind, _, z, _ = CARD[n]
        if kind == "C" and z:
            if self.on(RS):
                return 0
            c = max(CARD[n][4], c - len(self.has("cheap")))
        if kind == "C" and CARD[n][4]:
            c = max(CARD[n][4], c - len(self.has("bontu")))
        return c

    def value(self, n):
        v, fx = FX.get(n, (0, {}))
        miss, goal = self.missing()
        cmdsoon = self.czone and self.lands + 1 >= 5
        if "rock" in fx:
            return 97 if self.T <= 5 else 15
        if n in goal and not self.on(n):
            return 90 if len(miss) <= 1 else max(v, 60)
        if "tutor" in fx:
            if "sac" in fx and not self.fodder():
                return -1
            if fx["tutor"] == "yard" and not miss and self.best_dead():
                return -1
            return 85 if miss else 50
        if "rean" in fx:
            if "sac" in fx and not self.fodder():
                return -1
            b = self.best_dead()
            return -1 if not b or "life" in fx and self.life <= CARD[b][0] + 5 else 88 if b in goal else 72
        if "ld" in fx:
            dead = sum(CARD[c][1] == "C" for c in self.gy)
            return 80 if dead >= 4 and dead >= len([p for p in self.bf if p.kind == "C"]) - 1 else -1
        if "apoc" in fx:
            return 78 if sum(CARD[c][3] for c in self.gy) >= 4 else -1
        if "summons" in fx:
            return 41 if self.mana + self.tre >= 6 else -1
        if "gemp" in fx or "ctr" in fx or "rift" in fx or "wonder" in fx or n == "BLANK":
            return -1
        if CARD[n][1] == "C" and self.on(n) and n in LEGEND:
            return -1
        return v - (8 if cmdsoon and CARD[n][0] >= 4 else 0)

    def spend(self, c):
        m = min(self.mana, c)
        self.mana -= m
        self.tre -= c - m
        self.spent += c

    def turn(self, T):
        self.T, self.gh, self.spent = T, 0, 0
        for p in self.bf:
            p.new = p.tapd = False
        z = len(self.zs())
        if self.on(SG) and z:                           # upkeep: drain X, scry X
            self.each(z)
            if self.table:
                return
            miss = self.missing()[0]
            top = [self.lib.pop() for _ in range(min(z, len(self.lib)))]
            good = [c for c in top if c in miss] + [c for c in top if c not in miss and CARD[c][1] != "L" and FX.get(c, (0,))[0] >= 55]
            if self.lands < 5:
                good = [c for c in top if CARD[c][1] == "L"][:1] + good
            rest = [c for c in top if c not in good]
            self.lib = rest + self.lib + good[::-1]
        for _ in self.has("muse"):
            if self.life > z + 8:
                self.draw(z)
                self.life -= z
        for _ in self.has("ranks"):
            self.token(len(self.zs()) // 2)
        for _ in self.has("inv"):
            self.life -= 1
            a = next((p for p in self.bf if p.n == "army"), None)
            if a:
                a.pw += 1
            else:
                self.bf.append(P("army", "C", 1, True, {}, True))
        self.draw(1)
        for _ in self.has("bmc"):
            self.tre += 1
            self.draw(1)
            self.life -= 3
            if self.life > 22:
                self.token()
                self.life -= 3
        land = next((c for c in self.hand if CARD[c][1] == "L"), None)
        if land:
            self.hand.remove(land)
            self.lands += 1
        self.mana = self.lands + sum(p.fx["rock"] for p in self.bf if "rock" in p.fx)
        for p in [p for p in self.has("lilm")]:
            b = self.best_dead()
            if b and self.worth(b) >= 90 and p.loy > 3:
                p.loy -= 3
                self.gy.remove(b)
                self.enter(b)
            else:
                p.loy += 1
                self.token()
                self.mill(2)
        for p in self.has("lilg"):
            p.loy += 1
            self.token()
        self.walkers()
        self.casting()
        self.walkers()
        if self.table:
            return
        self.tryloop()
        if self.table:
            return
        self.extras()
        if self.table:
            return
        self.walkers()
        self.casting()
        if self.table:
            return
        self.tryloop()
        if self.table:
            return
        self.combat()
        if self.table:
            return
        if T >= 3 and self.spent <= 1:
            self.dead += 1
        self.endstep()

    def walkers(self):
        """Last Hope and Defiant Necromancer: one ability a turn each, the turn they arrive included."""
        for p in self.has("lilh"):
            if p.act == self.T:
                continue
            p.act = self.T
            if p.loy >= 7:
                p.loy -= 7
                self.emb += 1
                if p.loy == 0:
                    self.bf.remove(p)
                    self.gy.append(p.n)
            elif p.loy in (3, 4) and sum(CARD[c][1] != "L" for c in self.hand) <= 1:
                p.loy -= 2
                self.mill(2)
                c = [n for n in self.gy if CARD[n][1] == "C"]
                if c:
                    n = max(c, key=lambda n: (self.cost(n) <= self.lands + 1, self.worth(n)))
                    self.gy.remove(n)
                    self.hand.append(n)
            else:
                p.loy += 1                              # -2/-1 kills a 1-toughness blocker
                o = max(self.opps, key=lambda o: o.tok)
                o.tok = max(0, o.tok - 1)
        for p in self.has("necr"):
            if p.act == self.T:
                continue
            p.act = self.T
            c = [n for n in self.gy if CARD[n][1] == "C" and n not in LEGEND and n != GR and CARD[n][0] <= p.loy]
            n = max(c, key=self.worth, default=None)
            if p.loy >= 8:
                p.loy -= 8
                self.emb2 += 1
            elif n and CARD[n][0] >= 3:
                p.loy -= CARD[n][0]
                self.gy.remove(n)
                self.enter(n)
            else:
                p.loy += 2
                if self.hand:
                    x = min(self.hand, key=lambda c: (CARD[c][1] != "L" or self.lands < 5, FX.get(c, (0,))[0]))
                    self.hand.remove(x)
                    self.gy.append(x)
            if p.loy <= 0 and p in self.bf:
                self.dies(p)

    def casting(self):
        for _ in range(60):
            pool = self.mana + self.tre
            opts = [(self.value(n), n) for n in set(self.hand) if CARD[n][1] != "L" and self.cost(n) <= pool]
            if (self.czone or self.shand is None) and 5 + self.tax <= pool:
                opts.append((76, SG))
            if GR in self.gy and self.zs() and self.cost(GR) <= pool and not self.on(GR):
                opts.append((44, "gy"))
            b = self.best_dead()
            if self.on(SG) and pool >= 4:               # {2}{U}{B}: copy a creature card in any graveyard
                if b:
                    opts.append((87 if b in self.missing()[1] else 65 if self.worth(b) >= 90 else 48, "copy"))
                elif self.T >= 5:
                    opts.append((46, "theirs"))
            opts = [o for o in opts if o[0] > 0]
            if not opts:
                return
            _, n = max(opts)
            if n == SG:
                self.spend(5 + self.tax)
                self.czone = False
                self.shand = False
                self.enter(SG)
            elif n == "gy":
                self.spend(self.cost(GR))
                self.gy.remove(GR)
                self.cast_z(GR)
            elif n == "copy":
                self.spend(4)
                self.gy.remove(b)
                self.enter(b, tok=True, pw=4)
            elif n == "theirs":
                self.spend(4)
                self.token()
                self.bf[-1].pw = 4
            else:
                self.spend(self.cost(n))
                self.hand.remove(n)
                self.resolve(n)
            if self.table:
                return

    def cast_z(self, n):
        col = len(self.has("colo"))
        self.enter(n)
        self.token(col, tapd=True)

    def resolve(self, n):
        kind, fx = CARD[n][1], FX.get(n, (0, {}))[1]
        if kind == "C":
            for _ in self.has("bontu"):
                self.each(1)
                self.life += 1
            self.cast_z(n) if CARD[n][3] else self.enter(n)
            return
        if kind != "S":
            self.enter(n)
            if "rock" in fx:
                self.mana += fx["rock"]
            return
        self.gy.append(n)
        if "sac" in fx:
            self.dies(self.fodder()[0])
        if "tutor" in fx:
            self.tutor(fx)
        for _ in range(fx.get("rean", 0)):
            b = self.best_dead()
            if b:
                self.gy.remove(b)
                if "life" in fx:
                    self.life -= CARD[b][0]
                self.enter(b)
        if "ld" in fx:
            back = [c for c in self.gy if CARD[c][1] == "C"]
            self.gy = [c for c in self.gy if CARD[c][1] != "C"]
            for p in [p for p in self.bf if p.kind == "C"]:
                if p.n == SG:
                    self.shand = True
                    self.bf.remove(p)
                else:
                    self.dies(p)
            for c in sorted(back, key=lambda c: c in (GM, RH)):
                self.enter(c)
        if "apoc" in fx:
            back = [c for c in self.gy if CARD[c][1] == "C" and CARD[c][3]]
            for c in sorted(back, key=lambda c: c in (GM, RH)):
                if c in self.gy:                          # Rot Hulk may have taken it
                    self.gy.remove(c)
                    self.enter(c)
        if "summons" in fx:
            x = self.mana + self.tre
            self.spend(x)
            self.mill(x)
            self.token(round(4 * x * .28), tapd=True)

    def tryloop(self):
        hit = self.loop()
        if not hit:
            return
        eng, partial = hit
        if partial and partial[0] * partial[1] < 12 and partial[0] * partial[2] < min(p.life for p in self.alive()):
            return
        if self.r.random() < self.ans:
            ctr = [n for n in self.hand if "ctr" in FX.get(n, (0, {}))[1]]
            ctr = [n for n in ctr if (0 if n == "Fierce Guardianship" and self.on(SG) else max(1, FX[n][1]["ctr"] or 3)) <= self.mana + self.tre]
            if ctr:                                     # a counterspell protects the loop
                n = min(ctr, key=lambda n: FX[n][1]["ctr"])
                self.spend(0 if n == "Fierce Guardianship" and self.on(SG) else FX[n][1]["ctr"] or 3)
                self.hand.remove(n)
            else:
                self.fizz += 1
                key = {"Rooftop": RS, "Plunderer": PP, "Soultrader": WT, "Rot Hulk": ND, "Mikaeus": MK}[eng]
                for p in [p for p in self.bf if p.n == key][:1]:
                    self.dies(p)
                return
        if partial:
            n, e, o, _ = partial
            if n > 0 and (e * n >= 12 or o * n >= min(p.life for p in self.alive())):
                self.life -= n
                self.each(e * n)
                for _ in range(o * n):
                    if self.alive():
                        self.hurt(min(self.alive(), key=lambda q: q.life), 1)
                if self.table:
                    self.how = eng
            return
        self.how = eng
        for o in self.alive():
            self.hurt(o, 9999)

    def extras(self):
        outlet = any(self.on(o) for o in OUT) or self.on(WT)
        if self.has("heal") and outlet:                 # flip her on purpose
            f = [q for q in self.fodder() if not q.tok]
            if f:
                self.dies(f[0])
        if self.has("clamp"):
            for _ in range(2):
                f = self.fodder()
                if self.mana + self.tre >= 1 and f and (outlet or f[0].pw <= 1):
                    self.spend(1)
                    self.dies(f[0])
                    self.draw(2)
        for p in self.has("gisa"):
            c = [q for q in self.bf if q.kind == "C" and q is not p and q.n not in self.missing()[1] and q.n != SG and
                 q.pw + self.lords(q) >= 3 and (q.tok or q.n in (GM,))]
            if not p.new and c and self.mana + self.tre >= 1:
                q = max(c, key=lambda q: q.pw)
                n = q.pw + self.lords(q)
                self.spend(1)
                self.dies(q)
                self.token(n)
        for p in self.has("crypb"):
            fresh = [q for q in self.zs() if q.new and not q.tapd]
            if len(fresh) >= 3:
                self.draw(len(fresh) // 3)
                self.life -= len(fresh) // 3
            elif not p.new and self.mana + self.tre >= 2 and len(self.hand) >= 2:
                x = min(self.hand, key=lambda c: (CARD[c][1] != "L", FX.get(c, (0,))[0]))
                self.spend(2)
                self.hand.remove(x)
                self.gy.append(x)
                self.token()
        for p in self.has("reap"):
            if not p.new and self.mana + self.tre >= 3 and self.T >= 4:
                self.spend(3)
                self.token()
        for p in self.has("crypt"):
            if self.corpse >= 5 and self.mana + self.tre >= 6 and p in self.bf:
                self.spend(6)
                self.bf.remove(p)
                self.token(self.corpse, dec=True)
                self.corpse = 0
        z = len(self.zs())
        for p in self.has("shep"):
            if not p.new and self.life > z + 6 and z >= 2:
                self.life -= z
                self.each(z)
                p.tapd = True
        for _ in self.has("sub"):
            if self.on(SG):
                self.each(3)
        if "Gempalm Polluter" in self.hand and self.mana + self.tre >= 2 and z >= 3 and self.alive():
            self.spend(2)
            self.hand.remove("Gempalm Polluter")
            self.gy.append("Gempalm Polluter")
            self.draw(1)
            self.hurt(min(self.alive(), key=lambda o: o.life), z)
        if self.on(VS):                                 # scry with bodies that would die anyway
            miss = self.missing()[0]
            for p in [p for p in self.fodder() if p.dec][:2]:
                self.dies(p)
                if self.lib and self.lib[-1] not in miss:
                    self.lib.insert(0, self.lib.pop())

    def lords(self, p):
        if not p.z:
            return len(self.has("mik")) if p.n not in HUMAN and p.n != MK else 0
        return sum(q.fx.get("lord", 0) for q in self.bf if q is not p or q.n == "Undead Warchief") + (len(self.has("mik")) if p.n != MK else 0)

    def combat(self):
        att = [p for p in self.bf if p.kind == "C" and not p.new and not p.tapd]
        a = self.alive()
        if not att or not a:
            return
        for p in att:
            if "titan" in p.fx:
                self.token(2)
        self.draw(sum(p.z for p in att) * len(self.has("kin")))
        if "Cyclonic Rift" in self.hand and self.mana + self.tre >= 7 and sum(p.pw + self.lords(p) for p in att) >= 15:
            self.spend(7)
            self.hand.remove("Cyclonic Rift")
            for o in self.opps:
                o.crea, o.tok = [], 0
        fly = bool(self.has("fly")) or "Wonder" in self.gy
        walk = bool(self.has("walk"))
        tfly, tmen = bool(self.has("tfly")), bool(self.has("tmen"))
        ev = sorted(((p.pw + self.lords(p), p.tok and p.z) for p in att), reverse=True)
        for p in att:                                   # Postmortem Professor drains on attack
            if "prof" in p.fx:
                self.each(1)
                self.life += 1
        a = self.alive()
        if not a:
            return
        pw = sorted((p.pw + self.lords(p) for p in att), reverse=True)
        aff = 3 * bool(self.has("afflict"))

        def dmg(o):
            if fly or walk and o.swamp:
                return sum(pw)
            left, b, got = len(o.crea) + o.tok, 0, 0
            for x, tk in ev:                            # biggest first; Overseer: tokens have menace, Skylord: they fly
                need = 99 if tk and tfly else 2 if tk and tmen else 1
                if left >= need:
                    left, b = left - need, b + 1
                else:
                    got += x
            return got + aff * b
        o = max(a, key=lambda o: (dmg(o) >= o.life, dmg(o), -o.life))
        self.combat_dmg += dmg(o)
        self.hurt(o, dmg(o))
        if self.has("heal") and not fly and len(o.crea) + o.tok:   # a cheap attacker is blocked and dies
            f = [p for p in att if not p.tok and p in self.bf and p.n in CARD and p.z and CARD[p.n][0] <= 2]
            if f:
                self.dies(min(f, key=lambda p: CARD[p.n][0]))
        for p in [p for p in att if p.dec]:
            self.dies(p)

    def endstep(self):
        T = self.T
        for n in self.ret:
            if n in self.gy:
                self.gy.remove(n)
                self.enter(n)
        self.ret = []
        for _ in range(self.emb):
            self.token(2 + len(self.zs()))
        for p in self.has("wil"):
            f = [q for q in self.fodder() if q.z]
            if f:
                self.dies(f[0])
                self.draw(1)
        self.sizes[T] = len(self.hand)
        while len(self.hand) > 7:
            keep = self.missing()[1]
            x = min(self.hand, key=lambda c: (c in keep, CARD[c][1] != "L" or self.lands < 5, FX.get(c, (0,))[0]))
            self.hand.remove(x)
            self.gy.append(x)
        # the opponents' round
        if T >= 4:
            self.life -= self.r.choice((0, 0, 2, 3, 5))
        for o in self.alive():
            if T >= 2 or o is not self.opps[0]:
                if self.r.random() < .55:
                    o.crea = sorted(o.crea + [min(6, self.r.randint(1, 2 + T // 2))])
                o.tok += self.r.random() < .25
        if self.r.random() < self.hate:
            goal = self.missing()[1]
            t = [p for p in self.bf if p.n in CARD and p.n not in (GR, "Stitcher's Supplier") and "rock" not in p.fx and CARD[p.n][0] >= 2]
            if t:
                self.dies(max(t, key=lambda p: (p.n in goal, p.n == SG, CARD[p.n][0])))
        if WALK:
            for p in [p for p in self.bf if p.kind == "P"]:
                if self.r.random() < WALK:
                    p.loy -= self.r.randint(1, 4)
                    if p.loy <= 0:
                        self.dies(p)
        if self.wipe == T:
            for p in [p for p in self.bf if p.kind == "C"]:
                self.dies(p)
        if self.shand is True:                          # The Scarab God returns to hand: no tax
            self.shand, self.czone = None, False


def goals(cards):
    """Every set of cards that wins once assembled."""
    pays = [p for p in PAY if p in cards]
    outs = [o for o in OUT if o in cards]
    g = []
    if GR in cards:
        for p in pays:
            if WT in cards:
                g.append({WT, GR, p})
            for e in (RS, PP):
                if e in cards:
                    g += [{e, GR, o, p} for o in outs + [WT] if o in cards]
        for e in (RS, PP):
            if e in cards and AD in cards:
                g.append({e, GR, AD})
    if {ND, RH} <= cards:
        g += [{ND, RH, o, p} for o in outs + [WT] if o in cards for p in pays + [GM] if p in cards]
    if {MK, PB} <= cards:
        g += [{MK, PB, o, p} for o in outs + [WT] if o in cards for p in pays if p != PB]
    return [frozenset(x) for x in g]


ROWS = (("blockers only", 0, 0, 0), ("removal 35%, answered 35%", .35, .35, 0),
        ("removal 60%, answered 60%", .6, .6, 0), ("board wipe on T6", 0, 0, 6))


def job(a):
    global WALK
    name, base, swaps, games, rows, WALK = a
    d = list(base)
    for o, i in swaps:
        d[d.index(o)] = i
    load(d)
    res = []
    for _, h, an, w in rows:
        dec, tab, how, fizz, low, n8, dead, dr, cb = [], [], Counter(), 0, 0, 0, 0, 0, 0
        for i in range(games):
            g = Game(d, random.Random(55_000_000 + i), h, an, w)
            for T in range(1, MAXT + 1):
                g.turn(T)
                if g.table:
                    break
            dec.append(g.decap or 99), tab.append(g.table or 99)
            how[g.how if g.table else "none"] += 1
            fizz += g.fizz
            dead += g.dead
            dr, cb = dr + g.drained, cb + g.combat_dmg
            if 8 in g.sizes:
                n8 += 1
                low += g.sizes[8] <= 1
        res.append(dict(dec=sorted(dec)[games // 2], tab=sorted(tab)[games // 2], how=how, fizz=fizz / games, low=low / max(1, n8),
                        dead=dead / games, d8=sum(x <= 8 for x in dec) / games, **{f"t{t}": sum(x <= t for x in tab) / games for t in (6, 7, 8, 10, 12)}))
    return name, res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("list")
    ap.add_argument("--swap", action="append", default=[])
    ap.add_argument("--slots", action="store_true")
    ap.add_argument("--games", type=int, default=4000)
    ap.add_argument("--walkers", type=float, default=0.0)
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    deck, side = [], False
    for line in open(a.list, encoding="utf-8"):
        s = line.strip()
        side = s.upper().startswith("SIDEBOARD") or side and s != ""
        q, _, n = s.partition(" ")
        if q.isdigit() and not side:
            deck += [n] * int(q)
    assert len(deck) == 100 and SG in deck, len(deck)
    if not a.swap and not a.slots:
        _, res = job(("", deck, [], a.games, ROWS, a.walkers))
        print(f"{a.list}: {len(goals(set(deck)))} card sets that win, {a.games} games per row")
        print(f"{'':28}{'decap':>6}{'table':>6}{'<=T6':>6}{'<=T7':>6}{'<=T8':>6}{'<=T10':>6}{'<=T12':>6}{'fizz':>6}{'dead':>6}{'0-1 cards T8':>14}  how it won")
        f = lambda t: "T" + str(t) if t < 99 else ">T14"
        for (lab, *_), r in zip(ROWS, res):
            h = ", ".join(f"{k or 'drain and combat'} {v / a.games:.0%}" for k, v in r["how"].most_common())
            print(f"{lab:28}{f(r['dec']):>6}{f(r['tab']):>6}" + "".join(f"{r[f't{t}']:6.0%}" for t in (6, 7, 8, 10, 12)) +
                  f"{r['fizz']:6.2f}{r['dead']:6.2f}{r['low']:14.0%}  {h}")
        return
    rows = (ROWS[0], ROWS[1], ROWS[3])
    if a.slots:
        load(deck)
        jobs = [(n, deck, [(n, "BLANK")], a.games, rows, a.walkers) for n in dict.fromkeys(deck) if CARD[n][1] != "L" and n != SG]
    else:
        jobs = [(s, deck, [tuple(x.split("=")) for x in s.split(";")], a.games, rows, a.walkers) for s in a.swap]
    with ProcessPoolExecutor() as ex:
        out = list(ex.map(job, [("BASE", deck, [], a.games, rows, a.walkers)] + jobs))
    b = out[0][1]
    score = lambda r: sum((r[i]["t8"] + r[i]["t10"] - b[i]["t8"] - b[i]["t10"]) / 2 for i in range(3)) / 3 * 100
    print(f"{'':50}{'T8':>5}{'T10':>5} |{'T8*':>5}{'T10*':>5} |{'T8w':>5}{'T10w':>5}  change   (* 35% removal, w wipe on T6)")
    for n, r in out[:1] + sorted(out[1:], key=lambda x: score(x[1])):
        if len(n) > 49:
            print(n)
        print(f"{'   ^' if len(n) > 49 else n:50}" + " |".join(f"{x['t8']:5.0%}{x['t10']:5.0%}" for x in r) + f"  {score(r):+.1f}")


if __name__ == "__main__":
    main()

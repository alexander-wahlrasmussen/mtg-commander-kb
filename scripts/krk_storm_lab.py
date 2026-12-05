#!/usr/bin/env python3
"""krk_storm_lab.py — kill-turn goldfish for "Margin Call" (K'rrik, Son of Yawgmoth, mono-B
life-as-mana STORM). Candidate list decks/considering/margin-call-20261130.txt.
Sibling of krk_clock_lab.py (Deficit Spending, the aristocrats build); different model.

Origin: Nitpicking Nerds "7 Commanders That Win Immediately" (YouTube xvpp5r3xe6k), K'rrik
segment — rituals, Blood Celebrant, Peer, Aetherflux, Citadel. Every card text below read via
card_lookup.py on 2026-11-30.

KILL SHAPE (all decap == table — each ends the game for the whole pod):
  K1  DRAIN PAIR — {Sanguine Bond | Vito} + {Exquisite Blood | Bloodthirsty Conqueror}:
      gain -> opponent loses -> gain ... infinite (any life event starts it). Marauding
      Blight-Priest ("whenever you gain life, each opponent loses 1") + {Exquisite Blood |
      Conqueror} is the same loop. Five 2-card infinites from 6 cards.
  K2  CITADEL LOOP — Bolas's Citadel + Sensei's Divining Top + Aetherflux Reservoir: cast Top
      off the library for 1 life, {T}: draw + Top goes back on top; every cast is a storm
      spell, Aetherflux gains the storm count -> unbounded life -> 50-point shots.
  K2b AETHERFLUX + BLOOD — Aetherflux Reservoir + {Exquisite Blood | Bloodthirsty Conqueror}
      (CSB 3966-4740 / 4740-6191): at 51+ life, shoot 50 at an opponent -> they lose 50 ->
      Blood gains 50 back -> shoot again. Fires only once life reaches 51.
  K3  STORM — Aetherflux on the battlefield: spell n this turn gains n life; at 50 + reserve,
      shoot an opponent (one per 50). Tendrils of Agony: storm copies drain 2 each (+2 each
      with Professor Onyx's magecraft, which sees copies). Cast only if it kills the table.
  ENGINE  K'rrik pays every {B} with 2 life. Vilis ("whenever you lose life, draw that many")
      turns that life into cards 1:1 — every pip paid with life draws 2. Vilis's own
      activation ({B}, pay 2 life) = 4 life -> 4 cards under K'rrik. Blood Celebrant: 3 life ->
      one mana of any colour (pays GENERIC). Jet Medallion: black spells cost {1} less.

MODEL (greedy, our turn only, one mana pool):
  * life floor RESERVE=10 for all life payments (Aetherflux gains refill it);
  * pips paid with life once K'rrik is out, generic with mana, then Celebrant (3 life : 1);
  * colour ignored (Sol Ring / Mind Stone colourless pay pips: optimistic, small — the deck
    is 23 Swamps + Urborg and K'rrik pays pips with life);
  * rituals cast only when something in hand is unaffordable; Culling / Village Rites /
    Diabolic Intent / Dispute / Insight need sac fodder (non-key creature, Treasure);
  * tutors fetch the missing piece of the CLOSEST kill set (best-case selection: optimistic);
    top-of-library tutors (Vampiric, Cruel, Scheming Symmetry) put it on top;
  * Ad Nauseam reveals while life stays above reserve; Peer self-targets; Damnable Pact X =
    whatever the floor allows; Necrologia ignored (end step only);
  * drain-pair kill fires the turn the pair is complete (any life event starts it).
OMITTED (pessimistic): combat (K'rrik's lifelink beats), Gary's drain beyond one ETB, Coffers
beyond a flat bonus, Yawgmoth's Will, Reanimate/Unearth, Skullclamp, Mox Amber colour rules.
OPTIMISTIC: goldfish (no interaction), perfect tutor targeting, no colour.

Data: collection/oracle-cards.json (refresh via update_scryfall_data.py)
"""
import importlib.util
import random
from pathlib import Path

ROOT = Path(__file__).parent.parent
_spec = importlib.util.spec_from_file_location(
    "speed_lab_core", Path(__file__).parent / "speed_lab_core.py")
slc = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(slc)

DECK = ROOT / "decks" / "considering" / "margin-call-20261130.txt"
SEED = 20261130
TURNS = 14
SHOW = [4, 5, 6, 7, 8, 9, 10, 12, 14]
RESERVE = 10
KRRIK = "K'rrik, Son of Yawgmoth"

ROCKS = {"Sol Ring": (1, 2), "Arcane Signet": (2, 1), "Charcoal Diamond": (2, 1),
         "Mind Stone": (2, 1), "Coldsteel Heart": (2, 1)}

# name -> (generic, black pips)   [costs read via card_lookup 2026-11-30]
COST = {
    KRRIK: (4, 3), "Vilis, Broker of Blood": (5, 3), "Aetherflux Reservoir": (4, 0),
    "Bolas's Citadel": (3, 3), "Sensei's Divining Top": (1, 0), "Sanguine Bond": (3, 2),
    "Exquisite Blood": (4, 1), "Vito, Thorn of the Dusk Rose": (2, 1),
    "Marauding Blight-Priest": (2, 1), "Bloodthirsty Conqueror": (3, 2),
    "Tendrils of Agony": (2, 2), "Gray Merchant of Asphodel": (3, 2),
    "Professor Onyx": (4, 2), "Ad Nauseam": (3, 2), "Peer into the Abyss": (4, 3),
    "Sign in Blood": (0, 2), "Night's Whisper": (1, 1), "Read the Bones": (2, 1),
    "Damnable Pact": (0, 2), "Village Rites": (0, 1), "Deadly Dispute": (1, 1),
    "Eviscerator's Insight": (1, 1), "Dark Confidant": (1, 1), "Phyrexian Arena": (1, 2),
    "Black Market Connections": (2, 1), "Plunge into Darkness": (1, 1),
    "Vampiric Tutor": (0, 1), "Diabolic Intent": (1, 1), "Grim Tutor": (1, 2),
    "Beseech the Mirror": (1, 3), "Wishclaw Talisman": (1, 1), "Emeritus of Woe": (3, 1),
    "Scheming Symmetry": (0, 1), "Cruel Tutor": (2, 1),
    "Dark Ritual": (0, 1), "Cabal Ritual": (1, 1), "Culling the Weak": (0, 1),
    "Bubbling Muck": (0, 1), "Jet Medallion": (2, 0), "Crypt Ghast": (3, 1),
    "Blood Celebrant": (0, 1), "Vault Skirge": (1, 1),
    "Enduring Tenacity": (2, 2), "Defiant Bloodlord": (5, 2),
}
RITUAL = {"Dark Ritual": 3, "Cabal Ritual": 3, "Culling the Weak": 4}
SAC_RITUAL = {"Culling the Weak"}
DRAW = {"Sign in Blood": (2, 2), "Night's Whisper": (2, 2), "Read the Bones": (2, 2),
        "Village Rites": (2, 0), "Deadly Dispute": (2, 0), "Eviscerator's Insight": (2, 0)}
SAC_DRAW = {"Village Rites", "Deadly Dispute", "Eviscerator's Insight"}
TOP_TUTORS = {"Vampiric Tutor": 2, "Cruel Tutor": 2, "Scheming Symmetry": 0}
HAND_TUTORS = {"Grim Tutor": 3, "Diabolic Intent": 0, "Beseech the Mirror": 0,
               "Plunge into Darkness": 0}
SAC_TUTOR = {"Diabolic Intent"}
BONDS = ("Sanguine Bond", "Vito, Thorn of the Dusk Rose", "Marauding Blight-Priest",
         "Enduring Tenacity", "Defiant Bloodlord")
BLOODS = ("Exquisite Blood", "Bloodthirsty Conqueror")
CITADEL = ("Bolas's Citadel", "Sensei's Divining Top", "Aetherflux Reservoir")
ENGINES = ("Vilis, Broker of Blood", "Aetherflux Reservoir", "Bolas's Citadel",
           "Sensei's Divining Top", "Jet Medallion", "Blood Celebrant", "Crypt Ghast",
           "Dark Confidant", "Phyrexian Arena", "Black Market Connections",
           "Professor Onyx", "Vault Skirge", "Gray Merchant of Asphodel")
KEY = set(BONDS) | set(BLOODS) | set(CITADEL) | {"Vilis, Broker of Blood"}
FODDER = {"Blood Celebrant", "Vault Skirge", "Dark Confidant", "Emeritus of Woe",
          "Gray Merchant of Asphodel", "Crypt Ghast"}


class Trial:
    def __init__(self, library, rng, opts=frozenset()):
        self.g = slc.Goldfish(library, rng, rocks=ROCKS)
        self.tbl = slc.Table()
        self.life = 40
        self.bf = set()
        self.tre = 0
        self.storm = 0
        self.opts = opts
        self.T = 0
        self.cmc = {n: int(r.get("cmc") or 0) for n, r in library}
        self.swamps = 0
        self.why = None

    # ---- resources -----------------------------------------------------------
    def lose(self, x):
        """Life loss (payment or effect). Vilis draws that many."""
        if x <= 0:
            return
        self.life -= x
        if "Vilis, Broker of Blood" in self.bf:
            self.g.draw(x)

    def gain(self, x):
        self.life += x

    def afford(self, name, extra_life=0):
        """Return (mana, life) to pay `name`, or None. Pips -> life when K'rrik is out."""
        gen, pips = COST.get(name, (self.cmc.get(name, 0), 0))
        if "Jet Medallion" in self.bf and name != "Jet Medallion" and (pips or name == KRRIK):
            gen = max(0, gen - 1)
        avail = self.g.avail + self.tre
        budget = self.life - RESERVE - extra_life
        if KRRIK in self.bf or name == KRRIK:
            life_pips = min(pips, max(0, budget) // 2) if name != KRRIK else pips
            if name == KRRIK and budget < 6:
                life_pips = 0
        else:
            life_pips = 0
        mana = gen + (pips - life_pips)
        life = 2 * life_pips
        short = mana - avail
        if short > 0:
            if KRRIK in self.bf and "Blood Celebrant" in self.bf and budget - life >= 3 * short:
                return (avail, life + 3 * short)
            return None
        return (mana, life)

    def pay(self, name, extra_life=0):
        p = self.afford(name, extra_life)
        if p is None:
            return False
        mana, life = p
        use_tre = max(0, mana - self.g.avail)
        self.tre -= use_tre
        self.g.avail -= mana - use_tre
        self.lose(life)
        return True

    def cast(self, name, extra_life=0):
        if not self.g.has(name) or not self.pay(name, extra_life):
            return False
        self.g.hand.pop(self.g.in_hand(name))
        self.on_cast()
        return True

    def on_cast(self):
        self.storm += 1
        if "Aetherflux Reservoir" in self.bf:
            self.gain(self.storm)
        if "Professor Onyx" in self.bf:       # Tendrils is the only magecraft we score
            pass
        self.shoot()

    def shoot(self):
        while "Aetherflux Reservoir" in self.bf and self.life >= 50 + RESERVE \
                and not self.tbl.done:
            self.life -= 50
            self.tbl.hit_focus(50, self.T)
            if self.tbl.done:
                self.why = self.why or "Aetherflux storm shots"

    def fodder(self, artifact_ok=False):
        if self.bf & FODDER:
            return True
        return artifact_ok and self.tre > 0

    def sac(self, artifact_ok=False):
        f = sorted(self.bf & FODDER)
        if f:
            self.bf.discard(f[0]); return True
        if artifact_ok and self.tre:
            self.tre -= 1; return True
        return False

    # ---- kill sets -------------------------------------------------------------
    def sets(self):
        s = [[b, e] for b in BONDS for e in BLOODS]
        s.append(list(CITADEL))
        return s

    def missing(self, s):
        return [n for n in s if n not in self.bf]

    def kill_check(self):
        if self.tbl.done:
            return True
        if "Aetherflux Reservoir" in self.bf and self.bf & set(BLOODS) and self.life >= 51:
            self.why = self.why or "Aetherflux + Blood (CSB 3966-4740)"
            self.tbl.kill_all(self.T)
            return True
        for s in self.sets():
            if not self.missing(s):
                self.why = self.why or ("Citadel + Top + Aetherflux" if s == list(CITADEL)
                                        else "drain pair")
                self.tbl.kill_all(self.T)
                return True
        return False

    def best_target(self):
        """Missing piece of the closest kill set that we do NOT already hold."""
        lib = {n for n, _ in self.g.deck[self.g.ptr:]}
        best = None
        for s in self.sets():
            miss = self.missing(s)
            need = [n for n in miss if not self.g.has(n)]
            if need and self.g.ptr < len(self.g.deck) and self.g.deck[self.g.ptr][0] == need[0]:
                continue                      # already tutored to the top; draw it next
            if not need or need[0] not in lib:
                continue
            key = (len(need), len(miss))
            if best is None or key < best[0]:
                best = (key, need[0])
        if best is None and "Vilis, Broker of Blood" not in self.bf \
                and not self.g.has("Vilis, Broker of Blood") and "Vilis, Broker of Blood" in lib:
            return "Vilis, Broker of Blood"
        return best[1] if best else None

    def to_top(self, nm):
        g = self.g
        for i in range(g.ptr, len(g.deck)):
            if g.deck[i][0] == nm:
                g.deck[i], g.deck[g.ptr] = g.deck[g.ptr], g.deck[i]
                return True
        return False

    # ---- actions -----------------------------------------------------------------
    def try_permanents(self):
        order = ["Jet Medallion", "Blood Celebrant", "Vilis, Broker of Blood",
                 "Aetherflux Reservoir", "Bolas's Citadel", "Sensei's Divining Top"] + \
            list(BONDS) + list(BLOODS) + ["Crypt Ghast", "Dark Confidant", "Phyrexian Arena",
                                         "Black Market Connections", "Vault Skirge",
                                         "Professor Onyx", "Gray Merchant of Asphodel",
                                         "Emeritus of Woe"]
        for nm in order:
            if "no_vilis" in self.opts and nm == "Vilis, Broker of Blood":
                continue
            if nm == "Vilis, Broker of Blood" and KRRIK not in self.bf:
                continue                      # Vilis alone is a liability; wait for K'rrik
            if nm not in self.bf and self.g.has(nm) and self.cast(nm):
                self.bf.add(nm)
                if nm == "Gray Merchant of Asphodel":
                    dev = 2 + (3 if KRRIK in self.bf else 0) + sum(
                        COST.get(n, (0, 0))[1] for n in self.bf if n != nm)
                    self.tbl.hit_all(dev, self.T); self.gain(dev)
                    if self.tbl.done:
                        self.why = self.why or "Gray Merchant"
                if nm == "Emeritus of Woe":    # cast the prepared Demonic Tutor copy {1}{B}
                    t = self.best_target()
                    if t and self.g.avail + self.tre >= 1 and self.pay_raw(1, 1):
                        self.on_cast(); self.g.fetch(t)
                return True
        return False

    def pay_raw(self, gen, pips):
        """Pay an ad-hoc cost (an activation or a copy's cost). afford/pay never read the hand."""
        COST["__raw__"] = (gen, pips)
        return self.pay("__raw__")

    def try_tutor(self):
        t = self.best_target()
        if not t:
            return False
        for nm, life in TOP_TUTORS.items():
            if self.g.has(nm) and self.afford(nm, life):
                self.cast(nm, life)
                self.to_top(t)
                self.lose(life)
                if "Vilis, Broker of Blood" not in self.bf:
                    pass                       # lands on top: drawn next turn
                return True
        for nm, life in HAND_TUTORS.items():
            if not self.g.has(nm):
                continue
            if nm in SAC_TUTOR and not self.fodder():
                continue
            if nm == "Beseech the Mirror":
                bargain = self.tre > 0 or self.g.rock_out > 0 or                     bool(self.bf & {"Sensei's Divining Top", "Jet Medallion"})
                if self.cast(nm):
                    self.g.fetch(t)
                    mv = self.cmc.get(t, 9)
                    if bargain and mv <= 4 and t in COST:
                        self.g.hand.pop(self.g.in_hand(t)); self.bf.add(t); self.on_cast()
                    return True
                continue
            if self.afford(nm, life) and self.cast(nm, life):
                if nm in SAC_TUTOR:
                    self.sac()
                if nm == "Plunge into Darkness":   # pay X life, look at X, keep one, exile rest
                    x = min(10, max(0, self.life - RESERVE))
                    self.lose(x)
                    top = [n for n, _ in self.g.deck[self.g.ptr:self.g.ptr + x]]
                    if t in top:
                        self.g.fetch(t)
                    else:
                        self.g.draw(1)
                    self.g.mill(max(0, x - 1))
                    return True
                self.lose(life)
                self.g.fetch(t)
                return True
        if self.g.has("Wishclaw Talisman") and self.cast("Wishclaw Talisman"):
            self.bf.add("Wishclaw Talisman")
        if "Wishclaw Talisman" in self.bf and self.pay_raw(1, 0):
            self.bf.discard("Wishclaw Talisman")   # opponent gets it; we don't model reuse
            self.g.fetch(t)
            return True
        return False

    def try_draw(self):
        for nm in ("Ad Nauseam", "Peer into the Abyss", "Damnable Pact"):
            if not self.g.has(nm):
                continue
            if nm == "Ad Nauseam" and self.cast(nm):
                while self.g.ptr < len(self.g.deck):
                    nxt = self.g.deck[self.g.ptr]
                    mv = int(nxt[1].get("cmc") or 0)
                    if self.life - mv < RESERVE:
                        break
                    self.g.draw(1); self.lose(mv)
                return True
            if nm == "Peer into the Abyss":
                after = self.life - 6
                if after - (after + 1) // 2 >= RESERVE and self.cast(nm):
                    left = len(self.g.deck) - self.g.ptr
                    self.g.draw((left + 1) // 2)
                    self.lose((self.life + 1) // 2)
                    return True
            if nm == "Damnable Pact":
                p = self.afford(nm)
                if p is None:
                    continue
                spare = self.g.avail + self.tre - p[0]
                x = min(spare, self.life - RESERVE - p[1])
                if x >= 2 and self.cast(nm):
                    use = min(x, self.g.avail); self.g.avail -= use; self.tre -= x - use
                    self.g.draw(x); self.lose(x)
                    return True
        for nm, (n, life) in DRAW.items():
            if not self.g.has(nm) or self.life - life < RESERVE:
                continue
            if nm in SAC_DRAW and not self.fodder(artifact_ok=nm != "Village Rites"):
                continue
            if self.cast(nm, life):
                if nm in SAC_DRAW:
                    self.sac(artifact_ok=nm != "Village Rites")
                if nm == "Deadly Dispute":
                    self.tre += 1
                self.g.draw(n); self.lose(life)
                return True
        return False

    def try_ritual(self):
        """Cast a ritual only if something in hand is unaffordable right now."""
        hold = {"Tendrils of Agony", "Necrologia"} | ({"Vilis, Broker of Blood"}
                                                       if KRRIK not in self.bf else set())
        want = [n for n, _ in self.g.hand if n in COST and n not in RITUAL and n not in hold
                and self.afford(n) is None]
        if not want:
            return False
        for nm, add in RITUAL.items():
            if not self.g.has(nm):
                continue
            self.g.avail += add                # would the ritual's mana unlock a want?
            ok = any(self.afford(n, 2) is not None for n in want)
            self.g.avail -= add
            if not ok:
                continue
            if nm in SAC_RITUAL and not self.fodder():
                continue
            if self.cast(nm):
                if nm in SAC_RITUAL:
                    self.sac()
                self.g.avail += add
                return True
        if self.g.has("Bubbling Muck") and self.swamps >= 2 and self.cast("Bubbling Muck"):
            self.g.avail += self.swamps        # optimistic: cast before tapping the Swamps
            return True
        return False

    def try_citadel(self):
        if "Bolas's Citadel" not in self.bf or self.g.ptr >= len(self.g.deck):
            return False
        nm, r = self.g.deck[self.g.ptr]
        if "Land" in r.get("type_line", ""):
            return False
        mv = int(r.get("cmc") or 0)
        if self.life - mv < RESERVE:
            return False
        self.g.draw(1)                         # "cast from the top": into hand, then free cast
        self.lose(mv)
        self.g.hand.pop(self.g.in_hand(nm))
        self.on_cast()
        if nm in ENGINES or nm in KEY:
            self.bf.add(nm)
        elif nm in RITUAL:
            self.g.avail += RITUAL[nm]
        elif nm in DRAW:
            self.g.draw(DRAW[nm][0])
        return True

    def try_vilis(self):
        """Vilis activation: {B} + 2 life -> 4 life lost under K'rrik -> draw 4."""
        if "Vilis, Broker of Blood" in self.bf and KRRIK in self.bf \
                and self.life - 4 >= RESERVE and self.best_target():
            self.lose(4)
            return True
        return False

    def try_tendrils(self):
        if not self.g.has("Tendrils of Agony") or self.afford("Tendrils of Agony") is None:
            return False
        copies = self.storm + 1
        per = 2 * copies * (2 if "Professor Onyx" in self.bf else 1)
        alive = [d for d in self.tbl.dmg if d < self.tbl.life]
        if alive and all(d + per >= self.tbl.life for d in alive):
            self.cast("Tendrils of Agony")
            self.tbl.hit_all(per, self.T)
            self.why = self.why or "Tendrils"
            return True
        return False

    # ---- turn ----------------------------------------------------------------------
    def turn(self, T):
        g = self.g
        self.T = T
        self.storm = 0
        played = g.begin_turn(T)
        if played == "Swamp":
            self.swamps += 1
        if played == "Lotus Petal":
            pass
        while g.has("Lotus Petal"):
            g.hand.pop(g.in_hand("Lotus Petal")); g.avail += 1; self.on_cast()
        if g.has("Mox Amber") and (self.bf & {KRRIK, "Vito, Thorn of the Dusk Rose",
                                               "Vilis, Broker of Blood"}):
            g.hand.pop(g.in_hand("Mox Amber")); g.rock_out += 1; g.avail += 1
        g.deploy_rocks()
        if "Crypt Ghast" in self.bf:
            g.avail += self.swamps
        if self.tre:
            pass
        # upkeep-ish draw engines
        if "Dark Confidant" in self.bf and g.ptr < len(g.deck):
            mv = int(g.deck[g.ptr][1].get("cmc") or 0); g.draw(1); self.lose(mv)
        if "Phyrexian Arena" in self.bf:
            g.draw(1); self.lose(1)
        if "Black Market Connections" in self.bf and self.life - 3 >= RESERVE:
            g.draw(1); self.lose(2); self.tre += 1; self.lose(1)
        # commander
        if KRRIK not in self.bf:
            p = self.afford(KRRIK)
            if p is not None:
                mana, life = p
                g.avail -= mana; self.lose(life); self.bf.add(KRRIK); self.on_cast()
        for _ in range(60):
            if self.kill_check():
                return
            if self.try_tendrils() or self.try_permanents() or self.try_tutor() \
                    or self.try_draw() or self.try_citadel() or self.try_ritual() \
                    or self.try_vilis():
                if KRRIK not in self.bf:
                    p = self.afford(KRRIK)
                    if p is not None:
                        g.avail -= p[0]; self.lose(p[1]); self.bf.add(KRRIK); self.on_cast()
                continue
            break
        self.kill_check()


def run(lib, trials, opts=frozenset(), why=None):
    rng = random.Random(SEED)
    out = []
    for _ in range(trials):
        t = Trial(lib, rng, opts)
        for T in range(1, TURNS + 1):
            t.turn(T)
            if t.tbl.done:
                break
        out.append((t.tbl.decap, t.tbl.table))
        if why is not None and t.tbl.done:
            k = t.why or "other"
            why[k] = why.get(k, 0) + 1
    return out


def mode_clock(index, aliases, trials, deck=None):
    library, commander = slc.load_parsed(deck or DECK, index, aliases)
    library = [(n.split(" // ")[0].strip(), r) for n, r in library]
    print(f"\n### CLOCK — Margin Call (K'rrik storm)   library {len(library)} + {commander}"
          f"   trials={trials} seed={SEED}")
    why = {}
    res = run(library, trials, why=why)
    slc.report_clock(res, SHOW, TURNS, trials, single=True)
    tot = sum(why.values()) or 1
    print("  kill delivered by: " + "  |  ".join(
        "%s %.0f%%" % (k, 100 * v / tot) for k, v in sorted(why.items(), key=lambda x: -x[1])))
    print("  decap == table (every kill line ends the game). Combat OMITTED.")


def mode_tune(index, aliases, trials, deck=None):
    """Lab-driven tune: swap the storm payoffs that never deliver a kill for owned Bond copies."""
    library, _ = slc.load_parsed(deck or DECK, index, aliases)
    library = [(n.split(" // ")[0].strip(), r) for n, r in library]
    rows = [
        ("as listed", [], []),
        ("-Tendrils -Onyx +Tenacity +Bloodlord", ["Tendrils of Agony", "Professor Onyx"],
         ["Enduring Tenacity", "Defiant Bloodlord"]),
        ("-Tendrils -Onyx +Tenacity +Duress", ["Tendrils of Agony", "Professor Onyx"],
         ["Enduring Tenacity", "Duress"]),
    ]
    print(f"\n### TUNE — Margin Call   trials={trials} seed={SEED}")
    print("  " + "variant".ljust(40) + "median  " + "".join(f"<=T{t:<4}" for t in (5, 6, 7, 8, 10)))
    for label, rm, add in rows:
        lib = slc.build_lib(library, index, rm, add)
        why = {}
        res = run(lib, trials, why=why)
        c = slc.cum(res, 1, [5, 6, 7, 8, 10])
        print("  " + label.ljust(40) + f"{slc.median(res, 1)}".ljust(8)
              + "".join(f"{c[t]:4.0f}%  " for t in (5, 6, 7, 8, 10)))


def mode_ablate(index, aliases, trials, deck=None):
    """Which engine carries the clock? Cut each and replace with a Swamp-equivalent blank."""
    library, _ = slc.load_parsed(deck or DECK, index, aliases)
    library = [(n.split(" // ")[0].strip(), r) for n, r in library]
    rows = [
        ("as listed", [], frozenset()),
        ("-Vilis (never cast)", [], frozenset({"no_vilis"})),
        ("-Citadel loop (Citadel, Top)", ["Bolas's Citadel", "Sensei's Divining Top"], frozenset()),
        ("-drain pairs (Bond, Vito, Priest)", ["Sanguine Bond", "Vito, Thorn of the Dusk Rose",
                                               "Marauding Blight-Priest"], frozenset()),
        ("-Blood Celebrant", ["Blood Celebrant"], frozenset()),
        ("-Peer, -Ad Nauseam", ["Peer into the Abyss", "Ad Nauseam"], frozenset()),
    ]
    print(f"\n### ABLATION — Margin Call   trials={trials} seed={SEED}   (cuts -> Duress-class blanks)")
    print("  " + "variant".ljust(36) + "median  " + "".join(f"<=T{t:<4}" for t in (5, 6, 7, 8, 10)))
    blank = next(r for n, r in library if n == "Duress")
    for label, rm, opts in rows:
        lib = [(n, r) for n, r in library if n not in rm] + [("Duress", blank)] * len(rm)
        res = run(lib, trials, opts)
        c = slc.cum(res, 1, [5, 6, 7, 8, 10])
        print("  " + label.ljust(36) + f"{slc.median(res, 1)}".ljust(8)
              + "".join(f"{c[t]:4.0f}%  " for t in (5, 6, 7, 8, 10)))


if __name__ == "__main__":
    slc.run_cli(__doc__, {"clock": mode_clock, "ablate": mode_ablate, "tune": mode_tune}, default_trials=20000)

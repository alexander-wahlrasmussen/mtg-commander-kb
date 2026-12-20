#!/usr/bin/env python3
"""hob_clock_lab.py — Hobbit-set candidate BAKE-OFF: four kill-turn goldfish labs.

Opened 2026-11-23. User asked for an aggro or combo deck that features many cards
from The Hobbit (hob/hoc), and wanted to see how four candidates perform before
picking one. All four lists live in decks/considering/*-20261123.txt.
Every card text encoded below was read from the 2026-11-23 Scryfall refresh
(card_lookup.py / oracle dump); combos were confirmed with find_combos.py.

MODES (one per candidate; same Goldfish mana floor, same 3x40 opponents)
  magda     Magda, Brazen Outlaw (R)       — Dwarf aggro + extra-combat combos
  dain      Dain of the Ancient Halls (RW) — Dwarf aggro + non-combat table drain
  smaug     Smaug the Impenetrable (BR)    — 7-drop commander-as-combo-piece
  thranduil Thranduil, the Elvenking (BGU) — Elf ramp + Umbral Mantle / graveyard combos

KILL SHAPES (verified card text)
  * EXTRA-COMBAT LOOP (magda, dain): Aggravated Assault {3}{R}{R} "untap all creatures
    you control ... additional combat" (sorcery speed) and Hellkite Charger "whenever
    attacks, pay {5}{R}{R}: untap all attacking creatures, additional combat". The
    loop is MODELLED, not asserted: each combat pays out Treasures from Magda
    ("whenever a Dwarf you control becomes tapped, create a Treasure"), Thorin,
    Company's Leader ("whenever a Dwarf you control deals combat damage to a player,
    create two Treasures"), Goldspan / Face-Breaker / Ancient Copper; Sword of Feast
    and Famine untaps lands; Neheb adds R per life opponents lost this turn. If the
    payout re-buys the next combat, it keeps going (capped at 30 combats = a kill).
    Combat Celebrant + Helm of the Host (token copy each combat, exert -> extra combat)
    is a flat infinite once Helm is equipped to Celebrant.
  * DAIN: "Whenever Dain attacks, he deals damage equal to the number of Dwarves you
    control to each opponent" — modelled as hit_all per combat. Bifur, Melodic Rider
    doubles Dwarf triggers once storied (3+ artifacts/legendaries/Sagas).
  * SMAUG: "Whenever Smaug is dealt noncombat damage, create that many Treasure
    tokens." Infinite mana with Mayhem Devil / Havoc Jester (sac a Treasure -> 1 dmg to
    Smaug -> 1 Treasure, net +1 mana) or Chain Lightning (3 dmg -> 3 Treasures, pay RR to
    copy, net +1). Infinite mana alone does NOT win — it needs a sink in hand/play
    (Torment of Hailfire, Walking Ballista, Stone-Giant, a drain payoff, or Xorn with
    a Devil/Jester). Stone-Giant of High Pass ({2}{R}, sac an artifact: 4 dmg) nets ZERO
    Treasure (4 in, 3 mana + 1 sac out), so it needs a payoff already castable
    (Mirkwood Bats / Marionette Apprentice / Disciple of the Vault / Reckless Fireweaver)
    or Xorn (+1 Treasure per loop). Voltron: Smaug 8/7 flying haste, 21 cmdr damage.
  * THRANDUIL: (a) Umbral Mantle on Priest of Titania / Elvish Archdruid with >=4 Elves,
    or Marwyn with power >=4 -> infinite G ({3},{Q} untap nets >=+1). (b) Thranduil
    "has all activated abilities of all Elf cards in your graveyard": Devoted Druid in
    yard (untap by -1/-1 counter) + Immaculate Magistrate / Timberwatch Elf / Greenhilt
    Trainee in yard + another Elf in play -> infinite G. Both need a TABLE sink: Ezuri
    (play, or yard via Thranduil), Walking Ballista, or a creature tutor that finds one
    (Chord / Finale). Craterhoof with infinite mana kills the opponents its attackers
    reach — modelled as table kill only when >=3 non-mana attackers exist.

BIG OPTIMISM (shared): goldfish — no blockers, no removal, no counterspells; colours
  ignored (mana is a lands+rocks floor); Treasures are fungible mana; combo pieces cast
  the turn the mana exists. Combat damage spills across opponents (an unblocked board
  splits its attackers). Commander tax / recasts omitted.
OMITTED: blocks (the real limiter for every combat clock here), Pyrohemia as a kill
  (it hits you too — a draw unless you're ahead on life), card-draw beyond a flat
  table, Cadric/Hammers/Myriad copies, Ezuri regen, Fable flip.

Data: collection/oracle-cards.json (refresh via update_scryfall_data.py)
"""
import importlib.util
import random
from pathlib import Path

ROOT = Path(__file__).parent.parent
_spec = importlib.util.spec_from_file_location(
    "speed_lab_core", Path(__file__).parent / "speed_lab_core.py")
slc = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(slc)
ds = slc.ds

SEED = 20261123
TURNS = 14
SHOW = [4, 5, 6, 7, 8, 9, 10, 12, 14]
CONS = ROOT / "decks" / "considering"
DECKS = {
    # 2026-11-28: only the two Magda builds are kept; the 2026-11-23 bake-off lists (fair / combo /
    # turbo Magda, Dain, Smaug, Thranduil) were deleted at the user's request. Their classes stay
    # (MagdaExt / MagdaHybrid inherit from them); their results live in the bake-off write-up.
    "magda_ext": (CONS / "dwarven-hoard-magda-external-20261128.txt", "Magda, Brazen Outlaw"),
    "magda_hybrid": (CONS / "dwarven-hoard-magda-hybrid-free-20261128.txt", "Magda, Brazen Outlaw"),
    # 2026-12-05: hybrid after the Zhulodok rebuild took Throne / Fair / Blast Zone (free subs),
    # and that list with Spine of Ish Sah + Disruptor Flute back in (the external list's hate).
    "magda_hybrid_zhu": (ROOT / "decks" / "gold-standard-20261220-223731.txt", "Magda, Brazen Outlaw"),  # promoted 2026-12-20 as Gold Standard; was considering/dwarven-hoard-magda-hybrid-zhu-20261205.txt
    "magda_hybrid_hate": (CONS / "dwarven-hoard-magda-hybrid-hate-20261205.txt", "Magda, Brazen Outlaw"),
}
CMD_LETHAL = 21
MAX_COMBATS = 30
COMBAT_EFF = 1.0    # share of non-commander combat damage that connects (mode `blocked`)

ROCKS = {"Sol Ring": (1, 2), "Arcane Signet": (2, 1), "Fellwar Stone": (2, 1),
         "Mind Stone": (2, 1), "Ruby Medallion": (2, 1), "Talisman of Conviction": (2, 1),
         "Boros Signet": (2, 1), "Talisman of Indulgence": (2, 1), "Rakdos Signet": (2, 1),
         "Coldsteel Heart": (2, 1), "Mox Amber": (0, 1), "Springleaf Drum": (1, 1),
         "Firdoch Core": (3, 1), "Liquimetal Torque": (2, 1), "Chrome Mox": (0, 1),
         "Thought Vessel": (2, 1)}
TWO_LANDS = {"Ancient Tomb"}                      # taps for 2
# name -> (cost, cards drawn, treasures made, this-turn mana)   one-shot spells.
# Rituals / Petal / Spirit Guide / Jeska's Will add mana for THIS turn only (not a
# lasting Treasure); Mana Vault & Grim Monolith are one-shot bursts (no untap modelled).
SPELLS = {"Pirate's Pillage": (4, 1, 2, 0), "Big Score": (4, 1, 2, 0),
          "Unexpected Windfall": (4, 1, 2, 0), "Light Up the Stage": (2, 2, 0, 0),
          "Reckless Impulse": (2, 2, 0, 0), "Night's Whisper": (2, 2, 0, 0),
          "Sign in Blood": (2, 2, 0, 0), "Read the Bones": (3, 2, 0, 0),
          "Jeska's Will": (3, 3, 0, 3), "Lórien Revealed": (5, 3, 0, 0),
          "Dark Ritual": (1, 0, 0, 3), "Rite of Flame": (1, 0, 0, 2), "Lotus Petal": (0, 0, 0, 1),
          "Simian Spirit Guide": (0, 0, 0, 1), "Mana Vault": (1, 0, 0, 3),
          "Grim Monolith": (2, 0, 0, 3), "Strike It Rich": (1, 0, 1, 0)}
HASTE = {"Fíli and Kíli, Joyous", "Hellkite Charger", "Smaug the Magnificent", "Goldspan Dragon",
         "Ragavan, Nimble Pilferer", "Dáin of the Ancient Halls", "Craterhoof Behemoth"}
VIGILANCE = {"Dáin of the Ancient Halls", "Dáin, Lord of the Iron Hills"}
DOUBLE = {"Gimli of the Glittering Caves", "Giott, King of the Dwarves", "Iron Hills Blacksmith",
          "Fury"}
# equipment: name -> (cast, equip, +power)
EQUIP = {"Long-Lost Lances": (2, 2, 2), "Dwarven Mattock": (2, 0, 2), "Bearded Axe": (3, 2, 3),
         "Orcrist, Goblin-cleaver": (3, 3, 2), "Embercleave": (4, 0, 4), "Dwarven Hammer": (5, 0, 3),
         "Sword of Feast and Famine": (3, 2, 2)}


class CTable:
    """3 opponents @40 + commander damage from one source (21)."""

    def __init__(self, n=3, life=40):
        self.life = [life] * n
        self.cdmg = [0] * n
        self.decap = None
        self.table = None
        self.T = 0

    def alive(self, i):
        return self.life[i] > 0 and self.cdmg[i] < CMD_LETHAL

    def _upd(self):
        dead = sum(1 for i in range(len(self.life)) if not self.alive(i))
        if dead and self.decap is None:
            self.decap = self.T
        if dead == len(self.life) and self.table is None:
            self.table = self.T

    def combat(self, dmg, cmd=0):
        """Unblocked board: commander damage focuses the first living opponent; the
        rest of the damage spills in order (attackers split across players)."""
        for i in range(len(self.life)):
            if self.alive(i) and cmd:
                self.life[i] -= cmd; self.cdmg[i] += cmd
                break
        dmg = int(dmg * COMBAT_EFF)
        for i in range(len(self.life)):
            if dmg <= 0:
                break
            if self.alive(i):
                take = min(dmg, self.life[i])
                self.life[i] -= take; dmg -= take
        self._upd()

    def drain(self, x):
        for i in range(len(self.life)):
            if self.alive(i):
                self.life[i] -= x
        self._upd()

    def kill_all(self):
        self.life = [0] * len(self.life)
        self._upd()

    def lost_total(self):
        return sum(40 - max(l, 0) for l in self.life)

    @property
    def done(self):
        return self.table is not None


class Base:
    """Shared board/mana engine. Subclasses set CMDR / CMD_COST and override hooks."""
    CMDR = None
    CMD_COST = 0
    PRIORITY = ()            # cast these first when affordable (combo pieces)

    def __init__(self, library, rng, powers):
        self.g = slc.Goldfish(library, rng, rocks=ROCKS)
        self.rng = rng
        self.tbl = CTable()
        self.P = powers
        self.tre = 0
        self.bf = {}         # name -> turn it entered
        self.tokens = []     # [power, dwarf, turn]
        self.eq_bonus = 0
        self.cmd_on = False
        self.T = 0
        self.why = None          # what delivered the table kill (audit)
        self.loop_by = None

    def combo(self, tag):
        self.why = self.why or tag
        self.tbl.kill_all()

    def top(self, nm):
        """Tutor-to-top (Worldly / Vampiric / Harbinger): next draw is nm."""
        d, p = self.g.deck, self.g.ptr
        for i in range(p, len(d)):
            if d[i][0] == nm:
                d[i], d[p] = d[p], d[i]
                return True
        return False

    # ---- mana ---------------------------------------------------------------
    def mana(self):
        return self.g.avail + self.tre

    def spend(self, c):
        if self.mana() < c:
            return False
        a = min(c, self.g.avail)
        self.g.avail -= a
        self.tre -= c - a
        return True

    def rec(self, nm):
        i = self.g.in_hand(nm)
        return self.g.hand[i][1] if i is not None else None

    def cast(self, nm, cost=None):
        i = self.g.in_hand(nm)
        if i is None:
            return False
        c = int(self.g.hand[i][1]["cmc"]) if cost is None else cost
        if not self.spend(c):
            return False
        self.g.hand.pop(i)
        return True

    # ---- board ----------------------------------------------------------------
    def is_creature(self, r):
        return "Creature" in r["type_line"].split("//")[0]

    def types(self, nm):
        return self.typeline.get(nm, "")

    def enter(self, nm):
        self.bf[nm] = self.T
        self.on_enter(nm)

    def on_enter(self, nm):
        pass

    def ready(self, nm):
        return nm in self.bf and (self.bf[nm] < self.T or nm in HASTE)

    def power(self, nm):
        p = self.P.get(nm.lower()) or 0
        return p

    # ---- turn -------------------------------------------------------------------
    def begin(self, T):
        self.T = self.tbl.T = T
        played = self.g.begin_turn(T)
        if played in TWO_LANDS:
            self.g.rock_out += 1; self.g.avail += 1
        self.on_land(played)
        before = [n for n, _ in self.g.hand if n in ROCKS]
        self.g.deploy_rocks()
        after = [n for n, _ in self.g.hand if n in ROCKS]
        for n in before:
            if n in after:
                after.remove(n)
            else:
                self.bf[n] = T                   # rock is on the battlefield now
        self.upkeep()

    def on_land(self, played):
        pass

    def upkeep(self):
        pass

    def spells(self):
        """Cast one-shot draw/treasure spells we can afford (cheapest first)."""
        for nm in sorted((n for n, _ in self.g.hand if n in SPELLS), key=lambda n: SPELLS[n][0]):
            cost, cards, tre, burst = SPELLS[nm]
            if self.mana() >= cost and self.cast(nm, cost):
                self.g.draw(cards)
                self.tre += tre
                self.g.avail += burst
                if nm in ("Mana Vault", "Grim Monolith"):
                    self.bf[nm] = self.T            # stays as an (exhausted) artifact

    def deploy(self):
        """Commander, priority pieces, then every affordable permanent cheapest-first."""
        if not self.cmd_on and self.spend(self.CMD_COST):
            self.cmd_on = True
            self.enter(self.CMDR)
        for nm in self.PRIORITY:
            if nm not in self.bf and self.g.has(nm):
                r = self.rec(nm)
                if self.cast(nm, int(r["cmc"])):
                    self.enter(nm)
        self.spells()
        changed = True
        while changed:
            changed = False
            cand = sorted(((int(r["cmc"]), nm) for nm, r in self.g.hand
                           if not ds.is_land(r) and nm not in SPELLS and nm not in ROCKS
                           and self.wants(nm, r)), key=lambda x: x[0])
            for c, nm in cand:
                if self.mana() >= c and self.cast(nm, c):
                    if nm in EQUIP:
                        self.equip(nm)
                    else:
                        self.enter(nm)
                    changed = True
                    break

    def wants(self, nm, r):
        """Permanents worth deploying in the goldfish (creatures, equipment, engines)."""
        t = r["type_line"]
        return ("Creature" in t.split("//")[0] or nm in EQUIP or "Artifact" in t
                or "Enchantment" in t or "Planeswalker" in t)

    def equip(self, nm):
        _, eq, bonus = EQUIP[nm]
        self.bf[nm] = self.T
        if self.spend(eq):
            self.eq_bonus += bonus

    def creatures(self):
        return [n for n in self.bf if n in self.creature_names]

    def attackers(self):
        return [n for n in self.creatures() if self.ready(n)]


# =============================================================================
# DWARVES (Magda + Dain share the extra-combat engine)
# =============================================================================
class Dwarves(Base):
    def __init__(self, library, rng, powers):
        super().__init__(library, rng, powers)
        self.misty = 0

    def is_dwarf(self, nm):
        return "Dwarf" in self.typeline.get(nm, "")

    def storied(self):
        hist = sum(1 for n in self.bf if "Legendary" in self.typeline.get(n, "")
                   or "Artifact" in self.typeline.get(n, ""))
        return hist + self.tre >= 3

    def mult(self):
        """Bifur: Dwarf triggered abilities trigger an additional time (if storied)."""
        return 2 if "Bifur, Melodic Rider" in self.bf and self.storied() else 1

    def n_dwarves(self):
        return sum(1 for n in self.creatures() if self.is_dwarf(n)) + \
            sum(1 for t in self.tokens if t[1])

    def upkeep(self):
        if "Glóin the Mighty // Easy Pickings" in self.bf:
            self.g.avail += 2
        if "Smaug the Magnificent" in self.bf:
            self.tre += 1
        if "Smothering Tithe" in self.bf:
            self.tre += 2                      # optimistic: opponents never pay
        if self.misty and self.misty < 4:
            self.tre += 1; self.misty += 1
        if "Fíli and Kíli, Joyous" in self.bf and self.ready("Fíli and Kíli, Joyous"):
            self.g.avail += 2                  # taps for RR (Dwarf/Equipment/Saga only)
            if "Magda, Brazen Outlaw" in self.bf:
                self.tre += self.mult()        # tapped -> Magda Treasure

    def on_enter(self, nm):
        m = self.mult()
        if nm in ("Dori, Bearer of Friends", "Plundering Barbarian"):
            self.tre += 1
        if nm == "The Misty Mountains Cold":
            self.misty = 1; self.tre += 1
        if nm == "Dáin Ironfoot":
            self.eq_bonus += 1                 # Axe token
        if self.is_dwarf(nm) and "Thorin, King of Durin's Folk" in self.bf:
            self.tre += m
        if self.is_dwarf(nm) and nm in self.creature_names and "Fíli the Pathfinder" in self.bf \
                and nm != "Fíli the Pathfinder":
            for _ in range(m):
                self.tokens.append([2, True, self.T])
        if nm == "Fíli the Pathfinder":
            for _ in range(m):
                self.tokens.append([2, True, self.T])
        if nm == "Dwarven Shortsword":
            self.tokens.append([3, True, self.T])
        if nm == "Dwarven Hammer" and self.spend(2):
            self.tokens.append([2, True, self.T])

    def cast_party(self):
        """An Unexpected Party // At the Door: {X}{2}{W} — X 2/2 Dwarf tokens."""
        nm = "An Unexpected Party // At the Door"
        if self.g.has(nm) and self.mana() >= 5:
            x = self.mana() - 3
            self.cast(nm, x + 3)
            for _ in range(x):
                self.tokens.append([2, True, self.T])

    def magda_tutor(self):
        """Sacrifice five Treasures: artifact or Dragon onto the battlefield."""
        if "Magda, Brazen Outlaw" not in self.bf or self.tre < 5:
            return
        lib = {n for n, _ in self.g.deck[self.g.ptr:]}
        if "Combat Celebrant" in self.bf and "Helm of the Host" in lib and self.tre >= 10:
            want = "Helm of the Host"
        elif "Aggravated Assault" not in self.bf and "Hellkite Charger" in lib \
                and "Hellkite Charger" not in self.bf:
            want = "Hellkite Charger"
        elif "Sword of Feast and Famine" in lib and "Sword of Feast and Famine" not in self.bf:
            want = "Sword of Feast and Famine"
        else:
            return
        self.tre -= 5
        self.g.fetch(want); self.g.hand.pop()      # straight to battlefield
        if want in EQUIP:
            self.equip(want)
        else:
            self.enter(want)

    def helm_loop(self):
        if "Helm of the Host" in self.bf and "Combat Celebrant" in self.bf:
            if not getattr(self, "helm_on", False) and self.spend(5):
                self.helm_on = True
            return getattr(self, "helm_on", False)
        return False

    def combat_round(self, atk, first):
        """One combat: damage + Treasure payout. Returns the combat's damage."""
        m = self.mult()
        tok = [t for t in self.tokens if t[2] < self.T]
        magda = "Magda, Brazen Outlaw" in self.bf
        dw_atk = [n for n in atk if self.is_dwarf(n)]
        dmg = 0
        for n in atk:
            p = self.power(n) + (1 if magda and self.is_dwarf(n) and n != "Magda, Brazen Outlaw" else 0)
            if "Thorin, King of Durin's Folk" in self.bf and self.is_dwarf(n) \
                    and n != "Thorin, King of Durin's Folk":
                p += min(self.tre, 4)
            if n in DOUBLE:
                p *= 2
            dmg += max(p, 0)
        dmg += sum(t[0] + (1 if magda else 0) for t in tok)
        dmg += self.eq_bonus
        if "Torbran, Thane of Red Fell" in self.bf:
            dmg += 2 * (len(atk) + len(tok))
        n_dw = len(dw_atk) + len(tok)
        if magda:                                   # becomes tapped (vigilance doesn't tap)
            self.tre += m * sum(1 for n in dw_atk if n not in VIGILANCE) + m * len(tok)
        if "Thorin, Company's Leader" in self.bf:
            self.tre += 2 * m * n_dw
        if "Goldspan Dragon" in atk:
            self.tre += 1
        if "Professional Face-Breaker" in self.bf and dmg:
            self.tre += 1
        if "Ancient Copper Dragon" in atk:
            self.tre += self.rng.randint(1, 20)
        if "Gimli of the Glittering Caves" in atk:
            self.tre += 1
        if "Dáin of the Ancient Halls" in atk:
            self.tbl.drain(m * self.n_dwarves())
        self.tbl.combat(dmg)
        if "Sword of Feast and Famine" in self.bf and getattr(self, "sword_eq", True) and dmg:
            self.g.avail += self.g.lands
        if "Neheb, the Eternal" in self.bf:          # life lost THIS turn
            self.g.avail += self.tbl.lost_total() - self.lost0
        return dmg

    def turn(self, T):
        self.begin(T)
        self.lost0 = self.tbl.lost_total()
        self.deploy()
        self.fight()

    def fight(self):
        self.cast_party()
        self.magda_tutor()
        if self.helm_loop():
            self.combo("Helm of the Host + Combat Celebrant"); return
        atk = self.attackers()
        if not atk and not self.tokens:
            return
        self.combat_round(atk, True)
        combats = 1
        while not self.tbl.done and combats < MAX_COMBATS:
            if "Hellkite Charger" in atk and self.spend(7):
                self.loop_by = "Hellkite Charger"
            elif "Aggravated Assault" in self.bf and self.spend(5):
                self.loop_by = "Aggravated Assault"
                atk = self.attackers()
            else:
                break
            self.combat_round(atk, False)
            combats += 1
        if combats >= MAX_COMBATS:
            self.combo("infinite extra combats (%s)" % self.loop_by)
        elif self.tbl.done and combats > 1:
            self.why = self.why or "finite extra combats (%s)" % self.loop_by


class Magda(Dwarves):
    CMDR = "Magda, Brazen Outlaw"
    CMD_COST = 2
    PRIORITY = ("Aggravated Assault", "Combat Celebrant", "Thorin, Company's Leader")

    def deploy(self):
        if self.g.has("Gamble") and "Aggravated Assault" not in self.bf \
                and not self.g.has("Aggravated Assault") and self.spend(1):
            self.g.hand.pop(self.g.in_hand("Gamble"))
            self.g.fetch("Aggravated Assault")
        super().deploy()


ENABLERS = ("Universal Automaton", "Firdoch Core", "Liquimetal Torque", "Liquimetal Coating",
            "Adaptive Automaton", "Metallic Mimic")
# payoffs that convert the loop's artifact ETBs / KCI sacrifices into damage
CLOCK_PAY = ("Reckless Fireweaver", "Hedron Detonator", "Walking Ballista", "Penregon Strongbull",
             "Furnace Celebration", "Slag Strider")


class MagdaCombo(Magda):
    """Magda + Clock of Omens + an artifact Dwarf (changeling / Torque / Coating / Firdoch
    Core / Adaptive Automaton / Metallic Mimic naming Dwarf). Loop (Commander Spellbook
    930-1486-1651, traced): Clock taps the artifact Dwarf + one untapped artifact to untap
    the Dwarf -> it "became tapped" -> Magda makes an untapped Treasure. The untapped pool
    is constant and each loop leaves one more TAPPED Treasure. Tapped Treasures still pay
    Magda's "sacrifice five Treasures" (no tap needed) -> unlimited fetches of artifacts /
    Dragons, including Krark-Clan Ironworks (sac artifact: {C}{C}) -> unlimited colourless.
    WIN needs a payoff: Reckless Fireweaver / Hedron Detonator (artifact ETB pings) on the
    battlefield or in hand (castable via KCI + the loop's spare untapped Treasure), or
    Walking Ballista in hand (KCI mana for X). With no payoff the loop is NOT scored as a
    kill (conservative: fetching every Dragon/artifact usually still wins)."""
    PRIORITY = ("Clock of Omens", "Universal Automaton", "Reckless Fireweaver",
                "Hedron Detonator", "Aggravated Assault", "Thorin, Company's Leader")
    ENABLERS = ENABLERS
    PAY = CLOCK_PAY

    def __init__(self, library, rng, powers):
        super().__init__(library, rng, powers)
        self.saga = None
        self.fair = False
        self.engineer = None
        self.tez_used = False

    def on_land(self, played):
        if played == "Urza's Saga":
            self.saga = self.T               # chapter III two turns later
        if played == "Inventors' Fair":
            self.fair = True

    def upkeep(self):
        super().upkeep()
        magda = "Magda, Brazen Outlaw" in self.bf
        if magda and "Firdoch Core" in self.bf:
            self.tre += 1                     # Firdoch (a Dwarf) taps for mana -> Treasure
        if magda and "Springleaf Drum" in self.bf and                 any(self.is_dwarf(n) for n in self.creatures()):
            self.tre += 1                     # Drum taps a Dwarf -> Treasure
        if self.saga is not None and self.T == self.saga + 2:
            self.put("Universal Automaton")

    def put(self, nm):
        """Search -> battlefield."""
        if self.g.fetch(nm):
            self.g.hand.pop()
            self.enter(nm)
            return True
        return False

    def lib(self):
        return {n for n, _ in self.g.deck[self.g.ptr:]}

    def have(self, names):
        return any(n in self.bf or self.g.has(n) for n in names)

    def clock_ready(self):
        return ("Clock of Omens" in self.bf and "Magda, Brazen Outlaw" in self.bf
                and any(e in self.bf for e in self.ENABLERS))

    def payoff(self):
        return any(p in self.bf or self.g.has(p) for p in self.PAY)

    def _n_art(self):
        return sum(1 for n in self.bf if "Artifact" in self.typeline.get(n, "")) + self.tre

    def _hand_tutor(self, *tutors, want):
        for t, c in tutors:
            if self.g.has(t) and self.mana() >= c:
                self.cast(t, c)
                self.g.fetch(want)
                return True
        return False

    def tutor_combo(self):
        if "Magda, Brazen Outlaw" not in self.bf:
            return
        lib = self.lib()
        # Goblin Engineer binned an enabler last turn: {R},{T}, sac an artifact -> return it
        if self.engineer is not None and self.T > self.engineer and self.tre >= 1                 and not any(e in self.bf for e in self.ENABLERS) and self.mana() >= 2:
            self.tre -= 1                     # the sacrificed artifact
            self.spend(1)
            self.enter("Universal Automaton"); self.engineer = None
        need = []
        if not self.have(("Clock of Omens",)):
            need.append("clock")
        if not any(e in self.bf or self.g.has(e) for e in self.ENABLERS):
            need.append("enabler")
        if not self.payoff():
            need.append("payoff")
        for kind in need:
            if kind == "clock" and "Clock of Omens" in lib:
                if self.tre >= 5:
                    self.tre -= 5; self.put("Clock of Omens"); continue
                if self._hand_tutor(("Reckless Handling", 2), ("Gamble", 1), want="Clock of Omens"):
                    continue
                if self.fair and self.mana() >= 4 and self._n_art() >= 3:
                    self.spend(4); self.fair = False; self.g.fetch("Clock of Omens"); continue
            if kind == "enabler":
                want = next((e for e in self.ENABLERS if e in lib), None)
                if not want:
                    continue
                if self.tre >= 5:
                    self.tre -= 5; self.put(want); continue
                if "Tezzeret, Cruel Captain" in self.bf and not self.tez_used                         and "Universal Automaton" in lib:
                    self.tez_used = True; self.g.fetch("Universal Automaton"); continue
                if "Moonsilver Key" in self.bf and self.mana() >= 1:
                    k = next((e for e in ("Firdoch Core", "Liquimetal Torque") if e in lib), None)
                    if k:
                        self.spend(1); self.bf.pop("Moonsilver Key"); self.g.fetch(k); continue
                if self._hand_tutor(("Reckless Handling", 2), ("Gamble", 1), want=want):
                    continue
            if kind == "payoff":
                if "Reckless Fireweaver" in lib and self._hand_tutor(("Gamble", 1),
                                                                     want="Reckless Fireweaver"):
                    continue
                if "Walking Ballista" in lib and self._hand_tutor(("Reckless Handling", 2),
                                                                  want="Walking Ballista"):
                    continue

    def on_enter(self, nm):
        super().on_enter(nm)
        if nm == "Goblin Engineer" and not any(e in self.bf for e in self.ENABLERS)                 and "Universal Automaton" in self.lib():
            self.g.fetch("Universal Automaton"); self.g.discard("Universal Automaton")
            self.engineer = self.T
        if nm == "Dwarven Recruiter":
            for e in ("Universal Automaton", "Firdoch Core"):
                if e in self.lib() and not any(x in self.bf for x in self.ENABLERS):
                    self.top(e); break

    def deploy_priority(self):
        for nm in self.PRIORITY + self.ENABLERS:
            if nm not in self.bf and self.g.has(nm):
                c = int(self.rec(nm)["cmc"])
                if self.cast(nm, c):
                    self.enter(nm)

    def turn(self, T):
        self.begin(T)
        self.lost0 = self.tbl.lost_total()
        self.deploy()
        for _ in range(2):
            self.tutor_combo()
            self.deploy_priority()
        if self.clock_ready():
            if self.payoff():
                self.combo("Magda + Clock of Omens loop + payoff"); return
            if self.smaug_finish():
                return
        self.fight()

    def smaug_finish(self):
        """No payoff: the loop's unlimited Treasures let Magda fetch Smaug the Magnificent
        (haste, flying; ATTACK trigger = damage equal to #Treasures to any target — not
        combat damage, blockers irrelevant) -> one opponent per Smaug attack. Hellkite
        Charger (also a Dragon) buys extra combats for {5}{R}{R}: KCI covers the {5}, the RR
        must come from untapped red sources (this turn's leftover mana + the loop's one
        spare Treasure) unless Sword of Feast and Famine (fetchable, equip via KCI) untaps
        the lands on Smaug's hit."""
        lib = self.lib()
        if not ("Smaug the Magnificent" in lib or "Smaug the Magnificent" in self.bf):
            return False
        self.why = self.why or "Magda + Clock loop -> fetched Smaug the Magnificent"
        kills = 1
        if "Hellkite Charger" in lib or "Hellkite Charger" in self.bf:
            red = self.g.avail + 1
            if "Sword of Feast and Famine" in lib or "Sword of Feast and Famine" in self.bf:
                red = 99
            kills += min(2, red // 2)
        for _ in range(kills):
            for i in range(len(self.tbl.life)):
                if self.tbl.alive(i):
                    self.tbl.life[i] = 0; break
        self.tbl._upd()
        return self.tbl.done


VEHICLES = ("Smuggler's Copter", "Flywheel Racer", "Funeral Longboat", "High-Speed Hoverbike",
            "Burner Rocket", "Clown Car", "Lifecraft Engine")
TAP_LANDS = ("Holdout Settlement", "Survivors' Encampment")


class MagdaTurbo(MagdaCombo):
    """cEDH-core build (outside judge: six 2026 Archidekt cEDH Magda lists, two of them
    within our 3-GC cap). Adds, all card text read 2026-11-23:
      * TAP ENGINE — Dwarves rarely attack; they get TAPPED for Treasures. Crew
        (Smuggler's Copter, Flywheel Racer, Funeral Longboat, Hoverbike, Burner Rocket,
        Clown Car) taps any number of creatures, summoning-sick ones included, and can be
        activated repeatedly -> with a Vehicle out, every Dwarf yields a Treasure each turn.
        Without one, Holdout Settlement / Survivors' Encampment / Springleaf Drum each tap
        one Dwarf ("tap an untapped creature you control"). Xorn adds one per creation.
      * GOLEM LOOP (CSB 643-1486-3459--67, traced): Battered Golem ("whenever an artifact
        enters, you may untap") + Maskwood Nexus (creatures are every type -> Golem is a
        Dwarf) + any Vehicle: crew with Golem -> Magda Treasure (UNTAPPED) -> Golem untaps
        -> crew again. Infinite untapped Treasures = infinite coloured mana -> any sink.
      * More Clock enablers: Three Tree Mascot, Barkform Harvester, Bloodline Pretender
        (changeling), Roaming Throne (choose Dwarf), Mirror of the Forebears, Lifecraft
        Engine (crewed Vehicles become Dwarves).
      * Self-contained finisher: Grinding Station ({T}, sac an artifact: mill 3; untaps
        whenever an artifact enters) — Magda fetches it once the loop runs -> every
        opponent milled out (they lose on their next draw; scored as the kill turn).
        Weftstalker Ardent joins the in-play payoffs."""
    ENABLERS = ENABLERS + ("Three Tree Mascot", "Barkform Harvester", "Roaming Throne",
                           "Bloodline Pretender", "Mirror of the Forebears")
    PAY = CLOCK_PAY + ("Weftstalker Ardent",)
    PRIORITY = ("Clock of Omens", "Battered Golem", "Maskwood Nexus", "Universal Automaton",
                "Three Tree Mascot", "Smuggler's Copter", "Flywheel Racer", "Funeral Longboat",
                "Reckless Fireweaver", "Weftstalker Ardent")

    def __init__(self, library, rng, powers):
        super().__init__(library, rng, powers)
        self.taplands = 0
        self.tapped = set()

    def on_land(self, played):
        super().on_land(played)
        if played in TAP_LANDS:
            self.taplands += 1

    def upkeep(self):
        self.tapped = set()
        drum = self.bf.pop("Springleaf Drum", None)   # Drum handled by tap_engine
        super().upkeep()
        if drum is not None:
            self.bf["Springleaf Drum"] = drum

    def dwarf_bodies(self):
        mask = "Maskwood Nexus" in self.bf
        return [n for n in self.creatures()
                if n not in self.tapped and (mask or self.is_dwarf(n))]

    def tap_engine(self):
        if "Magda, Brazen Outlaw" not in self.bf:
            return
        bodies = self.dwarf_bodies()
        if any(v in self.bf for v in VEHICLES if v != "Lifecraft Engine"):
            k = len(bodies)
        else:
            k = min(len(bodies), self.taplands + (1 if "Springleaf Drum" in self.bf else 0))
        per = 2 if "Xorn" in self.bf else 1
        for n in bodies[:k]:
            self.tapped.add(n)
        self.tre += k * per

    def attackers(self):
        return [n for n in super().attackers() if n not in self.tapped]

    def golem_ready(self):
        return all(x in self.bf for x in ("Magda, Brazen Outlaw", "Battered Golem",
                                          "Maskwood Nexus")) and \
            any(v in self.bf for v in VEHICLES if v != "Lifecraft Engine")

    def clock_ready(self):
        if super().clock_ready():
            return True
        return ("Clock of Omens" in self.bf and "Magda, Brazen Outlaw" in self.bf
                and "Lifecraft Engine" in self.bf
                and any(v in self.bf for v in VEHICLES if v != "Lifecraft Engine"))

    def payoff(self):
        if super().payoff():
            return True
        return "Grinding Station" in self.lib() or "Grinding Station" in self.bf \
            or self.g.has("Grinding Station")

    def turn(self, T):
        self.begin(T)
        self.lost0 = self.tbl.lost_total()
        self.deploy()
        self.tap_engine()
        for _ in range(2):
            self.tutor_combo()
            self.deploy_priority()
            self.tap_engine()                 # newly cast Dwarves crew immediately
        if self.golem_ready():
            self.combo("Magda + Battered Golem + Maskwood Nexus + Vehicle"); return
        if self.clock_ready():
            if self.payoff():
                self.combo("Magda + Clock of Omens loop + payoff"); return
            if self.smaug_finish():
                return
        self.fight()

    def tutor_combo(self):
        super().tutor_combo()
        # Golem package: Magda fetches whichever artifact piece is missing (5 Treasures)
        if "Magda, Brazen Outlaw" not in self.bf or self.tre < 5:
            return
        lib = self.lib()
        if "Battered Golem" in self.bf and "Maskwood Nexus" in lib:
            self.tre -= 5; self.put("Maskwood Nexus")
        elif "Maskwood Nexus" in self.bf and "Battered Golem" in lib:
            self.tre -= 5; self.put("Battered Golem")
        elif not any(v in self.bf for v in VEHICLES) and "Smuggler's Copter" in lib:
            self.tre -= 5; self.put("Smuggler's Copter")


class MagdaExt(MagdaTurbo):
    """EXTERNAL budget list (Budget Pub Stomper, "Magda Budget Comp 2026", YouTube 2XtkdPyWWdo,
    2026-05-24; ~$100, 0 GC, 24 Mountains). decks/considering/dwarven-hoard-magda-external-
    20261128.txt. Same Clock / Golem engine as MagdaTurbo (shared 41 nonbasic names); the
    differences that matter to the model, card text read 2026-11-28:
      * NO Grinding Station / Ballista / Fireweaver / Detonator / Smaug the Magnificent. The
        finish is reached THROUGH the loop: infinite tapped Treasures -> Magda fetches Maskwood
        Nexus (now every creature card is a Dragon = fetchable) -> Xorn or Battered Golem +
        a tapper (Vehicle crew / Dwarven Bloodboiler) -> infinite UNTAPPED Treasures ->
        Skarrgan Hellkite (a Dragon; riot counter -> {3}{R}: 2 damage) burns the table.
        Backups: Barkform Harvester + Pyrite Spellbomb recursion; Magda, the Hoardmaster
        (sac 3 Treasures, tapped ones count: 4/4 flying haste Dragon, sorcery speed).
        So once the loop runs, the payoff is the LIBRARY (Nexus + Hellkite), not the hand.
      * Proteus Machine (morph {0}, face-up -> choose Dwarf: an artifact Dwarf) and
        Sculpting Steel (copy an artifact) join the enabler pool only as Proteus; Strike It
        Rich adds a Treasure. Fast mana is thinner (no Mana Vault / Jeska's Will / Tomb /
        rituals beyond Simian Spirit Guide)."""
    ENABLERS = MagdaTurbo.ENABLERS + ("Proteus Machine",)
    PAY = ("Skarrgan Hellkite", "Magda, the Hoardmaster")
    TAPPERS = ("Dwarven Bloodboiler",)
    # FULL_TAP (2026-11-28, after the creator's goldfish video l-C0QXRWx7k showed these lines):
    # the base tap engine only knew Vehicles / tap-lands / Drum. Card text read 2026-11-28:
    #   * Dwarven Bloodboiler "Tap an untapped Dwarf you control: ..." (no {T} symbol: summoning-
    #     sick Dwarves ok, repeatable) and Dermotaxi "Tap two untapped creatures you control: ..."
    #     are MASS tappers, like a Vehicle crew.
    #   * Axgard Cavalry "{T}: target creature gains haste" taps ITSELF (once not summoning sick).
    #   * Gogo, Mysterious Mime copies Magda at the beginning of combat (name stays Gogo, so no
    #     legend rule) -> a second "whenever a Dwarf becomes tapped" trigger; taps done during
    #     combat (crew / Drum) pay twice. Roaming Throne naming Dwarf makes Magda's trigger
    #     trigger an additional time. Xorn adds one Treasure per trigger.
    FULL_TAP = True
    MASS_TAP = ("Dwarven Bloodboiler", "Dermotaxi")

    def magda_triggers(self):
        n = 1
        if "Gogo, Mysterious Mime" in self.bf:
            n += 1
        if "Roaming Throne" in self.bf:
            n *= 2
        return n

    def mult(self):
        return self.magda_triggers() if self.FULL_TAP and "Magda, Brazen Outlaw" in self.bf \
            else super().mult()

    def tap_engine(self):
        if not self.FULL_TAP:
            return super().tap_engine()
        if "Magda, Brazen Outlaw" not in self.bf:
            return
        bodies = self.dwarf_bodies()
        mass = any(v in self.bf for v in VEHICLES if v != "Lifecraft Engine") or \
            any(t in self.bf for t in self.MASS_TAP)
        if mass:
            k = len(bodies)
            chosen = bodies
        else:
            self_tap = [n for n in bodies if n == "Axgard Cavalry" and self.ready(n)]
            rest = [n for n in bodies if n not in self_tap]
            k2 = min(len(rest), self.taplands + (1 if "Springleaf Drum" in self.bf else 0))
            chosen = self_tap + rest[:k2]
            k = len(chosen)
        per = self.magda_triggers() * (2 if "Xorn" in self.bf else 1)
        for n in chosen:
            self.tapped.add(n)
        self.tre += k * per

    def payoff(self):
        lib = self.lib()
        here = lambda n: n in self.bf or self.g.has(n) or n in lib
        if "Magda, the Hoardmaster" in self.bf:
            return True
        # Nexus makes every creature card a Dragon; Xorn or Golem then make UNTAPPED Treasures
        return here("Maskwood Nexus") and (here("Xorn") or here("Battered Golem")) and (
            here("Skarrgan Hellkite") or (here("Barkform Harvester") and here("Pyrite Spellbomb"))
            or here("Magda, the Hoardmaster"))

    def golem_ready(self):
        base = all(x in self.bf for x in ("Magda, Brazen Outlaw", "Battered Golem", "Maskwood Nexus"))
        tap = any(v in self.bf for v in VEHICLES if v != "Lifecraft Engine") or             any(t in self.bf for t in self.TAPPERS)
        lib = self.lib()
        sink = any(n in self.bf or n in lib for n in ("Skarrgan Hellkite", "Magda, the Hoardmaster"))
        return base and tap and sink


class MagdaHybrid(MagdaExt):
    """HYBRID (2026-11-28, user request): the external $100 shell + its full interaction suite,
    with our turbo build's speed package swapped in for its stax/slow value (0 GC):
      + Urza's Saga, Inventors' Fair (for 2 Mountains), Goblin Engineer, Tezzeret, Reckless
        Handling, Lotus Petal, Rite of Flame, Mox Amber, Firdoch Core, Arcane Signet, Light Up
        the Stage, Reckless Impulse, Grinding Station, Roaming Throne
      - Thorn of Amethyst, God-Pharaoh's Statue, Spine of Ish Sah, Dwarven Miner, Chiss-Goria,
        Gadrak, Gogo, Glóin, Plundering Barbarian, Prophetic Ravings, Disruptor Flute,
        Unlicensed Hearse.
    Payoff = either finish: the external list's through-the-loop Hellkite line OR Grinding
    Station / in-play pingers (turbo)."""

    def payoff(self):
        return MagdaExt.payoff(self) or MagdaTurbo.payoff(self)


ACD = "Ancient Copper Dragon"


class MagdaHybridLever(MagdaHybrid):
    """Video-lever test (2026-11-30, Nitpicking Nerds "7 Commanders That Win Immediately",
    YouTube xvpp5r3xe6k): "Ancient Copper Dragon is the first thing people fetch with Magda".
    Card text read 2026-11-30: ACD {4}{R}{R} 6/5 flying, "whenever this creature deals combat
    damage to a player, roll a d20; create that many Treasures" (mean 10.5 = two more Magda
    fetches). Not a Dwarf, so it attacks instead of crewing (excluded from the tap engine even
    under Maskwood Nexus).
      POSTCOMBAT — Magda's fetch is instant speed: after combat, run the fetch/assemble pass
        again (main phase 2). Applied to BOTH rows of a comparison so the base is fair.
      DRAGON_FETCH — when the loop is two pieces short (no Clock + no enabler) and the
        Treasures can pay only one fetch (5-9), fetch ACD instead of a loop piece. It is
        summoning-sick that turn (same as an opponent's-end-step fetch) and swings next turn.
    Goldfish caveat: ACD's swing is unblocked here; a flier or removal blanks it."""
    POSTCOMBAT = True
    DRAGON_FETCH = False

    def dwarf_bodies(self):
        return [n for n in super().dwarf_bodies() if n != ACD]

    def _missing(self):
        clock = self.have(("Clock of Omens",))
        enab = any(e in self.bf or self.g.has(e) for e in self.ENABLERS)
        return (not clock) + (not enab)

    def tutor_combo(self):
        if self.DRAGON_FETCH and "Magda, Brazen Outlaw" in self.bf and 5 <= self.tre < 10 \
                and ACD in self.lib() and ACD not in self.bf and self._missing() >= 2:
            self.tre -= 5
            self.put(ACD)
        super().tutor_combo()

    def turn(self, T):
        super().turn(T)
        if self.tbl.done or not self.POSTCOMBAT:
            return
        for _ in range(2):
            self.tutor_combo()
            self.deploy_priority()
        if self.golem_ready():
            self.combo("Magda + Battered Golem + Maskwood Nexus + Vehicle (post-combat)")
        elif self.clock_ready() and self.payoff():
            self.combo("Magda + Clock of Omens loop + payoff (post-combat)")


def mode_video_levers(index, aliases, trials, deck=None):
    """Hybrid list vs the Nitpicking Nerds video's Magda suggestions (2026-11-30)."""
    key = "magda_hybrid"
    rows = [
        ("A  hybrid as listed (published model)", MagdaHybrid, {}, [], []),
        ("B  hybrid + post-combat fetch pass", MagdaHybridLever, {}, [], []),
        ("C  B + Ancient Copper Dragon (-Wild Magic Surge)", MagdaHybridLever,
         {"DRAGON_FETCH": False}, ["Wild Magic Surge"], [ACD]),
        ("D  C + fetch ACD when two pieces short", MagdaHybridLever,
         {"DRAGON_FETCH": True}, ["Wild Magic Surge"], [ACD]),
    ]
    print(f"\n### MAGDA HYBRID — video levers   trials={trials} seed={SEED}")
    print("  " + "variant".ljust(52) + "decap / table    P(tbl<=T5) P(tbl<=T6) P(tbl<=T7)")
    lib0, powers, tl, cr = load(key, index, aliases, deck)
    for label, cls, attrs, rm, add in rows:
        lib = slc.build_lib(lib0, index, rm, add)
        tl2 = dict(tl); tl2.update({n: r["type_line"] for n, r in lib})
        cr2 = cr | {n for n, r in lib if "Creature" in r["type_line"].split("//")[0]}
        sub = type("V", (cls,), attrs)
        rng = random.Random(SEED)
        out = []
        for _ in range(trials):
            t = sub(lib, rng, powers); t.typeline, t.creature_names = tl2, cr2
            for T in range(1, TURNS + 1):
                t.turn(T)
                if t.tbl.done:
                    break
            out.append((t.tbl.decap, t.tbl.table))
        c = slc.cum(out, 1, [5, 6, 7])
        print("  " + label.ljust(52) + f"{slc.median(out, 0)} / {slc.median(out, 1)}".ljust(17)
              + f"{c[5]:8.0f}%  {c[6]:8.0f}%  {c[7]:8.0f}%")


class Dain(Dwarves):
    CMDR = "Dáin of the Ancient Halls"
    CMD_COST = 5
    PRIORITY = ("Magda, Brazen Outlaw", "Aggravated Assault", "Bifur, Melodic Rider",
                "Thorin, Company's Leader")


# =============================================================================
# SMAUG
# =============================================================================
ENG_MANA = ("Mayhem Devil", "Havoc Jester")
SINKS = ("Torment of Hailfire", "Walking Ballista", "Stone-Giant of High Pass",
         "Mirkwood Bats", "Marionette Apprentice", "Disciple of the Vault", "Reckless Fireweaver")
PAYOFF = ("Mirkwood Bats", "Marionette Apprentice", "Disciple of the Vault",
          "Reckless Fireweaver", "Xorn")
TUTORS = {"Demonic Tutor": 2, "Grim Tutor": 3, "Diabolic Intent": 2}


class Smaug(Base):
    CMDR = "Smaug the Impenetrable"
    CMD_COST = 7

    def __init__(self, library, rng, powers):
        super().__init__(library, rng, powers)
        self.misty = 0

    def avail_piece(self, nm):
        return nm in self.bf or self.g.has(nm)

    def upkeep(self):
        if "Smaug the Magnificent" in self.bf:
            self.tre += 1
        if "Black Market Connections" in self.bf:
            self.tre += 1; self.g.draw(1)
        if "Phyrexian Arena" in self.bf:
            self.g.draw(1)
        if self.misty and self.misty < 4:
            self.tre += 1; self.misty += 1

    def on_enter(self, nm):
        if nm == "The Misty Mountains Cold":
            self.misty = 1; self.tre += 1
        if nm == "The Sackville-Bagginses" and self.tre:
            self.g.draw(1)                  # sac a Treasure: draw + Treasure (net 0 tre)

    def wants(self, nm, r):
        if nm in ("Pyrohemia", "Blasphemous Act", "Torment of Hailfire", "Walking Ballista"):
            return False                    # held: wipes / X sinks
        if nm in TUTORS or nm == "Vampiric Tutor":
            return False
        if not self.cmd_on and int(r["cmc"]) >= 4 and nm not in ROCKS:
            # ramp toward the 7-drop first: don't tap out for big non-ramp spells pre-Smaug
            return nm in ("Smaug, Wicked Worm", "Smaug the Magnificent", "Goldspan Dragon",
                          "Professional Face-Breaker", "Grim Hireling")
        return super().wants(nm, r)

    def inf_mana(self):
        for e in ENG_MANA:
            if e in self.bf and self.tre >= 1:
                return True
            if self.g.has(e) and self.mana() >= int(self.rec(e)["cmc"]) + 1:
                return True
        return self.g.has("Chain Lightning") and self.mana() >= 1

    def sink(self):
        if any(self.avail_piece(s) for s in SINKS):
            return True
        return "Xorn" in self.bf or self.g.has("Xorn")     # Devil/Jester + Xorn

    def giant_loop(self):
        """Stone-Giant nets 0: needs 3 mana + an artifact + a payoff castable now."""
        here = "Stone-Giant of High Pass" in self.bf
        need = 3 if here else 10            # cast (7, Boulder = the artifact) + first activation
        if not (here or self.g.has("Stone-Giant of High Pass")):
            return False
        left = self.mana() - need
        if left < 0:
            return False
        for p in PAYOFF:
            if p in self.bf:
                return True
            if self.g.has(p) and left >= int(self.rec(p)["cmc"]):
                return True
        return False

    def tutor(self):
        """One piece missing -> tutor it (Demonic/Grim/Diabolic). Vampiric = next turn."""
        have_eng = any(self.avail_piece(e) for e in ENG_MANA + ("Chain Lightning",
                                                                "Stone-Giant of High Pass"))
        have_sink = self.sink()
        if have_eng and have_sink:
            return
        want = "Mayhem Devil" if not have_eng else "Torment of Hailfire"
        lib = {n for n, _ in self.g.deck[self.g.ptr:]}
        if want not in lib:
            return
        for t, c in TUTORS.items():
            if self.g.has(t) and self.mana() >= c:
                if t == "Diabolic Intent" and not self.creatures():
                    continue
                self.cast(t, c); self.g.fetch(want); return
        if self.g.has("Vampiric Tutor") and self.mana() >= 1:
            self.cast("Vampiric Tutor", 1)
            self.top(want)                   # drawn next turn

    def turn(self, T):
        self.begin(T)
        self.deploy()
        if self.cmd_on:
            self.tutor()
            if self.inf_mana() and self.sink():
                self.combo("infinite mana (Devil/Jester/Chain) + sink"); return
            if self.giant_loop():
                self.combo("Stone-Giant loop + payoff"); return
            if self.g.has("Blasphemous Act") and self.mana() >= 5:
                self.cast("Blasphemous Act", 5); self.tre += 13
            if self.g.has("Fiery Confluence") and self.mana() >= 4:
                self.cast("Fiery Confluence", 4); self.tbl.drain(6)
        atk = [n for n in self.attackers() if n != self.CMDR]
        dmg = sum(self.power(n) for n in atk) + (self.eq_bonus if atk else 0)
        cmd = 8 if self.cmd_on else 0
        if dmg or cmd:
            self.tbl.combat(dmg, cmd)
            if "Professional Face-Breaker" in self.bf:
                self.tre += 1
            if "Grim Hireling" in self.bf:
                self.tre += 2
            if "Goldspan Dragon" in atk:
                self.tre += 1
            if "Ragavan, Nimble Pilferer" in atk:
                self.tre += 1


# =============================================================================
# THRANDUIL
# =============================================================================
DORKS = {"Llanowar Elves": 1, "Elvish Mystic": 1, "Fyndhorn Elves": 1, "Arbor Elf": 1,
         "Elves of Deep Shadow": 1, "Elvish Harbinger": 1, "Birchlore Rangers": 0}
MANTLE_HOSTS = ("Priest of Titania", "Elvish Archdruid", "Marwyn, the Nurturer")
PUMP = ("Immaculate Magistrate", "Timberwatch Elf", "Greenhilt Trainee")
T_SINKS = ("Ezuri, Renegade Leader", "Walking Ballista")
T_FETCH_SINK = {"Chord of Calling": 3, "Finale of Devastation": 2}
BINNERS = {"Entomb": 1, "Buried Alive": 3}
MILLERS = {"Stitcher's Supplier": 3, "Satyr Wayfinder": 4, "Glowspore Shaman": 3}


class Thranduil(Base):
    CMDR = "Thranduil, the Elvenking"
    CMD_COST = 5
    PRIORITY = ("Umbral Mantle", "Priest of Titania", "Elvish Archdruid")

    def is_elf(self, nm):
        return "Elf" in self.typeline.get(nm, "")

    def n_elves(self):
        return sum(1 for n in self.creatures() if self.is_elf(n)) + len(self.tokens)

    def upkeep(self):
        # mana creatures that were here at the start of the turn
        ne = self.n_elves()
        strat = "Thranduil the Strategist" in self.bf
        for n in list(self.bf):
            if not self.ready(n) or n not in self.creature_names:
                continue
            if n == "Priest of Titania" or n == "Elvish Archdruid":
                self.g.avail += ne
            elif n == "Marwyn, the Nurturer":
                self.g.avail += 1 + self.marwyn
            elif n in DORKS:
                self.g.avail += DORKS[n]
            elif n == "Heritage Druid" and ne >= 3:
                self.g.avail += 2
            elif strat and self.is_elf(n) and n not in ("Thranduil, the Elvenking",):
                self.g.avail += 1
        if "Tyvar Kell" in self.bf:
            self.tokens.append([1, True, self.T])

    def on_enter(self, nm):
        if self.is_elf(nm) and "Marwyn, the Nurturer" in self.bf and nm != "Marwyn, the Nurturer":
            self.marwyn += 1
        if nm in MILLERS:
            self.g.mill(MILLERS[nm])
        if nm == "Elvish Visionary":
            self.g.draw(1)
        if nm == "Elvish Harbinger":
            w = self.wanted()
            if w and self.is_elf(w):
                self.top(w)
        if nm == "Elvish Warmaster":
            pass
        if self.is_elf(nm) and "Elvish Warmaster" in self.bf and nm != "Elvish Warmaster" \
                and getattr(self, "wm_T", None) != self.T:        # once each turn
            self.wm_T = self.T
            self.tokens.append([1, True, self.T])
        if nm == "Shaman of the Pack":
            self.tbl.combat(self.n_elves())     # target opponent loses life = #Elves
        if "Legendary" in self.typeline.get(nm, "") and self.is_elf(nm) \
                and self.CMDR in self.bf and nm != self.CMDR:
            self.g.draw(2); self.loot_discard()

    def loot_discard(self):
        for p in ("Devoted Druid",) + PUMP:
            if self.g.discard(p):
                return
        if self.g.hand:
            self.g.yard.append(self.g.hand.pop())

    def outlet(self):
        return "Survival of the Fittest" in self.bf or self.ready("Fauna Shaman")

    def in_yard_or_binnable(self, group):
        if any(self.g.in_yard(p) for p in group):
            return True
        if self.outlet() and any(self.g.has(p) for p in group) and self.mana() >= 1:
            return True
        return False

    def mantle_line(self):
        if "Umbral Mantle" not in self.bf:
            return False
        ne = self.n_elves()
        for h in ("Priest of Titania", "Elvish Archdruid"):
            if self.ready(h) and ne >= 4:
                return True
        return self.ready("Marwyn, the Nurturer") and 1 + self.marwyn >= 4

    def yard_line(self):
        if not self.ready(self.CMDR) or self.n_elves() < 2:
            return False
        druid = self.g.in_yard("Devoted Druid") or "Devoted Druid" in self.bf or \
            (self.g.has("Devoted Druid") and self.mana() >= 2) or \
            self.in_yard_or_binnable(("Devoted Druid",))
        return druid and self.in_yard_or_binnable(PUMP)

    def table_sink(self):
        if any(n in self.bf or self.g.has(n) for n in T_SINKS):
            return True
        if self.CMDR in self.bf and self.g.in_yard("Ezuri, Renegade Leader"):
            return True
        return any(self.g.has(t) for t in T_FETCH_SINK) or self.g.has("Green Sun's Zenith")

    def bin_with_tutors(self):
        """Entomb / Buried Alive: put missing yard pieces in the graveyard."""
        if self.CMDR not in self.bf:
            return
        need = []
        if not self.g.in_yard("Devoted Druid"):
            need.append("Devoted Druid")
        if not any(self.g.in_yard(p) for p in PUMP):
            need.append("Immaculate Magistrate")
        if not self.g.in_yard("Ezuri, Renegade Leader") and not self.table_sink():
            need.append("Ezuri, Renegade Leader")
        if not need:
            return
        for b, c in BINNERS.items():
            if self.g.has(b) and self.mana() >= c:
                self.cast(b, c)
                k = 1 if b == "Entomb" else 3
                for p in need[:k]:
                    if self.g.fetch(p):
                        self.g.discard(p)
                return

    def wanted(self):
        if not self.table_sink():
            return "Ezuri, Renegade Leader"
        if self.mantle_line() or self.yard_line():
            return None
        if "Umbral Mantle" not in self.bf and not self.g.has("Umbral Mantle"):
            return "Umbral Mantle"
        if not any(h in self.bf or self.g.has(h) for h in MANTLE_HOSTS):
            return "Priest of Titania"
        return None

    def tutor(self):
        want = self.wanted()
        lib = {n for n, _ in self.g.deck[self.g.ptr:]}
        if not want or want not in lib:
            return
        creature = want in self.creature_names
        if self.g.has("Demonic Tutor") and self.mana() >= 2:
            self.cast("Demonic Tutor", 2); self.g.fetch(want); return
        if creature and ("Survival of the Fittest" in self.bf or self.ready("Fauna Shaman")):
            fodder = next((n for n, r in self.g.hand if n in self.creature_names), None)
            if fodder and self.spend(1):
                self.g.discard(fodder); self.g.fetch(want); return
        if creature and self.g.has("Worldly Tutor") and self.mana() >= 1:
            self.cast("Worldly Tutor", 1); self.top(want); return

    def wants(self, nm, r):
        if nm in BINNERS or nm in T_FETCH_SINK or nm in ("Green Sun's Zenith", "Walking Ballista",
                                                           "Craterhoof Behemoth"):
            return False
        return super().wants(nm, r)

    def turn(self, T):
        self.marwyn = getattr(self, "marwyn", 0)
        self.begin(T)
        self.deploy()
        self.tutor()
        self.bin_with_tutors()
        if self.table_sink():
            if self.mantle_line():
                self.combo("Umbral Mantle + Priest/Archdruid/Marwyn"); return
            if self.yard_line():
                self.combo("Thranduil + Devoted Druid (graveyard)"); return
        # Collected Company: up to two creatures (mv<=3) from the top six onto the battlefield
        if self.g.has("Collected Company") and self.mana() >= 4:
            self.cast("Collected Company", 4)
            top = self.g.deck[self.g.ptr:self.g.ptr + 6]
            hits = [t for t in top if t[0] in self.creature_names and t[1]["cmc"] <= 3][:2]
            for h in hits:
                self.g.deck.remove(h); self.enter(h[0])
        # fair: Craterhoof / Ezuri / Warmaster alpha, else chip with non-mana creatures
        atk = [n for n in self.attackers() if n not in DORKS and n not in MANTLE_HOSTS]
        tok = [t for t in self.tokens if t[2] < T]
        lord = (1 if "Thranduil, Sindarin Liege // Silvan Rally" in self.bf else 0) + \
            (1 if "Elvish Archdruid" in self.bf else 0)
        n_atk = len(atk) + len(tok)
        n_elf_atk = sum(1 for n in atk if self.is_elf(n)) + len(tok)
        dmg = sum(self.power(n) + (lord if self.is_elf(n) else 0) for n in atk) + \
            sum(1 + lord for _ in tok)
        if self.g.has("Craterhoof Behemoth") and self.mana() >= 8:
            self.cast("Craterhoof Behemoth", 8)
            x = len(self.creatures()) + len(self.tokens) + 1
            dmg += 5 + x + x * n_atk
        # Ezuri, Renegade Leader {2}{G}{G}{G}: Elves +3/+3 & trample (repeatable, no tap)
        if "Ezuri, Renegade Leader" in self.bf and n_elf_atk:
            while self.spend(5):
                dmg += 3 * n_elf_atk
        # Elvish Warmaster {5}{G}{G}: Elves +2/+2 & deathtouch
        if "Elvish Warmaster" in self.bf and n_elf_atk:
            while self.spend(7):
                dmg += 2 * n_elf_atk
        if dmg:
            self.tbl.combat(dmg)


# =============================================================================
CLASSES = {"magda_hybrid": MagdaHybrid, "magda_hybrid_zhu": MagdaHybrid,
           "magda_hybrid_hate": MagdaHybrid, "magda_ext": MagdaExt, "magda": Magda, "magda_combo": MagdaCombo, "magda_turbo": MagdaTurbo, "dain": Dain, "smaug": Smaug, "thranduil": Thranduil}


def load(key, index, aliases, deck=None):
    path, cmdr = DECKS[key]
    lib, _ = slc.load_parsed(deck or path, index, aliases)
    lib = [t for t in lib if t[0] != cmdr]
    names = [n for n, _ in lib] + [cmdr]
    powers = slc.load_powers(names)
    tl = {n: r["type_line"] for n, r in lib}
    tl[cmdr] = index[cmdr.lower()]["type_line"]
    creatures = {n for n, r in lib if "Creature" in r["type_line"].split("//")[0]} | {cmdr}
    return lib, powers, tl, creatures


def run(key, index, aliases, trials, deck=None):
    lib, powers, tl, cr = load(key, index, aliases, deck)
    cls = CLASSES[key]
    rng = random.Random(SEED)

    def make():
        t = cls(lib, rng, powers)
        t.typeline, t.creature_names = tl, cr
        return t
    out, why = [], {}
    for _ in range(trials):
        tr = make()
        for T in range(1, TURNS + 1):
            tr.turn(T)
            if tr.tbl.done:
                break
        out.append((tr.tbl.decap, tr.tbl.table))
        if tr.tbl.done:
            k = tr.why or "combat / drain"
            why[k] = why.get(k, 0) + 1
    return out, len(lib), why


def _mode(key, label):
    def fn(index, aliases, trials, deck=None):
        res, n, why = run(key, index, aliases, trials, deck)
        print(f"\n### {label}   library {n} + commander   trials={trials} seed={SEED}")
        slc.report_clock(res, SHOW, TURNS, trials)
        tot = sum(why.values()) or 1
        print("  table kill delivered by: " + "  |  ".join(
            "%s %.0f%%" % (k, 100 * v / tot) for k, v in sorted(why.items(), key=lambda x: -x[1])))
    return fn


def mode_blocked(index, aliases, trials, deck=None):
    """Crude blocker SENSITIVITY: only half of non-commander combat damage connects
    (chump blocks / a wall). Drains, Dain's attack trigger, flying commander damage and
    infinite combos are untouched. It separates combat-dependent clocks from the rest."""
    global COMBAT_EFF
    COMBAT_EFF = 0.5
    print(f"\n### BLOCKED SENSITIVITY — 50% of combat damage connects   trials={trials}")
    print("  " + "deck".ljust(14) + "median decap / table".ljust(26) + "P(table<=T8)  P(table<=T10)")
    for key in DECKS:
        res, _, _ = run(key, index, aliases, trials)
        c = slc.cum(res, 1, [8, 10])
        print("  " + key.ljust(14) + f"{slc.median(res, 0)} / {slc.median(res, 1)}".ljust(26)
              + f"{c[8]:9.0f}%  {c[10]:11.0f}%")
    COMBAT_EFF = 1.0


GC_VARIANTS = [
    ("A  Gamble + Mana Vault + Ancient Tomb (as listed)", [], []),
    ("B  Gamble + Jeska's Will + Ancient Tomb", ["Mana Vault"], ["Jeska's Will"]),
    ("C  Gamble + Mana Vault + Grim Monolith", ["Ancient Tomb", "Light Up the Stage"],
     ["Mountain", "Grim Monolith"]),
    ("D  Mana Vault + Ancient Tomb + Chrome Mox (no Gamble)", ["Gamble"], ["Chrome Mox"]),
    ("E  zero Game Changers", ["Mana Vault", "Ancient Tomb", "Gamble"],
     ["Coldsteel Heart", "Mountain", "Thought Vessel"]),
]


TURBO_GC_VARIANTS = [
    ("A  Mana Vault + Jeska's Will + Ancient Tomb (as listed)", [], []),
    ("B  Mana Vault + Gamble + Ancient Tomb", ["Jeska's Will"], ["Gamble"]),
    ("C  Mana Vault + Chrome Mox + Ancient Tomb", ["Jeska's Will"], ["Chrome Mox"]),
    ("D  zero Game Changers", ["Mana Vault", "Jeska's Will", "Ancient Tomb"],
     ["Coldsteel Heart", "Mind Stone", "Mountain"]),
]


def mode_magda_gc(index, aliases, trials, deck=None, key="magda_combo", variants=None,
                  cls=None):
    """Which 3 Game Changers make the Magda combo list fastest?"""
    variants = variants or GC_VARIANTS
    cls = cls or MagdaCombo
    print(f"\n### {key.upper()} — Game Changer package comparison   trials={trials}")
    print("  " + "package".ljust(52) + "decap / table    P(tbl<=T5) P(tbl<=T6) P(tbl<=T7)")
    lib0, powers, tl, cr = load(key, index, aliases, deck)
    for label, rm, add in variants:
        lib = slc.build_lib(lib0, index, rm, add)
        tl2 = dict(tl); tl2.update({n: r["type_line"] for n, r in lib})
        cr2 = cr | {n for n, r in lib if "Creature" in r["type_line"].split("//")[0]}
        rng = random.Random(SEED)
        out = []
        for _ in range(trials):
            t = cls(lib, rng, powers); t.typeline, t.creature_names = tl2, cr2
            for T in range(1, TURNS + 1):
                t.turn(T)
                if t.tbl.done:
                    break
            out.append((t.tbl.decap, t.tbl.table))
        c = slc.cum(out, 1, [5, 6, 7])
        print("  " + label.ljust(52) + f"{slc.median(out, 0)} / {slc.median(out, 1)}".ljust(17)
              + f"{c[5]:8.0f}%  {c[6]:8.0f}%  {c[7]:8.0f}%")


HYBRID_GC_VARIANTS = [
    ("A  zero Game Changers (as listed)", [], []),
    ("B  + Mana Vault + Jeska's Will + Ancient Tomb", ["Strike It Rich", "Dermotaxi", "Mountain"],
     ["Mana Vault", "Jeska's Will", "Ancient Tomb"]),
    ("C  + Mana Vault + Jeska's Will (no Tomb)", ["Strike It Rich", "Dermotaxi"],
     ["Mana Vault", "Jeska's Will"]),
    ("D  + Gamble + Mana Vault + Jeska's Will", ["Strike It Rich", "Dermotaxi", "Sculpting Steel"],
     ["Gamble", "Mana Vault", "Jeska's Will"]),
]


def _run_variant(key, cls, index, aliases, trials, rm, add, deck=None):
    lib0, powers, tl, cr = load(key, index, aliases, deck)
    lib = slc.build_lib(lib0, index, rm, add)
    tl2 = dict(tl); tl2.update({n: r["type_line"] for n, r in lib})
    cr2 = cr | {n for n, r in lib if "Creature" in r["type_line"].split("//")[0]}
    rng = random.Random(SEED)
    out = []
    for _ in range(trials):
        t = cls(lib, rng, powers); t.typeline, t.creature_names = tl2, cr2
        for T in range(1, TURNS + 1):
            t.turn(T)
            if t.tbl.done:
                break
        out.append((t.tbl.decap, t.tbl.table))
    return out


# 2026-12-05: the Zhulodok rebuild (eldrazi-stampede-chaos-20260808) took Blast Zone,
# Inventors' Fair and Roaming Throne, which the hybrid had counted as free; it also took
# Spine of Ish Sah from the external list (War Room was already contended there).
# Substitutes are owned + free (free_pool, 2026-12-05), card text read 2026-12-05:
#   Storm-Kiln Artist — 4-MV Dwarf body (tap fodder; magecraft Treasures, unmodelled).
#   Treasure Vault — artifact land, {T}: {C}.
ZHU_CUT = ["Roaming Throne", "Inventors' Fair", "Blast Zone"]
ZHU_VARIANTS = [
    ("A  hybrid as listed (needs all 3 contended)", "magda_hybrid", MagdaHybrid, [], []),
    ("B  hybrid, free subs: +Storm-Kiln +Vault +Mountain", "magda_hybrid", MagdaHybrid,
     ZHU_CUT, ["Storm-Kiln Artist", "Treasure Vault", "Mountain"]),
    ("C  hybrid, buy Throne only: +Vault +Mountain", "magda_hybrid", MagdaHybrid,
     ["Inventors' Fair", "Blast Zone"], ["Treasure Vault", "Mountain"]),
    ("D  hybrid, buy Fair only: +Storm-Kiln +Mountain", "magda_hybrid", MagdaHybrid,
     ["Roaming Throne", "Blast Zone"], ["Storm-Kiln Artist", "Mountain"]),
    ("E  external as listed", "magda_ext", MagdaExt, [], []),
]


def mode_zhulodok_contention(index, aliases, trials, deck=None):
    """Magda lists after the Zhulodok rebuild took three hybrid cards (2026-12-05)."""
    print(f"\n### MAGDA — Zhulodok contention   trials={trials} seed={SEED}")
    print("  " + "variant".ljust(52) + "decap / table    P(tbl<=T5) P(tbl<=T6) P(tbl<=T7)")
    for label, key, cls, rm, add in ZHU_VARIANTS:
        out = _run_variant(key, cls, index, aliases, trials, rm, add)
        c = slc.cum(out, 1, [5, 6, 7])
        print("  " + label.ljust(52) + f"{slc.median(out, 0)} / {slc.median(out, 1)}".ljust(17)
              + f"{c[5]:8.0f}%  {c[6]:8.0f}%  {c[7]:8.0f}%")


FETCH_TURNS = (5, 6, 7, 8)


def fetch_availability(key, index, aliases, trials, turns=FETCH_TURNS, deck=None, ceiling=False):
    """P(Magda can make a SPARE fetch at the end of our turn K), % per K — the input that lets
    delay_lab credit artifact answers Magda tutors at instant speed (Spine, Flute, Needle...).
    Spare = Magda on the battlefield with >= 5 Treasures left after the goldfish has spent what
    it wanted on its own assembly that turn, and the game not already won. Conservative: a
    pilot holding up interaction would also bank Treasures instead of spending them.
    Returned CONDITIONAL on the game not yet won by K.
    ceiling=True: Magda on the battlefield — assumes the pilot can
    always bank 5 Treasures for an answer (an upper bound; it ignores that banking slows the kill)."""
    lib, powers, tl, cr = load(key, index, aliases, deck)
    cls = CLASSES[key]
    rng = random.Random(SEED)
    hits = {K: 0 for K in turns}
    alive = {K: 0 for K in turns}
    for _ in range(trials):
        t = cls(lib, rng, powers); t.typeline, t.creature_names = tl, cr
        for T in range(1, max(turns) + 1):
            t.turn(T)
            if t.tbl.done:
                break
            if T in hits:
                alive[T] += 1
                if "Magda, Brazen Outlaw" in t.bf and (ceiling or t.tre >= 5):
                    hits[T] += 1
    # CONDITIONAL on the game still going: the pod models only ask for our disruption in games
    # we have not already won, so P(fetch | not won by K) is the right input.
    return {K: 100.0 * hits[K] / (alive[K] or 1) for K in turns}


def mode_fetch(index, aliases, trials, deck=None):
    """Spare-fetch availability per Magda list (see fetch_availability)."""
    print(f"\n### MAGDA — P(spare 5-Treasure fetch at end of our turn K)   trials={trials}")
    print("  " + "list".ljust(22) + "".join(f"{'T' + str(K):>8}" for K in FETCH_TURNS))
    print("  floor = Magda out with >=5 Treasures left after the goldfish's own spend;"
          " ceil = Magda out. Both | game not won by K")
    for key in ("magda_ext", "magda_hybrid", "magda_hybrid_zhu", "magda_hybrid_hate"):
        for ceil in (False, True):
            fa = fetch_availability(key, index, aliases, trials, ceiling=ceil)
            print("  " + (key + (" ceil" if ceil else " floor")).ljust(22)
                  + "".join(f"{fa[K]:7.0f}%" for K in FETCH_TURNS))


MODES = {
    "fetch": mode_fetch,
    "magda_hybrid_zhu": _mode("magda_hybrid_zhu", "MAGDA hybrid after Zhulodok (free subs)"),
    "magda_hybrid_hate": _mode("magda_hybrid_hate", "MAGDA hybrid after Zhulodok + Spine + Flute"),
    "zhulodok_contention": mode_zhulodok_contention,
    "magda_ext": _mode("magda_ext", "MAGDA, BRAZEN OUTLAW — external $100 budget-comp list"),
    "magda_hybrid": _mode("magda_hybrid", "MAGDA, BRAZEN OUTLAW — hybrid (contention-free): "
                                          "external shell + turbo speed"),
    "hybrid_gc": lambda i, a, t, deck=None: mode_magda_gc(i, a, t, deck, "magda_hybrid",
                                                         HYBRID_GC_VARIANTS, MagdaHybrid),
    "blocked": mode_blocked,
    "video_levers": mode_video_levers,
}

if __name__ == "__main__":
    slc.run_cli(__doc__, MODES, default_trials=20000)

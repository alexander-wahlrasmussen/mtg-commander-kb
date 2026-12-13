#!/usr/bin/env python3
"""wb_clock_lab.py — Zero-Sum Game (Witherbloom, the Balancer) KILL-TURN goldfish.

First lab for the NEW deck (decks/zero-sum-game-20260619.txt, built 2026-06-11
from proposals/witherbloom-balancer-v2b-20260607.txt minus Bayou/Coffers/Urborg).
Converts the proposal's 2026-06-07 ad-hoc deployment model ("33% T6 / 46% T7 /
56% T8 deployable") into a harness-cited clock per the verification rule.
Built on speed_lab_core.py.

THE KILL IS A CLOSED LOOP, so decap and table CONVERGE by construction: once a
blood-half (opponent-loses->you-gain) and a vito-half (you-gain->opponent-loses)
are both on the battlefield, any single life event drains the whole table out
one player at a time with you gaining through every step. kill_all on the turn
the loop closes with an igniter live.

COMBO SLOTS (all oracle-verified 2026-06-01/07/11):
  blood-half: Exquisite Blood (5), Bloodthirsty Conqueror (5)
  vito-half:  Vito (3), Sanguine Bond (5), Enduring Tenacity (4),
              Defiant Bloodlord (7)
  igniter:    Witherbloom Apprentice (2; magecraft - needs ANY I/S cast that
              turn), Cauldron Familiar (1; ETB turn, or every turn with
              Witch's Oven out), Professor Dellian Fel (4; +2 gains 3 every
              turn), Blood Artist / Zulaport Cutthroat / Marionette Apprentice
              (2; need a sac outlet + a body)

RULES FACTS the model encodes (each checked against card_lookup.py):
  * Witherbloom grants I/S "affinity for creatures" = GENERIC cost reduction
    only; coloured pips untouched. Commander herself costs 8 - creatures
    (floor {B}{G} = 2). Affinity applies to tutors/rituals, NOT to the combo
    permanents themselves.
  * Beseech the Queen {2/B}{2/B}{2/B}: payable {B}{B}{B}=3 or generically,
    so with the commander out its cost is min(3, 6 - creatures); its target
    must have MV <= lands you control (Blood @5 needs 5 lands).
  * Increasing Ambition is {4}{B} (CMC 5; 4 generic shrinks under affinity).
  * Dark Petition {3}{B}{B}; spell mastery (2+ I/S in yard) refunds {B}{B}{B}
    -> net 2.
  * Nature's Rhythm / Finale of Devastation put the creature ONTO THE
    BATTLEFIELD ({X} generic shrinks under affinity); Chord of Calling
    convokes (each creature taps for 1). Creature tutors can fetch the
    Conqueror and every vito-half EXCEPT Sanguine Bond (enchantment) —
    Enduring Tenacity is an enchantment CREATURE and is fetchable.
  * Vampiric Tutor puts the card on TOP: it reaches hand on the NEXT draw
    (modelled as a pending fetch, +1 turn).
  * Diabolic Intent needs a creature to sacrifice.
  * Gilded Goose makes mana only by eating Food — modelled as a body, not a
    dork. Delighted Halfling modelled as a full dork (optimistic: its
    coloured mode is legendary-only).
  * Cauldron Familiar + Witch's Oven loop = a drain trigger EVERY turn.
  * Razaketh: pay 2 life + sac another creature -> any card to hand,
    repeatable at instant speed; fed by tokens.
  * Dryad Arbor is a creature land (affinity body on the land drop);
    Khalni Garden ETBs with a Plant token.

MODELLED PLAY POLICY: greedy combo-first — cast/blitz missing combo halves,
then igniters, then spend any-card tutors on the highest missing slot
(blood > vito > igniter), creature tutors straight to the battlefield,
commander when affordable (she is a tutor-discount engine here, NOT a combo
piece — the line is commander-independent), dorks/token-makers with spare
mana. Rituals (Dark +2 net, Cabal +1/+3 net on threshold) pop only when they
complete a cast that turn. Necropotence = +3 draws at the start of each
following turn (life is goldfish-free).

OMITTED (conservative): Skullclamp / Black Market Connections / Night's
Whisper draw, Corpse Dance recursion, Deathrite drain mode, and the combat
backup line entirely (tokens stay home as fodder; a token-beats decap would
be T12+, irrelevant next to the combo clock). Combat only ever STARTS the
loop. The Chain of Smog and affinity infinites (Sprout Swarm, Lab Rats +
Phyrexian Altar) are modelled since the 2026-12-06 refit (smog / aff
below); before it they were omitted. OPTIMISTIC (noted): rocks tap the turn they land, Jet Medallion
approximated as a rock, mana is colour-blind (lands+rocks+dorks floor), no
opposing interaction. Trust shapes and deltas, not second decimals.

Modes:
  clock   — baseline kill-turn goldfish (the Summary citation).
  gcswap  — GC suite A/B: -Demonic Tutor +Mana Vault (rock (1,3), optimistic:
            ignores the untap tax). Answers "is the 3rd GC better as fast
            mana than as a tutor?" — kill is mana-gated per the 06-07 model.
  avail   — simulate_groups cross-check of the two combo halves vs the
            2026-06-07 deployment-model availability numbers.
  lines   — which infinite closes each game (lifeloop / Chain of Smog /
            Sprout Swarm / Lab Rats), open and blocked-out board.
  refit   — 2026-12-06 fidelity refit, paired seeds, one fix added per row
            (asked after the first real games felt faster than T9):
              tfix  creature tutors (Chord/Finale/Rhythm) can fetch the
                    blood half as Bloodthirsty Conqueror (the base policy
                    only ever asked for Exquisite Blood, an enchantment, so
                    creature tutors were dead whenever blood was missing);
                    a failed tutor on the first missing slot tries the next;
                    Vampiric targets in transit count as found.
              smog  the Rev-2026-06-19 commander-FREE 2-card infinite:
                    Chain of Smog targeting yourself, copying it each time;
                    "cast or copy" magecraft on Witherbloom Apprentice /
                    Professor Onyx drains on every copy (oracle 2026-12-06).
                    Apprentice is cast as an ordinary 2-drop; tutors pick
                    whichever package (loop / smog) is fewer pieces away.
              aff   Line B affinity infinites (Sprout Swarm, or Lab Rats +
                    Phyrexian Altar) with Witherbloom out, >=4 creatures and
                    a magecraft payoff down. Never tutored (tested: tutoring
                    Sprout Swarm is flat, so the conservative policy stays).
              cmdr  Witherbloom is cast from the COMMAND ZONE. The old code
                    cast her "from hand", where she never is: 0 of 3000
                    probe games ever resolved her, so every affinity
                    discount was dead. Fixed, she lands T3-5 in ~30% of
                    games (modal T5) yet adds only ~+2pp: she discounts
                    instants/sorceries and herself, NOT the loop halves
                    (permanents), and the tutors are already 1-2 mana.
                    Policy variants (her before tutors; tutoring Sprout
                    Swarm once she's down) were flat within 1pp.
              dign  body-death ignition (found by wb_raid_lab's base+ row).
                    A death payoff (Zulaport / Blood Artist / Marionette) +
                    sac outlet ignites off ANY spare body, not only a token,
                    and the model now actually casts an outlet (Seer /
                    Altars / Soultrader were never deployed). Witch's Oven
                    Food likewise eats any spare body. Open board unchanged
                    to the decimal (an attack already starts the loop in those games);
                    no-combat never-kill 30% -> 25% on the 20261206 list
                    (T12 cum 70 -> 75, median T9 held); 33% -> 28% and
                    median T10 -> T9 on the 20260707 list.
            The fixes are the canonical model (FIXES, default in clock /
            gcswap); refit's base row is the pre-fix model for comparison.

Data: collection/oracle-cards.json (refresh via update_scryfall_data.py)
Writeup: decks/Zero_Sum_Game_Summary.md
"""
import importlib.util
import random
from pathlib import Path

ROOT = Path(__file__).parent.parent
_spec = importlib.util.spec_from_file_location(
    "speed_lab_core", Path(__file__).parent / "speed_lab_core.py")
slc = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(slc)
ds = slc.ds

DECK = ROOT / "decks" / "zero-sum-game-20261206.txt"
SEED = 20260611
TURNS = 12
SHOW = [4, 5, 6, 7, 8, 9, 10, 12]

ROCKS = {"Sol Ring": (1, 2), "Arcane Signet": (2, 1), "Jet Medallion": (2, 1),
         # gcswap variant only (absent from base library)
         "Mana Vault": (1, 3)}

DORKS = {"Birds of Paradise", "Llanowar Elves", "Elvish Mystic",
         "Fyndhorn Elves", "Boreal Druid", "Arbor Elf",
         "Elves of Deep Shadow", "Deathrite Shaman", "Delighted Halfling"}

BLOOD_HALF = {"Exquisite Blood": 5, "Bloodthirsty Conqueror": 5}
VITO_HALF = {"Vito, Thorn of the Dusk Rose": 3, "Sanguine Bond": 5,
             "Enduring Tenacity": 4, "Defiant Bloodlord": 7}
# igniters that fire by themselves every turn once down
SELF_IGNITERS = {"Professor Dellian Fel": 4}
DEATH_IGNITERS = {"Blood Artist": 2, "Zulaport Cutthroat": 2,
                  "Marionette Apprentice": 2}
OUTLETS = {"Viscera Seer": 1, "Witch's Oven": 1, "Warren Soultrader": 3,
           "Ashnod's Altar": 3, "Phyrexian Altar": 3}
OUTLET_BODIES = {"Viscera Seer", "Warren Soultrader"}        # creatures
# dign fix: payoffs whose OWN death triggers them (oracle 2026-12-06)
SELF_DEATH_PAYOFFS = {"Zulaport Cutthroat", "Blood Artist"}
# loop halves that are creatures — never the body you sacrifice
LOOP_CREATURES = {"Bloodthirsty Conqueror", "Vito, Thorn of the Dusk Rose",
                  "Enduring Tenacity", "Defiant Bloodlord"}
TOKEN_MAKERS = {"Bitterblossom": (2, 1, 0),       # (cost, per-turn, on-cast)
                "Tendershoot Dryad": (5, 1, 0),
                "Saproling Migration": (2, 0, 2),
                "Hornet Queen": (7, 0, 5)}
# creatures fetchable by Chord / Finale / Nature's Rhythm (name -> MV)
CREATURE_TARGETS = {"Bloodthirsty Conqueror": 5,
                    "Vito, Thorn of the Dusk Rose": 3,
                    "Enduring Tenacity": 4, "Defiant Bloodlord": 7,
                    "Witherbloom Apprentice": 2, "Cauldron Familiar": 1,
                    "Blood Artist": 2, "Marionette Apprentice": 2,
                    "Zulaport Cutthroat": 2}
CHEAP_IS = {"Lab Rats": 1, "Sprout Swarm": 2, "Dark Ritual": 1,
            "Abrupt Decay": 2, "Assassin's Trophy": 2, "Veil of Summer": 1,
            "Night's Whisper": 2, "Corpse Dance": 3}   # magecraft fuel

MAGECRAFT = {"Witherbloom Apprentice", "Professor Onyx"}   # "cast or copy"
CREATURE_TUTORS = {"Chord of Calling", "Finale of Devastation",
                   "Nature's Rhythm", "Eldritch Evolution"}

# --- external-list candidates (2026-12-06, mode `ext`) -----------------------
# Cards from the creator's cEDH/budget Witherbloom lists, oracle-read 2026-12-06.
# Every behaviour below is INERT unless the card is in the library, so the
# canonical clock (and the golden snapshot) are unchanged.
#   Tooth and Nail {5}{G}{G} + entwine {2}: search two creatures AND put two
#     from hand onto the battlefield -> Conqueror + a creature vito-half = the
#     whole loop off one card. 7 generic shrinks under Witherbloom's affinity.
#   Stinging Study {4}{B} instant: draw X / lose X, X = MV of a commander you
#     own in play OR in the command zone -> always draw 8.
#   Behold the Beyond {5}{B}{B}: discard hand, tutor three (cast only with no
#     combo piece in hand).  Final Parting {3}{B}{B}: tutor one to hand (the
#     second card goes to the yard; unused).  Diabolic Tutor {2}{B}{B}.
#   Eldritch Evolution {1}{G}{G}: sac a creature, put a creature with MV <=
#     sac MV + 2 onto the battlefield (dork MV1 -> Vito; token -> Apprentice).
#   Badgermole Cub {1}{G}: each creature tapped for mana adds an extra {G}.
#   Priest of Titania {1}{G}: {T}: {G} per Elf on the battlefield.
#   Enduring Vitality {1}{G}{G}: creatures you control tap for any colour
#     (summoning sickness applies -> non-dork bodies/tokens from last turn).
EXT_BODIES = {"Badgermole Cub": 2, "Priest of Titania": 2, "Enduring Vitality": 3}
ELVES = {"Llanowar Elves", "Elvish Mystic", "Fyndhorn Elves", "Boreal Druid",
         "Arbor Elf", "Elves of Deep Shadow"}

IS_CARDS = {"Vampiric Tutor", "Demonic Tutor", "Beseech the Queen",
            "Increasing Ambition", "Dark Petition", "Diabolic Intent",
            "Chord of Calling", "Finale of Devastation", "Nature's Rhythm",
            "Dark Ritual", "Cabal Ritual"} | set(CHEAP_IS)


class Trial:
    def __init__(self, library, rng):
        self.g = slc.Goldfish(library, rng, rocks=ROCKS)
        self.tbl = slc.Table()
        self.bf = set()
        self.entered = {}
        self.dork_out = 0          # mana from dorks deployed BEFORE this turn
        self.dork_new = 0
        self.tokens = 0
        self.bodies = 0            # nontoken creatures on bf (incl. commander)
        self.token_rate = 0
        self.commander = False
        self.life = 40
        self.cast_is_this_turn = False
        self.pending_top = []      # Vampiric targets, arrive next turn
        self.is_in_yard = 0        # for Dark Petition mastery / Cabal threshold
        self.rituals_held = []
        self.prev_creatures = 0    # non-sick bodies+tokens (attack ignition)
        self.combat_ign = True
        self.flags = set()         # refit fixes: tfix / smog / aff / cmdr
        self.elves = 0             # elves on bf (Priest of Titania)
        self.kill_line = None      # which infinite closed it (mode lines)
        self.loop_also = False     # was the lifeloop live too at that point
        self.cmd_tax = 0           # commander tax (raised by wb_wipe_lab only)

    def may_expose(self, nm):
        """Pilot hook: may this loop half go onto the battlefield now?
        Always yes here; wb_wipe_lab's HOLD pilot overrides it."""
        return True

    # ---- derived ----
    @property
    def creatures(self):
        return self.bodies + self.tokens

    def aff(self, generic):
        """Affinity discount on an I/S generic portion (commander out)."""
        return min(generic, self.creatures) if self.commander else 0

    def missing(self):
        m = []
        if not (self.bf & set(BLOOD_HALF)):
            m.append("blood")
        if not (self.bf & set(VITO_HALF)):
            m.append("vito")
        if not self.igniter_live(future=True):
            m.append("igniter")
        return m

    def igniter_live(self, future=False):
        """Can a loop-starting life event happen this turn (or any later turn
        with the current board, if future=True)?

        Combat ignition: with the blood-half down, ANY unblocked combat damage
        is an opponent life loss that closes the loop — one non-sick body is
        an igniter under the goldfish unblocked convention. The stricter
        no-combat rows model a blocked-out board (Abolisher does NOT stop
        this either way — triggers aren't cast spells or activations)."""
        g = self.g
        if self.combat_ign and (self.prev_creatures >= 1 or future):
            return True
        if "Professor Dellian Fel" in self.bf:
            return True
        if "Cauldron Familiar" in self.bf and "Witch's Oven" in self.bf:
            return True
        if (self.bf & set(DEATH_IGNITERS)) and (self.bf & set(OUTLETS)) \
                and self.tokens >= 1:
            return True
        if "dign" in self.flags and self.body_death_ignites():
            return True
        # Food = "{2}, Sacrifice: gain 3 life" — Goose ETBs with one and makes
        # more; Oven turns any spare body into one. Eating it starts the loop.
        if "Gilded Goose" in self.bf and (future or g.avail >= 2):
            return True
        if "Witch's Oven" in self.bf and (
                self.tokens >= 1
                or ("dign" in self.flags and self.spare_bodies() >= 1)) \
                and (future or g.avail >= 2):
            return True
        payoffs = MAGECRAFT if "smog" in self.flags else {"Witherbloom Apprentice"}
        if self.bf & payoffs:
            if future or self.cast_is_this_turn:
                return True
            for nm, c in CHEAP_IS.items():
                cost = max(0, c - self.aff(max(0, c - 1)))
                if g.has(nm) and g.avail >= cost:
                    return True
        if not future and self.entered.get("Cauldron Familiar") == self._T:
            return True
        return False

    def spare_bodies(self):
        """Nontoken creatures that are NOT a loop half (safe to sacrifice;
        includes the commander, dorks, the payoffs and Viscera Seer)."""
        return self.bodies - len(self.bf & LOOP_CREATURES)

    def body_death_ignites(self):
        """dign fix (2026-12-06): a death payoff + sac outlet ignites off ANY
        spare body, not only a token (the base rule's tokens >= 1 was
        pessimistic). Oracle 2026-12-06: Viscera Seer / Ashnod's / Phyrexian
        Altar / Witch's Oven "Sacrifice a creature" (can be the payoff or the
        Seer itself); Warren Soultrader sacrifices ANOTHER creature;
        Zulaport ("this creature or another creature you control dies") and
        Blood Artist ("this creature or another creature dies") trigger on
        their own death; Marionette Apprentice only on ANOTHER creature."""
        payoffs = self.bf & set(DEATH_IGNITERS)
        outlets = self.bf & set(OUTLETS)
        if not payoffs or not outlets:
            return False
        spare = self.spare_bodies()
        any_outlet = outlets - {"Warren Soultrader"}
        if payoffs & SELF_DEATH_PAYOFFS:
            # sac the payoff to an any-creature outlet; Soultrader needs
            # itself + another spare body (the payoff)
            return spare >= (1 if any_outlet else 2)
        # Marionette only: needs another body to die; via Soultrader, a
        # third body (neither Soultrader nor Marionette)
        return spare >= (2 if any_outlet else 3)

    # ---- casting helpers ----
    def ritual_boost(self, needed):
        """Pop held rituals to cover a shortfall on a kill-relevant cast."""
        while self.g.avail < needed and self.rituals_held:
            nm = self.rituals_held.pop()
            if nm == "Dark Ritual":
                self.g.add_mana(2)
            else:  # Cabal Ritual
                self.g.add_mana(3 if self.is_in_yard >= 7 else 1)
            self.cast_is_this_turn = True
            self.is_in_yard += 1

    def deploy(self, nm, cost, body=False):
        self.ritual_boost(cost)
        if not self.g.cast(nm, cost):
            return False
        self.bf.add(nm)
        self.entered[nm] = self._T
        if body:
            self.bodies += 1
        return True

    def fetch_for(self, slot):
        """Name worth tutoring for the given missing slot."""
        g = self.g
        have = set(self.pending_top) if "tfix" in self.flags else set()
        if slot == "smog":
            return None if g.has("Chain of Smog") or "Chain of Smog" in have \
                else "Chain of Smog"
        if slot == "payoff":
            if self.bf & MAGECRAFT or have & MAGECRAFT \
                    or any(g.has(n) for n in MAGECRAFT):
                return None
            return "Witherbloom Apprentice"
        if slot == "blood":
            if g.has("Exquisite Blood") or g.has("Bloodthirsty Conqueror") \
                    or have & set(BLOOD_HALF):
                return None
            if "tfix" in self.flags and any(g.has(n) for n in CREATURE_TUTORS):
                return "Bloodthirsty Conqueror"
            return "Exquisite Blood"
        if slot == "vito":
            for nm in VITO_HALF:
                if g.has(nm) or nm in have:
                    return None
            return "Vito, Thorn of the Dusk Rose"
        for nm in ("Witherbloom Apprentice", "Cauldron Familiar",
                   "Professor Dellian Fel"):
            if self.g.has(nm):
                return None
        return "Witherbloom Apprentice"

    # ---- one turn ----
    def turn(self, T):
        self._T = T
        g = self.g
        self.cast_is_this_turn = False
        self.dork_out += self.dork_new
        self.dork_new = 0
        self.tokens += self.token_rate
        played = g.begin_turn(T)
        if played == "Khalni Garden":
            self.tokens += 1
        if played == "Dryad Arbor":
            self.bodies += 1
        g.add_mana(self.dork_out)
        self.ext_mana(T)
        g.deploy_rocks()
        if "Necropotence" in self.bf and self.entered["Necropotence"] < T:
            g.draw(3)
        # Vampiric pending arrives
        for nm in self.pending_top:
            g.fetch(nm)
        self.pending_top = []
        # bank rituals from hand (held until a cast needs them)
        for r in ("Dark Ritual", "Cabal Ritual"):
            while g.has(r):
                g.hand.pop(g.in_hand(r))
                self.rituals_held.append(r)
        # Razaketh chains: 2 life + a token per fetch
        if "Razaketh, the Foulblooded" in self.bf:
            for slot in self.missing():
                tgt = self.fetch_for(slot)
                if tgt and self.tokens >= 1 and self.life > 8:
                    if g.fetch(tgt):
                        self.tokens -= 1
                        self.life -= 2

        progress = True
        while progress:
            progress = False
            if self.try_smog():
                return
            # 1. combo halves from hand
            for nm, c in list(BLOOD_HALF.items()) + list(VITO_HALF.items()):
                if nm not in self.bf and g.has(nm) and not (
                        self.bf & set(BLOOD_HALF) and nm in BLOOD_HALF) and not (
                        self.bf & set(VITO_HALF) and nm in VITO_HALF) \
                        and self.may_expose(nm):
                    self.ritual_boost(c)
                    if g.avail >= c and self.deploy(
                            nm, c, body=nm != "Exquisite Blood" and nm != "Sanguine Bond"):
                        progress = True
            # 2. igniters
            if "igniter" in self.missing() or not self.igniter_live(future=True):
                for nm, c in [("Witherbloom Apprentice", 2),
                              ("Cauldron Familiar", 1), ("Witch's Oven", 1),
                              ("Professor Dellian Fel", 4)] + \
                             list(DEATH_IGNITERS.items()):
                    if nm not in self.bf and g.has(nm) and g.avail >= c:
                        self.deploy(nm, c, body=nm in ("Witherbloom Apprentice",
                                                       "Cauldron Familiar",
                                                       *DEATH_IGNITERS))
                        progress = True
                        break
            # 2a. (dign) a death payoff with no outlet: put the cheapest sac
            #     outlet down (the base model never cast Seer/Altars/Soultrader)
            if "dign" in self.flags and (self.bf & set(DEATH_IGNITERS)) \
                    and not (self.bf & set(OUTLETS)):
                for nm, c in sorted(OUTLETS.items(), key=lambda kv: kv[1]):
                    if g.has(nm) and g.avail >= c:
                        self.deploy(nm, c, body=nm in OUTLET_BODIES)
                        progress = True
                        break
            # 2b. (smog) magecraft payoffs are ordinary deploys, not igniters
            #     — only when Chain is in hand (else she waits behind dorks)
            if "smog" in self.flags and not (self.bf & MAGECRAFT) \
                    and g.has("Chain of Smog"):
                for nm, c in (("Witherbloom Apprentice", 2), ("Professor Onyx", 6)):
                    if g.has(nm) and g.avail >= c:
                        self.deploy(nm, c, body=nm == "Witherbloom Apprentice")
                        progress = True
                        break
            # 3a. external-list candidates (inert unless the card is in hand)
            if self.ext_turn():
                progress = True
            # 3. tutors -> highest missing slot
            for slot in self.tutor_slots():
                tgt = self.fetch_for(slot)
                if tgt and self.cast_any_tutor(tgt):
                    progress = True
                    break
                if "tfix" not in self.flags:
                    break
            # 4. commander
            if not self.commander:
                # {6}{B}{G}: affinity shrinks the generic part, commander
                # tax (wb_wipe_lab; 0 here) adds to it. Same as max(2, 8-n).
                c = 2 + max(0, 6 + self.cmd_tax - self.creatures)
                # cmdr fix: she is cast from the COMMAND ZONE (pay), never
                # from hand — the pre-2026-12-06 g.cast() never found her, so
                # she resolved in 0 of 3000 probe games (all affinity dead).
                if (g.pay(c) if "cmdr" in self.flags
                        else g.cast("Witherbloom, the Balancer", c)):
                    self.commander = True
                    self.bodies += 1
                    progress = True
            # 5. engines: Necropotence, Razaketh, outlets, token makers, dorks
            if "Necropotence" not in self.bf and g.has("Necropotence") \
                    and g.avail >= 3:
                self.deploy("Necropotence", 3)
                progress = True
            for nm, (c, rate, burst) in TOKEN_MAKERS.items():
                if nm not in self.bf and g.has(nm) and g.avail >= c:
                    self.deploy(nm, c, body=nm in ("Tendershoot Dryad",
                                                   "Hornet Queen"))
                    self.token_rate += rate
                    self.tokens += burst
                    progress = True
            for nm, c in EXT_BODIES.items():
                if nm not in self.bf and g.has(nm) and g.avail >= c:
                    self.deploy(nm, c, body=True)
                    if nm == "Priest of Titania":
                        self.elves += 1
                    progress = True
            for nm in list(DORKS) + ["Gilded Goose"]:
                if g.has(nm) and g.avail >= 1:
                    g.cast(nm, 1)
                    self.bodies += 1
                    self.elves += nm in ELVES
                    if nm != "Gilded Goose":
                        self.dork_new += 1
                    progress = True
            if "Razaketh, the Foulblooded" not in self.bf \
                    and g.has("Razaketh, the Foulblooded") and g.avail >= 8:
                self.deploy("Razaketh, the Foulblooded", 8, body=True)
                progress = True
            if "smog" in self.flags and "Witherbloom Apprentice" not in self.bf \
                    and g.has("Witherbloom Apprentice") and g.avail >= 2:
                self.deploy("Witherbloom Apprentice", 2, body=True)
                progress = True
            if "aff" in self.flags and "Phyrexian Altar" not in self.bf \
                    and g.has("Phyrexian Altar") and g.has("Lab Rats") \
                    and g.avail >= 3:
                self.deploy("Phyrexian Altar", 3)
                progress = True

        if self.try_smog() or self.try_affinity():
            return
        # win check
        if self._loop_live():
            self._mark("loop")
            self.tbl.kill_all(T)
        self.prev_creatures = self.creatures

    def _loop_live(self):
        return bool((self.bf & set(BLOOD_HALF)) and (self.bf & set(VITO_HALF))
                    and self.igniter_live())

    def _mark(self, line):
        """Record which infinite closed the game. Chain of Smog and the
        affinity loops are checked before the lifeloop, so loop_also says
        whether the loop would have killed that turn anyway."""
        self.kill_line = line
        self.loop_also = line == "loop" or self._loop_live()

    # ---- external-list candidates (mode ext) ----
    def _active(self, nm, T):
        return nm in self.bf and self.entered.get(nm, T) < T

    def ext_mana(self, T):
        g = self.g
        priest = self._active("Priest of Titania", T)
        tappers = self.dork_out + priest
        if priest:
            g.add_mana(self.elves)
        if self._active("Enduring Vitality", T):
            extra = max(0, self.prev_creatures - tappers)
            g.add_mana(extra)
            tappers += extra
        if self._active("Badgermole Cub", T):
            g.add_mana(tappers)

    def ext_turn(self):
        """Tooth and Nail / Behold the Beyond / Stinging Study. True if cast."""
        g = self.g
        need_b = not (self.bf & set(BLOOD_HALF))
        need_v = not (self.bf & set(VITO_HALF))
        lib = {g.deck[i][0] for i in range(g.ptr, len(g.deck))}
        if g.has("Tooth and Nail") and (need_b or need_v):
            picks = []
            if need_b and ("Bloodthirsty Conqueror" in lib
                           or g.has("Bloodthirsty Conqueror")):
                picks.append("Bloodthirsty Conqueror")
            if need_v:
                v = next((n for n in ("Vito, Thorn of the Dusk Rose",
                                      "Enduring Tenacity", "Defiant Bloodlord")
                          if n in lib or g.has(n)), None)
                if v:
                    picks.append(v)
            cost = max(2, 9 - self.aff(7))
            if picks and len(picks) == need_b + need_v:
                self.ritual_boost(cost)
                if g.cast("Tooth and Nail", cost):
                    self._note_is()
                    for n in picks:
                        if not g.has(n):
                            g.fetch(n)
                        g.hand.pop(g.in_hand(n))
                        self.bf.add(n)
                        self.entered[n] = self._T
                        self.bodies += 1
                    return True
        pieces = set(BLOOD_HALF) | set(VITO_HALF) | {"Chain of Smog"}
        if g.has("Behold the Beyond") and (need_b or need_v) \
                and not any(g.has(n) for n in pieces):
            cost = max(2, 7 - self.aff(5))
            self.ritual_boost(cost)
            if g.cast("Behold the Beyond", cost):
                self._note_is()
                g.yard.extend(g.hand)
                g.hand = []
                got = 0
                for slot in ("blood", "vito", "smog", "payoff"):
                    tgt = self.fetch_for(slot)
                    if tgt and got < 3 and g.fetch(tgt):
                        got += 1
                return True
        if g.has("Stinging Study") and (need_b or need_v) and self.life > 16:
            cost = max(1, 5 - self.aff(4))
            if g.avail >= cost and g.cast("Stinging Study", cost):
                self._note_is()
                g.draw(8)
                self.life -= 8
                return True
        return False

    # ---- refit lines ----
    def tutor_slots(self):
        """Slots to tutor for, best first. Base policy: the loop's missing
        slots (only the first is ever tried without tfix). With smog, the
        package strictly fewer pieces away goes first; ties -> the loop, which
        has 2 blood x 4 vito natural outs vs smog's single Chain)."""
        loop = self.missing()
        if "smog" not in self.flags:
            return loop
        smog = [s for s in ("smog", "payoff") if self.fetch_for(s)]
        if "Chain of Smog" not in self.g.hand and not any(
                self.g.deck[i][0] == "Chain of Smog"
                for i in range(self.g.ptr, len(self.g.deck))) \
                and "Chain of Smog" not in self.pending_top:
            return loop                       # Chain already spent/gone
        loop_away = sum(1 for s in loop if s != "igniter" and self.fetch_for(s))
        return smog + loop if len(smog) < loop_away else loop + smog

    def try_smog(self):
        """Chain of Smog on yourself + a magecraft payoff: copy forever."""
        if "smog" not in self.flags or not (self.bf & MAGECRAFT) \
                or not self.g.has("Chain of Smog"):
            return False
        cost = max(1, 2 - self.aff(1))
        self.ritual_boost(cost)
        if self.g.cast("Chain of Smog", cost):
            self._mark("smog")
            self.tbl.kill_all(self._T)
            return True
        return False

    def try_affinity(self):
        """Line B: Witherbloom + >=4 creatures zeroes buyback generic."""
        if "aff" not in self.flags or not self.commander \
                or not (self.bf & MAGECRAFT) or self.creatures < 4:
            return False
        if self.g.has("Sprout Swarm"):        # convoke a green body for {G}
            self._mark("sprout")
            self.tbl.kill_all(self._T)
            return True
        if self.g.has("Lab Rats") and "Phyrexian Altar" in self.bf \
                and self.g.avail >= 1:
            self._mark("labrats")
            self.tbl.kill_all(self._T)
            return True
        return False

    def cast_any_tutor(self, tgt):
        g = self.g
        if not any(g.deck[i][0] == tgt for i in range(g.ptr, len(g.deck))):
            return False
        tgt_cmc = {**BLOOD_HALF, **VITO_HALF, "Chain of Smog": 2,
                   "Witherbloom Apprentice": 2}.get(tgt, 3)
        # creature tutors put it straight onto the battlefield
        if tgt in CREATURE_TARGETS and self.may_expose(tgt):
            for nm, base in (("Nature's Rhythm", 2), ("Finale of Devastation", 2)):
                cost = max(2, tgt_cmc + base - self.aff(tgt_cmc))
                if g.has(nm):
                    self.ritual_boost(cost)
                    if g.cast(nm, cost):
                        self.bf.add(tgt)
                        self.entered[tgt] = self._T
                        self.bodies += 1
                        self._note_is()
                        # remove fetched card from library
                        g.fetch(tgt) and g.hand.pop(g.in_hand(tgt))
                        return True
            if g.has("Eldritch Evolution") and (self.bodies or self.tokens):
                # sac a token (MV0, limit 2) only if no dork body (MV1, limit 3)
                lim = 3 if self.bodies else 2
                cost = max(2, 3 - self.aff(1))
                if tgt_cmc <= lim:
                    self.ritual_boost(cost)
                    if g.cast("Eldritch Evolution", cost):
                        if self.bodies:
                            self.bodies -= 1
                        else:
                            self.tokens -= 1
                        self.bf.add(tgt)
                        self.entered[tgt] = self._T
                        self.bodies += 1
                        self._note_is()
                        g.fetch(tgt) and g.hand.pop(g.in_hand(tgt))
                        return True
            if g.has("Chord of Calling"):
                cost = max(0, tgt_cmc + 3 - self.creatures)
                self.ritual_boost(cost)
                if g.cast("Chord of Calling", cost):
                    self.bf.add(tgt)
                    self.entered[tgt] = self._T
                    self.bodies += 1
                    self._note_is()
                    g.fetch(tgt) and g.hand.pop(g.in_hand(tgt))
                    return True
        # to-hand tutors
        opts = []
        if g.has("Demonic Tutor"):
            opts.append(("Demonic Tutor", max(1, 2 - self.aff(1)), False))
        if g.has("Dark Petition"):
            net = 2 if self.is_in_yard >= 2 else max(2, 5 - self.aff(3))
            opts.append(("Dark Petition", net, False))
        if g.has("Final Parting"):
            opts.append(("Final Parting", max(2, 5 - self.aff(3)), False))
        if g.has("Diabolic Tutor"):
            opts.append(("Diabolic Tutor", max(2, 4 - self.aff(2)), False))
        if g.has("Increasing Ambition"):
            opts.append(("Increasing Ambition", max(1, 5 - self.aff(4)), False))
        if g.has("Beseech the Queen") and tgt_cmc <= self.g.lands:
            opts.append(("Beseech the Queen",
                         min(3, max(0, 6 - self.aff(6))), False))
        if g.has("Diabolic Intent") and self.creatures >= 1:
            opts.append(("Diabolic Intent", max(1, 2 - self.aff(1)), True))
        if g.has("Vampiric Tutor"):
            opts.append(("Vampiric Tutor", 1, "top"))
        for nm, cost, sac in sorted(opts, key=lambda o: o[1]):
            self.ritual_boost(cost)
            if g.cast(nm, cost):
                self._note_is()
                if sac == "top":
                    self.pending_top.append(tgt)
                else:
                    if sac:
                        if self.tokens:
                            self.tokens -= 1
                        else:
                            self.bodies = max(0, self.bodies - 1)
                    g.fetch(tgt)
                return True
        return False

    def _note_is(self):
        self.cast_is_this_turn = True
        self.is_in_yard += 1


# All refit fixes are the CANONICAL model from 2026-12-06 (clock / gcswap and
# every downstream reader: deck_registry, pod_gauntlet). refit's "base" row
# passes flags=() to reproduce the old buggy T9 citation for comparison.
FIXES = ("tfix", "smog", "aff", "cmdr", "dign")


def goldfish(library, trials, rng, combat_ign=True, flags=FIXES, lines=None):
    out = []
    for _ in range(trials):
        tr = Trial(library, rng)
        tr.combat_ign = combat_ign
        tr.flags = set(flags)
        for T in range(1, TURNS + 1):
            tr.turn(T)
            if tr.tbl.done:
                break
        out.append((tr.tbl.decap, tr.tbl.table))
        if lines is not None:
            lines.append((tr.kill_line, tr.loop_also, tr.tbl.table))
    return out


def report(label, res):
    dec, tab = slc.cum(res, 0, SHOW), slc.cum(res, 1, SHOW)
    print(slc.row(f"{label} decap (cum %)", dec, SHOW))
    print(slc.row(f"{label} table (cum %)", tab, SHOW))
    print(f"    median decap {slc.median(res, 0)} / table {slc.median(res, 1)}")


def mode_clock(index, aliases, trials):
    print("=" * 72)
    print("CLOCK — Zero-Sum Game baseline goldfish "
          f"({trials} trials, seed {SEED})")
    print("=" * 72)
    rng = random.Random(SEED)
    library, commander = slc.load_parsed(DECK, index, aliases)
    print(f"  library {len(library)} + commander "
          f"{commander or '?'}")
    print("  turns:".ljust(44) + "".join(f"{t:6d}" for t in SHOW))
    report("combo kill", goldfish(library, trials, rng))
    rng2 = random.Random(SEED + 1)
    report("no-combat ignition", goldfish(library, trials, rng2,
                                          combat_ign=False))


def mode_gcswap(index, aliases, trials):
    print("=" * 72)
    print("GCSWAP — 3rd GC as fast mana: -Demonic Tutor +Mana Vault")
    print("=" * 72)
    rng = random.Random(SEED)
    library, _ = slc.load_parsed(DECK, index, aliases, warn=False)
    lib = slc.build_lib(library, index, ["Demonic Tutor"], ["Mana Vault"])
    print("  turns:".ljust(44) + "".join(f"{t:6d}" for t in SHOW))
    report("gcswap kill", goldfish(lib, trials, rng))


def mode_avail(index, aliases, trials):
    print("=" * 72)
    print("AVAIL — combo-half availability cross-check vs 2026-06-07 model")
    print("=" * 72)
    rng = random.Random(SEED)
    library, _ = slc.load_parsed(DECK, index, aliases, warn=False)
    groups = [list(BLOOD_HALF), list(VITO_HALF)]
    tutors = ["Demonic Tutor", "Vampiric Tutor", "Beseech the Queen",
              "Increasing Ambition", "Dark Petition", "Diabolic Intent",
              "Chord of Calling", "Finale of Devastation", "Nature's Rhythm",
              "Razaketh, the Foulblooded"]
    drawn, with_t = slc.simulate_groups(library, groups, tutors,
                                        trials, rng, TURNS)
    show = {t: drawn[t] for t in SHOW}
    showt = {t: with_t[t] for t in SHOW}
    print("  turns:".ljust(44) + "".join(f"{t:6d}" for t in SHOW))
    print(slc.row("both halves drawn (%)", show, SHOW))
    print(slc.row("both halves +tutor wildcards (%)", showt, SHOW))


REFIT_ROWS = [("base (cited T9)", ()),
              ("+tfix", ("tfix",)),
              ("+tfix +smog", ("tfix", "smog")),
              ("+tfix +smog +aff", ("tfix", "smog", "aff")),
              ("+cmdr", ("tfix", "smog", "aff", "cmdr")),
              ("+dign (all fixes)", ("tfix", "smog", "aff", "cmdr", "dign"))]


def mode_refit(index, aliases, trials):
    print("=" * 72)
    print("REFIT — fidelity fixes, cumulative, paired seed "
          f"({trials} trials, seed {SEED})")
    print("=" * 72)
    library, _ = slc.load_parsed(DECK, index, aliases, warn=False)
    for combat in (True, False):
        print(f"\n  {'attack ignition' if combat else 'NO combat ignition'}")
        print("  turns:".ljust(44) + "".join(f"{t:6d}" for t in SHOW))
        for label, flags in REFIT_ROWS:
            res = goldfish(library, trials, random.Random(SEED + (not combat)),
                           combat_ign=combat, flags=flags)
            print(slc.row(f"{label} (cum %)", slc.cum(res, 1, SHOW), SHOW))
            print(f"    median {slc.median(res, 1)}")


# 2026-12-06: Tooth and Nail (the best single; owned & free) was APPLIED
# (-Springheart Nantuko -> zero-sum-game-20261206.txt), so the base row already
# has it. The rows below price the remaining buys
# (proposals/Zero_Sum_Game_Tutor_Package_2026-12-06.md).
EXT_CUT = "Corpse Dance"   # buyback recursion, lab-dead: a neutral slot
EXT_SINGLES = ["Stinging Study", "Behold the Beyond",
               "Final Parting", "Diabolic Tutor", "Eldritch Evolution",
               "Enduring Vitality", "Badgermole Cub", "Priest of Titania"]


def ext_rows(index, library, trials, rows):
    print("  turns:".ljust(44) + "".join(f"{t:6d}" for t in SHOW))
    for label, cuts, adds in rows:
        lib = slc.build_lib(library, index, cuts, adds) if adds else library
        res = goldfish(lib, trials, random.Random(SEED))
        print(slc.row(f"{label} (cum %)", slc.cum(res, 1, SHOW), SHOW))
        print(f"    median {slc.median(res, 1)}  never {slc.never_pct(res, 1, trials):.0f}%")


def mode_ext(index, aliases, trials, deck=None):
    print("=" * 72)
    print("EXT — creator's cEDH/budget Witherbloom cards, one-for-one vs "
          f"{EXT_CUT} ({trials} trials, seed {SEED}, paired)")
    print("=" * 72)
    library, _ = slc.load_parsed(deck or DECK, index, aliases, warn=False)
    rows = [("base (current list)", [], [])] + \
           [(f"+{a}", [EXT_CUT], [a]) for a in EXT_SINGLES]
    ext_rows(index, library, trials, rows)
    print("\n  PACKAGES (stacked; cuts in weakest-role order — Hornet Queen and "
          "Mirkwood Bats are igniter/fodder, so those cuts cost something)")
    ext_rows(index, library, trials, [
        (f"P{i + 1} " + "+".join(a.split()[0] for a in adds), EXT_PKG_CUTS[:len(adds)], adds)
        for i, adds in enumerate(EXT_PACKAGES)])


EXT_PKG_CUTS = ["Corpse Dance", "Hornet Queen", "Mirkwood Bats"]
EXT_PACKAGES = [["Diabolic Tutor", "Final Parting"],
                ["Diabolic Tutor", "Final Parting", "Behold the Beyond"],  # the proposal
                ["Diabolic Tutor", "Final Parting", "Stinging Study"]]


LINE_NAMES = {"loop": "Exquisite Blood lifeloop",
              "smog": "Chain of Smog + magecraft payoff",
              "sprout": "Sprout Swarm affinity loop",
              "labrats": "Lab Rats + Phyrexian Altar"}


def mode_lines(index, aliases, trials):
    """Which infinite closes each game, open board and blocked-out board."""
    print("=" * 72)
    print(f"LINES - which infinite kills ({trials} trials, seed {SEED})")
    print("=" * 72)
    library, _ = slc.load_parsed(DECK, index, aliases)
    for label, seed, comb in (("open board (an attack may start the loop)",
                               SEED, True),
                              ("blocked-out board (no attack connects)",
                               SEED + 1, False)):
        lines = []
        goldfish(library, trials, random.Random(seed), combat_ign=comb,
                 lines=lines)
        kills = [ln for ln in lines if ln[0]]
        n = len(kills)
        print(f"  {label}: {n / trials:.0%} of games killed by T{TURNS}")
        for key, name in LINE_NAMES.items():
            k = [ln for ln in kills if ln[0] == key]
            if not k:
                continue
            note = ""
            if key != "loop":
                solo = sum(1 for ln in k if not ln[1])
                note = f"   (loop not also live: {solo / n:.1%} of kills)"
            print(f"    {name:<36}{len(k) / n:6.1%} of kills{note}")
        for T in (6, 7, 8):
            only = sum(1 for ln in kills if ln[2] and ln[2] <= T
                       and ln[0] != "loop" and not ln[1])
            print(f"    by T{T}: games only a non-loop infinite won "
                  f"= {only / trials:.1%}")


if __name__ == "__main__":
    slc.run_cli(__doc__, {"clock": mode_clock, "gcswap": mode_gcswap,
                          "avail": mode_avail, "refit": mode_refit,
                          "ext": mode_ext, "lines": mode_lines})

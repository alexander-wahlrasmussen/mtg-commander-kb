#!/usr/bin/env python3
"""ct_speed_lab.py — The Calamity Tax (Glarb, Calamity's Augur) kill-turn lab.

The missing piece of proposals/Calamity_Tax_Speed_Curve_Analysis.md (2026-06-08):
that analysis measured finisher AVAILABILITY and showed the kill is mana-gated,
but the Summary's "T7-9 goldfish" was only corroborated, never goldfished
(status ◐ in proposals/Framework_Clock_Gap_2026-06-09.md). This lab runs the
actual kill-turn Monte Carlo for three variants:

  V1  archived list         archive/old_decklists/calamity-tax-20260405-061741.txt
  V2  31-May oppression     -Savvy Trader -Flash Photography -Druid of
                            Purification -High Fae Trickster -Starfield
                            Vocalist  +Exsanguinate +Sheoldred +Mystic Remora
                            +Bloom Tender +Carpet of Flowers
  V4  reanimator lean       same five cuts + -Mirrorform; +Exsanguinate
                            +The Scarab God +Final Parting +Jarad +Lord of
                            Extinction +Victimize
                            (proposals/Calamity_Tax_Reanimator_Pivot.md —
                            claims the fast line lands "~T5-6")

Built on scripts/speed_lab_core.py (first lab on the shared harness). Goldfish
clock, 3 opponents @ 40, sorcery speed. Kill lines modelled:

  X-DRAIN  Torment of Hailfire / Exsanguinate. Goldfish dummies hold no
           permanents and no cards, so Torment is forced 3-life-per-iteration
           (ceiling — real opponents dodge with chaff; text verified).
           Lethal-only casting unless both X-drains are held (then the spare
           chips at X>=5). Mana engine: lands + Sol Ring + ramp spells
           (Farseek/Nature's Lore/Three Visits +1 land, Skyshroud Claim +2,
           Hour of Promise +2 with Coffers+Urborg fetch priority, Tempt with
           Discovery +1 any land), Azusa/Exploration/Oracle extra drops,
           Lotus Cobra/Nissa landfall mana, Cabal Coffers+Urborg = lands-2
           extra black each turn, Glarb top-of-library land plays and MV>=4
           casts, Sylvan Library +1 card/turn. V2 adds Bloom Tender (3 mana
           with Glarb out per Vivid, else 1) and Carpet of Flowers (+2/turn —
           POD-META assumption: the matchup matrix pod is islands-heavy;
           strict goldfish would be 0).

  COPY     kicked Rite of Replication (9) / Doppelgang (X=2, 8) on a board
           death-drainer. On Gray Merchant: 5 token ETBs, each draining
           devotion-to-black counted AFTER all five enter (+10 pips) — the
           ~60-per-opponent table kill. On Kokusho (legendary): 5 tokens die
           to the legend rule = 25/opponent. On Archon: 5 ETBs x 3 to one
           target. Devotion counts only modelled permanents' B pips
           (conservative).

  REANIM   Glarb's {T}: Surveil 2 bins fat targets (the only V1/V2 enabler);
           V4 adds Final Parting (bin Gray/Kokusho AND fetch Reanimate/Rite),
           Victimize (sac fodder, return 2 fats tapped — ETBs still fire),
           The Scarab God (upkeep drain = Zombies; {2}{U}{B}: eternalize a
           binned Gray as a 4/4 Zombie — ETB drain fires, mana cost copied).
           Agadeem's Awakening mass-reanimates distinct MVs. Reanimate {B}.

  JARAD    V4: Jarad + Lord of Extinction; {1}{B}{G} sac Lord = each opponent
           loses Lord's power = cards in OUR graveyard only (goldfish dummies
           have empty yards — conservative, real tables 2-3x bigger).

  COMBAT   all modelled creatures attack the focused opponent from their
           second turn (Glarb stays back to surveil); Archon adds its attack
           trigger. Unblocked throughout — pure ceiling.

HEURISTIC, NOT a rules engine. Not modelled (all real, all small or
goldfish-dead): Seedborn Muse (kill is sorcery-speed), counterspell suite,
Meathook/Toxic/Culling sweepers, Mystic Remora draws (opponents cast nothing
in goldfish — the point of the V2 comparison), Sheoldred's drain-on-their-draw,
Noxious Revival, Timeless Witness, Mirrorform/Flash Photography copies,
Valley Floodcaller, V.A.T.S. Trust curve shapes and variant deltas.

Card text verified via card_lookup.py 2026-06-10: Glarb, Torment, Exsanguinate,
Rite of Replication, Doppelgang, Kokusho, Gray Merchant, Archon of Cruelty,
Reanimate, Agadeem's Awakening, Final Parting, Victimize, Jarad, Lord of
Extinction, The Scarab God, Cabal Coffers, Urborg, Bloom Tender, Sheoldred,
Carpet of Flowers, Mystic Remora, ramp suite, GSZ/Chord/Finale, sweepers.

Writeup: proposals/Calamity_Tax_Kill_Turn_Lab_2026-06-10.md
Data: collection/oracle-cards.json (refresh via update_scryfall_data.py)
"""
import importlib.util
import random
from pathlib import Path

_spec = importlib.util.spec_from_file_location(
    "speed_lab_core", Path(__file__).parent / "speed_lab_core.py")
core = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(core)
ds = core.ds

ROOT = Path(__file__).parent.parent
# V1 is archived (deck re-roled 2026-06-15); this lab keeps the historical V1-V4 bake-off.
# The DEPLOYED list's clock (grind-fortress + anti-dragon pkg) is harvested separately into
# analysis/pod_gauntlet_clocks.json — see analysis/Calamity_Tax_vs_Ur_Dragon_2026-06-15.md.
DECK = ROOT / "archive" / "old_decklists" / "calamity-tax-20260405-061741.txt"
# The grind list as deployed 2026-06-23 (-Lier +Aesi), archived since the 2026-07-01 combo rebuild;
# the current list's clock is glarb_inevitable_lab.py. mode_gary / frontload / landramp A/B THIS list. mode_croak reproduces the
# Lier loan-out A/B against the pre-swap baseline (Lier still in, now archived).
CROAK_DECK = ROOT / "archive" / "old_decklists" / "croak-and-dagger-20260623-215731.txt"
CROAK_BASE_LIER = ROOT / "archive" / "old_decklists" / "croak-and-dagger-20260623.txt"
SEED = 12345
TURNS = 14
SHOW = [4, 5, 6, 7, 8, 9, 10, 12, 14]

V2_OUT = ["Savvy Trader", "Flash Photography", "Druid of Purification",
          "High Fae Trickster", "Starfield Vocalist"]
V2_IN = ["Exsanguinate", "Sheoldred, the Apocalypse", "Mystic Remora",
         "Bloom Tender", "Carpet of Flowers"]
V4_OUT = V2_OUT + ["Mirrorform"]
V4_IN = ["Exsanguinate", "The Scarab God", "Final Parting",
         "Jarad, Golgari Lich Lord", "Lord of Extinction", "Victimize"]
# V3 = 06-01 Witherbloom/Dellian build (The_Calamity_Tax_Swaps_2026-06-01.md):
# the 31-May oppression cuts + Archon, adding Witherbloom (affinity = generic-cost
# relief on the mana-gated X-drains) + Dellian Fel (0-loyalty draw). Carpet dropped.
V3_OUT = V2_OUT + ["Archon of Cruelty"]
V3_IN = ["Exsanguinate", "Sheoldred, the Apocalypse", "Mystic Remora",
         "Bloom Tender", "Witherbloom, the Balancer", "Professor Dellian Fel"]
WITHER = "Witherbloom, the Balancer"
DELLIAN = "Professor Dellian Fel"
# Hybrid (combo) build for the unified comparison: a Thoracle finish on the Glarb shell.
HYBRID_DECK = ROOT / "decks" / "considering" / "glarb-hybrid-final-20260613.txt"
HYBRID_B3_DECK = ROOT / "decks" / "considering" / "glarb-hybrid-b3-20260613.txt"  # <=3 GC trim
COMBO_ENABLERS = ["Demonic Consultation", "Tainted Pact"]
COMBO_FINISH = ["Thassa's Oracle", "Jace, Wielder of Mysteries"]
COMBO_PIECES = set(COMBO_ENABLERS + COMBO_FINISH)
VAMPIRIC = "Vampiric Tutor"

# ---- card names ------------------------------------------------------------
TORMENT = "Torment of Hailfire"
EXSANG = "Exsanguinate"
RITE = "Rite of Replication"
DOPPEL = "Doppelgang"
GRAY = "Gray Merchant of Asphodel"
KOKUSHO = "Kokusho, the Evening Star"
ARCHON = "Archon of Cruelty"
REANIMATE = "Reanimate"
AGADEEM = "Agadeem's Awakening"
PARTING = "Final Parting"
VICTIMIZE = "Victimize"
JARAD = "Jarad, Golgari Lich Lord"
LORD = "Lord of Extinction"
SCARAB = "The Scarab God"
COFFERS = "Cabal Coffers"
URBORG = "Urborg, Tomb of Yawgmoth"
DEMONIC = "Demonic Tutor"
SYLVAN = "Sylvan Library"
TENDER = "Bloom Tender"
CARPET = "Carpet of Flowers"
# --- Lier-replacement candidates (mode_croak, 2026-06-23) -------------------
LIER = "Lier, Disciple of the Drowned"
AESI = "Aesi, Tyrant of Gyre Strait"        # extra land drop + draw/land
TATYOVA = "Tatyova, Benthic Druid"          # draw/land (+life, goldfish-dead)
SAVVY = "Savvy Trader"                       # spells from top cost {1} less
MIRROR = "Mirrorform"                        # instant: all nonlands -> copy of target
WAN = "Wan Shi Tong, Librarian"             # ETB draw X/2 (opp-search draw goldfish-dead)

ROCKS = {"Sol Ring": (1, 2)}
# Front-loaded-ramp counterfactual (mode_frontload, 2026-06-24). Cheap repeatable
# ramp that comes online in the opening turns — the lever the BDD --need heuristic
# flagged as MISSING (deck draws ramp early but only ~30% castable by T3 because the
# suite is 4-6 MV land-tutors). Card text + cmc verified via card_lookup 2026-06-24:
# Birds {G} cmc1 (already IN the deck but unmodelled as mana = a faithfulness gap);
# all four rocks are {2} cmc2, untapped, BUG-castable (Talisman of Dominance is UB).
# Modelled (name -> (cost, mana_output)) like Sol Ring: drawn naturally, deployed
# cheapest-first when affordable. Caveat: the rock model taps same-turn-as-cast — exact
# for rocks, ~1-turn optimistic for Birds (summoning sickness), so Birds is a slight ceiling.
BIRDS = "Birds of Paradise"
FAST_ROCKS = {"Arcane Signet": (2, 1), "Fellwar Stone": (2, 1),
              "Mind Stone": (2, 1), "Talisman of Dominance": (2, 1)}
# The deck's top-end MODELLED ramp — the fairly-costed cut for the realistic swap row.
# These four are the only expensive ramp the lab already models faithfully (so removing
# them is honestly priced); cutting Hour+Tempt also strips BOTH Coffers fetchers, which
# is the real cost of front-loading — making that row a LOWER bound (pure-addition = upper).
FRONT_OUT = ["Hour of Promise", "Skyshroud Claim", "Tempt with Discovery",
             "Oracle of Mul Daya"]
RAMP1 = {"Farseek": 2, "Nature's Lore": 2, "Three Visits": 2}   # +1 land
RAMP2 = {"Skyshroud Claim": 4}                                  # +2 lands
EXTRA_DROP = {"Azusa, Lost but Seeking": (3, 2), "Exploration": (1, 1),
              "Oracle of Mul Daya": (4, 1)}                     # (cost, drops)
LANDFALL = {"Lotus Cobra": 2, "Nissa, Resurgent Animist": 3}    # +1/land
FATS = {GRAY: 5, KOKUSHO: 6, ARCHON: 8}                          # name -> MV
# B-pips of modelled permanents (devotion for Gray's drain)
PIPS = {GRAY: 2, KOKUSHO: 2, ARCHON: 2, "Sheoldred, the Apocalypse": 2,
        JARAD: 2, LORD: 1, SCARAB: 1, "Glarb, Calamity's Augur": 1}
POWER = {GRAY: 2, KOKUSHO: 5, ARCHON: 6, "Sheoldred, the Apocalypse": 4,
         SCARAB: 5, "Lotus Cobra": 2, "Nissa, Resurgent Animist": 3,
         TENDER: 1, "Azusa, Lost but Seeking": 1, "Oracle of Mul Daya": 2}
CREATURE_TUTORS = {"Chord of Calling": 8, "Finale of Devastation": 7}  # -> Gray


def kill_turns(library, rng, v4=False, wither=False, dig=0, combo=False, cand=None,
               rocks=None, land_ramp=None, lr_basics=None):
    """One trial. Returns (decap, table, via). via in
    {'xdrain','copy','mirror','jarad','drain','combat',None}.

    `rocks` overrides the modelled mana-rock set (default ROCKS = Sol Ring only).
    mode_frontload passes an extended dict to model Birds + cheap signets/talismans
    as faithful drawn-and-deployed sources (the front-loaded-ramp counterfactual).

    `land_ramp` (mode_landramp) is a list of (name, cost) ramp SORCERIES to model
    on top of the deck's already-modelled RAMP1/2 (Farseek/Nature's Lore/Three Visits/
    Skyshroud) — the Cultivate/Kodama's Reach counterfactual the user asked about.
    `lr_basics` controls the fetch constraint: None = CEILING (each cast = +1 land,
    ignores the basic-only restriction); an int = the basic-restricted REAL model —
    Cultivate/Kodama fetch BASIC lands only (card_lookup 2026-06-24), so a counter of
    basics-in-deck caps how much these spells can ever produce. The deployed list runs
    exactly ONE basic (Forest), so lr_basics=1 makes the pair worth +1 land TOTAL,
    once, then dead 3-mana sorceries. Generous: both found basics treated as in play
    (real timing puts the 2nd in hand tapped) — so even this OVER-states the lever.

    `cand` (mode_croak) swaps the Lier slot for a replacement engine, modelled
    CONSERVATIVELY: 'aesi' = +1 extra land drop AND draw 1/land entering;
    'tatyova' = draw 1/land (lifegain goldfish-dead); 'savvy' = +1 mana/turn once
    Glarb is out (proxy for the {1}-off-from-top discount — generous-but-bounded);
    'mirror' = a 6-mana Kokusho copy-death kill line (5 * (nonland perms - 1));
    'wan' = a 4-mana ETB that draws 1 (the opponent-search draw is goldfish-dead).

    `dig` adds N RAW DRAWS per turn once Glarb is out — a FICTIONAL upper-bound knob, NOT a
    model of Glarb. His look-at-top / play-from-top / surveil-2 are SELECTION (net-zero on
    card count) and are ALREADY modelled in the baseline (dig=0). Raw draw IS card advantage,
    so it DOES speed a mana+find-gated kill (~T13->T8) — but Glarb doesn't draw, so the honest
    clock is dig=0 (~T12-13). dig>0 measures what fictional draw would buy. (Corrected 2026-06-29:
    the old code passed dig=2/3 as 'realistic Glarb', overstating the Croak clock ~T13 -> ~T10.)"""
    g = core.Goldfish(library, rng, rocks=rocks or ROCKS)
    tb = core.Table()
    glarb = False
    coffers = urborg = False
    sylvan = carpet = False
    witherbloom = dellian = False
    lr_basics_left = lr_basics     # basics still fetchable by Cultivate/Kodama (mode_landramp)
    extra_drops = 0                # standing extra land drops
    landfall_mana = 0              # standing +mana per land entering
    landfall_draw = 0              # standing +cards per land entering (Aesi/Tatyova)
    cand_on = False                # the Lier-replacement candidate has resolved
    board = []                     # names of modelled permanents in play
    cast_turn = {}                 # name -> turn it entered
    zombies = 0                    # Scarab upkeep count (Gray + tokens)
    gray_tokens = 0
    chip_used = False
    lands_in_play_names = set()

    def devotion():
        return sum(PIPS.get(n, 0) for n in board) + 2 * gray_tokens

    def affinity():
        """Witherbloom: your I/S spells have affinity for creatures = generic cost
        reduced by creatures you control. Proxy = board creatures (excl. Exploration)."""
        if not witherbloom:
            return 0
        return sum(1 for n in board if n != "Exploration")

    def enter(nm, T):
        board.append(nm)
        cast_turn[nm] = T

    def gray_etb(k, T):
        """k Gray ETBs entering together (tokens already counted)."""
        tb.hit_all(k * devotion(), T)

    def land_entered(n=1):
        nonlocal landfall_mana
        g.lands += n
        g.add_mana(landfall_mana * n)
        if landfall_draw:
            g.draw(landfall_draw * n)

    for T in range(1, TURNS + 1):
        played = g.begin_turn(T)
        if played:
            lands_in_play_names.add(played)
            g.add_mana(landfall_mana)
            if landfall_draw:
                g.draw(landfall_draw)
        # Coffers + Urborg: one tap, lands-2 black (counted off begin-of-turn lands)
        if coffers and urborg:
            g.add_mana(max(0, g.lands - 2))
        if carpet:
            g.add_mana(2)          # pod-meta assumption, see module docstring
        if TENDER in board and cast_turn[TENDER] < T:
            g.add_mana(3 if glarb else 1)
        if cand == "savvy" and cand_on and glarb:
            g.add_mana(1)          # {1}-off-from-top proxy: ~1 top-cast/turn under Glarb
        if sylvan:
            g.draw(1)
        if dig and glarb:
            g.draw(dig)          # dig-sensitivity knob (extra Glarb filtering); see docstring
        # Scarab upkeep drain
        if SCARAB in board and cast_turn[SCARAB] < T and zombies:
            tb.hit_all(zombies, T)
            if tb.done:
                return tb.decap, tb.table, "drain"

        # extra land drops from hand
        for _ in range(extra_drops):
            extra = g.begin_turn.__self__  # noqa - readability: reuse pure-land pref
            li = next((i for i, (_, r) in enumerate(g.hand) if ds.is_pure_land(r)), None)
            if li is None:
                li = next((i for i, (_, r) in enumerate(g.hand) if ds.is_land(r)), None)
            if li is None:
                break
            lands_in_play_names.add(g.hand[li][0])
            g.hand.pop(li)
            land_entered()
            g.add_mana(1)          # entered untapped this turn

        g.deploy_rocks()

        # ---- Glarb: surveil 2 (bin fats / pull combo pieces), top-of-library velocity --
        if glarb:
            for _ in range(2):     # surveil 2
                if g.ptr < len(g.deck):
                    nm = g.deck[g.ptr][0]
                    if combo and nm in COMBO_PIECES:        # keep combo pieces -> hand
                        g.hand.append(g.deck[g.ptr]); g.ptr += 1
                    elif nm in FATS or (v4 and nm == LORD) or (wither and nm == WITHER):
                        g.yard.append(g.deck[g.ptr]); g.ptr += 1  # bin fat reanim targets
                    # non-fats stay on top (drawn normally)
                    else:
                        break
            moved = True
            while moved and g.ptr < len(g.deck):
                moved = False
                nm, rec = g.deck[g.ptr]
                if ds.is_pure_land(rec) and extra_drops == 0 and played is None:
                    g.ptr += 1
                    lands_in_play_names.add(nm)
                    land_entered(); g.add_mana(1)
                    played = nm
                    moved = True
                elif rec["cmc"] >= 4 and not ds.is_land(rec) and g.avail >= rec["cmc"]:
                    g.hand.append((nm, rec)); g.ptr += 1
                    moved = True

        # ---- ramp spells -----------------------------------------------------
        for nm, cost in RAMP1.items():
            if g.cast(nm, cost):
                land_entered()
        # ---- land-ramp SORCERIES counterfactual (Cultivate/Kodama's Reach) ---
        if land_ramp:
            for nm, cost in land_ramp:
                if g.cast(nm, cost):
                    if lr_basics_left is None:        # ceiling: ignore the basic-only limit
                        land_entered()
                    elif lr_basics_left > 0:          # real: fetch up to 2 basics, capped
                        got = min(2, lr_basics_left)
                        lr_basics_left -= got
                        land_entered(got)             # generous (2nd basic really goes to hand)
                    # else: no basics left -> a dead 3-mana sorcery (the deployed 1-Forest case)
        if g.cast("Skyshroud Claim", 4):
            land_entered(2)
        if g.cast("Hour of Promise", 5):     # fetch Coffers/Urborg first
            for want in (COFFERS, URBORG):
                if want not in lands_in_play_names and g.fetch(want):
                    i = g.in_hand(want)
                    g.hand.pop(i)
                    lands_in_play_names.add(want)
            land_entered(2)
        if g.cast("Tempt with Discovery", 4):
            for want in (COFFERS, URBORG, None):
                if want is None:
                    land_entered()
                    break
                if want not in lands_in_play_names and g.fetch(want):
                    i = g.in_hand(want)
                    g.hand.pop(i)
                    lands_in_play_names.add(want)
                    land_entered()
                    break
        coffers = COFFERS in lands_in_play_names
        urborg = URBORG in lands_in_play_names
        for nm, (cost, drops) in EXTRA_DROP.items():
            if nm not in board and g.cast(nm, cost):
                enter(nm, T)
                extra_drops += drops
        for nm, cost in LANDFALL.items():
            if nm not in board and g.cast(nm, cost):
                enter(nm, T)
                landfall_mana += 1

        # ---- commander / value ----------------------------------------------
        if not glarb and g.pay(3):
            glarb = True
            enter("Glarb, Calamity's Augur", T)
        if not sylvan and g.cast(SYLVAN, 2):
            sylvan = True
        if not carpet and g.cast(CARPET, 1):
            carpet = True
        if TENDER not in board and g.cast(TENDER, 2):
            enter(TENDER, T)
        # ---- Lier-replacement candidate (mode_croak) -------------------------
        if cand == "aesi" and not cand_on and g.cast(AESI, 6):
            enter(AESI, T); extra_drops += 1; landfall_draw += 1; cand_on = True
        elif cand == "tatyova" and not cand_on and g.cast(TATYOVA, 5):
            enter(TATYOVA, T); landfall_draw += 1; cand_on = True
        elif cand == "savvy" and not cand_on and g.cast(SAVVY, 4):
            enter(SAVVY, T); cand_on = True           # ETB GY-replay ignored (conservative)
        elif cand == "wan" and not cand_on and g.cast(WAN, 4):
            enter(WAN, T); cand_on = True; g.draw(1)   # X=2 ETB draws 1; opp-search draw goldfish-dead
        if g.cast("Sheoldred, the Apocalypse", 4):
            enter("Sheoldred, the Apocalypse", T)
        # ---- V3 Witherbloom / Dellian ----------------------------------------
        if wither:
            # Reanimate her cheaply if binned (the 06-01 "Reanimate T3-4" line),
            # else hardcast at 8 (Glarb top-casts MV4+ into hand).
            if not witherbloom and g.in_yard(WITHER) and g.has(REANIMATE) and g.avail >= 1:
                g.hand.pop(g.in_hand(REANIMATE)); g.avail -= 1
                g.take_yard(WITHER); enter(WITHER, T); witherbloom = True
            elif not witherbloom and g.cast(WITHER, 8):
                enter(WITHER, T); witherbloom = True
            if not dellian and g.cast(DELLIAN, 4):
                dellian = True
            if dellian:
                g.draw(1)        # 0: draw a card (lose 1 life — goldfish-free)

        # ---- Demonic Tutor decision (grind/reanimator) -----------------------
        if not combo and g.has(DEMONIC) and g.avail >= 2:
            want = None
            if GRAY in board and not g.has(RITE):
                want = RITE
            elif any(g.in_yard(f) for f in FATS) and not g.has(REANIMATE):
                want = REANIMATE
            elif not (g.has(TORMENT) or g.has(EXSANG)):
                want = TORMENT if any(nm == TORMENT for nm, _ in g.deck[g.ptr:]) else EXSANG
            if want and g.fetch(want):
                g.hand.pop(g.in_hand(DEMONIC))
                g.avail -= 2

        # ---- combo (hybrid): tutor the missing piece, then check the Thoracle kill --
        if combo:
            have_e = any(g.has(e) for e in COMBO_ENABLERS)
            have_f = any(g.has(f) for f in COMBO_FINISH)
            need = "Demonic Consultation" if not have_e else ("Thassa's Oracle" if not have_f else None)
            if need:
                done = False
                for tut, cost in ((DEMONIC, 2), (VAMPIRIC, 1)):
                    if g.has(tut) and g.avail >= cost and g.fetch(need):
                        g.hand.pop(g.in_hand(tut)); g.avail -= cost; done = True
                        break
                if not done and need == "Thassa's Oracle":   # creature tutors fetch Thoracle
                    for tut, cost in (("Green Sun's Zenith", 3), ("Chord of Calling", 5),
                                      ("Finale of Devastation", 5)):
                        if g.has(tut) and g.avail >= cost and g.fetch("Thassa's Oracle"):
                            g.hand.pop(g.in_hand(tut)); g.avail -= cost
                            break
            if (any(g.has(e) for e in COMBO_ENABLERS)
                    and any(g.has(f) for f in COMBO_FINISH) and g.avail >= 3):
                tb.kill_all(T)
                return tb.decap, tb.table, "combo"

        # ---- reanimator package ----------------------------------------------
        if v4 and g.cast(PARTING, 5):        # bin Gray, fetch Rite (or Reanimate)
            target = GRAY if not (GRAY in board or g.in_yard(GRAY)) else KOKUSHO
            if g.fetch(target):
                g.yard.append(g.hand.pop(g.in_hand(target)))
            grab = RITE if not g.has(RITE) else REANIMATE
            g.fetch(grab)
        if g.has(REANIMATE) and g.avail >= 1:
            for f in (GRAY, KOKUSHO, ARCHON):
                if g.in_yard(f):
                    g.hand.pop(g.in_hand(REANIMATE)); g.avail -= 1
                    g.take_yard(f)
                    enter(f, T)
                    if f == GRAY:
                        zombies += 1
                        gray_etb(1, T)
                    elif f == ARCHON:
                        tb.hit_focus(3, T); g.draw(1)
                    break
        if v4 and g.has(VICTIMIZE) and g.avail >= 3:
            in_yard_fats = [f for f in (GRAY, KOKUSHO, ARCHON, LORD) if g.in_yard(f)]
            fodder = [n for n in board if n in LANDFALL or n == TENDER]
            if len(in_yard_fats) >= 2 and fodder:
                g.hand.pop(g.in_hand(VICTIMIZE)); g.avail -= 3
                board.remove(fodder[0])
                if fodder[0] in LANDFALL:
                    landfall_mana -= 1
                for f in in_yard_fats[:2]:
                    g.take_yard(f)
                    enter(f, T)
                    if f == GRAY:
                        zombies += 1
                        gray_etb(1, T)
                    elif f == ARCHON:
                        tb.hit_focus(3, T); g.draw(1)
        if g.has(AGADEEM):                    # X+BBB mass reanimate, distinct MVs
            in_yard_fats = sorted({FATS[f] for f in FATS if g.in_yard(f)})
            if len(in_yard_fats) >= 2:
                cost = 3 + max(in_yard_fats)
                if g.avail >= cost:
                    g.hand.pop(g.in_hand(AGADEEM)); g.avail -= cost
                    for f in (GRAY, KOKUSHO, ARCHON):
                        if g.in_yard(f):
                            g.take_yard(f)
                            enter(f, T)
                            if f == GRAY:
                                zombies += 1
                                gray_etb(1, T)
                            elif f == ARCHON:
                                tb.hit_focus(3, T); g.draw(1)
        # creature tutors put Gray on the battlefield directly
        for nm, cost in CREATURE_TUTORS.items():
            if GRAY not in board and g.has(nm) and g.avail >= cost:
                if g.fetch(GRAY):
                    g.hand.pop(g.in_hand(nm)); g.avail -= cost
                    g.hand.pop(g.in_hand(GRAY))
                    enter(GRAY, T)
                    zombies += 1
                    gray_etb(1, T)
                    break

        # ---- hardcast fats ----------------------------------------------------
        for f, mv in FATS.items():
            if f not in board and g.cast(f, mv):
                enter(f, T)
                if f == GRAY:
                    zombies += 1
                    gray_etb(1, T)
                elif f == ARCHON:
                    tb.hit_focus(3, T); g.draw(1)
        if v4:
            if JARAD not in board and g.cast(JARAD, 4):
                enter(JARAD, T)
            if LORD not in board and g.cast(LORD, 5):
                enter(LORD, T)
            if SCARAB not in board and g.cast(SCARAB, 5):
                enter(SCARAB, T)
            # GSZ can fetch Lord (green)
            if LORD not in board and g.has("Green Sun's Zenith") and g.avail >= 6:
                if g.fetch(LORD):
                    g.hand.pop(g.in_hand("Green Sun's Zenith")); g.avail -= 6
                    g.hand.pop(g.in_hand(LORD))
                    enter(LORD, T)

        # ---- copy kills --------------------------------------------------------
        # Mirrorform (cand): instant, all nonland permanents become a Kokusho copy ->
        # legend rule kills all but one -> each death drains 5 (death trigger, NOT ETB,
        # so it whiffs on Gray/Archon). board = modelled nonland perms (undercounts Sol
        # Ring/Sylvan -> conservative). Cheaper than kicked Rite (6 vs 9) when board is wide.
        if cand == "mirror" and KOKUSHO in board and g.cast(MIRROR, 6):
            tb.hit_all(5 * max(0, len(board) - 1), T)
            if tb.done:
                return tb.decap, tb.table, "mirror"
        if GRAY in board and g.cast(RITE, max(2, 9 - affinity())):
            gray_tokens += 5
            zombies += 5
            gray_etb(5, T)                       # devotion counted after entry
            if tb.done:
                return tb.decap, tb.table, "copy-gray"
        elif KOKUSHO in board and g.cast(RITE, max(2, 9 - affinity())):
            tb.hit_all(25, T)                    # 5 legend-rule deaths
            if tb.done:
                return tb.decap, tb.table, "copy-kok"
        elif ARCHON in board and g.cast(RITE, max(2, 9 - affinity())):
            tb.hit_focus(15, T); g.draw(5)
            if tb.done:
                return tb.decap, tb.table, "copy-arc"
        if GRAY in board and g.cast(DOPPEL, max(2, 8 - affinity())):  # X=2 on Gray
            gray_tokens += 2
            zombies += 2
            gray_etb(2, T)
            if tb.done:
                return tb.decap, tb.table, "copy-gray"
        # Scarab eternalize a binned Gray
        if SCARAB in board and g.in_yard(GRAY) and g.avail >= 4:
            g.avail -= 4
            g.take_yard(GRAY)
            gray_tokens += 1
            zombies += 1
            gray_etb(1, T)
            if tb.done:
                return tb.decap, tb.table, "drain"
        # Jarad + Lord
        if v4 and JARAD in board and LORD in board and g.avail >= 3:
            g.avail -= 3
            board.remove(LORD)
            yard_n = len(g.yard) + 1             # Lord joins the yard it counts
            tb.hit_all(yard_n, T)
            g.yard.append((LORD, {}))
            if tb.done:
                return tb.decap, tb.table, "jarad"

        # ---- X-drain ------------------------------------------------------------
        alive = [d for d in tb.dmg if d < tb.life]
        worst = max((tb.life - d for d in tb.dmg if d < tb.life), default=0)
        aff = affinity()                          # Witherbloom generic relief (V3)
        for nm, per in ((TORMENT, 3), (EXSANG, 1)):
            if not g.has(nm) or not alive:
                continue
            lethal_x = -(-worst // per)
            cost = max(0, lethal_x - aff) + 2     # affinity cuts the {X} generic
            if g.avail >= cost:
                g.hand.pop(g.in_hand(nm)); g.avail -= cost
                tb.kill_all(T)
                return tb.decap, tb.table, "xdrain"
            both = g.has(TORMENT) and g.has(EXSANG)
            if both and not chip_used and g.avail >= 7 and per == 3:
                x = g.avail - 2 + aff             # affinity lets X go higher per mana
                g.hand.pop(g.in_hand(nm)); g.avail = 0
                chip_used = True
                tb.hit_all(x * per, T)
                if tb.done:
                    return tb.decap, tb.table, "xdrain"

        # ---- combat ---------------------------------------------------------------
        atk = sum(POWER.get(n, 0) for n in board
                  if cast_turn[n] < T and n != "Glarb, Calamity's Augur")
        atk += 2 * gray_tokens
        if v4 and JARAD in board and cast_turn[JARAD] < T:
            atk += 2 + sum(1 for _, r in g.yard if "Creature" in r.get("type_line", ""))
        if v4 and LORD in board and cast_turn[LORD] < T:
            atk += len(g.yard)
        if ARCHON in board and cast_turn[ARCHON] < T:
            tb.hit_focus(3, T); g.draw(1)        # attack trigger
        if atk:
            tb.hit_focus(atk, T)
            if tb.done:
                return tb.decap, tb.table, "combat"
    return tb.decap, tb.table, None


def mode_clock(index, aliases, trials):
    print(f"\n### CLOCK — goldfish kill-turn Monte Carlo   trials={trials} seed={SEED}")
    print("    3 opponents @40. Drains hit all; combat/Archon focus-fire. Unblocked")
    print("    ceiling. Summary claim under test: 'Goldfish T7-9' (status PARTIAL).")
    print("    V4 claim under test: fast reanimator line lands '~T5-6'.\n")
    base, commander = core.load_parsed(DECK, index, aliases)
    variants = [
        ("V1 committed", base, False, False),
        ("V2 31-May oppression", core.build_lib(base, index, V2_OUT, V2_IN), False, False),
        ("V3 06-01 Witherbloom", core.build_lib(base, index, V3_OUT, V3_IN), False, True),
        ("V4 reanimator lean", core.build_lib(base, index, V4_OUT, V4_IN), True, False),
    ]
    print("  metric".ljust(42) + "".join(f"{t:>6}" for t in SHOW) + "   median")
    for tag, lib, v4, wither in variants:
        rng = random.Random(SEED)
        res = [kill_turns(lib, rng, v4, wither) for _ in range(trials)]
        print(core.row(f"{tag}  decap", core.cum(res, 0, SHOW), SHOW)
              + f"   {core.median(res, 0)}")
        print(core.row(" " * len(tag) + "  table", core.cum(res, 1, SHOW), SHOW)
              + f"   {core.median(res, 1)}")
        n = len(res)
        via = {}
        for r in res:
            if r[1] is not None:
                via[r[2]] = via.get(r[2], 0) + 1
        kills = sum(via.values())
        if kills:
            parts = ", ".join(f"{k} {100.0 * v / kills:.0f}%"
                              for k, v in sorted(via.items(), key=lambda x: -x[1]))
            print(f"    table kills by line: {parts}   (killed {100.0 * kills / n:.0f}% of trials in {TURNS}T)")
    print()


def mode_digtest(index, aliases, trials):
    print(f"\n### DIGTEST — does MORE Glarb dig speed V1/V4?   trials={trials} seed={SEED}")
    print("    Baseline (dig=0) ALREADY models Glarb's real card flow: surveil-2 bin-fats +")
    print("    MV4+/land top-cast + Sylvan's +1. dig=N adds N RAW DRAWS/turn on top — which")
    print("    Glarb does NOT do (look-at-top / play-from-top / surveil are SELECTION, net-zero")
    print("    on card count). So dig>0 is a FICTIONAL upper bound, not 'more Glarb'.\n")
    base, _ = core.load_parsed(DECK, index, aliases)
    builds = [("V1 committed", base, False),
              ("V4 reanimator", core.build_lib(base, index, V4_OUT, V4_IN), True)]
    print("  build / dig".ljust(34) + "".join(f"{t:>6}" for t in SHOW) + "   median(decap)")
    for tag, lib, v4 in builds:
        for d in (0, 3, 6):
            rng = random.Random(SEED)
            res = [kill_turns(lib, rng, v4, dig=d) for _ in range(trials)]
            print(core.row(f"{tag}  dig={d}", core.cum(res, 0, SHOW), SHOW)
                  + f"   {core.median(res, 0)}")
    print("\n  Medians are NOT flat (raw draw is card ADVANTAGE -> speeds a mana+find-gated")
    print("  kill, ~T13->T8). But Glarb SELECTS, not draws, so the HONEST clock is the dig=0")
    print("  row (~T12-13); the swing only shows what fictional raw draw would buy. (2026-06-29)")


def mode_unified(index, aliases, trials):
    print(f"\n### UNIFIED — V1 / V4 / Hybrid through ONE engine + same dig   trials={trials} seed={SEED}")
    print("    Same mana model (Coffers/ramp/dorks), same Glarb dig knob, applied to all three.")
    print("    V1/V4 kill = mana-gated X-drain/copy/reanim; Hybrid = Thoracle combo (+grind backup).")
    print("    decap = table for the drains/combo (converge / kill_all). dig=0 = realistic Glarb")
    print("    (selection already modelled); dig>0 is a FICTIONAL raw-draw upper bound.\n")
    base, _ = core.load_parsed(DECK, index, aliases)
    v4lib = core.build_lib(base, index, V4_OUT, V4_IN)
    hybrid, _ = core.load_parsed(HYBRID_DECK, index, aliases)
    hybrid_b3, _ = core.load_parsed(HYBRID_B3_DECK, index, aliases)
    builds = [("Original (V1)", base, dict(v4=False, combo=False)),
              ("Reanimator (V4)", v4lib, dict(v4=True, combo=False)),
              ("Hybrid (6-GC, brkt4)", hybrid, dict(v4=False, combo=True)),
              ("Hybrid (3-GC, brkt3)", hybrid_b3, dict(v4=False, combo=True))]
    print("  -- kill curve at realistic dig=0 (Glarb selection modelled, NO fictional draw) --")
    print("  build".ljust(34) + "".join(f"{t:>6}" for t in SHOW) + "   median")
    for tag, lib, kw in builds:
        rng = random.Random(SEED)
        res = [kill_turns(lib, rng, dig=0, **kw) for _ in range(trials)]
        print(core.row(f"{tag}  decap", core.cum(res, 0, SHOW), SHOW) + f"   {core.median(res, 0)}")
    print("\n  -- median decap by RAW-DRAW dig level (fictional sensitivity / upper bound) --")
    print("  build".ljust(28) + "dig=0   dig=2   dig=4")
    for tag, lib, kw in builds:
        ms = []
        for d in (0, 2, 4):
            rng = random.Random(SEED)
            res = [kill_turns(lib, rng, dig=d, **kw) for _ in range(trials)]
            ms.append(core.median(res, 0))
        print(f"  {tag:<26}" + "".join(f"{m:>7}" for m in ms))
    print("\n  GAP: the Hybrid Thoracle combo lands ~T6-7 (finding-gated, REAL); the realistic")
    print("  dig=0 V1/V4 X-drain grind is ~T12-13 (mana+find gated). The combo's case is a")
    print("  board-independent ~3-mana kill (resilience + speed), not a marginal edge.")


def mode_croak(index, aliases, trials):
    print(f"\n### CROAK — Lier loan-out replacement A/B   trials={trials} seed={SEED}")
    print("    Baseline = deployed croak-and-dagger-20260623.txt (WITH Lier). Each row swaps")
    print("    -Lier +candidate. Goldfish kill-turn; same mana/kill engine as mode_clock.")
    print("    CAVEAT: the model can't see what Lier DID (uncounterable + the only instant/")
    print("    sorcery recursion = a 2nd Torment from yard) — those are goldfish-invisible. So")
    print("    this measures 'what the candidate ADDS to the clock', not 'candidate vs Lier'.\n")
    base, _ = core.load_parsed(CROAK_BASE_LIER, index, aliases)
    variants = [
        ("baseline (with Lier)", base, None),
        ("-Lier +Aesi", core.build_lib(base, index, [LIER], [AESI]), "aesi"),
        ("-Lier +Tatyova", core.build_lib(base, index, [LIER], [TATYOVA]), "tatyova"),
        ("-Lier +Savvy Trader", core.build_lib(base, index, [LIER], [SAVVY]), "savvy"),
        ("-Lier +Mirrorform", core.build_lib(base, index, [LIER], [MIRROR]), "mirror"),
        ("-Lier +Wan Shi Tong", core.build_lib(base, index, [LIER], [WAN]), "wan"),
    ]
    for dig in (0, 2):
        label = ("realistic Glarb (selection modelled, dig=0)" if dig == 0
                 else "raw-draw UPPER BOUND (dig=2 — FICTIONAL: Glarb SELECTS, doesn't draw)")
        print(f"  -- {label} --")
        print("  metric".ljust(42) + "".join(f"{t:>6}" for t in SHOW) + "   median")
        for tag, lib, cand in variants:
            rng = random.Random(SEED)
            res = [kill_turns(lib, rng, cand=cand, dig=dig) for _ in range(trials)]
            print(core.row(f"{tag}  decap", core.cum(res, 0, SHOW), SHOW)
                  + f"   {core.median(res, 0)}")
            print(core.row(" " * len(tag) + "  table", core.cum(res, 1, SHOW), SHOW)
                  + f"   {core.median(res, 1)}")
            via = {}
            for r in res:
                if r[1] is not None:
                    via[r[2]] = via.get(r[2], 0) + 1
            kills = sum(via.values())
            if kills:
                parts = ", ".join(f"{k} {100.0 * v / kills:.0f}%"
                                  for k, v in sorted(via.items(), key=lambda x: -x[1]))
                print(f"    table kills by line: {parts}   (killed {100.0 * kills / len(res):.0f}% in {TURNS}T)")
        print()
    print("  Read the DELTA vs baseline. Aesi is the only candidate whose extra LAND DROP")
    print("  feeds the mana gate (real ramp, not raw draw); the rest are expected flat on")
    print("  TURN -> their case is resilience/lifegain/anti-tutor the goldfish can't see.")
    print("  Headline clock = the dig=0 (realistic Glarb) baseline: decap ~T13 / table never-")
    print("  in-horizon. The dig=2 row is a FICTIONAL raw-draw upper bound (corrected 2026-06-29).")


def mode_gary(index, aliases, trials):
    print(f"\n### GARY — is Gray Merchant pulling weight in the committed list?   trials={trials} seed={SEED}")
    print("    Sultai devotion is LOW (Glarb 1B, Gray 2B, Kokusho/Archon 2B, M.Wurm 3B, Meathook 2B):")
    print("    standalone Gray ETB drains only ~devotion (3-5 typical). Its real value is as the")
    print("    kicked-Rite target — 5 copies count each other's pips => ~60/opp (vs Kokusho-Rite 25).")
    print("    A/B the committed list (with Aesi) at realistic dig=0 (Glarb selection modelled;")
    print("    dig is fictional raw draw). copy-gray vs copy-kok = how often Gray is the closer.\n")
    base, _ = core.load_parsed(CROAK_DECK, index, aliases)
    variants = [
        ("committed (Rite only)", base),
        ("-Gray Merchant (removed)", core.build_lib(base, index, [GRAY], [])),
        ("-Rite of Replication (copy axis GONE)", core.build_lib(base, index, [RITE], [])),
        ("+Doppelgang (2nd mass-copy, 101)", core.build_lib(base, index, [], [DOPPEL])),
        ("-Gray +Exsanguinate (2nd X-drain)", core.build_lib(base, index, [GRAY], [EXSANG])),
    ]
    print("  metric".ljust(42) + "".join(f"{t:>6}" for t in SHOW) + "   median")
    for tag, lib in variants:
        rng = random.Random(SEED)
        res = [kill_turns(lib, rng, dig=0) for _ in range(trials)]
        print(core.row(f"{tag}  decap", core.cum(res, 0, SHOW), SHOW)
              + f"   {core.median(res, 0)}")
        print(core.row(" " * len(tag) + "  table", core.cum(res, 1, SHOW), SHOW)
              + f"   {core.median(res, 1)}")
        via = {}
        for r in res:
            if r[1] is not None:
                via[r[2]] = via.get(r[2], 0) + 1
        kills = sum(via.values())
        if kills:
            parts = ", ".join(f"{k} {100.0 * v / kills:.0f}%"
                              for k, v in sorted(via.items(), key=lambda x: -x[1]))
            print(f"    table kills by line: {parts}   (killed {100.0 * kills / len(res):.0f}% in {TURNS}T)")
    print("\n  Read: does removing Gray drop the kill rate, and how big is copy-gray's share?")
    print("  If -Gray is ~flat and copy-gray is small, Gary rides entirely on the 2-card Gray+Rite")
    print("  line (a near-blank 2/4 otherwise). +Exsanguinate tests a board-independent replacement.")


def mode_frontload(index, aliases, trials):
    print(f"\n### FRONTLOAD — does CHEAP EARLY ramp pull the mana-gated clock?   trials={trials} seed={SEED}")
    print("    The BDD --need heuristic (deck_sim --need ramp) found Croak DRAWS ramp early")
    print("    (~65% in hand by T3) but only ~30% is CASTABLE by T3 — the suite is 4-6 MV")
    print("    land-tutors. This A/Bs adding cheap repeatable ramp (Birds + 2-MV signets/")
    print("    talismans) that comes online T1-3, to see if it moves the decap/table median.")
    print("    BRACKET: pure-addition rows = UPPER bound (free, no cut cost); the realistic")
    print("    swap = LOWER bound (cuts the deck's top-end ramp incl. BOTH Coffers fetchers).")
    print("    Truth sits between. If even the upper bound is flat, the kill is mana-gated on")
    print("    something cheap ramp can't fix (Coffers scaling + drawing Torment), lever dead.\n")
    base, _ = core.load_parsed(CROAK_DECK, index, aliases)
    birds_rocks = {**ROCKS, BIRDS: (1, 1)}
    add2 = ["Arcane Signet", "Fellwar Stone"]
    add4 = add2 + ["Mind Stone", "Talisman of Dominance"]
    rocks2 = {**birds_rocks, **{k: FAST_ROCKS[k] for k in add2}}
    rocks4 = {**birds_rocks, **FAST_ROCKS}
    variants = [
        ("baseline (Sol Ring only, as published)", base, ROCKS),
        ("+ Birds modelled (already in deck)", base, birds_rocks),
        ("+2 fast rocks (101 cards)", core.build_lib(base, index, [], add2), rocks2),
        ("+4 fast rocks (103 cards)", core.build_lib(base, index, [], add4), rocks4),
        ("realistic -4 topramp +4 rocks (99)",
         core.build_lib(base, index, FRONT_OUT, add4), rocks4),
    ]
    for dig in (0, 2):
        label = ("realistic Glarb (selection modelled, dig=0)" if dig == 0
                 else "raw-draw UPPER BOUND (dig=2 — FICTIONAL: Glarb SELECTS, doesn't draw)")
        print(f"  -- {label} --")
        print("  metric".ljust(42) + "".join(f"{t:>6}" for t in SHOW) + "   median")
        for tag, lib, rocks in variants:
            rng = random.Random(SEED)
            res = [kill_turns(lib, rng, dig=dig, rocks=rocks) for _ in range(trials)]
            print(core.row(f"{tag}  decap", core.cum(res, 0, SHOW), SHOW)
                  + f"   {core.median(res, 0)}")
            print(core.row(" " * len(tag) + "  table", core.cum(res, 1, SHOW), SHOW)
                  + f"   {core.median(res, 1)}")
        print()
    print("  Read the DELTA vs baseline. +Birds is a faithfulness fix (cheap dork already")
    print("  in the list); the fast-rock rows are the counterfactual. A flat decap median")
    print("  across all rows = the front-loaded-ramp lever is flat (mana-gated elsewhere).")


def mode_landramp(index, aliases, trials):
    print(f"\n### LANDRAMP — do land-FETCH spells (Cultivate/Kodama) pull the clock?   trials={trials} seed={SEED}")
    print("    Companion to mode_frontload (which tested cheap ROCKS). The user's point: ramp")
    print("    can be land-fetch SORCERIES, not just dorks/rocks. CARD-TEXT GOTCHA (card_lookup")
    print("    2026-06-24): Cultivate / Kodama's Reach / Explosive Veg / Migration Path /")
    print("    Search for Tomorrow all fetch BASIC LANDS ONLY. The deployed list runs exactly")
    print("    ONE basic (Forest) — so these are ~dead here. The land ramp that WORKS on a")
    print("    dual manabase (Farseek, Nature's Lore, Three Visits @2-MV; Skyshroud @4) is")
    print("    ALREADY in the deck and already modelled (RAMP1/RAMP2). Rows below bracket it:\n")
    print("      real (1 Forest)  = +Cultivate+Kodama, basic-restricted to the deck's 1 basic")
    print("      +5 Forests       = make basic-ramp live (build cost: +basics dilute the duals)")
    print("      CEILING          = model them as generic 3-MV '+1 land', basic limit ignored\n")
    base, _ = core.load_parsed(CROAK_DECK, index, aliases)
    LR = [("Cultivate", 3), ("Kodama's Reach", 3)]
    add_names = ["Cultivate", "Kodama's Reach"]
    base_plus = core.build_lib(base, index, [], add_names)            # +2 cards (101)
    base_plus_basics = core.build_lib(base, index, [], add_names + ["Forest"] * 5)  # +7 (106)
    variants = [
        ("baseline (as published)", base, None, None),
        ("+Cultivate+Kodama  real (1 Forest)", base_plus, LR, 1),
        ("+Cultivate+Kodama  +5 Forests (live)", base_plus_basics, LR, 6),
        ("+Cultivate+Kodama  CEILING (ignore basics)", base_plus, LR, None),
    ]
    for dig in (0, 2):
        label = ("realistic Glarb (selection modelled, dig=0)" if dig == 0
                 else "raw-draw UPPER BOUND (dig=2 — FICTIONAL: Glarb SELECTS, doesn't draw)")
        print(f"  -- {label} --")
        print("  metric".ljust(46) + "".join(f"{t:>6}" for t in SHOW) + "   median")
        for tag, lib, lr, basics in variants:
            rng = random.Random(SEED)
            res = [kill_turns(lib, rng, dig=dig, land_ramp=lr, lr_basics=basics)
                   for _ in range(trials)]
            print(core.row(f"{tag}  decap", core.cum(res, 0, SHOW), SHOW, width=44)
                  + f"   {core.median(res, 0)}")
            print(core.row(" " * len(tag) + "  table", core.cum(res, 1, SHOW), SHOW, width=44)
                  + f"   {core.median(res, 1)}")
        print()
    print("  Read the DELTA vs baseline. The 'real' row is the honest answer to the user's")
    print("  question; CEILING isolates the 3-MV netting SHAPE from the basic-fetch problem.")
    print("  If even CEILING is flat, land-ramp spells are the same dead lever as fast rocks:")
    print("  the kill is mana-gated on Coffers scaling + drawing Torment, not ramp velocity.")


def main():
    core.run_cli(__doc__, {"clock": mode_clock, "digtest": mode_digtest,
                           "unified": mode_unified, "croak": mode_croak, "gary": mode_gary,
                           "frontload": mode_frontload, "landramp": mode_landramp})


if __name__ == "__main__":
    main()

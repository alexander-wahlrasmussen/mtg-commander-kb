# Zero-Sum Game — Witherbloom, the Balancer

## Quick Reference

| Field | Value |
|---|---|
| **Commander** | Witherbloom, the Balancer ({6}{B}{G}, 5/5 Legendary Creature — Elder Dragon) |
| **Colors** | Golgari (BG) |
| **Archetype** | Spellslinger-drain / lifeloop combo (bracket-4-in-spirit) |
| **Pitch** | Witherbloom makes your instants and sorceries cost less for each creature you control, so the deck goes wide on cheap tokens, then wins with a lifegain loop such as Exquisite Blood plus Sanguine Bond that drains the whole table. |
| **Bracket** | 3 by GC count (3/3). Contains a 2-card infinite — **pod-approved** for this build (2026-06-01, extension of the Berta approval). |
| **Game Changers** | Necropotence, Vampiric Tutor, Demonic Tutor (3 of 3 slots used) |
| **Conversion Check** | **16/20 (5 / 5 / 4 / 2)** · audited 2026-06-27 from the list (pre-pod; re-audit after first games). Lowest axis = **Interaction** (only 6 dedicated pieces). See the Conversion Check section below. The proposal's 18–19 ceiling was optimistic — the interaction count is the real cap. |
| **Kill Window** | Clock: **T7 decap = T7 table** **(spell, instant)** (median; 20% T5 / 36% T6 / 50% T7 / 61% T8; lab 2026-12-06, `wb_clock_lab.py`). Decap and table converge by construction — the loop kills the whole table the turn it closes. Every lab kill is the infinite loop; combat only matters as one way to *start* it (one creature connecting is the first life loss). If no attacker can connect, the loop has to start some other way: median T9. Through interaction: unmodeled *(unverified)*. |
| **Ramp** | 19 sources (4 burst / 14 repeatable) · 54 mana sources, 36 land · over band, 5 payoffs cmc>=6 (`ramp_audit.py` 2026-06-21) |
| **Status** | **BUILT & PHYSICALLY ASSEMBLED 2026-07-08** — final cards sourced by dismantling **Diminishing Returns** (10 cards pulled: Ashnod's Altar, Bojuka Bog, Dark Ritual, Gemstone Caverns, Phyrexian Altar, Phyrexian Tower, Razaketh, Skullclamp, Viscera Seer, Zulaport Cutthroat); current list `zero-sum-game-20261206.txt`. Built 2026-06-11 from the v2b proposal list. **Rev 2026-06-19:** −Beast Within −Heroic Intervention → +Chain of Smog +Professor Onyx (new 2-card infinite, pod-accepted under the 2026-06-19 house-rule revision). **Rev 2026-07-07:** −Nurturing Peatland → +Swamp (missing 2nd physical copy; mana base unaffected, still 36 lands). **Rev 2026-12-06:** −Springheart Nantuko → +Tooth and Nail (owned spare, free; entwined it puts Bloodthirsty Conqueror + a creature vito-half onto the battlefield, so one card is the whole loop; T8 → T7). Three further tutor buys are proposed in `proposals/Zero_Sum_Game_Tutor_Package_2026-12-06.md`. Audit pending first pod games. |

-----

## Conversion Check — 16/20 (audited 2026-06-27)

Scored from the list per `reference/REF_The_Conversion_Check.md`. The four axes are judged; the clock is measured (`wb_clock_lab.py`, refit 2026-12-06). Pre-pod — re-audit after first games.

| Axis | Score | Rationale |
|---|---|---|
| **Core Loop** | **5/5** | Three independent infinite axes, ~10 two-card configs, the 2×4 lifeloop redundancy (blood-halves × vito-halves), and 10 tutors to find them. Highly redundant; the loop is the deck. |
| **Kill Reliability** | **5/5** | Multiple *independent* infinites — the lifeloop is commander-free, Chain of Smog + Witherbloom Apprentice needs no board, the affinity infinites are a third vector. Instant-speed once online, 10 tutors to assemble. Hating one axis doesn't disarm the deck. |
| **Durability** | **4/5** | The axes dodge each other's hate — Chain of Smog survives a wrath with no board, commander removal doesn't stop the loop, loop-hate doesn't stop the affinity lines. Off 5 because it still must reassemble two pieces after a reset, and graveyard hate nicks the recursion package. |
| **Interaction** | **2/5** | The genuine soft spot. Only **6** dedicated pieces (Assassin's Trophy, Abrupt Decay, Deadly Rollick, Toxic Deluge, Pernicious Deed, Veil of Summer) — below the count anchor for a 3 (8–10). Plays a touch above a flat 2 on quality (cheap catch-alls + two sweepers + free Rollick) and tutor-access, but *protect-own* for the combo turn is thin (Veil ×1) and stack-interaction against an opposing combo is near-absent. |

**Reading:** Solid (13–16), top of band. The deck is a glass-cannon combo: elite at finding and firing its kill (5/5 Core + Kill), genuinely resilient *to its own plan* (4 Durability via independent axes), but light on stopping *opponents* — it bets on racing plus an Abolisher-proof kill rather than on answers. **No single axis compensates** (framework): the interaction floor is the real ceiling, not the clock. Same total as Forced Liquidation (16) but the opposite shape (FL is Durability-capped). Lifting Interaction toward 3 (a couple of efficient counters / a 3rd protect-own piece) is the highest-leverage upgrade once pod games confirm it.

**Deck Doctor `--interaction` / `--vitals` (2026-06-27) corroborate the floor:** coverage by type is OK (artifact 4 / enchantment 4 / creature 8 / land 3 / indestructible 4) but **past-protection/hexproof is thin (2: Pernicious Deed, Professor Onyx)** — the targeted removal (Trophy / Decay / Rollick) whiffs on a hexproof or warded threat, so a couple of the Interaction upgrade slots should be non-targeted or stack-based. The deck is also **draw-light** (5 draw sources, 47% in hand by T6 vs the BDD ~8 anchor): it substitutes its 10 tutors for raw card advantage — which finds combo pieces but refuels worse after a wipe (a quiet contributor to the Durability-4-not-5). Combo scan confirms the kill: intended line present (Exquisite Blood + Sanguine Bond), 14 complete / 14 infinite configs.

-----

## Commander Rules Text

Witherbloom, the Balancer — three abilities (verified `card_lookup.py` 2026-06-01, re-checked 2026-06-11):

1. **Affinity for creatures** (on herself): she costs {1} less per creature you control — 8 MV shrinks to the {B}{G} floor with 6+ bodies.
2. **Flying, deathtouch.**
3. **"Instant and sorcery spells you cast have affinity for creatures."** Generic-cost reduction only — coloured pips are untouched. This is the deck's mana engine: with a token board out, every tutor, ritual, and buyback spell costs its coloured pips only.

She is not required for the *primary* kill (the lifeloop is commander-independent), but she is **the engine for the secondary affinity-infinite axis** (see Combo Suite Audit) — so she is both a tutor-discount and a combo enabler, not "not a combo piece" as earlier drafts claimed.

-----

## What the Deck Does

Go wide cheaply (dorks, Bitterblossom, Saprolings, Hornet Queen), then convert board width into spell discounts and the board+spells into one of three drain engines:

1. **The lifeloop (primary):** one *blood-half* + one *vito-half* + any life event = the table dies.
   - Blood-halves ("opponent loses → you gain"): **Exquisite Blood**, **Bloodthirsty Conqueror**
   - Vito-halves ("you gain → opponent loses"): **Vito, Thorn of the Dusk Rose**, **Sanguine Bond**, **Enduring Tenacity**, **Defiant Bloodlord** (+ Professor Dellian Fel's −6 emblem as a 7th copy)
   - 2 × 4 redundancy is why this finds itself: 6 of the 8 pieces are creatures or enchantment creatures, so Chord of Calling / Finale of Devastation / Nature's Rhythm fetch them straight onto the battlefield, and an entwined **Tooth and Nail** puts Bloodthirsty Conqueror + Vito down together.
2. **Affinity infinite (secondary kill, NOT a "slow clock"):** with Witherbloom out and 4+ creatures, her spell-affinity zeroes the buyback on **Sprout Swarm** (convoke pays the {G}; the green Saproling it makes feeds the next cast) and on **Lab Rats** (paired with **Phyrexian Altar**: sac a Rat for {B}, recast for {B}, repeat). Both are *bona fide infinite* magecraft loops (Commander Spellbook-confirmed, 2026-06-19) — each cast drains the table through **Witherbloom Apprentice**. Earlier drafts called this "a slow drain clock"; that was wrong. It is commander-DEPENDENT (so it comes online later than the loop), which is why it's the secondary axis, not the primary.
3. **Razaketh chain:** tokens become tutors at 2 life each; finds whatever the loop is missing at instant speed.

**Igniters** (anything that starts the loop once both halves are down): any unblocked attacker (combat damage = life loss), Witherbloom Apprentice + any spell, Cauldron Familiar (+ Witch's Oven for every-turn recursion), any Food token ({2}, sac: gain 3 — Gilded Goose ships with one), Blood Artist / Zulaport Cutthroat / Marionette Apprentice + a sacrifice, Dellian Fel's +2.

-----

## Kill Lines

**Line A — Exquisite Blood loop (primary).** Deploy a blood-half (5 MV) and a vito-half (3–5 MV), trigger once, table dies at instant speed. Confirmed by Sanguine Bond's own ruling: the loop runs until a player wins or someone breaks it. Commander-independent; survives a Witherbloom tax-out completely.

**Line B — affinity infinite (secondary).** Witherbloom + 4+ creatures + **Sprout Swarm** (self-contained) OR **Lab Rats + Phyrexian Altar** → infinite free casts → **Witherbloom Apprentice** drains the table. A real infinite, not a clock — but commander-DEPENDENT, so it assembles later than the loop (isolated lab `wb_storm_lab.py`: standalone ~T12 / often beyond horizon because it needs the 8-mana commander + a payoff + the engine + a board; the loop is commander-free and faster). Its value is **resilience**, not speed: it wins through a different vector when the enchantment loop is answered.

**Line C — Razaketh assembly.** 8 MV body that turns every token into Vampiric Tutor. The lab models him fetching missing loop pieces; he also finds answers.

**Backup — combat.** Bitterblossom fliers + Tendershoot + Hornet Queen; irrelevant as a clock (T12+), relevant as ignition and Razaketh fuel.

-----

## Don't-Miss Rulings

- **Exquisite Blood + a "you-gain/opponent-loses" half loops until someone wins or breaks it** — this is Sanguine Bond's own ruling, not an assumption. One life-gain (or one opponent-life-loss) event seeds the loop; you don't need a payoff turn, just the trigger.
- **Which half decides table-vs-single** — with a *Vito-style "each opponent loses"* half it's a **table kill**; with **Sanguine Bond** (it targets ONE opponent) the loop only drains that one player to death — re-aim it or run the each-opponent half to actually close the game.
- **Exquisite Blood can lose YOU the game first** — if you and an opponent lose life simultaneously and it drops you to 0, you lose before its trigger resolves (its own ruling). Watch symmetrical life-loss while the loop is live.
- **Magecraft triggers on cast OR COPY** — Witherbloom Apprentice (1) and Professor Onyx (2) fire on every *copy* too, which is exactly what makes the copy loops lethal rather than one-shot.
- **Chain of Smog goes infinite targeting YOURSELF** — once your hand is empty each copy still triggers magecraft (you "discard two" = discard what you can, including zero) and you may keep copying at no further cost, draining 1/2 per copy. Land the Apprentice or Onyx *first*.
- **The affinity infinites need the commander** — Witherbloom, the Balancer grants your instants/sorceries *affinity for creatures*, which zeroes the GENERIC on Sprout Swarm's buyback (convoke taps a creature for the {G}; the Saproling it makes feeds the next cast) and on Lab Rats + Phyrexian Altar (sac the Rat for {B} to recast). Affinity reduces generic mana only — never the colored pip.
- **The primary lifeloop is commander-INDEPENDENT** — Exquisite Blood + a vito-half still kills with Witherbloom dead; the affinity infinites are the commander-*dependent* backup, which is why they come online a turn later and rank as the secondary axis.

-----

## Combo Suite Audit (Commander Spellbook find-my-combos, 2026-06-19)

A systematic scan (variants API over the deck's combo-dense cards) confirms Zero-Sum carries **three independent infinite axes**, not one:

1. **Lifeloop** (commander-INDEPENDENT) — Exquisite Blood / Bloodthirsty Conqueror + any of {Sanguine Bond, Vito, Enduring Tenacity, Defiant Bloodlord} (+ Professor Dellian Fel). Up to 8 two-card configs → highest redundancy; the primary (T7 clock, shared with Chain of Smog).
2. **Sprout Swarm** affinity infinite (commander-dependent) → drains via Witherbloom Apprentice.
3. **Lab Rats + Phyrexian Altar** affinity infinite (commander-dependent) → drains via Witherbloom Apprentice.

~10 infinite kill configurations across two payoff types. Hating out one axis does **not** disarm the deck — its real strength is redundancy/resilience, which the lone T7 clock number understates. (Corrected lab: `wb_storm_lab.py`. An earlier finite-drip model wrongly called the affinity lines "slow"; they are infinites.)

### Added 2026-06-19 (in the `.txt`)

Committed swap **−Beast Within −Heroic Intervention → +Chain of Smog +Professor Onyx** (`decks/zero-sum-game-20260619.txt`, old list archived). Both adds verified mono-B; neither is a Game Changer (3/3 GC unaffected — Necropotence/Vampiric/Demonic). **Prices unverified — check at order.** Chain of Smog is a new 2-card infinite — **pod-accepted** under the 2026-06-19 house-rule revision (`REF_Bracket_3_House_Rules.md`: infinites are now evaluated on merit, not gated on approval).

- **Chain of Smog** ({1}{B}) — with the in-deck Witherbloom Apprentice, a two-card infinite drain needing **no board and no commander** ([combo](https://commanderspellbook.com/combo/326-2522/)). The only line that survives loop-hate AND commander removal AND a clogged board — the highest-value diversification.
- **Professor Onyx** (6, planeswalker) — second magecraft payoff (each opp loses **2**) backing Chain of Smog + both affinity infinites; incidental drain on the deck's instants/sorceries + a resilient body.
- Cut rationale: the deck keeps 3 catch-all removal (Assassin's Trophy, Abrupt Decay, Pernicious Deed) + Toxic Deluge + Deadly Rollick + Veil of Summer, so −Beast Within −Heroic Intervention leaves the interaction/protection suite intact.

Marginal near-misses (NOT recommended — redundant with existing axes): Academy Manufactor / Samwise Gamgee (Cauldron Familiar infinites); additional Exquisite Blood partners (Marauding Blight-Priest, Vizkopa Guildmage, etc.).

-----

## Decklist (100 cards)

### Commander (1)
1 Witherbloom, the Balancer

### Drain Payoffs (lifeloop + magecraft) (9)
1 Exquisite Blood
1 Bloodthirsty Conqueror
1 Vito, Thorn of the Dusk Rose
1 Sanguine Bond
1 Enduring Tenacity
1 Defiant Bloodlord
1 Professor Dellian Fel
1 Witherbloom Apprentice
1 Professor Onyx

### Affinity-Infinite / Magecraft Loop (3)
1 Sprout Swarm
1 Lab Rats
1 Chain of Smog

### Aristocrats — Sac Payoffs & Igniters (5)
1 Blood Artist
1 Zulaport Cutthroat
1 Marionette Apprentice
1 Cauldron Familiar
1 Mirkwood Bats

### Sacrifice Outlets & Recursion (6)
1 Phyrexian Altar
1 Ashnod's Altar
1 Warren Soultrader
1 Viscera Seer
1 Witch's Oven
1 Corpse Dance

### Token Generators / Go-Wide (4)
1 Bitterblossom
1 Saproling Migration
1 Tendershoot Dryad
1 Hornet Queen

### Mana Dorks (10)
1 Birds of Paradise
1 Llanowar Elves
1 Elvish Mystic
1 Fyndhorn Elves
1 Boreal Druid
1 Arbor Elf
1 Elves of Deep Shadow
1 Gilded Goose
1 Delighted Halfling
1 Deathrite Shaman

### Mana Rocks & Rituals (5)
1 Sol Ring
1 Arcane Signet
1 Jet Medallion
1 Dark Ritual
1 Cabal Ritual

### Tutors (11)
1 Vampiric Tutor
1 Demonic Tutor
1 Beseech the Queen
1 Increasing Ambition
1 Dark Petition
1 Chord of Calling
1 Finale of Devastation
1 Nature's Rhythm
1 Diabolic Intent
1 Tooth and Nail
1 Razaketh, the Foulblooded

### Card Advantage / Draw (4)
1 Necropotence
1 Skullclamp
1 Black Market Connections
1 Night's Whisper

### Interaction & Protection (6)
1 Assassin's Trophy
1 Abrupt Decay
1 Deadly Rollick
1 Toxic Deluge
1 Pernicious Deed
1 Veil of Summer

### Lands (36)
1 Overgrown Tomb
1 Woodland Cemetery
1 Twilight Mire
1 Tainted Wood
1 Llanowar Wastes
1 Necroblossom Snarl
1 Deathcap Glade
1 Darkbore Pathway
1 Undergrowth Stadium
1 Polluted Delta
1 Verdant Catacombs
1 Bloodstained Mire
1 Wooded Foothills
1 Misty Rainforest
1 Marsh Flats
1 Windswept Heath
1 Command Tower
1 Yavimaya, Cradle of Growth
1 Phyrexian Tower
1 Bojuka Bog
1 Boseiju, Who Endures
1 Castle Locthwain
1 Underground Mortuary
1 Khalni Garden
1 Dryad Arbor
1 Gemstone Caverns
6 Swamp
4 Forest

## Kill Window (wb_clock_lab.py, 40k trials, seed 20260611, refit + Tooth and Nail 2026-12-06)

| cumulative % killed by | T5 | T6 | T7 | T8 | T9 | T10 | T12 | median |
|---|---|---|---|---|---|---|---|---|
| **Standard goldfish (an attack may start the loop)** | 20 | 36 | 50 | 61 | 70 | 76 | 85 | **T7** |
| Loop started without attacking (blocked-out board) | 10 | 21 | 34 | 46 | 55 | 63 | 75 | T9 |
| *Before Tooth and Nail (2026-07-07 list)* | 19 | 33 | 46 | 56 | 65 | 72 | 81 | *T8* |
| GC A/B: −Demonic +Mana Vault | 20 | 35 | 48 | 59 | 67 | 73 | 82 | T8 |
| *Pre-refit model (old citation)* | 12 | 25 | 38 | 48 | 57 | 64 | 75 | *T9* |

- **Refit 2026-12-06** (the deck played faster than T9). Three fidelity bugs, all pessimistic: (1) **Witherbloom was never cast.** The lab tried to cast her from hand, but she lives in the command zone, so she resolved in 0 of 3000 probe games and all affinity was dead. (2) **Creature tutors were dead when the blood half was missing**: the policy only ever asked for Exquisite Blood (an enchantment), never Bloodthirsty Conqueror. (3) **Chain of Smog + Witherbloom Apprentice / Professor Onyx** (added Rev 2026-06-19) was never in the clock. Contribution, cumulative at T6: tutor fix +6pp, Chain of Smog +1pp (+7pp in the blocked-out row, where it's the commander-free, board-free out), commander +2pp. `--mode refit` reproduces each step.
- **Sacrifice ignition fix (`dign`, 2026-12-06)**, found while re-checking the raid lab. The lab only started the loop from a sacrifice when you had a token, and it never cast a sacrifice outlet at all. But Viscera Seer and the Altars sacrifice any creature, and Zulaport Cutthroat and Blood Artist trigger on their own death, so any spare body starts the loop. The standard clock is unchanged to the decimal, because in those games an attack had already started the loop. The blocked-out row improves: never-kill by T12 falls from 30% to 25% (median T9 held).
- **Which infinite kills** (`--mode lines`, 40k, 2026-12-07). All three infinites are in the lab. Open board: Exquisite Blood loop 82% of kills, Chain of Smog (on yourself, copying it, with Witherbloom Apprentice / Professor Onyx) 15%, Sprout Swarm affinity loop 3%, Lab Rats + Phyrexian Altar <1%. Almost every Chain of Smog kill came on a turn the loop could not have killed: it wins ~10% of all games by T7 that the loop alone would not. Blocked-out board: loop 67%, Chain of Smog 26%, Sprout Swarm 7%. Chain of Smog needs no attack and no commander, so it matters most when attacks are walled.
- **Why fixing the commander barely moves the clock.** She now lands T3–5 in ~30% of games (modal T5), but affinity discounts instants, sorceries and herself, not the loop halves (permanents at 3–5 MV). The tutors already cost 1–2. Casting her before tutors, and tutoring Sprout Swarm once she's down, were both flat within 1pp. The deck is gated on *finding* the pieces, not on mana — same as the gcswap and K'rrik results.
- **Tooth and Nail (Rev 2026-12-06)** came from the creator's cEDH/budget Witherbloom lists (`decks/considering/witherbloom-*-ext-20261206.txt`): the best single swap of nine tested (`--mode ext`), owned and free. Ramp from those lists (Enduring Vitality, Badgermole Cub, Priest of Titania) was flat; more finders are what move this deck — see the tutor-package proposal.
- **GC verdict: keep the tutor suite.** Mana Vault is flat-to-worse at every turn — same conclusion as the DR lab (combos want tutors, not fast mana).
- Model is still conservative where it matters: Skullclamp / Black Market Connections / Night's Whisper draw, Necropotence capped at 3 cards a turn, Dellian's 0, Corpse Dance recursion. Optimistic: unblocked combat ignition, colour-blind mana, rocks tap same turn, no opposing interaction.
- Real games: one logged (2026-08-08), lethal on board T5 and declined. That's the front edge of this curve (20% by T5), one data point.

**Versus the pod combo opponent (T6–7 behind Grand Abolisher):** the raw race is level-or-ahead in ~36–50% of games. The rest is the interaction plan — and the kill itself is Abolisher-proof (triggered loop on our turn, no cast or activation an Abolisher can gate). Veil of Summer ×1 (owned ×3), Deadly Rollick, and instant-speed creature removal (Abrupt Decay / Assassin's Trophy) for their Abolisher on *our* turn cover the combo window. This is the best racing profile in the roster, not a guaranteed out-race — honest framing per the framework clock rule.

-----

## The Grand Abolisher Plan

1. **The kill doesn't care.** Abolisher stops spells and activations *on its controller's turn*; our loop closes on our turn off triggered abilities.
2. **Kill it on sight, on our turn:** Abrupt Decay (uncounterable), Assassin's Trophy, Toxic Deluge, Pernicious Deed.
3. **Race insurance:** Veil of Summer for the combo turn vs UB interaction; Deadly Rollick free at their combo attempt.

-----

## Provenance & Files

- Decklist: `decks/zero-sum-game-20261206.txt` (100 cards: 99 + commander; rev 2026-12-06 −Springheart Nantuko +Tooth and Nail; priors `zero-sum-game-20260707.txt`, `zero-sum-game-20260619.txt` and `zero-sum-game-20260611.txt` archived to `archive/old_decklists/`)
- Pending proposal: `proposals/Zero_Sum_Game_Tutor_Package_2026-12-06.md` (three cheap tutor buys, not bought yet)
- Proposal: `archive/proposals/PROP_Witherbloom_the_Balancer.md` (2026-06-01, consistency scale-up 2026-06-07; archived 2026-07-10 — deck built & assembled)
- Build readiness / donor analysis: `archive/proposals/Witherbloom_Build_Readiness_2026-06-11.md` (archived 2026-06-13 — deck is built)
- Source list: `archive/old_decklists/witherbloom-balancer-v2b-20260607.txt` minus Bayou / Cabal Coffers / Urborg (locked in protected decks, not strategy-critical) plus 2 Swamp 1 Forest
- Clock labs: `scripts/wb_clock_lab.py` (loop clock / gcswap / avail) + `scripts/wb_storm_lab.py` (Line-B affinity-infinite clock, 2026-06-19)
- Combo audit: Commander Spellbook find-my-combos scan, 2026-06-19 (see Combo Suite Audit above)
- Availability re-run 2026-06-27 (`availability_check.py` vs `moxfield_haves_2026-06-25-0748Z.csv`, `--exclude-deck zero-sum-game`): **32 true buys · 10 proxy-only · 41 donor-pull · 10 free.** Ramp re-confirmed (`ramp_audit.py`): 19 sources / 54 mana — over the fair-deck band but justified (9 dorks double as affinity-creatures + sac fodder, not pure ramp). Scarce contention is concentrated in **Diminishing Returns** (Ashnod's Altar, Viscera Seer, Zulaport, Skullclamp, Razaketh, Mirkwood Bats) + the black GCs Demonic/Vampiric Tutor — which is exactly why the consolidated buy-list scenario dismantles DR to free them.
- Shopping list: `collection/deck_safe_collection.xlsx` → Shopping List tab, "Zero Sum Game" rows (51 cards; **prices unverified — check Cardmarket at order time**). **Added to .txt 2026-06-19: Chain of Smog + Professor Onyx (new buys, prices unverified; the new infinite is pod-accepted per the 2026-06-19 house-rule revision)** — see Combo Suite Audit.
- Card text: all combo pieces, igniters, and tutors verified via `card_lookup.py` (2026-06-01 / 06-07 / 06-11 logs in the proposal and readiness docs)

**Roster notes:** building this standalone consumed the deferred "Witherbloom into Calamity Tax as a 99" option (`decks/The_Calamity_Tax_Swaps_2026-06-01.md` §Witherbloom — now closed). Pest Control proposal is the natural roster casualty (same BG substrate, unbuilt). The Loam Cycle is dismantled and archived.

-----

## Piloting Notes (for borrowers)

**Mulligan.** What matters is finding the combo: keep 2–4 lands plus at least one of, in descending strength — **any tutor** (Demonic/Vampiric/Diabolic Intent/Dark Petition/Increasing Ambition find either combo half; Chord/Nature's Rhythm find the creature halves; Tooth and Nail with entwine IS the combo), **any loop half** (not just Exquisite Blood / Sanguine Bond — Bloodthirsty Conqueror, Vito, Enduring Tenacity and Defiant Bloodlord all count; a Conqueror + Bloodlord hand is a complete combo), or **two or more draw/dig cards** (Night's Whisper, Skullclamp, Black Market Connections). Never mulligan for an igniter, ramp, or Witherbloom — the deck is saturated with life events and the combo is commander-independent. Ship removal-plus-value piles with no finder. A tutor in the opening hand is worth about a turn, but don't mulligan below six looking for one: in testing, digging that hard lost more than it gained.

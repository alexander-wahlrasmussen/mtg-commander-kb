# Hobbit-set candidate bake-off — 2026-11-23

**Brief:** build an aggro or combo deck that features plenty of cards from *The Hobbit* (set `hob`, plus the `hoc` precons). The commander doesn't have to come from the set. Complete rebuild/buy is fine; the user owns no Hobbit cards. Four candidates were drafted, validated and goldfish-labbed.

- Decklists: `decks/considering/*-20261123.txt` (all 100 cards, legal, inside colour identity, 3/3 Game Changers each)
- Lab: `scripts/hob_clock_lab.py` (`--mode magda|magda_combo|magda_gc|magda_turbo|turbo_gc|dain|smaug|thranduil|blocked`), 20 000 trials, seed 20261123
- Card text: Scryfall bulk refreshed 2026-11-23 (the updater needed a fix for Scryfall's switch to gzipped JSONL)
- Combos: `find_combos.py` on each list + Commander Spellbook's per-commander combo search

## Results

| Deck | Commander | Hobbit cards | Goldfish clock | 50%-blocked clock | Kill mostly from | Buy ≈ |
|---|---|---|---|---|---|---|
| **Dwarven Hoard — turbo (cEDH core)** | Magda, Brazen Outlaw (R) | 6 | Clock: T5 decap / T6 table (lab 2026-11-23) | n/a (non-combat) | Clock of Omens loop 97% | €116 unowned (+€283 for 9 locked copies) |
| Dwarven Hoard — combo | Magda, Brazen Outlaw (R) | 7 | Clock: T6 decap / T7 table (lab 2026-11-23) | T7 / T7 | Clock of Omens loop 84% | €117 unowned (+€350 for locked copies) |
| Dwarven Hoard — fair | Magda, Brazen Outlaw (R) | 23 | Clock: T7 decap / T8 table (lab 2026-11-23) | T7 / T8 | extra combats (Hellkite / Assault) 88% | €137 |
| Dragon's Hoard | Smaug the Impenetrable (BR) | 15 | Clock: T8 decap / T10 table (lab 2026-11-23) | T8 / T10 | infinite combo 78% | €80 |
| Durin's Folk | Dáin of the Ancient Halls (RW) | 29 | Clock: T8 decap / T10 table (lab 2026-11-23) | T9 / T11 | combat + Dáin drain 82% | €166 |
| Woodland Realm | Thranduil, the Elvenking (BGU) | 18 | Clock: T9 decap / T11 table (lab 2026-11-23) | T10 / T13 | combat / overrun 57%, combos 43% | €101 |

The clocks are medians. P(table kill ≤ T6): Magda combo 47% · Magda fair 20% · Smaug 9% · Thranduil 9% · Dáin 1%. P(table kill ≤ T8): Magda combo 88% · Magda fair 78% · Smaug 37% · Thranduil 21% · Dáin 19%.

Smaug's table median was first reported as T9. It is T10 after a lab fix: rituals now give mana for the turn only, instead of persisting as a Treasure.

## Outside-judge pass (2026-11-23): the turbo build

Prompted by Felix Rieseberg's *How to be more ambitious* (2026-10-13), three of its lessons were applied:
- **Outside judge:** I had written both the list and the lab grading it.
- **Rawest source:** real tournament lists, not my own model of the deck.
- **Unreasonable target:** a T5 table kill instead of T7.

**Source.** Six cEDH (bracket-5-tagged) Magda lists from Archidekt, all updated 2026-06 to 2026-11 (IDs 12161825, 5009594, 6719171, 9320513, 17350096, 4900778). Two of them already fit our cap: MagLite (17350096) has 0 GC and Maggie (12161825) has 2.

**What they showed** (cards in at least 4 of the 6 lists that our combo build lacked):
- **Tap engine, not combat.** Cheap 1-mana Dwarves are tapped for Magda Treasures every turn by crewing Vehicles, which taps any number of creatures, summoning-sick ones included, any number of times. Holdout Settlement, Survivors' Encampment and Springleaf Drum do the same for one Dwarf each. The Treasures pay for Magda's five-Treasure tutor by about T3–4, and she fetches Clock of Omens straight onto the battlefield.
- **More changeling artifact enablers:** Three Tree Mascot, Barkform Harvester, Bloodline Pretender, Roaming Throne.
- **A second loop, Battered Golem + Maskwood Nexus + any Vehicle** (CSB 643-1486-3459--67). Crewing with the Golem makes an **untapped** Treasure, which untaps the Golem, which crews again: infinite coloured mana.
- **A self-contained finisher Magda can fetch: Grinding Station.** It untaps whenever an artifact enters and mills 3 per sacrificed artifact, so it mills the table out. Weftstalker Ardent joins the payoffs.
- **44 of our nonbasic cards appeared in none of the six lists.** That includes the whole combat package: Aggravated Assault, Hellkite, Helm, Thorin CL.

**The turbo list:** dwarven-hoard-magda-turbo-20261123 (not kept; 100 cards, 3/3 GC, 11 complete combos, 6 Hobbit cards).
- Symmetric stax and land destruction from the source lists were left out (Blood Moon, Magus, Torpor Orb, Damping Sphere, Strip Mine, Volatile Fault). That's a house-rule judgement call.

**Lab** (`--mode magda_turbo`): **Clock: T5 decap / T6 table (lab 2026-11-23).**
- P(table kill ≤ T4) 18% · ≤ T5 50% · ≤ T6 76% · ≤ T7 90%.
- 97% of kills come from the Clock loop.
- 76% of those Clocks were *tutored*, mostly by Magda's own fetch. That's the cEDH pattern, which corroborates the model.

**Game Changers** (`--mode turbo_gc`) again matter little:
- Vault + Jeska's Will + Tomb: 50% by T5.
- With Chrome Mox: 51%.
- With Gamble: 48%.
- **Zero Game Changers: 46%.** Ancient Tomb (€108, locked) can go for about −4 points.

**Caveats.**
- It's a goldfish. Magda, a 2/1, is the single point of failure, and nothing ever kills her here.
- Grinding Station's mill counts as the kill turn, although opponents actually lose on their next draw.
- This is cEDH speed. At T5–6 it would be the fastest deck on the roster by about two turns (Genome / Radiation T7 / T8), and the pod should probably know before it lands.

## Against the roster (2026-11-24): `scripts/magda_meta_lab.py`

Each Magda build was dropped into the self-meta field alone, alongside the 17 active decks. It was then scored with the roster's own oracles, which were left unchanged. Neither build is registered; this is a candidate overlay.
- **RACE** is the self_meta_lab model: random 4-seat pods, and the first deck to close the table wins.
- **INTER** is the interaction_meta_lab model, at TAX 0.6. A deck's close slips while the other seats hold live answers.
- **Head-to-head** is a 2-seat race against each roster deck.
- Magda's answer suites were classified from card text read on 2026-11-24, using the delay_lab conventions. Her PROTECT values are judgment priors, swept below.

Run: 20k goldfish trials and 40k pod trials.

| Build | Clock | RACE P(win) | INTER P(win) | Rank | Head-to-head (INTER) | Glass stress: TAX 0.9, 3 turns lost per answer |
|---|---|---|---|---|---|---|
| Combo | Clock: T6 decap / T7 table (lab 2026-11-23) | 76% | 73% | #1 of 18 | favoured 17/17; worst matchup Lightning War 69% | 49%, #2 behind Genome (51%) |
| **Turbo** | Clock: T5 decap / T6 table (lab 2026-11-23) | **88%** | **86%** | #1 of 18 | favoured 17/17; worst matchup Lightning War 81% | **68%, still #1** |

Par for a random 4-seat pod is 25%. Without Magda in the field, the best roster deck (Genome) wins 52–54%.

**Readings:**
- **Both builds would be the strongest deck on the roster by a wide margin.** The turbo build is about three turns ahead of most of the field.
- **Interaction barely slows them.** The stock tax lets a stopped close slip only one turn, and Magda's lead absorbs that.
- **The glass-commander stress test** charges Magda 2–3 turns per answer, since each answer means recasting her and rebuilding Treasures. Under that, the combo build falls to roughly level with Genome, while the turbo build stays #1.
- **The closest matchups** are the decks that are fast themselves or hold interaction: Lightning War, Genome, Zero-Sum and Croak.

**Caveats:**
- These are still goldfish table clocks with an abstract interaction overlay. There is no rules engine, no politics, and no focus-fire on the obvious threat.
- A real pod that sees Magda coming will aim its removal at her. The glass stress test is the best proxy for that, and it is still a proxy.

## Decision (2026-11-23): Magda, combo build

The user picked Magda and was happy to trade Hobbit cards for speed under the 3-Game-Changer cap. The list was dwarven-hoard-magda-combo-20261123 (not kept; superseded by the hybrid-free list, `decks/considering/dwarven-hoard-magda-hybrid-free-20261128.txt`).

- **Primary combo (traced, CSB 930-1486-1651).** Magda + Clock of Omens + an artifact Dwarf: Universal Automaton or Firdoch Core (both changeling), Liquimetal Torque or Coating on Magda, or Adaptive Automaton / Metallic Mimic naming Dwarf.
  - Clock taps the Dwarf plus one untapped artifact to untap the Dwarf. The Dwarf "became tapped", so Magda makes an untapped Treasure.
  - Each loop therefore adds one *tapped* Treasure, and those still pay Magda's "sacrifice five Treasures".
  - That gives unlimited fetches: Krark-Clan Ironworks for unlimited colourless mana, or any artifact or Dragon.
- **How it wins.**
  - **A payoff in hand or in play:** Reckless Fireweaver, Hedron Detonator, Penregon Strongbull, Furnace Celebration, Slag Strider, or Walking Ballista from hand.
  - **No payoff:** Magda fetches Smaug the Magnificent. His attack trigger deals damage equal to the Treasure count, which isn't combat damage. Hellkite Charger (also fetchable) buys an extra combat per {5}{R}{R}.
- **Tutors for the pieces:** Magda herself, Gamble, Reckless Handling, Tezzeret, Cruel Captain (−3), Urza's Saga (III), Goblin Engineer, Moonsilver Key, Dwarven Recruiter and Inventors' Fair.
- **Backups:** the 8 combat combos stay (Assault / Hellkite / Thorin CL / Helm + Celebrant). 14 complete combos in total per find_combos.
- **Speed.** Clock: T6 decap / T7 table (lab 2026-11-23), against T7 / T8 for the fair build. P(table kill ≤ T6) goes from 20% to 47%. It barely slows when blocked (T7 / T7), because 84% of kills don't need combat damage.
- **The Game Changer choice barely matters:**
  - All variants land at T6–7 / T7: Gamble + Mana Vault + Ancient Tomb · Jeska's Will instead of Vault · Grim Monolith instead of Tomb · Chrome Mox instead of Gamble.
  - Even zero Game Changers is only about 4 points worse at T6.
  - The limit is card access, finding the single Clock of Omens, not mana. Ancient Tomb (€108, and its only copy is in Eldrazi Stampede) is a cheap cut.
- **Availability** (`free_pool.py --check`; the Moxfield CSV is from 2026-07-11):
  - 34 cards are unowned (≈ €117).
  - About 16 are owned but every copy is deployed (≈ €350 to buy second copies): Ancient Tomb, Deflecting Swat, Mox Amber, Sword of Feast and Famine, Tezzeret, Gamble, Goldspan, KCI, Ballista, Hellkite, Celebrant, Valakut Awakening, Light Up the Stage, Chaos Warp, Lotus Petal, War Room.
  - Wheel of Fortune has no price in the data. It's a Reserved List card, so likely expensive (unverified).

The buy figures are deck_doctor's indicative Scryfall prices. They count your owned copies as free, but many of those copies are deployed elsewhere (not contention-checked yet). The Moxfield CSV dates from 2026-07-11.

## Per deck

### Magda, Brazen Outlaw — fastest, and the most robust in the lab
- **Engine.** "Whenever a Dwarf you control becomes tapped, create a Treasure." Attacking taps the Dwarves, so every combat pays for the next one.
  - Aggravated Assault costs 5 per extra combat. Hellkite Charger costs 7, and Magda can tutor it straight onto the battlefield by sacrificing five Treasures.
  - Thorin, Company's Leader adds 2 Treasures for each Dwarf that connects. With Assault in play, two connecting Dwarves are enough to sustain the loop.
- **Combos in the list (8).** Magda / Thorin CL / Neheb / Ancient Copper / Sword of Feast and Famine, each with Aggravated Assault; Thorin CL / Sword of F&F with Hellkite; Combat Celebrant + Helm of the Host.
- **Why it survives the blocked test.** The Treasures come from *tapping*, not from connecting, so the extra combats still happen.
- **Weak spots.** Magda is a 2/1 that dies to everything. The lab never removes her, and it never kills any of the Dwarves either. Realistically this is "fast and fragile".

### Smaug the Impenetrable — the combo deck
- **Engine.** "Whenever Smaug is dealt noncombat damage, create that many Treasure tokens." The commander is half of every combo.
  - **Infinite mana:** Mayhem Devil, Havoc Jester (sacrifice a Treasure → ping Smaug → +1) or Chain Lightning (RR copy loop, +1 each time).
  - **Sinks that win:** Torment of Hailfire, Walking Ballista, Stone-Giant, any drain payoff, or Xorn with Devil/Jester.
  - **Stone-Giant of High Pass** (a Hobbit card) loops at net-zero Treasure, so it needs a payoff: Mirkwood Bats, Marionette Apprentice, Disciple of the Vault or Reckless Fireweaver.
- **Strengths.** The kill doesn't go through combat, so blockers don't slow it at all. Four tutors find the missing piece. It's also the cheapest build.
- **Weak spots.**
  - Smaug costs 7; the median cast turn is around T6–7.
  - Exile, bounce or tuck stops it, since indestructible doesn't help against those.
  - It has the fewest Hobbit cards (15).
- **Excluded from the kill model.** Pyrohemia is in the list, but its loop hits you too, so it only counts as a board wipe here.

### Dáin of the Ancient Halls — the most Hobbit cards, a steady aggro deck
- **Engine.** Each attack deals damage equal to your Dwarf count to *every* opponent, and blockers don't stop that. Bifur doubles Dwarf triggers once you have an enduring story.
- **Backup combos.** Magda and Thorin, Company's Leader are in the 99 for Assault/Hellkite loops.
- **Strengths.** The most Hobbit cards (29), and its table damage ignores blockers.
- **Weak spots.**
  - It's the slowest deck to finish the whole table.
  - At 5 mana, Dáin arrives around T5. He has haste, though, so he attacks the turn he lands.
  - It's the most expensive build. Dáin alone costs about €47.

### Thranduil, the Elvenking — the slowest as drafted
- **Kill lines.**
  - **Umbral Mantle** on Priest of Titania, Elvish Archdruid or Marwyn makes infinite green mana. This line doesn't need Thranduil.
  - **Thranduil plus a graveyard** holding Devoted Druid and one of Immaculate Magistrate, Timberwatch Elf or Greenhilt Trainee also makes infinite mana.
  - Both lines need a sink: Ezuri, Walking Ballista, or Chord/Finale to fetch one.
- **The problem.** Neither combo line assembles often in this list. The graveyard line peaks at about 5% of games on any turn, because the list has too few ways to put specific cards into the graveyard. Most kills (57%) come from an Ezuri or Craterhoof overrun, which is combat and slows down once blocked.
- **Levers to try (unlabbed).**
  - More Mantle-style untappers, for example Staff of Domination.
  - More ways to put chosen cards in the graveyard.
  - Cutting the weakest Hobbit filler.
  - Per the lab-before-proposing rule, none of these count until they're measured.

## Model caveats (all four)
- **Goldfish:** no blockers apart from the crude 50% sensitivity, no removal and no counterspells. Mana is lands plus rocks, and colours are ignored.
- **Combat damage spills across opponents**, as an unblocked board would split its attackers.
- **Smothering Tithe** is modelled as +2 Treasures per round, which assumes opponents never pay.
- **Not modelled:** Cadric/myriad copies, Fable's flip, or card draw beyond a flat table.
- **Not run yet:** none of the decks has been through the opponent-facing tools (`pod_gauntlet`, `delay_lab`, `vs_dragon_lab`). They need registry entries first.
- **Trust the ranking and the gaps between decks**, not the single-turn decimals.

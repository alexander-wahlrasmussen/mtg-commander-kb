# Magda, Brazen Outlaw: external $100 list vs our Magda builds and the roster (2026-11-28)

**Source:** Budget Pub Stomper, *"Magda Budget Comp 2026"* (YouTube `2XtkdPyWWdo`, uploaded 2026-05-24; Moxfield `Fww7o7Iqh0yiV2MF_MkV6w`). The user pasted it in full.

The pitch: "one of the most powerful decks at $100", "virtually always ready to go on turn 4", and wins "on the stack, at instant speed, without casting a single spell".

- **Saved as** `decks/considering/dwarven-hoard-magda-external-20261128.txt`. It is 100 cards and mono-red, with **0/3 Game Changers** and 24 Mountains. All cards are legal.
- **Lab:** the existing `scripts/hob_clock_lab.py`, new mode `magda_ext` (class `MagdaExt`, built on our `MagdaTurbo` engine) at 20 000 trials, seed 20261123.
- **Roster overlay:** `scripts/magda_meta_lab.py --cands magda_ext,magda_turbo`.

## How it relates to what we already built

This is the same deck family as our 2026-11-23 turbo build (dwarven-hoard-magda-turbo-20261123, not kept). That build was itself distilled from six cEDH Magda lists.

They share **41 nonbasic card names**, including the whole engine:
- Magda + Clock of Omens + an artifact Dwarf (Universal Automaton, Three Tree Mascot, Barkform Harvester, Bloodline Pretender, Torque, Coating, Mimic, Adaptive Automaton, Mirror of the Forebears)
- Battered Golem + Maskwood Nexus
- The Vehicle and tap-land Treasure engine
- Xorn

`find_combos` finds the same family, about 10 complete combos.

**Where the external list differs:**

| | External $100 list | Our turbo build |
|---|---|---|
| Finisher | *Through the loop:* infinite tapped Treasures → fetch Maskwood Nexus (every creature becomes a fetchable Dragon) → Xorn or Battered Golem for **untapped** Treasures → **Skarrgan Hellkite** pings the table. Backups: Barkform Harvester + Pyrite Spellbomb, Magda the Hoardmaster (4/4 hasty flyers). | Grinding Station (Magda fetches it; mills out the table), plus in-play pingers (Fireweaver, Detonator, Ballista) |
| Fast mana / tutors | Sol Ring, Simian Spirit Guide, Strike It Rich | Mana Vault, Ancient Tomb, Jeska's Will, Lotus Petal, Rite of Flame, Mox Amber, Urza's Saga, Inventors' Fair, Gamble-free tutors (Goblin Engineer, Tezzeret, Reckless Handling) |
| Interaction | **Heavy and mostly free:** Pyrokinesis, Thunderclap, Galvanic Blast, Bolt, Abrade, Bottle-Cap Blast, Stoke, Zoyowa's, Wild Magic Surge, Mogg Salvage, REB, Return the Favor, Ricochet Trap, Flare of Duplication, Pithing Needle, Disruptor Flute | Lighter: Pyroblast, Swat, Redirect, Malfunction, Abrade |
| Light stax | Thorn of Amethyst, God-Pharaoh's Statue, Dwarven Miner, Blast Zone | None (Blood Moon, Torpor Orb and similar were left out as a house-rule call) |

All card text was read on 2026-11-28 from the Scryfall bulk. The Hellkite kill checks out:
- Skarrgan Hellkite is a Dragon, so Magda can fetch it straight onto the battlefield.
- Riot lets it enter with the +1/+1 counter, which turns on {3}{R}: 2 damage divided.
- Infinite untapped Treasures make that unlimited.

## Clock (same model, same seed)

| Build | Decap / table median | P(table ≤ T4) | ≤ T5 | ≤ T6 | ≤ T7 | Kills from the Clock loop |
|---|---|---|---|---|---|---|
| **External $100 list (0 GC)** | **T6 / T6** | 10% | 31% | 57% | 78% | 98% |
| Our turbo (3 GC: Vault, Jeska's Will, Tomb) | T5 / T6 | 18% | 50% | 76% | 90% | 97% |
| Our turbo with zero GCs | T6 / T6 | — | 46% | 73% | 89% | — |

**Clock: T6 decap / T6 table (lab 2026-11-28).**

> **Superseded clock, later the same day:** the tap engine was fixed after the creator's goldfish video. The current figures are external **T6/T6, 36% by T5** and hybrid **T5/T5, 52% by T5**. See "Creator's mulligan and goldfish guide" at the end. The tables below are the pre-fix figures, kept for the record.

**"Turn four, game after game" is not borne out.** The goldfish has the table dead by T4 only 10% of the time. The creator's own words are softer: "ready to win" by T4, "not actually going to win on turn four". Even read that way, the model gets there about one game in three by T5.

**It is about 15 points slower than our turbo at every turn**, and the Game Changers are not the reason: our zero-GC turbo still beats it 46% to 31% by T5. The gap comes from tutors and burst mana: Urza's Saga, Inventors' Fair, Goblin Engineer, Tezzeret, Lotus Petal and the rituals.

## Against the roster (`magda_meta_lab`)

| Build | RACE | INTER | Rank | Head-to-head | Glass stress (TAX 0.9, 3 turns lost per answer) | Interaction P(disrupt T6/T7) |
|---|---|---|---|---|---|---|
| **External $100** | **79%** | **78%** | **#1 of 18** | favoured 17/17; closest are Lightning War 75% and Genome 78% | **62%, still #1** (Genome 49%) | **72% / 75%** |
| Our turbo | 88% | 86% | #1 of 18 | favoured 17/17 | 68%, #1 | 60% / 64% |

Par is 25%. Without a Magda in the field, the best roster deck (Genome) wins about 52%.

**Reading:** either build would be the strongest deck on the roster by a wide margin. The external list gives up about 8 points of win rate for **much more interaction**, the best of any deck measured: 75% P(disrupt at T7), against 64% for our turbo and 71% for Lightning War, the roster's best.

## Cost (free_pool --check + Scryfall prices, 2026-11-28)

| Build | Unowned | Locked in other decks | Total to build without stripping anything |
|---|---|---|---|
| **External $100** | 57 cards ≈ **€110** | **1** (War Room €3, in Mass Production) | **≈ €113** |
| Our turbo | 50 cards ≈ €115 | 9 ≈ €283 (Ancient Tomb €108, Deflecting Swat, Mox Amber…) | ≈ €398, or pull from donor decks |

**Top unowned for the external list:** Xorn €16, Clown Car €13, Gimli €12, Magda €7, Dwarven Armorer €6, then mostly under €5.

## Verdict

This is the **best external list evaluated today, and a strong practical way into Magda**:
- **Clock:** T6 decap / T6 table (lab 2026-11-28).
- **Roster:** #1 of 18, at 78–79%.
- **Interaction:** the deepest of anything measured.
- **Cost:** about €113, with almost no contention.

It is **not faster than our turbo build.** Our turbo is still a turn ahead (50% vs 31% by T5) and wins 86% vs 78%. But reaching that last turn costs about €285 more, or stripping Ancient Tomb, Swat and Mox Amber from other decks.

**The obvious hybrid is our turbo's speed package on this list's shell.** Add Urza's Saga, Inventors' Fair, Goblin Engineer, Tezzeret, Lotus Petal and Grinding Station, cutting some of its stax and duplicate removal. That is a lab question, not a claim, and it needs a run before any purchase.

**House-rule flags:**
- Thorn of Amethyst, God-Pharaoh's Statue, Disruptor Flute and Pithing Needle are light symmetric or targeted taxes, not MLD. Dwarven Miner and Blast Zone are single-target.
- Like the turbo, it is cEDH-speed against a roster that tops out at T8. The pod should know before it lands (see the Hobbit bake-off note).

## Hybrid: external shell + turbo speed (labbed 2026-11-28, user request)

**Lists:**
- dwarven-hoard-magda-hybrid-20261128 (0 GC; not kept)
- `decks/considering/dwarven-hoard-magda-hybrid-free-20261128.txt` (0 GC, **zero contended cards**: the recommended build)

**Lab:** `hob_clock_lab --mode magda_hybrid`, plus `--mode hybrid_gc` for the Game Changer variants. Class `MagdaHybrid` accepts either finish: the external list's Hellkite line through the loop, or turbo's Grinding Station and in-play pingers.

**Swap:**
- **Kept whole:** the external list's interaction suite.
- **Added:** turbo's speed package. That is Urza's Saga and Inventors' Fair (replacing 2 Mountains), Goblin Engineer, Tezzeret, Reckless Handling, Lotus Petal, Rite of Flame, Mox Amber, Firdoch Core, Arcane Signet, Light Up the Stage, Reckless Impulse, Grinding Station and Roaming Throne.
- **Cut:** Thorn of Amethyst, God-Pharaoh's Statue, Spine of Ish Sah, Dwarven Miner, Chiss-Goria, Gadrak, Gogo, Glóin, Plundering Barbarian, Prophetic Ravings, Disruptor Flute and Unlicensed Hearse.

| Build | GC | Decap / table | P(table ≤ T4) | ≤ T5 | ≤ T6 | ≤ T7 | INTER P(win) | Interaction (T7) | Cost to build |
|---|---|---|---|---|---|---|---|---|---|
| External $100 | 0 | T6 / T6 | 10% | 31% | 57% | 78% | 78% | 75% | ≈ €113, 1 contended |
| **Hybrid (contention-free)** | 0 | **T6 / T6** | 15% | **45%** | **73%** | 90% | about 86% | 74% | **≈ €112, 0 contended** |
| Hybrid as first built | 0 | T6 / T6 | 17% | 46% | 74% | 90% | 86% | 74% | ≈ €107 + 5 contended (Mox Amber €59, Tezzeret €24, Petal, Light Up the Stage, War Room) |
| Hybrid + Vault + Jeska's Will + Tomb | 3 | T6 / T6 | — | 50% | 77% | 91% | — | — | + Ancient Tomb €108 (locked) |
| Our turbo | 3 | T5 / T6 | 18% | 50% | 76% | 90% | 86% | 64% | ≈ €398 incl. contention |

**Clock (contention-free hybrid): T6 decap / T6 table (lab 2026-11-28).** It is 45% by T5. *This is the pre-fix figure. The current figure is T5 decap / T5 table, 52% by T5 (lab 2026-11-28, tap-engine fix); see the end of this doc.*

The INTER figure for the contention-free version is estimated from the hybrid as first built. Its clock is within 1 point, and the overlay was run on the first version: RACE 87%, INTER 86%, #1 of 18, favoured 17/17, and still 68% under glass stress.

**Findings:**
1. **The speed gap was the package, not the Game Changers.** Swapping in turbo's tutors and burst mana lifts the external shell from 31% to 45–46% by T5. That equals our zero-GC turbo (46%), and the full 3-GC turbo is only 4 points ahead.
2. **The borrowed cards don't matter.** Removing Mox Amber, Tezzeret, Petal, Light Up the Stage and War Room costs about 1 point at T5 and T6. Mox Amber (€59, in Crystal Sickness and Lorehold) is not worth pulling.
3. **The hybrid keeps the external list's interaction** (74% P(disrupt at T7)), against 64% for our turbo. It ties turbo in pod win rate (86% INTER).
4. **Game Changers buy about 4 points** (46% → 50% by T5). That is the same as on the turbo build. Ancient Tomb (€108, locked) is still not worth it.

**Recommendation:** if Magda gets built, build **`dwarven-hoard-magda-hybrid-free-20261128.txt`**.
- About €112 in new cards, with no cards pulled from active decks.
- 0 GC, Clock: T5 decap / T5 table (lab 2026-11-28, after the tap-engine fix; it was T6/T6 before).
- Turbo-level win rate (#1 of 18, about 86%) with the deepest interaction measured.
- Its 3 empty Game Changer slots are a later +4-point option.

**Not yet done:**
- A fresh Moxfield export to confirm the "unowned" count.
- Price checks on the Reserved-List-free buy list (Lotus Petal is unpriced in the bulk file, but it's cut in the free version).
- A registry entry and the opponent-facing labs if it's promoted.
- Telling the pod: this is cEDH speed.

## Play analysis: which is simpler, which is more engaging (2026-11-28, user request)

The user is keeping only the two Magda builds: the external list and the contention-free hybrid.

**Lab:** `scripts/magda_play_lab.py`, at 20 000 games each with seed 20261123. It runs the same goldfish engines as the clock lab, with instrumentation added.
- **Measured:** how the kill is executed, library searches, decision cards cast, interaction held on opponents' turns, table-facing permanents, game length and variety.
- **Hand-judged:** the decision-card categories (`DECISION` table). Card text for every differing card and every kill piece was read on 2026-11-28.

**Context:** the lists share 90 of 100 cards. Every difference below comes from ten swaps.
- **Hybrid adds:** four tutors (Urza's Saga, Inventors' Fair, Goblin Engineer, Reckless Handling), mana (Rite, Signet, Firdoch, Throne, Impulse) and Grinding Station.
- **External adds:** taxes (Thorn of Amethyst, God-Pharaoh's Statue), targeted hate (Disruptor Flute, Dwarven Miner, Spine, Hearse) and slow value (Chiss-Goria, Gadrak, Prophetic Ravings, War Room).

| | External $100 | Hybrid (contention-free) |
|---|---|---|
| Table kill median / IQR / spread (sd) | T6 / T5–T7 / 1.65 turns | T6 / T5–T7 / **1.37 turns** |
| Turns played before the kill (mean) | **6.4** | 5.8 |
| Kill once the loop is live | Nexus → Xorn → Skarrgan Hellkite (98%) | **Grinding Station (99%)** |
| Magda fetches / extra cards to finish | 2.6 / 2.9 | **0.9 / 1.0** |
| Engine found by searching (Magda fetch or a tutor) | 88% | 88% |
| Library searches per game | 1.15 | 1.21 |
| Tutor cards cast per game | 0 | 0.48 |
| Table-read decision cards cast per game (name, target or goad an opponent's card) | **0.92** | 0.46 |
| Sequencing cards cast per game (Thorn self-tax, loot, War Room / rituals, Impulse) | 0.55 | 0.35 |
| Interaction held on opponents' turns (mean in hand) | 1.32 | 1.26 |
| P(holding 2 or more pieces at T4) | 40% | 40% |
| Table-facing permanents deployed by the kill | **0.98** | 0.33 |
| Game-shape variety (entropy over Clock source × enabler × kill turn) | **6.18 bits** | 6.03 bits |
| Most common single game shape | 8.2% of kills | 9.9% |

**Simpler to play: the hybrid.**
1. **The finish is one card.** Once the Clock loop runs, Magda fetches Grinding Station. Each loop Treasure *entering* untaps it, and tap + sacrifice a tapped Treasure mills 3. No colour or untapped mana is needed.
   - The external list's robust finish is a three-fetch chain with two rules traps. Xorn is an Elemental, so Magda can fetch it only *after* Maskwood Nexus makes it a Dragon. Skarrgan Hellkite's riot must be the **+1/+1 counter**, not haste, or its ping ability never turns on.
   - The external list's shortcut, fetching Magda the Hoardmaster through Nexus (1.6 fetches), gives up the instant-speed, fog-proof kill the creator pitched. It is a sorcery-speed combat kill.
2. **Its clock is tighter** (sd 1.37 vs 1.65 turns), so it is easier to plan a game around.
3. **Its extra decisions are library searches**, which are learnable once you know the combo map. The external list's extra decisions are table reads: what to name with Flute, which nonbasic to Miner, when Spine is worth 7 mana. It also has a self-tax to sequence around: Thorn of Amethyst taxes *your* noncreature spells too, which the goldfish does not model, so the external clock is mildly optimistic.

**More engaging: the external list**, at the cost of being harder.
1. **About 0.6 more turns per game** before the kill.
2. **Twice the table-read decisions.**
3. **Three times the table-facing permanents.** The taxes and targeted hate give you something to do about the opponents, not just your combo.
4. **Slightly more game-to-game variety** from the wider kill-turn spread, and a longer, more puzzle-like finish.

The stax pieces cut both ways for the table. Thorn and Statue make opponents' turns worse, which some pods read as feel-bad.

**What does *not* differ:**
- The opening five turns play almost identically: the same engine, found the same way 88% of the time.
- The same enablers (Universal Automaton about 35%).
- The same instant-speed interaction held on opponents' turns (about 1.3 cards; 40% hold two or more by T4).
- The external list's interaction edge is its *permanents*, not its instants.

**Caveats:**
- **Grinding Station is a mill kill.** Each opponent gets an upkeep before their draw, and an Eldrazi titan's shuffle trigger undoes it. The hybrid still runs the full Nexus / Xorn / Hellkite line as the backup, so a hybrid pilot should learn both finishers.
- **Goldfish model.** No opponent acts, and stax effects on opponents are not modelled.

**Verdict:**
- **The hybrid is simpler.** Its plan is "assemble the loop, fetch Station". It is the better first Magda deck and is faster.
- **The external list is more engaging,** with longer games, more decisions aimed at opponents and a harder finish. It is the deck to graduate to if the hybrid feels too solitaire.

## How the turns play out (`magda_play_lab.py --turns`, 20 000 games each)

These are end-of-turn states as a share of all games, with the external list first and the hybrid second.

| Turn | Mana available | Magda in play | Clock of Omens in play | An enabler in play | Table dead | Cards in hand | What typically happens |
|---|---|---|---|---|---|---|---|
| T1 | 1.1 | 6% / 6% | 0 | 7% | 0 | 5.1 | Land plus a 1-drop: Universal Automaton, Clown Car or Strike It Rich. Rarely Magda off Spirit Guide or Rite. |
| T2 | 2.1 | **92% / 86%** | 0 | 18% / 19% | 0 | 4.8 | **Magda.** In the hybrid, Arcane Signet and Firdoch Core create a real "Magda or rock" choice; the goldfish takes the rock. |
| T3 | 3.6 | 99% | 5% | 43% / 49% | 1% | 3.7 | Vehicles and artifact bodies: Copter, Flywheel Racer, Three Tree Mascot, Battered Golem. Crewing taps Dwarves, so Magda makes Treasures. |
| T4 | 5.4 | 99% | 21% / 26% | 59% / 68% | 10% / 15% | 2.7 | Hard-cast Clock (5% / 10%) or keep stacking Treasures. Nexus, Xorn and Gimli come down. |
| T5 | 7.0 | 100% | 45% / 55% | 71% / 82% | **31% / 45%** | 2.2 | **Sacrifice 5 Treasures to fetch Clock** (25% / 30% of games that turn), loop, finish. |
| T6 | 8.2 | 100% | 68% / 79% | 81% / 91% | **57% / 73%** | 2.1 | Same, for the games that were one piece short. External late games add Spine, Statue and Chiss-Goria. |
| T7 | 8.9 | 100% | 84% / 92% | 89% / 96% | 78% / 90% | 2.2 | Stragglers: the Clock is found by T7 in 84% / 92% of games. |
| T8 | 9.3 | 100% | 93% / 97% | 94% / 98% | 90% / 97% | 2.6 | — |

**The shape:** Magda T2, build a Treasure-making board T3–T4, Magda fetches Clock T5–T6, then win.
- The hand is nearly empty by T5, about 2 cards, which are mostly the instant-speed interaction you're holding.
- The decks diverge at T4–T6. The hybrid's tutors put Clock in play about 10 points more often by T5–T6.
- The external list's slow cards (Spine, Statue, Chiss-Goria) show up in the T6+ games it hasn't won yet.

**Sample T6 games** (the first such game in the seed):
- **External:** Mutavault, Mountain; T3 Strike It Rich + Hoverbike; T4 Axgard Cavalry + Glóin; T5 Chiss-Goria; T6 Liquimetal Coating, then Magda fetches Clock and the loop runs. The finish is Nexus → Xorn → Hellkite (3 fetches).
- **Hybrid:** T1 Rite of Flame + Axgard Cavalry; T3 Dwarven Bloodboiler; T4 Face-Breaker; T5 Gogo + Roaming Throne; T6 Magda fetches Clock, the loop runs, then she fetches Grinding Station (1 fetch).

## Price (English printings only, `scripts/deck_price_en.py`, 2026-11-28)

Each card is priced at its cheapest English paper printing, using non-foil Cardmarket EUR and TCGplayer USD from the Scryfall API. Ownership comes from `free_pool --check`.

| | External $100 | Hybrid (contention-free) |
|---|---|---|
| **Full deck at retail** | **€116 / $110** | **€218 / $217** |
| Unowned, to buy | 57 cards · **€92 / $80** | 54 cards · **€93 / $85** |
| Owned, in another deck | 1 (War Room, €2) | 0 |
| Owned and free | 42 cards · €22 | 46 cards · €125 |

**Why the full prices differ:** about €100 of the hybrid's price is cards you already own and have free: Urza's Saga €41, Roaming Throne €39, Inventors' Fair €13 and Goblin Engineer €10. **The out-of-pocket cost is the same, about €92–93 each.**

**Top buys (both lists):** Gimli of the Glittering Caves €12, Xorn €12, Clown Car €8, Magda €6.50, Dwarven Armorer €6, Grinding Station €5 (hybrid only), Clock of Omens €3.50.

These replace the earlier oracle-bulk estimates of €110–113. Prices are a 2026-11-28 snapshot from the API, and ownership is as of the 2026-07-11 Moxfield export.

## Creator's mulligan and goldfish guide (YouTube `l-C0QXRWx7k`, 2026-05-25), checked 2026-11-28

Budget Pub Stomper's companion video, about 33 minutes, plays three goldfish hands live. I read the transcript in full.

**What it shows:**
- **Keep rule:** lands, a Dwarf or artifact Dwarf, and a way to tap creatures (Springleaf Drum, a Vehicle). Interaction is a bonus.
  - He ships a 1-lander even when the rest of the hand is strong.
  - He ships a Maskwood Nexus hand that is short on Dwarves.
  - He says going to six is rare: "second time in like 30" hands.
  - In his own game 3 he kept a 1-lander with Sol Ring, missed land drops and red mana, and stalled.
- **Pilot pattern:**
  - Magda T1–2.
  - Clown Car crew is a 0-mana way to tap Dwarves for Treasures. Attacking Dwarves make Treasures even when blocked.
  - Gogo copies Magda for double triggers. Axgard Cavalry taps itself.
  - **Don't go off main phase.** Sit on 10 or more Treasures and win at instant speed in response to removal or someone else's win. With 20 Treasures you can win "on top" of their answer.
- **Finish order:**
  - Plan A: Maskwood Nexus → Xorn → Skarrgan Hellkite. His "go-to", and riot is the counter.
  - Plan B: Barkform Harvester + Pyrite Spellbomb. This needs Xorn or Golem mana, not Nexus.
  - Battered Golem + Nexus + a Vehicle, if Xorn is answered.
  - Plan C: Magda the Hoardmaster tokens. Sorcery speed, for when there is no infinite mana.
- **His hands:**
  - Game 1: "close to a turn three", won T4.
  - Game 2: mulled to 5 and still went off.
  - Game 3: the 1-land keep, a stumbling T5-ish win through combat with Gogo.

**What it changed: the tap engine had four blind spots.** All of them are in *both* kept lists. Card text read 2026-11-28; pinned by `tests/test_magda_tap_engine_regression.py`.
- **Dwarven Bloodboiler.** "Tap an untapped Dwarf you control" has no {T} symbol, so it taps every Dwarf, summoning-sick ones included.
- **Dermotaxi.** "Tap two untapped creatures" is a mass tapper the same way.
- **Axgard Cavalry.** It taps itself.
- **Gogo and Roaming Throne.** Gogo copying Magda, and Throne naming Dwarf, each double Magda's trigger.

| Build (0 GC) | Before fix: decap/table, ≤T4 / T5 / T6 / T7 | **After fix** | Roster overlay after fix (RACE / INTER, rank) |
|---|---|---|---|
| External $100 | T6/T6 · 10 / 31 / 57 / 78% | **T6/T6 · 11 / 36 / 64 / 83%** | 82% / 81%, #1 of 18; favoured 17/17; glass TAX 0.9 slip 3 → 64% |
| Hybrid (contention-free) | T6/T6 · 15 / 45 / 73 / 90% | **T5/T5 · 18 / 52 / 79 / 93%** | 89% / 88%, #1 of 18; favoured 17/17; glass TAX 0.9 slip 3 → 70% |

**Clock: external T6 decap / T6 table; hybrid T5 decap / T5 table (lab 2026-11-28, `hob_clock_lab` with FULL_TAP).**

**Game Changers on the hybrid are now worth about 2 points:** 52% → 54% by T5 with Vault + Jeska's Will + Tomb.

**Play-lab deltas after the fix:**
- External: median T6, sd 1.56, 6.2 turns played.
- Hybrid: median T5, sd 1.28, 5.6 turns played.
- The simplicity and engagement verdict is unchanged.

**Mulligans** (`magda_play_lab.py --mull`):

| Arm | External ≤T5 / ≤T7 | Hybrid ≤T5 / ≤T7 | Cards mulled per game |
|---|---|---|---|
| Free mulligans, 2–5 lands (lab default) | 31 / 78% | 45 / 90% | 0 |
| London (max 2), 2–5 lands | 30 / 76% | 43 / 88% | about 0.4 |
| London, the creator's keep rule (land + Dwarf + tapper) | 33 / 74% | 45 / 84% | about 1.2 |

These arms were run before the tap-engine fix, so they compare mulligan policies, not absolute clocks.

- **London mulligans cost the lab about 1–2 points.** The default free-mulligan model is only slightly optimistic.
- **The strict "must have a tapper" rule buys about 2 points of fast starts and costs 4–6 points of T7 reliability**, because it ships too many hands. Use it as a tiebreaker, not a hard rule.
- **His real mulligan rate is lower.** Going to six about 2 times in 30 means he keeps looser than the rule he states. The loose keep is right except on 1-landers, which the video itself shows going wrong.
- **Red mana is not a deck problem.** A hard red source (Mountain, Barbarian Ring, Signet, Spirit Guide) is in the opening hand plus the first two draws in **96–97%** of games for both lists. His game-3 stall was the 1-land keep.

**The "turn 4 almost every game" claim still doesn't hold up.** The external list has the table dead by T4 in 11% of games and by T5 in 36%.
- His own demos match the lab: T4 at best, then T4–T5.
- "Ready at T4" in his sense means holding the loop at instant speed, which the goldfish treats as an immediate kill. That still doesn't add turns.

**The pilot lesson that the goldfish can't price** applies to both lists, since the engine is shared:
- Hold the assembled loop until an opponent's end step, or until something is pointed at Magda.
- Keep a second 5-Treasure fetch in reserve so you can re-fetch an answered piece.
- This is the real skill in the deck, and it makes the deck more engaging to play than the goldfish metrics suggest.

## What the hybrid gives up: the external list's hate, measured (2026-12-05, user request)

**Question:** the external list is a budget-cEDH player's build. Its ten non-hybrid cards are mostly hate (Spine of Ish Sah, Disruptor Flute, Thorn of Amethyst, God-Pharaoh's Statue, Dwarven Miner, Unlicensed Hearse) plus slow value. What does the hybrid lose by cutting them?

**Why earlier numbers could not see it:** both lists were scored with the same answer suite (`magda_meta_lab.EXT_ANS`: instants and Pithing Needle). The hate pieces scored zero, and so did the fact that **Magda can fetch any of them at instant speed** ("search your library for an artifact or Dragon card, put it onto the battlefield"). Card text for every piece was read 2026-12-05.

**What was added (all opt-in, published numbers unchanged when off; pinned by `tests/test_magda_hate_model.py`):**
- `delay_lab.simulate(fetch=...)`: on our turn K, with probability p(K), every unseen Magda-fetchable answer is live at 0 land mana. Fetched Spine = instant-speed removal; Flute and Needle = Revoker-class statics; Pyrite Spellbomb (in every list) = 2 damage.
- `hob_clock_lab.py --mode fetch`: p(K) = P(Magda out with 5 spare Treasures after the goldfish's own spend | game not yet won) ≈ **22–38%** by T5–T8 for every list (the *floor*). `--fetch bank` assumes a pilot who banks Treasures: 60%.
- Drawn Spine (own-turn, 7 mana) and Flute (static, 2) in the answer suites of the lists that run them.
- `lock_lab.CATALOG`: Thorn (MANATAX τ 1.0, noncreature only) and Statue (τ 4.0, one-sided double Sphere). `pod_gauntlet.simulate_vs(tax=...)` pushes the pod's combo turn out by τ/1.4 turns (unbiased; rounding the mean zeroed it).
- New lists, both 100 cards: the considering list dwarven-hoard-magda-hybrid-zhu-20261205 (hybrid with the Zhulodok substitutes) and `dwarven-hoard-magda-hybrid-hate-20261205.txt` (that list −Storm-Kiln Artist −Strike It Rich +Spine +Flute).

**Results** (`magda_meta_lab.py [--pod] --cands magda_ext,magda_ext_hate,magda_hybrid_zhu,magda_hybrid_hate --fetch off|floor|bank --tax-scale 0|0.5|1|2`; 40k trials):

| List | Clock ≤T5 / ≤T7 | Interaction P(disrupt T7): none / +drawn hate / +fetch floor / +fetch bank | Roster INTER P(win) | Vs measured pod (weighted; H&K column) |
|---|---|---|---|---|
| External, as published | 36 / 83% | 75% / — | 81% #1 | 96% (H&K 88%) |
| External, hate + fetch + taxes credited | 36 / 83% | 75 / **77 / 84 / 89%** | **81% #1 (unchanged)** | 97% (H&K 91–92%) |
| Hybrid, Zhulodok subs | 49 / 92% | 74 / — / 82 / 87% | **87% #1** | 98% (H&K 93%) |
| Hybrid + Spine + Flute | 47 / 89% | 77 / — / 84 / 89% | 86% #1 | 98% (H&K 93%) |

Taxes: at the judged τ the external list gains about +1 point vs H&K and nothing elsewhere; at double τ, +2. Two singletons are rarely live by the pod's T6–8.

**Findings:**
1. **The hate is real interaction.** Credited properly, the external list's disruption rises from 75% to 84% (floor) or 89% (banking). Most of that comes from Magda fetching it at instant speed, not from drawing it.
2. **But it doesn't win games here.** The roster win rate doesn't move (81% → 81%), and vs the real pod it moves 96% → 97%. Magda is already the fastest deck at every table you play: T6 table vs your best roster deck's T8 and the pod's medians of T8–T12 (H&K has a T5–6 front edge, which is the one place the hate shows up). In a race you're already winning, stopping the other player rarely matters. It matters only when someone is faster than you, and here no one is.
3. **That's what the creator knows that our pod doesn't need.** In cEDH the opponents threaten T3–5 wins, so a Spine fetch on the Thassa's Oracle turn decides games and the hate earns its slots. In this pod, the hybrid's speed package is worth more: +6 points of roster win rate vs +0 for the hate.
4. **Hybrid + Spine + Flute is a wash:** −2 points by T5 for +3 interaction, −1 roster win rate. Not worth it as a default, but a sensible sideboard if the pod gets faster.

**Not modelled (each named so the verdict can be revisited):**
- Thorn of Amethyst taxes our own noncreature spells too. Not on our clock, so the external list is mildly flattered.
- Magda fetching Statue or Thorn (lock_lab hard-casts them only), which under-credits the taxes.
- Hearse, Miner, Gadrak, Chiss-Goria and the value cards. None answers a combo turn; they matter in long games, which Magda rarely plays.
- Politics. A T5 deck draws focus; the goldfish and the overlay don't model being targeted.

**Verdict unchanged:** build the hybrid with the free Zhulodok substitutes (the considering list dwarven-hoard-magda-hybrid-zhu-20261205). If the pod speeds up to T5 or adds an Abolisher-style lock, re-run with `--fetch floor` and consider the Spine + Flute swap.

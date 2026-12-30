# Creative Destruction — Hearthhull, the Worldseed

## Quick Reference

| Field | Value |
|---|---|
| **Commander** | Hearthhull, the Worldseed ({1}{B}{R}{G}, Legendary Artifact — Spacecraft, 6/7) |
| **Colors** | Jund (BRG) |
| **Archetype** | Land-sacrifice combo (Schumpeter: tear your own lands down, rebuild them bigger) |
| **Pitch** | Once fully stationed, Hearthhull drains each opponent for 2 whenever you sacrifice a land. The deck ramps hard, sacrifices every land in one turn with Zuran Orb or Sylvan Safekeeper, returns them all with Splendid Reclamation or a card like it, and sacrifices them again. |
| **Bracket** | 4. Four Game Changers, no Game Changer fast mana. The infinite loops all need a land that has become a creature, or three cards. No MLD (it only sacrifices its own lands), no extra turns. |
| **Game Changers** | Crop Rotation, Gamble, Jeska's Will, The One Ring (4 of 6; fast mana 0 of 3) |
| **Conversion Check** | **16/20 (5/4/4/3)** · self-assessed 2026-12-30 from the list (re-audit after first games) |
| **Kill Window** | Clock: **T7 decap / T7 table** (lab `cd_rebuild_lab.py --mode creative`, 2026-12-30). The old list measures T8 / T8 in the same lab. |
| **Status** | List rebuilt 2026-12-30, 28 cards, 100% owned. **Physical swap owed** (`Assembly_Guide_2026-12-30.md`). Ground truth: `decks/creative-destruction-20261230.txt`. |

-----

## Commander Rules Text

**Hearthhull, the Worldseed** ({1}{B}{R}{G}, Legendary Artifact — Spacecraft, 6/7). Verified via `card_lookup.py` 2026-12-30.

- **Station** — Tap another creature you control: put charge counters equal to its power on Hearthhull. Sorcery speed only; it's an artifact creature at 8+. *Charge counters stay between turns, and a creature that arrived this turn can charge it.*
- **2+ |** {1}, {T}, Sacrifice a land: Draw two cards. You may play an additional land this turn. *The early engine: a spent fetch land or basic becomes two cards.*
- **8+ |** Flying, vigilance, haste, and "Whenever you sacrifice a land, each opponent loses 2 life." *The drain is inside the 8+ box. Before that, sacrificing lands costs opponents nothing.*

Hearthhull is the main payoff. If it is destroyed on turn 6, the lab's table kill moves from T7 to T8.

-----

## What the Deck Does

The deck spends its first turns on ramp and extra land drops while creatures charge Hearthhull to 8. Then it wins in one turn: float mana, sacrifice every land to Zuran Orb or Sylvan Safekeeper, return them all with Splendid Reclamation, Aftermath Analyst or Will of the Sultai, and sacrifice them again. Each land costs every opponent 2 life per sacrifice, so ten lands sacrificed twice is 40 damage to the whole table without an attack. Until that turn the same cards do ordinary work: fetch lands and basics become cards, and Tannuk, Sabotender and Koth ping the table with every land.

-----

## Kill Lines

**Line 1 — The big sacrifice turn (primary, 87% of kills):** Hearthhull at 8, a free outlet (Zuran Orb or Sylvan Safekeeper) and a mass return (Splendid Reclamation, Aftermath Analyst or Will of the Sultai). Zuran Orb is the best card in the deck: Urza's Saga and Tezzeret both find it. Mayhem Devil and Titania add to every sacrifice.

**Line 2 — A board made of lands (combat, 5% of kills):** Titania's 5/3 Elementals, Scute Swarm's copies and Hearthhull itself (6/7, flying, vigilance, haste) attack one player at a time.

**Line 3 — Landfall damage (2% of kills):** Tannuk, Sabotender and Koth each deal 1 to every opponent per land; Valakut Exploration adds the exiled cards at end of turn. Ob Nixilis costs one player 3 life per land.

**Line 4 — Ashaya + Badgermole Cub + an outlet (combo, 2% of kills):** Ashaya makes the Cub a land. The Cub enters, earthbends itself, and returns each time Zuran Orb or Sylvan Safekeeper sacrifices it. That is endless land sacrifices and landfall, so Hearthhull or any ping kills the table.

**Line 5 — Springheart Nantuko + Lotus Cobra or Tireless Provisioner (combo, 1% of kills):** Springheart must be bestowed on a **land** that is a creature (Badgermole Cub or Ba Sing Se makes one). Each new land taps for one mana, Cobra or Provisioner adds the other, and that pays {1}{G} for the next copy.

-----

## Kill Window

- **Goldfish:** Clock **T7 decap / T7 table** (lab `scripts/cd_rebuild_lab.py --mode creative`, 40,000 games on `creative-destruction-20261230.txt`, 2026-12-30). Table kill by T5 4%, T6 28%, T7 68%, T8 89%, T10 98%.
- **The lab changed too.** The old T9 / T11 came from `ws_clock_lab.py`, which made Hearthhull charge in a single turn and left out the big sacrifice turn. Measured the same way, the rebuild gains about one turn: T8 / T8 → T7 / T7.
- **Through interaction** (same lab, 8,000 to 10,000 games a row, 2026-12-30):

| Situation | Decap / table | Table by T6 | T7 | T8 | T10 |
|---|---|---|---|---|---|
| Opponents chump-block | T7 / T7 | 27% | 65% | 87% | 97% |
| No combat damage at all | T7 / T7 | 26% | 64% | 86% | 97% |
| One opponent gains 6 life a turn | T7 / T7 | 19% | 51% | 78% | 95% |
| Creatures wiped on turn 6 | T9 / T9 | 26% | 31% | 49% | 87% |
| Hearthhull destroyed on turn 6 | T7 / T8 | 27% | 49% | 77% | 96% |
| Zuran Orb removed | T7 / T7 | 20% | 57% | 83% | 97% |
| Graveyard exiled on turn 6 | T7 / T7 | 27% | 62% | 86% | 97% |

- **With opponents who remove, sweep, counter and race** (the lab's `pod` scenario, 6,000 games, 2026-12-30): the new list won 72% and the old one 47%. How often opponents have an answer is a judgment, so trust the gap more than the percentages.
- **With 2 mana kept up** (`scripts/protected_clock.py`, 4,000 games, 2026-12-30): still T7 decap / T7 table, and 71% of games kill one player by T7 instead of 74%. Holding mana is cheap here. Having something to spend it on is not: an answer to a counterspell is in hand for 13% of kills.
- **Against the pod model** (2026-12-30): 67% against the combo pod (`pod_gauntlet.py`), 45% in a random four-deck pod of this collection (`self_meta_lab.py`, 3rd of 20). This lab plays the deck's combos more fully than some other decks' labs do, which flatters it a little.

-----

## Conversion Check — 16/20 (self-assessed 2026-12-30)

Scored from the list per `reference/REF_The_Conversion_Check.md`. Four judged axes; the clock is measured.

| Axis | Score | Rationale |
|---|---|---|
| **Core Loop** | **5/5** | The loop is the deck: well over 18 cards play extra lands, sacrifice them, return them or pay you for it, on top of 42 lands. |
| **Kill Reliability** | **4/5** | One fast line that rarely needs combat, with three mass returns and two free outlets. Four smaller lines share its cards, so it isn't a 5. |
| **Durability** | **4/5** | Losing Zuran Orb or the graveyard barely moves the clock; losing Hearthhull costs a turn. A creature wipe is the worst case and costs about two. |
| **Interaction** | **3/5** | Eight cheap instants, plus The Meathook Massacre and two utility lands. Down from twelve before the rebuild. |

**Reading:** limited by Interaction. The rebuild traded removal for speed on purpose: four to ten pieces gave the same win rate in the lab, and none was worse.

-----

## Durability

Lands in the graveyard are a resource here. Crucible of Worlds, Ramunap Excavator, Icetill Explorer and Life from the Loam replay them one at a time, and the three mass returns bring them all back. Hearthhull is a noncreature artifact until it reaches 8, so creature wipes miss it while it charges. What hurts is a wipe *before* it is charged, because the creatures are the fuel. The dangerous moment is the big turn itself: with every land sacrificed, a countered mass return leaves nothing.

-----

## Interaction Package

**8 pieces, all instants.** Removal: Infernal Grasp, Bitter Triumph (creature or planeswalker), Beast Within, Tear Asunder (any nonland permanent when kicked), Rakdos Charm (artifact, or a whole graveyard). Protection: Deflecting Swat, Heroic Intervention, Obscuring Haze (free while Hearthhull is on the battlefield; stops all damage from opponents' creatures for a turn).

**Partial answers:** The Meathook Massacre (sweeper), Boseiju, Who Endures (artifact, enchantment or nonbasic land), Bojuka Bog (one graveyard).

-----

## Known Weaknesses

- **A creature wipe before Hearthhull is charged.** The lab's worst case: T7 becomes T9.
- **No counterspells.** A combo that goes off on turn 6 has to be stopped by killing a piece in response, or by winning first. A Grand Abolisher in play turns off every instant on that player's turn.
- **All-in at the end.** Zuran Orb leaves no lands. If the mass return is countered, the game is usually over, and Deflecting Swat is the only card that protects it.
- **Lifegain.** Every 2 life an opponent gains costs one more sacrificed land, so a lifegain player may need a second mass return.

-----

## Don't-Miss Rulings

Card text verified via `card_lookup.py` 2026-12-30.

- **Hearthhull, the Worldseed** — The drain only works at 8 or more charge counters. It counts every land you sacrifice, including fetch lands, Crop Rotation, Harrow and Hearthhull's own draw ability.
- **Splendid Reclamation, Aftermath Analyst, Will of the Sultai** — The lands return tapped, so float the mana you need before you sacrifice them. Unspent mana disappears at the end of the phase, so do it all in one main phase.
- **Springheart Nantuko** — For the endless loop it must be attached to a land that is a creature, not to Lotus Cobra or Tireless Provisioner. Ashaya does not help here, because it only turns nontoken creatures into lands and the copies are tokens.
- **Badgermole Cub and Ba Sing Se** — An earthbent land that dies or is exiled returns to the battlefield tapped. Sacrificing it to Zuran Orb still drains, and it comes back by itself.
- **Titania, Protector of Argoth** — Each land put into your graveyard from the battlefield makes a 5/3, including fetch lands. Tokens from Awaken the Woods are lands too, so they count.
- **Obscuring Haze** — It is free if you control a commander, even while Hearthhull is only an artifact. It stops damage from opponents' creatures only.
- **Curse-Marred Demon** — You discard a card at random after the search, and it can be the card you just found. Cast it with other cards in hand, or search for a land you are happy to have in the graveyard.
- **The One Ring** — Protection from everything needs a cast, and lasts until your next turn.

-----

## Decklist (100 cards)

*The dated `.txt` (`decks/creative-destruction-20261230.txt`) is ground truth; these functional buckets are labels only.*

### Commander (1)
- Hearthhull, the Worldseed

### Sacrifice outlets and mass returns (6)
- Zuran Orb · Sylvan Safekeeper · Evendo Brushrazer · Splendid Reclamation · Aftermath Analyst · Will of the Sultai

### Land recursion (6)
- Crucible of Worlds · Ramunap Excavator · Icetill Explorer · Life from the Loam · Restore · The Gitrog Monster

### Extra land drops (4)
- Azusa, Lost but Seeking · Exploration · Oracle of Mul Daya · Explore

### Land payoffs (10)
- Titania, Protector of Argoth · Scute Swarm · Tannuk, Memorial Ensign · Sabotender · Koth, the Geomancer · Ob Nixilis, the Fallen · Valakut Exploration · Mayhem Devil · Jarad, Golgari Lich Lord · Korvold, Fae-Cursed King

### Combo pieces (3)
- Springheart Nantuko · Ashaya, Soul of the Wild · Badgermole Cub

### Ramp (12)
- Sol Ring · Arcane Signet · Lotus Cobra · Tireless Provisioner · Skittering Precursor · Farseek · Nature's Lore · Cultivate · Skyshroud Claim · Harrow · Awaken the Woods · Jeska's Will *(GC)*

### Tutors (5)
- Crop Rotation *(GC)* · Gamble *(GC)* · Curse-Marred Demon · Formidable Speaker · Tezzeret, Cruel Captain

### Card advantage (2)
- Night's Whisper · The One Ring *(GC)*

### Interaction (9)
- Infernal Grasp · Bitter Triumph · Beast Within · Tear Asunder · Rakdos Charm · Deflecting Swat · Heroic Intervention · Obscuring Haze · The Meathook Massacre

### Lands (42)
- **Basics (14):** 6 Forest · 4 Mountain · 4 Swamp
- **Fetches (14):** Arid Mesa · Bloodstained Mire · Fabled Passage · Marsh Flats · Misty Rainforest · Polluted Delta · Prismatic Vista · Scalding Tarn · Verdant Catacombs · Windswept Heath · Wooded Foothills · Cabaretti Courtyard · Maestros Theater · Riveteers Overlook
- **Duals (8):** Badlands · Taiga · Blood Crypt · Stomping Ground · Overgrown Tomb · Karplusan Forest · Llanowar Wastes · Woodland Cemetery
- **Utility (6):** Command Tower · Yavimaya, Cradle of Growth · Boseiju, Who Endures · Urza's Saga · Ba Sing Se · Bojuka Bog

-----

## Piloting Notes (for borrowers)

- **Mulligan for mana.** Keep two to five lands with ramp or an extra land drop. Any sacrifice outlet or mass return is a bonus.
- **Charge Hearthhull early and often.** Counters stay, and a creature that just arrived can charge it. Attack only with creatures you don't need for charging.
- **Before the big turn, count.** Lands you can sacrifice, times 2, times the number of times you can sacrifice them. Forty life with ten lands needs one full return.
- **Order on the big turn:** tap all lands for mana, sacrifice them, cast the return, sacrifice them again. Hold Heroic Intervention or Deflecting Swat mana if someone can answer Hearthhull.
- **Search for Zuran Orb first,** then for a mass return. Urza's Saga gets the Orb without spending a card.
- **Against a fast combo player,** keep one removal spell ready from turn 5.

-----

## Changelog

- **2026-12-30 (28-card rebuild, €0):** **Out:** the Mazirek + Basking Broodscale combo and its payoffs (Exsanguinate, Syr Konrad, All Will Be One, Natural Order, Victimize), five removal spells, Veil of Summer, slower ramp and value cards, and eight lands. **In:** extra land drops (Azusa, Exploration, Explore), a third mass return (Will of the Sultai), tutors (Curse-Marred Demon, Formidable Speaker, Tezzeret), Jeska's Will, The One Ring, Heroic Intervention, Obscuring Haze, three fetch lands and nine basics. Fetch lands were running out of basics to find, so the basics helped more than any other land change. Table kill by T8 against blockers: 48% → 86% (`cd_rebuild_lab.py`, 4,000 games each). Titania, Scute Swarm and Ob Nixilis stay by choice. Removal went from ten pieces to five, protection from two to three. The deck's roster lab is now `cd_rebuild_lab.py`; the old list is `archive/old_decklists/creative-destruction-20260720.txt`. Full swap list: `Assembly_Guide_2026-12-30.md`.
- **2026-07-20 (Purphoros contention fix, 1 swap, $0):** **−Purphoros, God of the Forge / +Syr Konrad, the Grim.** Physical pull for the vacation pod surfaced a triple allocation of Purphoros (CD + Lorehold + Exile's Return) against **2 owned copies** (CSV single row ×2; no reskin alias). The 2026-07-10 teardown pass had already assigned both (Lorehold keeps its own; the freed Earthbend copy → Exile's Kill Line 5), so CD — shallowest claim (fallback Line 4 + 6th converter) — cedes its slot. Konrad in: 1 free copy (`free_pool.py`), mono-B ⊂ Jund, non-GC (unanchored grep incl. Removed section), `card_lookup` verified. Better-integrated than Purphoros here: converts the Mazirek+Broodscale infinite (each Spawn death = 1/opp), pings every creature sac and creature card binned (Gitrog/Dakmor mill), and his 5/4 body joins Line 4 combat. `deck_doctor` PASS (100 cards, identity, banlist, GC 3/3). **Clock re-verified:** `ws_clock_lab.py` retargeted to `-20260720`, model taught Konrad (converter + death/mill pings), re-run @40k — **table T11 point-identical**; decap +3pp at T9 (50→53%) flips the median label T10→T9 (Konrad's body attacks; combat share 27→31%). `pod_gauntlet_clocks.json` CD entry updated with the measured rows. Pod-overlay oracles not re-harvested (sub-pp shift; Mass Production 07-17 precedent). List `creative-destruction-20260720.txt`; old list archived.
- **2026-07-11:** Built and promoted to the active roster from `world-shapers-tuned-20260709.txt` (precon + free pool + Earthbend the Meta retirement pool; zero further buys). Named *Creative Destruction* 2026-07-05. Registered in `deck_registry` (lab `ws_clock_lab.py --mode creative`). Clock harvested decap T10 / table T11.

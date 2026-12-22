# Proposal: The Dark Lord's Army, "The Nine" direction (Sauron, the Dark Lord)

*Status: **APPLIED 2026-12-21**: the tuned list below is the active deck, `decks/the-dark-lords-army-20261221.txt`. The user asked for a direction that plays to Sauron's strengths the way The Genome Project plays to Kuja's, not another combo deck, using owned cards.*

*Numbers corrected 2026-12-21 (evening) after an audit found errors in the lab. The direction holds; the first version's clocks were about half a turn to a turn too fast. See "What the audit changed".*

- **Recommended list: `decks/the-dark-lords-army-20261221.txt`** (32 cards out, 32 in, **€0**; every card coming in is owned and in no active deck)
- Before the tuning pass: `archive/old_decklists/the-dark-lords-army-nine-20261221.txt` (25 out, 25 in)
- Variant with a drain package: `archive/old_decklists/the-dark-lords-army-nine-drain-20261221.txt` (also €0, see "The two lists the user sent")
- Lab: `../../scripts/dla_ring_lab.py`
- List it replaced ("Current" in the tables): `archive/old_decklists/the-dark-lords-army-20260630.txt`

## Tuning pass (2026-12-21, late)

**The recommended list became `the-dark-lords-army-20261221.txt`.** Eight more swaps, still €0. The sections after this one describe The Nine *before* these swaps, unless they say "tuned".

| Out | In | Why |
|---|---|---|
| Diabolic Intent | Thran Dynamo | Sauron sooner, and recast after a counterspell or removal |
| Cover of Darkness | Prismatic Lens | An 8% dead card on T3 becomes a turn 2 rock |
| Saruman, the White Hand | Wonder | Discarded to the Ring, it gives the whole team flying (needs an Island) |
| Witch-king of Angmar | Palantír of Orthanc | A card or damage every turn, with or without Sauron |
| Reanimate | Worn Powerstone | More early mana: Sauron sooner and more often |
| Mindless Conscription | Proft's Eidetic Memory | Replaces itself, then turns each draw-four into counters |
| 2 Swamp | Fell the Profane, Sink into Stupor | Lands that are also removal; no change in speed |

Each new card is owned and in no active deck. Same six Game Changers, 0 combos, 37 lands. Interaction goes from 15 to 17 pieces.

| Normal blockers unless stated (8,000 games; mixed pod 5,000) | Current | The Nine | **Tuned** |
|---|---|---|---|
| Decap by T7 / T8 / T9 | 14 / 30 / 48 | 35 / 63 / 82 | **43 / 71 / 88** |
| Table by T8 / T9 / T10 | 2 / 7 / 19 | 12 / 38 / 65 | **18 / 49 / 75** |
| Heavily walled: table by T10 | 7 | 52 | **62** |
| First Sauron countered: decap by T9, table by T12 | 13, 19 | 42, 65 | **54, 78** |
| Wipe on T6: decap by T9, table by T12 | 30, 41 | 56, 80 | **67, 87** |
| Kills a T6–7 combo player in time (Abolisher 30 / 60%) | 21 / 17 | 41 / 36 | **47 / 42** |
| Mixed pod: table by T10 / T12 | 2 / 16 | 16 / 54 | **24 / 64** |
| Sauron out by T5 | 33 | 50 | **59** |

Clock: T8 decap / T10 table (lab 2026-12-21). The medians did not move; the odds of hitting them did.

- **Method:** `../../scripts/dla_tune_lab.py` replaces a card in place and replays the same shuffles. 33 free cards were screened, the weakest slot was swapped round by round, and the final list was checked on fresh games. Scored on normal, countered and mixed games together, not speed alone.
- **Where it comes from:** the first four swaps give most of the gain (about 0.4 turns) on the average table clock. Past them, single swaps are worth 0.03–0.05 turns, so more tuning with free cards is not worth much.
- **Hexing Squelcher was in the first tuned version and came out** (the user: it belongs in a combo or storm deck). Worn Powerstone is 0.07–0.08 turns faster in normal and mixed games and only 0.02 slower when Sauron is countered.
- **The cost of a third colourless rock:** T3s that only make mana rise from 10% to 16%, so "working" T3s fall from 71% to 68%. T4 on is level or better.
- **Turn 2 is not fixed:** 18% of T2s still have nothing to do (19% before, 14% in the current list).
- **Wonder's risks:** graveyard hate turns it off. If 60% of opposing blockers can block flyers, its gain halves.
- **No clear gain in the weakest slot:** The One Ring (would also need a Game Changer cut), Swiftfoot Boots, Horn of the Mark, Currency Converter, Lazotep Chancellor. A 38th land was worth 0.03 turns; a 36-land list was slower.
- **Lab changes:** coloured mana already spent in a turn is now tracked, which moved the older numbers by about a point.

## The idea

Sauron's text is a loop: opponents cast spells, the Army grows, the Army connects, the Ring tempts you, you discard your hand and draw four. **Every tempt is a new hand.** The current list treats that as a side effect and spends its slots on drain and sacrifice pieces.

"The Nine" builds on the loop instead:

| Layer | Cards | Job |
|---|---|---|
| Tempts on demand | **9 Nazgûl** (now 4), Uruk-hai Berserker, Call of the Ring, Ringsight, Sauron's Ransom, Inherited Envelope, Claim the Precious | With Sauron out, a Nazgûl is "3 mana: draw four, and every Wraith grows" |
| An Army without Sauron | Mindless Conscription (amass 3, and again whenever a discard-and-draw-four makes it your third card that turn), Dreadhorde Invasion, Orcish Bowmasters, March from the Black Gate | Early turns do something, and a countered Sauron is not the end |
| The Army connects | Brotherhood Regalia (equips for {1}, because the Ring-bearer is legendary), Cover of Darkness, Minas Morgul (a permanent shadow counter), Orcish Siegemaster | Evasion was the current list's biggest gap |
| Multipliers | Mauhúr (+1 per amass), Berserkers' Onslaught (two hits = two tempts), All Will Be One (every counter is also 1 damage) | The equivalent of Kuja's Harmonic Prodigy / City on Fire |
| Discards pay | Archfiend of Ifnir (discarding a hand shrinks every opposing creature), Monument to Endurance (3 to each opponent, a Treasure and a card each turn) | Turns the discard into the reward |

Finite damage only: Commander Spellbook finds **0 combos** in the list.

## How it plays

Always having an on-plan play is a requirement, so it was measured (`../../scripts/dla_play_lab.py`, 6,000 games). "Working" = a play or attack that does something right now, not a mana rock or a card waiting for another piece.

| Turns that are "working" | T2 | T3 | T4 | T5 | T6 | T7 | Sauron out by T5 | Sauron out, per turn |
|---|---|---|---|---|---|---|---|---|
| Current | 32% | 71% | 79% | 83% | 90% | 93% | 32% | 1.1 tempts, 2.0 spells |
| The Nine | 22% | 72% | 85% | 92% | 96% | 98% | 51% | 1.9 tempts, 2.7 spells |
| The Nine + drain | 21% | 74% | 87% | 92% | 96% | 98% | 51% | 1.9 tempts, 2.7 spells |

- **T1–3, set up:** a rock, Cover of Darkness, Call of the Ring, Mindless Conscription, or hold up a counterspell. T1 is usually just a land; T2 is a rock in over a third of games.
- **T4–5, Sauron**, or a Nazgûl first if he isn't castable.
- **T5 on, the loop:** empty the hand first, then connect with the Army. The tempt trades the leftovers for four new cards, which you cast after combat.
- **Finish:** the Army takes out one player around T8 and the rest about two turns later. A fourth tempt adds 3 damage to each opponent per connection.
- **If Sauron is countered**, 6–12% of turns on T4–6 have nothing to do, in every list tested (normally 0–2%). That is the deck's worst stretch.
- **T2 is slightly worse than today:** 18% of T2s have no play and no answer to hold up, against 14% in the current list.
- **Tension to know about:** the draw-four discards held counterspells. An affordable answer is still in hand at the end of only about 26% of turns with Sauron out.

The first draft of The Nine had too many cards waiting for a carrier early on. Key to the City, Trailblazer's Boots and My Precious became Mindless Conscription, Dreadhorde Invasion and Uruk-hai Berserker. Cards are now waiting on 9% of turn 3s. (The first draft was not re-measured after the lab correction.)

## What public lists do

Compared with 27 Archidekt lists (the most viewed, plus the ones tagged Bracket 3–5) and EDHREC's "optimized" page:

- They split into amass/Ring, wheels, reanimator, aristocrats, and Thassa's Oracle cEDH shells.
- Underworld Dreams, Wound Reflection, Gray Merchant, Propaganda and Strionic Resonator are in **0 of 27**.
- Common cards we own free but don't run: Relic of Sauron (20 of 27), Orcish Siegemaster (10), Sauron's Ransom (9), Archfiend of Ifnir (9).

Directions not taken: **wheels** (Forced Liquidation already is that deck and holds Windfall, Reforge the Soul, Psychosis Crawler and Notion Thief) and **Thassa's Oracle** (a combo). **Reanimator and drain** are fine with the user, so both were built and tested; see "The two lists the user sent".

## The two lists the user sent

Jurassic Magic (reanimator) and SurfCity (Army as sacrifice fodder). The lab was extended to play both plans: sacrifice outlets, death and token drain, Treasure, Haakon, Living Death, Terror of the Peaks.

| List (normal blockers) | Decap by T8 | Table by T9 | Median | Kills the combo player in time | Combos |
|---|---|---|---|---|---|
| Current | 30% | 7% | T10 / T12 | 17% | |
| Jurassic Magic | 39% | 15% | T9 / T11 | 22% | 2 (one is Devastating Onslaught + Terror of the Peaks) |
| SurfCity | 56% | 30% | T8 / T11 | 33% | 0 |
| **The Nine** | **64%** | **39%** | **T8 / T10** | **37%** | 0 |
| The Nine + drain | 62% | 36% | T8 / T10 | 35% | 0 |
| Reanimator from free cards | 57% | 32% | T8 / T10 | 32% | not checked |
| Drain with 4 cards that aren't free (Viscera Seer, Zulaport Cutthroat, The Great Goblin, Haakon) | 56% | 35% | T8 / T10 | 33% | 0 |

- **SurfCity's idea is good.** Every opponent spell makes an Army; sacrifice it and the next spell makes another. It ran only 1.1 tempts by turn 7, though, so it uses half of Sauron.
- **The Nine + drain** adds that half: Mirkwood Bats and Nadier's Nightblade, and keeps Goblin Bombardment and Yawgmoth. Against The Nine it gives up Monument to Endurance, Saruman the White Hand, Uruk-hai Berserker and Witch-king of Angmar. It is 2–3 points behind on the T8 decap and T9 table marks. It is not the resilient choice either: a sacrifice outlet and a drain payoff are both in play by T8 in only 18% of games.

**Is drain more resilient?** Only when the deck commits to it (`../../scripts/dla_resilience_lab.py`, 5,000 games). Table dead by T10 / T12:

| Pressure | The Nine | The Nine + drain | Committed drain (the 4-cards-not-free build above) |
|---|---|---|---|
| None | **66 / 91** | 63 / 91 | 61 / 87 |
| First Sauron countered | **21 / 66** | 18 / 63 | 17 / 54 |
| Army removed half the time | 32 / 71 | 34 / 72 | **39 / 75** |
| Army removed every round | 8 / 29 | 13 / 39 | **22 / 51** |
| No attacks from T6 | 1 / 7 | 8 / 20 | **21 / 42** |
| Sauron killed half the time | **36 / 76** | 31 / 71 | 28 / 62 |
| Wipes on T6 and T9 | 5 / **43** | 4 / 38 | **8** / 40 |
| **Mixed pod** (see "Can it win") | 16 / **52** | 15 / 51 | **18** / 51 |

In the mixed pod all three are level, so the light drain version has no case of its own and is not recommended.
- **Haakon, Stromgald Scourge** (unowned, €0.48) recasts Nazgûl from the graveyard, but as a single swap it was slightly slower. Heartless Summoning (€1.56) was worse: it kills 1/1 Armies.
- Small gains not taken: Mystic Remora (about 0.1 turn, but our only copy is in The Replication Crisis) and Worn Powerstone (about 0.04 turn).

## Measured (lab 2026-12-21, corrected, `dla_ring_lab.py`, 8,000 games per cell)

Opponents build boards and chump-block; 6 spells and 4 draws per cycle. `T7/T8/T9` = % of games finished by that turn.

| Scenario | Clock | Current T7/T8/T9 | The Nine T7/T8/T9 | Median |
|---|---|---|---|---|
| Normal blockers | decap | 13 / 30 / 48 | **36 / 64 / 82** | T10 → **T8** |
| | table | 0 / 2 / 7 | **2 / 13 / 39** | T12 → **T10** |
| No blockers | decap | 34 / 61 / 77 | **60 / 82 / 93** | T8 → **T7** |
| | table | 2 / 11 / 32 | **5 / 29 / 64** | T10 → **T9** |
| Creature-heavy pod (`--block 0.6`) | decap | 9 / 22 / 38 | **28 / 56 / 76** | T10 → **T8** |
| | table | 0 / 1 / 4 | **1 / 9 / 31** | T13 → **T10** |
| Heavily walled (`--block 0.8`) | decap | 6 / 16 / 29 | **24 / 50 / 72** | T11 → **T8** |
| | table | 0 / 0 / 2 | **1 / 7 / 26** | T14 → **T10** |
| 2 mana held up (`--hold 2`) | decap | 12 / 26 / 43 | **29 / 57 / 78** | T10 → **T8** |
| | table | 0 / 1 / 4 | **1 / 7 / 27** | T13 → **T10** |
| Only Army + Siegemaster attack (`--home`) | decap | 5 / 14 / 29 | **19 / 45 / 69** | T11 → **T9** |
| | table | 0 / 0 / 2 | **0 / 6 / 24** | T14 → **T11** |
| Board wipe on T6 | decap | 4 / 9 / 29 | **11 / 23 / 55** | T10 → **T9** |
| | table | 0 / 0 / 1 | **0 / 1 / 4** | T13 → **T11** |
| First Sauron countered | decap | 1 / 5 / 12 | **4 / 18 / 42** | T12 → **T10** |
| | table | 0 / 0 / 0 | **0 / 1 / 5** | after T14 → **T12** |

- Slow pod (3 spells, 3 draws): decap T10 → T8, table T13 → T10. Busy pod (9 and 6): decap T9 → T8, table T12 → T10.
- **Weak point:** both lists lean on Sauron. One counterspell on him costs The Nine about two turns.

### Can it win?

Yes, as a T8/T10 combat deck that uses its counterspells to survive the fast deck. It is not a racer.

| Question | Current | The Nine |
|---|---|---|
| Kills a T6–7 combo player in time, Grand Abolisher out 30% / 60% of the time | 21 / 17% | **42 / 37%** |
| The same, holding up 2 mana | 19 / 15% | **37 / 32%** |
| Stops an opponent from the measured pod before they win (weighted) | 62% | **81%** |
| Mixed pod: table dead by T10 / T12 | 2 / 16% | **16 / 52%** |

- The first three rows (`--race`) only ask whether *that opponent* dies in time. Two players are still left, so they are not game-win rates. They also assume the deck attacks with everything.
- **Mixed pod** (`dla_resilience_lab.py`): 25% of first Saurons countered, the Army removed 25% and Sauron killed 10% of rounds, one wipe on T5–9 in half the games, 2 mana held up. The rates are assumptions, but this is the closest test here to a real game.
- Do not compare these with the published gauntlet table, whose curves come from labs without blockers.
- No lab counts damage taken. The deck's own cards cost about 5 life by T8 on average, and 18 or more in the worst tenth of games.

### What the audit changed

| The Nine, normal blockers | First version | Corrected |
|---|---|---|
| Decap by T8 | 77% | 64% |
| Table by T9 | 56% | 39% |
| Kills the combo player in time (Abolisher 60%) | 46% | 37% |

- **Most of it:** the lab saw the blocks before choosing whom to attack, and it ignored colours and tapped lands.
- **Card text, 0–2 points each:** Ringsight fetched the colourless Brotherhood Regalia (it can't); Diabolic Intent needed no sacrifice; The Black Gate worked on any player, not only one with the most life; a new Nazgûl arrived with every earlier counter; Zombie Armies counted as Orcs for Cover of Darkness.
- The current list fell too, so the gap is real: 34 points on decap by T8 (was 32), and 32 on table by T9 (was 41).

### Where the gain comes from

- **13 of the 25 swaps give over 80% of the table-speed gain:** Brotherhood Regalia, Minas Morgul, Orcish Siegemaster, Berserkers' Onslaught; Jeska's Will, Relic of Sauron, Dimir Signet, Izzet Signet, Thought Vessel; and 4 Nazgûl. That version reaches decap 58% by T8 and table 31% by T9.
- Best single additions to the current list, in turns off the mean table clock: Brotherhood Regalia −0.46, My Precious −0.40, Orcish Siegemaster −0.37, Jeska's Will −0.21, Minas Morgul −0.20, Berserkers' Onslaught −0.15.
- **Flexible slots:** Mindless Conscription, Dreadhorde Invasion and Uruk-hai Berserker each cost 0.05 turns or less when replaced with a blank. They are there for early plays and for games where Sauron is countered, not for speed. Counterspells also score zero here, because the lab never casts them.
- The One Ring, Teferi's Ageless Insight, The Ozolith, Chandra's Ignition, The Reaver Cleaver and Animate Dead were no better than Night's Whisper.

### Limits of the lab

- It ignores opponents attacking or racing us, life paid, and creatures dying in combat. Spot removal is only in the resilience lab. Trust the gap between lists more than the turn numbers.
- Skullclamp, Snapcaster Mage and artifact/land tutors are blanks, which slightly under-rates the current list and SurfCity.
- The old clock lab (decap T9 / table T12, removed with this rebuild) was a different model, so the two clocks are not comparable.

## The swap

This is the first step, from the current list to The Nine. For the tuned list, also make the eight swaps under "Tuning pass". Net change from the current list: 32 cards.

**Out (25):** Animate Dead, Baleful Strix, Braids, Arisen Nightmare, Corsairs of Umbar, Dauthi Voidwalker, Deadly Dispute, Ellie's Rage (Dictate of Erebos), Faithless Looting, Goblin Bombardment, Gray Merchant of Asphodel, It'll Quench Ya!, Ledger Shredder, Living Death, Necromancy, Nihil Spellbomb, Pitiless Plunderer, Propaganda, Sauron, Lord of the Rings, Skullclamp, Snapcaster Mage, Strionic Resonator, Talisman of Creativity, Underworld Dreams, Wound Reflection, Yawgmoth, Thran Physician

**In (25):** 5 Nazgûl, All Will Be One, Archfiend of Ifnir, Berserkers' Onslaught, Brotherhood Regalia, Dimir Signet, Fierce Guardianship, Dreadhorde Invasion, Inherited Envelope, Izzet Signet, Jeska's Will, Lazotep Plating, Mindless Conscription, Minas Morgul, Dark Fortress, Monument to Endurance, Orcish Siegemaster, Relic of Sauron, Saruman's Trickery, Sauron's Ransom, Thought Vessel, Uruk-hai Berserker

(One Swamp stays in; Minas Morgul takes the land count from 36 to 37.)

- **Interaction:** still 15 pieces (7 counterspells, 8 removal/wipes), plus Lazotep Plating as protection.
- **Bracket 4, 6 of 6 Game Changers, no fast-mana ones:** Cyclonic Rift, Demonic Tutor, Fierce Guardianship, Jeska's Will, Mana Drain, Orcish Bowmasters. There is no room for a seventh.
- **Colours** are unchanged: all three by T5 in 86% of games for both lists.
- **Competes with other candidates:** Fierce Guardianship has 2 free copies, but Iroh and Dead Weight also want one each. The one free Izzet Signet is also in the Iroh list.
- Talisman of Creativity was over-allocated (own 2, listed in 3 decks), so cutting it fixes that too.

## What gets worse

- **More of a creature deck.** Graveyard hate matters less, but wipes hit more cards, and Living Death and Yawgmoth are gone. The wipe test still favours the new list.
- **Less passive drain.** Hiding behind Propaganda and Underworld Dreams is no longer the plan; the deck must attack.
- **Our own Blasphemous Act and Toxic Deluge** now hurt us too. Pilot's call whether both stay.

## If approved (done 2026-12-21)

1. Regenerate the assembly guide: `Assembly_Guide_2026-12-21.md` still describes the list before tuning.
2. Replace the active `.txt` under a new date and archive the old one.
3. Rewrite the Summary (pitch, core loop, kill lines, Conversion Check) and the deck-page content.
4. Point the registry at `dla_ring_lab.py`, then re-harvest the cross-deck JSON files.

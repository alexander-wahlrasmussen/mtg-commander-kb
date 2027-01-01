# Black / aristocrats / graveyard: the wide search (2026-12-22)

**Question.** The collection feels deep in mono-black, aristocrats and graveyard recursion, yet every
deck tried there has come up short. What can it actually do?

**Answer.** The pool is deep. The earlier decks fell short because of their commanders, not their cards:
each one still had to find two or three specific singletons. Choosing commanders that are themselves
half of the kill gives one clear winner, **The Gitrog Monster combo: T7 decap = T7 table, about EUR 6**.
Proposal: `archive/proposals/PROP_Gitrog_Compound_Interest.md`.

## Why the earlier decks came up short

| Deck | Clock | What went wrong |
|---|---|---|
| Diminishing Returns (Teysa) | T9 / T12+ | value engine; the kill was separate from the commander |
| Sephiroth / Yawgmoth Liquidation | about T12 | never short of mana, short of single copies (drain missing 25%) |
| Deficit Spending (K'rrik) | past T14 | same |
| Margin Call (K'rrik storm) | T8 / T8 | 94% of kills are Zero-Sum Game's drain pairs |
| War of Attrition (Yahenni) | T6-7 / T11 | fast on one player, slow on the table |
| Gitrog, July 2026 | past T14 | **the list and its lab left out the Dakmor Salvage loop** |

## Pool depth (free / owned, Crystal Sickness counted as dismantled)

Mono-B 711 / 967, BG 1184 / 1523, WB 1186 / 1546, UB 1161 / 1493, BR 1063 / 1468, WBG 1692 / 2143.
Tool: `scripts/grave_pool.py`.

## The sweep

`scripts/grave_sweep.py` scored every legal black commander of up to three colours against about 32,000
Commander Spellbook combos: P(a complete combo in 14 cards seen), **free cards only**. A blank commander
scores 32-41% depending on colours. This is a screen, not a clock. It skips "near-infinite" lines, so it
missed Gitrog, which was added by hand.

| Commander | Screen | Verdict |
|---|---|---|
| Sharuum the Hegemon | 70 | artifact combo, not this theme |
| Chatterfang, Squirrel General | 68 | needs the one Pitiless Plunderer plus a drain; not labbed |
| Shilgengar, Sire of Famine | 67 | not labbed |
| **Eirdu // Isilu** | 64 | **labbed: best aristocrats option** |
| Rakdos, the Muscle | 62 | not labbed |
| Necrobloom / Ghave / Ratadrabik / Slimefoot | 48-51 | little above the colour baseline |
| **The Gitrog Monster** | by hand | **labbed: best overall** |
| **Iname, Death Aspect** | by hand | **labbed: best mono-black dump** |
| Doctor Doom, Unrivaled + Leveler | by hand | two-card "empty library" win, about EUR 40; close to the Thoracle play pattern already declined |

## Lab results

`scripts/grave_clock_lab.py`, 40,000 games each. Goldfish: no blockers or opposing answers, colours
ignored, tapped lands charged. Race = the `pod_gauntlet --vs --measured` model.

| | Gitrog (graveyard) | Eirdu // Isilu (aristocrats) | Iname (mono-black) |
|---|---|---|---|
| Clock, decap / table (lab 2026-12-22) | **T7 / T7** | T8 / T8 | T10 / T10 |
| Won by T5 / T6 / T7 | 25 / 49 / 65% | 8 / 27 / 42% | 1 / 5 / 15% |
| Commander answered once | T10 | T12 | past T14 |
| Graveyard piece exiled once | combo is dead | T11 | combo is dead |
| Race vs the measured pod | 77% | 66% | 49% |
| Same, commander answered every game | 51% | 40% | 22% |
| Buy (indicative) | about EUR 6 | about EUR 17 | about EUR 29 |

Roster on the same race: Gold Standard 98, Genome Project 89, Curse of the Scarab 77,
Creative Destruction 72, Zero-Sum Game 70.

**The Gitrog loop is played out card by card**, not assumed: with Gaea's Blessing in the library, 99% of
attempts end in Exsanguinate for 40+ with no floating mana.

## What moved the Gitrog clock (8,000 games per row)

| Change | Won by T6 / T7 / T10 |
|---|---|
| Base list | 49 / 64 / 83% |
| No Game Changers at all | 43 / 60 / 80% |
| Nothing taken from Crystal Sickness (no Mox, Petal, Entomb, Street Wraith) | 45 / 63 / 82% |
| Ulamog, the Infinite Gyre as a second reshuffler (about EUR 30) | 53 / 70 / 94% |
| Without Gaea's Blessing | 3 / 6 / 12% |
| One mana behind all game (median T8) | 24 / 45 / 76% |

## Limits

- The pod race treats PROTECT 0.10 for all three as a prior; it is not measured.
- Whether the pod plays instant-speed graveyard hate is unknown, and it decides how good Gitrog is.
- Rules trap for Isilu: 0/0 creatures with one +1/+1 counter (Arcbound Worker, Arcbound Mouser, Star
  Pupil) do **not** loop. They die with the -1/-1 counter still on them. Arcbound Prototype does.

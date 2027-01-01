# Afterlife Insurance — Meren of Clan Nel Toth

## Quick Reference

| Field | Value |
|---|---|
| **Commander** | Meren of Clan Nel Toth ({2}{B}{G}, 3/4 Legendary Creature — Human Shaman) |
| **Colors** | Golgari (BG) |
| **Archetype** | Aristocrats combo — small creatures die for value, three-card sacrifice loops drain the table |
| **Pitch** | Meren returns a creature from your graveyard at each of your end steps, and every other creature you lose makes her better at it. The deck sacrifices small creatures for value while she brings back the pieces of a loop: Warren Soultrader, Gravecrawler and anything that drains when a creature dies. |
| **Bracket** | 3. Three Game Changers, none of them fast mana, and every infinite needs three cards or more. It meets the limits but is quick for the bracket (28% by T6 in the lab), so tell the pod. No MLD, no extra turns. |
| **Game Changers** | Demonic Tutor, Entomb, The One Ring (3 of 3; fast mana 0 of 0) |
| **Conversion Check** | **14/20 (5/4/3/2)** · self-assessed 2026-12-25 from the list (pre-pod; re-audit after first games) |
| **Kill Window** | Clock: **T7 decap / T7 table** (lab `braids_lab.py --mode clock`, 2026-12-25). With 35% removal a round, T9 / T9. |
| **Ramp** | 14 sources (2 burst / 12 repeatable) · 51 mana sources, 37 land cards with Boggart Trawler · in band (`ramp_audit.py` 2026-12-25) |
| **Status** | Built 2026-12-25; 100% owned. Ground truth: `decks/afterlife-insurance-20261225.txt`. Proposal: `archive/proposals/PROP_Meren_Afterlife_Insurance.md`. |

-----

## Commander Rules Text

> **Meren of Clan Nel Toth** {2}{B}{G} — Legendary Creature — Human Shaman 3/4
> Whenever another creature you control dies, you get an experience counter.
> At the beginning of your end step, choose target creature card in your graveyard. If that card's mana value is less than or equal to the number of experience counters you have, return it to the battlefield. Otherwise, put it into your hand.

- **She is the engine, not the combo.** Every loop works without her. She finds and rebuilds the pieces: a creature in the graveyard is as good as one in hand.
- **Experience counters are yours, not hers.** They stay when she dies, so recasting her costs mana but no progress.

-----

## What the Deck Does

Small creatures die for value, Meren brings one back every turn, and the same creatures assemble a three-card loop that drains the table. The early turns ramp and fill the graveyard on purpose (Stitcher's Supplier, Hermit Druid, Buried Alive, Entomb), because Meren turns the graveyard into a second hand. From turn 5 the deck sacrifices something every turn and looks for the missing piece with nine tutors. The usual finish is Warren Soultrader and Gravecrawler: each sacrifice makes the Treasure that recasts the Gravecrawler, and a drain such as Cauldron of Essence costs every opponent a life each time round. If no loop comes together, Meren returns Kokusho or Gray Merchant of Asphodel each turn and a sacrifice outlet kills them again.

-----

## Kill Lines

**Line 1 — Warren Soultrader + Gravecrawler + a drain (primary, 75% of kills):** Pay 1 life, sacrifice Gravecrawler, get a Treasure, recast Gravecrawler with it; Soultrader is the Zombie Gravecrawler needs. Stridehangar Automaton or Quina, Qu Gourmet can replace Gravecrawler: each Treasure brings a Thopter or a Frog, which is the next sacrifice, so that version doesn't use the graveyard. Drains: Cauldron of Essence, Al Bhed Salvagers and Sephiroth give the life back; Marionette Apprentice and Agent of the Iron Throne don't. Nadier's Nightblade works in the Thopter and Frog versions, where tokens leave. **Single point:** Warren Soultrader.

**Line 2 — Pitiless Plunderer + a free outlet + a body + a drain (14% of kills):** Plunderer makes the Treasure when another creature dies. Outlets: Carrion Feeder, Ashnod's Altar, Yawgmoth. Bodies: Gravecrawler (with another Zombie, such as Carrion Feeder), Stridehangar Automaton or Quina. Reassembling Skeleton works too, with Ashnod's Altar or Soultrader as the outlet.

**Line 3 — Ashaya + an earthbender + a free outlet + a drain (11% of kills):** Ashaya makes nontoken creatures lands. Badgermole Cub, Toph, the Blind Bandit or Earthbending Student enters, earthbends itself, and comes back each time it dies. This is the backup when Soultrader and Plunderer are both gone.

**Line 4 — Meren + Kokusho or Gray Merchant (grind backup):** no loop needed. Meren returns one at the end step and an outlet kills it again. Kokusho costs each opponent 5 life per death.

-----

## Kill Window

- **Goldfish:** Clock **T7 decap / T7 table** (lab `scripts/braids_lab.py --mode clock`, 20,000 games on `afterlife-insurance-20261225.txt`, 2026-12-25). Table kill by T5 7%, T6 28%, T7 51%, T8 68%, T10 87%. Decap runs ahead from T7 (83% by T8) because Kokusho, Gary and combat finish a hurt player before a loop finishes everyone.
- **Through interaction** (`--solo`, 10,000 games a row, 2026-12-25):

| Opponents | Decap / table | Table by T6 | T7 | T8 | T10 |
|---|---|---|---|---|---|
| Blockers only | T7 / T7 | 29% | 54% | 71% | 87% |
| 35% removal each round, 35% chance a loop is answered | T9 / T9 | 11% | 25% | 41% | 67% |
| 60% / 60% | T12 / T12 | 4% | 10% | 18% | 37% |

- **Against the pod model** (2026-12-25): 51% against the combo pod (`pod_gauntlet.py`), 40% in a random four-deck pod of this collection (`self_meta_lab.py`, 6th of 20).
- **Not modelled:** graveyard hate, which is the deck's worst matchup. The pod numbers above don't include it either.

-----

## Conversion Check — 14/20 (self-assessed 2026-12-25)

Scored from the list per `reference/REF_The_Conversion_Check.md`. Four judged axes; the clock is measured. Pre-pod — re-audit after first games.

| Axis | Score | Rationale |
|---|---|---|
| **Core Loop** | **5/5** | The loop is the deck: 10 loop pieces, 3 outlets and 8 drains, plus nine tutors and a graveyard package that all feed it. |
| **Kill Reliability** | **4/5** | Three infinite lines, and the third shares no engine card with the first two. Off 5 because about three quarters of kills use Warren Soultrader. |
| **Durability** | **3/5** | Board wipes feed Meren, experience counters survive her death, and the pieces are cheap. But one graveyard-hate card stops most of it, and the hand is down to one card or none in 39% of games that reach T8. |
| **Interaction** | **2/5** | Seven narrow pieces, two of them instant-speed removal spells, and no counterspells. |

**Reading:** solid foundation; Interaction is the lowest axis. The deck wins by being early, not by stopping others.

-----

## Durability

A creature wipe costs less here than in most decks: every creature that dies with Meren in play is an experience counter, and she starts returning them at the next end step. Losing one key card for the whole game is survivable (wins by T10 against 35% removal, 15,000 games, lab 2026-12-23): nothing gone 67%, Pitiless Plunderer gone 67%, Gravecrawler gone 60%, Warren Soultrader gone 49%, both Soultrader and Plunderer gone 38%. Graveyard exile is the real problem. Into it, lead with the Stridehangar Automaton and Quina loops, which don't need the graveyard, and answer it with Haywire Mite, Beast Within or Boseiju.

-----

## Interaction Package

**7 pieces total.** Instant removal: 2 — Beast Within (any permanent), Putrefy (artifact or creature). Sweeper: Toxic Deluge. Artifact and enchantment answers: 2 — Haywire Mite, Boseiju, Who Endures. Graveyard hate: Boggart Trawler. Small creatures: Yawgmoth's -1/-1 counters. Counters: 0. **Protection:** Heroic Intervention for the loop turn, and Spore Frog, which Meren can return every turn to stop all combat damage.

-----

## Known Weaknesses

- **Graveyard hate.** Rest in Peace stops Meren, Gravecrawler, the reanimation spells and "dies" triggers at once.
- **It can't stop a stack-based win.** No counterspells and two instant removal spells.
- **It runs out of cards.** The hand is down to one card or none in 39% of games that reach turn 8 (lab 2026-12-25).
- **Warren Soultrader is the best card by a distance.** Exiled, he takes about 18 points off wins by T10 against removal.
- **Mulligans.** 41% of opening hands go back, though the first one is free.

-----

## Don't-Miss Rulings

- **Meren targets as the end step begins.** The creature has to be in the graveyard by then. Something you sacrifice in response is too late for that trigger.
- **Meren counts experience when the ability resolves.** If the mana value is low enough the creature must go to the battlefield; you can't choose your hand instead (official ruling).
- **Meren sees creatures that die with her.** In a board wipe her first ability triggers for each other creature that dies at the same time (official ruling).
- **Birthing Ritual and Meren both trigger at your end step.** Let Meren resolve first: the creature she returns can then be the Ritual's sacrifice.
- **Agent of the Iron Throne gives its drain to Meren.** With her off the battlefield it does nothing.
- **Al Bhed Salvagers and Sephiroth drain one opponent at a time.** Spread the triggers across the table during a loop.
- **Nadier's Nightblade needs tokens to leave.** A Gravecrawler dying doesn't trigger it, but the Treasure you spend does.
- **Midnight Reaper isn't optional.** Every nontoken creature that dies costs you 1 life and draws a card, so sacrifice Reaper before a long Gravecrawler loop.
- **Gravecrawler needs a Zombie only while you cast it.** Losing the other Zombie once it's on the stack changes nothing (official ruling).
- **Invasion of Ikoria can't fetch Humans.** That rules out Plunderer, Toph, Earthbending Student, Marionette Apprentice, Al Bhed Salvagers, Sephiroth and Yawgmoth. For Warren Soultrader it costs five mana.
- **Never add Young Necromancer and Altar of Dementia together.** They are a two-card loop, which Bracket 3 forbids.

-----

## Decklist (100 cards)

### Commander (1)
- Meren of Clan Nel Toth

### Loop Pieces (10)
- Warren Soultrader
- Gravecrawler
- Pitiless Plunderer
- Stridehangar Automaton
- Quina, Qu Gourmet
- Reassembling Skeleton
- Ashaya, Soul of the Wild
- Badgermole Cub
- Toph, the Blind Bandit
- Earthbending Student

### Sacrifice Outlets (3)
- Carrion Feeder
- Ashnod's Altar
- Yawgmoth, Thran Physician

### Drains (8)
- Cauldron of Essence
- Al Bhed Salvagers
- Marionette Apprentice
- Agent of the Iron Throne
- Nadier's Nightblade
- Sephiroth, Fabled SOLDIER // Sephiroth, One-Winged Angel
- Gray Merchant of Asphodel
- Kokusho, the Evening Star

### Tutors (9)
- Demonic Tutor *(GC)*
- Diabolic Intent
- Dina's Guidance
- Grim Servant
- Increasing Ambition
- The Creation of Avacyn
- Invasion of Ikoria // Zilortha, Apex of Ikoria
- Defense of the Heart
- Birthing Ritual

### Graveyard Setup & Recursion (13)
- Buried Alive
- Entomb *(GC)*
- Unmarked Grave
- Stitcher's Supplier
- Satyr Wayfinder
- Hermit Druid
- Dark Matter Manipulator
- Town Greeter
- Malevolent Rumble
- Ripples of Undeath
- Animate Dead
- Reanimate
- Emeritus of Abundance // Regrowth

### Card Draw (4)
- Phyrexian Arena
- The One Ring *(GC)*
- Skullclamp
- Midnight Reaper

### Ramp (9)
- Sol Ring
- Arcane Signet
- Talisman of Resilience
- Birds of Paradise
- Delighted Halfling
- Sakura-Tribe Elder
- Nature's Lore
- Farseek
- Studious First-Year // Rampant Growth

### Interaction & Protection (6)
- Beast Within
- Putrefy
- Toxic Deluge
- Haywire Mite
- Spore Frog
- Heroic Intervention

### Lands (37)
- 12 Swamp
- 11 Forest
- Boggart Trawler // Boggart Bog
- Boseiju, Who Endures
- Command Tower
- Deathcap Glade
- Desert of the Glorified
- Fabled Passage
- Llanowar Wastes
- Overgrown Tomb
- Prismatic Vista
- Tranquil Thicket
- Verdant Catacombs
- Vernal Fen
- Wastewood Verge
- Woodland Cemetery

-----

## Piloting Notes (for borrowers)

- **Keep:** three or four lands, or two with a mana creature. A tutor is better than a third drain.
- **Typical game:** ramp or fill the graveyard on turns 1–3, Meren on turn 4 (out by then in 88% of simulated games), then sacrifice something every turn while you find the missing piece.
- **Buried Alive usually gets** Gravecrawler, Warren Soultrader and a drain creature.
- **Hold Heroic Intervention for the loop turn,** and protect Soultrader, Gravecrawler, Carrion Feeder and Plunderer.
- **An earthbent land is something to sacrifice.** It comes back tapped as a plain land.
- **Watch your life with Soultrader and Marionette Apprentice.** She drains the table but gives you nothing back.
- **Hermit Druid is safe here.** With 23 basics he mills a few cards at a time, not the library.

-----

## Changelog

- **2026-12-25:** Built and promoted to the active roster in the seat Crystal Sickness left. The list is the considering list of 2026-12-23 unchanged, saved as `afterlife-insurance-20261225.txt`. The lab gained `--mode clock` and now gives the same result on every run (ties between equal-cost pieces used to depend on Python's hash seed); the clock didn't move.
- **2026-12-23:** Commander picked and list rebuilt around the cards that could be found. See the proposal for what was tested and left out.

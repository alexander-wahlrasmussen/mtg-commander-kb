# Proposal: "Afterlife Insurance": Meren of Clan Nel Toth (BG aristocrats combo, Bracket 3)

*Status: **PIPELINE, commander picked by the user 2026-12-23.** Name provisional. Nothing is bought or built yet.*

| File | Role |
|---|---|
| `decks/considering/afterlife-insurance-meren-20261223.txt` | **The build.** 100 cards, Bracket 3, 3/3 Game Changers. |
| `decks/considering/constructive-dismissal-braids-20261223.txt` | Runner-up (Braids, mono-black). Shares about 21 single copies with this list, so building both needs proxies. |

## The deck

Meren: "Whenever another creature you control dies, you get an experience counter. At the beginning of your end step, choose target creature card in your graveyard. If that card's mana value is less than or equal to the number of experience counters you have, return it to the battlefield. Otherwise, put it into your hand."

Small creatures die for value, Meren brings one back every turn, and the same creatures assemble a three-card loop that drains the table.

**How a game goes**
- **Turns 1–3:** ramp, or fill the graveyard (Stitcher's Supplier, Satyr Wayfinder, Buried Alive, Entomb).
- **Turn 4:** Meren (out by then in 88% of simulated games).
- **Turns 5–7:** sacrifice something every turn and find the missing loop piece. A creature in the graveyard is as good as one in hand: Meren returns it.
- **If no loop comes together:** Meren returns Gary or Kokusho each turn and a sacrifice outlet kills them again. Kokusho costs each opponent 5 life per death.

**Kill lines.** All need three cards or more; none is a two-card combo.
1. **Warren Soultrader + Gravecrawler + a drain** (about three quarters of the simulated wins). Pay 1 life, sacrifice Gravecrawler, get a Treasure, recast Gravecrawler with it. Soultrader is the Zombie that Gravecrawler needs. Drains: Zulaport Cutthroat, Bastion of Remembrance, Cauldron of Essence, Al Bhed Salvagers, Sephiroth; each also gives the life back.
2. **Warren Soultrader + Stridehangar Automaton or Quina + a drain.** Each Treasure brings a Thopter or a Frog, which is the next sacrifice. Nadier's Nightblade works as the drain here.
3. **Pitiless Plunderer + a free outlet + Gravecrawler, Stridehangar or Quina.** Outlets: Carrion Feeder, Ashnod's Altar, Altar of Dementia. Altar of Dementia mills the table without needing a drain. With Gravecrawler you need another Zombie (Carrion Feeder is one).
4. **Ashaya + Badgermole Cub + a free outlet.** With Ashaya out first, the Cub is a land, so it earthbends itself and comes back each time it dies.

## Numbers

**Clock: T7 decap / T7 table (lab 2026-12-23)**, against blockers and no other interaction. `scripts/braids_lab.py --solo`, 15,000 games per row.

| Opponents | Decap / table | Won by T6 | T7 | T8 | T10 |
|---|---|---|---|---|---|
| Blockers only | T7 / T7 | 30% | 53% | 68% | 84% |
| 35% removal each round, 35% chance a loop is answered | T9 / T9 | 11% | 24% | 39% | 64% |
| 60% / 60% | T12 / T12 | 3% | 9% | 16% | 34% |
| Blockers only, **without Soultrader** (Viscera Seer in the slot) | T9 / T9 | 10% | 29% | 47% | 72% |

- **Smoothness:** a mulligan in 40% of games (the first is free), 0.3 colour-stuck turns a game.
- **Weak spot:** in 35% of games that reach turn 8 the hand is down to one card or none. Extra draw spells did not fix it.
- **Not simulated:** graveyard hate (this deck's worst matchup), and any credit for removal, Spore Frog, Heroic Intervention outside a loop turn, or Toxic Deluge. It has not been raced against the measured pod.

**Bracket 3:** `deck_doctor --bracket 3 --combos` passes: 100 legal cards; Entomb, The One Ring and Worldly Tutor as the three Game Changers, none of them fast mana; 29 complete combos, none with two cards. The card limits are met, but it is quick for the bracket (30% by T6 against blockers alone), so tell the pod.

## What it costs

About **€5** with Warren Soultrader and Buried Alive from Curse of the Scarab, about **€21** if both are bought. Indicative Scryfall prices from 2026-11-23. Everything else is owned and free, counting Crystal Sickness as dismantled.

| Card | Price | Why it's needed |
|---|---|---|
| Warren Soultrader | €15.23 | Own 2, in Curse of the Scarab and Zero-Sum Game |
| Zulaport Cutthroat | €1.63 | Own 1, in Zero-Sum Game |
| Buried Alive | €1.32 | Own 2, in The Grand Design and free from Curse of the Scarab since 2026-12-23 |
| Diabolic Tutor | €1.10 | Not owned |
| Bastion of Remembrance | €0.97 | Not owned |
| Village Rites | €0.42 | Not owned |
| Final Parting | €0.21 | Own 1, in Forced Liquidation |
| Vile Entomber | €0.21 | Not owned |

**Take Soultrader from Curse of the Scarab.** That deck became low to mid-power Zombie typal on 2026-12-23 and no longer runs him
(`analysis/Curse_of_the_Scarab_Zombie_Typal_2026-12-23.md`). The list is changed; the card still has to come out of the sleeves.
Leave Zero-Sum Game's copy where it is.

## Why these cards

- **Tutors are the biggest lever after Soultrader.** The deck wins when it finds the third piece; more sacrifice outlets and more draw did little.
- **Kokusho and Gary are both in by preference** (user, 2026-12-23). Kokusho took Yahenni's slot at no measurable cost.
- **Mikaeus was tested and left out:** six mana, 1–2 points slower, and the only copy is in Curse of the Scarab.
- **Viscera Seer was tested and makes no measurable difference here,** so it stays out.
- **Never add Young Necromancer** while Altar of Dementia is in: together they are a two-card loop, which Bracket 3 forbids.

## Pilot notes (judgment, from card text and lab traces)

- **Keep** three or four lands, or two with a mana creature. A tutor is better than a third drain.
- **Protect Soultrader, Gravecrawler, Carrion Feeder and Plunderer.** Hold Heroic Intervention for the loop turn.
- **Buried Alive usually gets Gravecrawler, Soultrader and a drain creature.**
- **Watch your life with Soultrader and Marionette Apprentice:** she drains but gives no life back.
- **Undead Augur and Midnight Reaper must draw and cost life on every Gravecrawler loop.** Sacrifice them first.
- **Guardian Project also draws on every Gravecrawler loop.** Use a drain that hits all opponents then (Zulaport, Bastion, Cauldron), not Salvagers or Sephiroth alone, or the library can run out. The lab does not check this.
- **Into graveyard hate,** lead with the Stridehangar and Quina loops, which don't use the graveyard.

## Before building

- [ ] Pull Warren Soultrader from Curse of the Scarab (its list changed 2026-12-23).
- [ ] Buy or proxy the other six cards.
- [ ] Take a fresh Moxfield export and re-check that the owned cards are still free.
- [ ] Pick the final name.
- [ ] If promoted: a registry entry and `BRACKET_TARGETS` = 3, a Summary, and the opponent-facing labs (`workflows/WF_New_Deck.md`).

## Pull sheet

**(buy)** marks the six cards to buy or proxy; **(Scarab)** comes out of Curse of the Scarab.

### Creature (31)
- [ ] 1 Al Bhed Salvagers
- [ ] 1 Ashaya, Soul of the Wild
- [ ] 1 Badgermole Cub
- [ ] 1 Birds of Paradise
- [ ] 1 Carrion Feeder
- [ ] 1 Delighted Halfling
- [ ] 1 Eternal Witness
- [ ] 1 Gravecrawler
- [ ] 1 Gray Merchant of Asphodel
- [ ] 1 Grim Servant
- [ ] 1 Haywire Mite
- [ ] 1 Kokusho, the Evening Star
- [ ] 1 Marionette Apprentice
- [ ] 1 Meren of Clan Nel Toth
- [ ] 1 Midnight Reaper
- [ ] 1 Morbid Opportunist
- [ ] 1 Nadier's Nightblade
- [ ] 1 Pitiless Plunderer
- [ ] 1 Quina, Qu Gourmet
- [ ] 1 Sakura-Tribe Elder
- [ ] 1 Satyr Wayfinder
- [ ] 1 Sephiroth, Fabled SOLDIER // Sephiroth, One-Winged Angel
- [ ] 1 Spore Frog
- [ ] 1 Stitcher's Supplier
- [ ] 1 Stridehangar Automaton
- [ ] 1 Twilight Diviner
- [ ] 1 Undead Augur
- [ ] 1 Vile Entomber **(buy)**
- [ ] 1 Warren Soultrader **(Scarab)**
- [ ] 1 Yawgmoth, Thran Physician
- [ ] 1 Zulaport Cutthroat **(buy)**

### Instant (7)
- [ ] 1 Beast Within
- [ ] 1 Dina's Guidance
- [ ] 1 Entomb
- [ ] 1 Heroic Intervention
- [ ] 1 Putrefy
- [ ] 1 Village Rites **(buy)**
- [ ] 1 Worldly Tutor

### Sorcery (11)
- [ ] 1 Buried Alive **(Scarab)**
- [ ] 1 Diabolic Intent
- [ ] 1 Diabolic Tutor **(buy)**
- [ ] 1 Farseek
- [ ] 1 Final Parting **(buy)**
- [ ] 1 Increasing Ambition
- [ ] 1 Nature's Lore
- [ ] 1 Rampant Growth
- [ ] 1 Reanimate
- [ ] 1 Toxic Deluge
- [ ] 1 Unmarked Grave

### Artifact (8)
- [ ] 1 Altar of Dementia
- [ ] 1 Arcane Signet
- [ ] 1 Ashnod's Altar
- [ ] 1 Cauldron of Essence
- [ ] 1 Skullclamp
- [ ] 1 Sol Ring
- [ ] 1 Talisman of Resilience
- [ ] 1 The One Ring

### Enchantment (6)
- [ ] 1 Animate Dead
- [ ] 1 Bastion of Remembrance **(buy)**
- [ ] 1 Defense of the Heart
- [ ] 1 Grave Pact
- [ ] 1 Guardian Project
- [ ] 1 Phyrexian Arena

### Land (14)
- [ ] 1 Bojuka Bog
- [ ] 1 Boseiju, Who Endures
- [ ] 1 Command Tower
- [ ] 1 Deathcap Glade
- [ ] 1 Desert of the Glorified
- [ ] 1 Fabled Passage
- [ ] 1 Llanowar Wastes
- [ ] 1 Nurturing Peatland
- [ ] 1 Overgrown Tomb
- [ ] 1 Prismatic Vista
- [ ] 1 Tranquil Thicket
- [ ] 1 Verdant Catacombs
- [ ] 1 Wastewood Verge
- [ ] 1 Woodland Cemetery

### Basic Land (23)
- [ ] 11 Forest
- [ ] 12 Swamp

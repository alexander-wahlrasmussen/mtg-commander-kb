# Proposal: "Afterlife Insurance": Meren of Clan Nel Toth (BG aristocrats combo, Bracket 3)

*Status: **PIPELINE, commander picked by the user 2026-12-23.** Name provisional. Being assembled: the list was rebuilt the same day around the cards the user could physically find.*

| File | Role |
|---|---|
| `decks/considering/afterlife-insurance-meren-20261223-234937.txt` | **The build.** 100 cards, Bracket 3, 3/3 Game Changers. |
| `decks/considering/constructive-dismissal-braids-20261223.txt` | Runner-up (Braids, mono-black). Shares about 21 single copies with this list, so building both needs proxies. |

## The deck

Meren: "Whenever another creature you control dies, you get an experience counter. At the beginning of your end step, choose target creature card in your graveyard. If that card's mana value is less than or equal to the number of experience counters you have, return it to the battlefield. Otherwise, put it into your hand."

Small creatures die for value, Meren brings one back every turn, and the same creatures assemble a three-card loop that drains the table.

**How a game goes**
- **Turns 1–3:** ramp, or fill the graveyard (Stitcher's Supplier, Hermit Druid, Buried Alive, Entomb).
- **Turn 4:** Meren (out by then in 86% of simulated games).
- **Turns 5–7:** sacrifice something every turn and find the missing loop piece. A creature in the graveyard is as good as one in hand: Meren returns it.
- **If no loop comes together:** Meren returns Gary or Kokusho each turn and a sacrifice outlet kills them again. Kokusho costs each opponent 5 life per death.

**Kill lines.** All need three cards or more; none is a two-card combo.
1. **Warren Soultrader + Gravecrawler + a drain** (about three quarters of the simulated wins). Pay 1 life, sacrifice Gravecrawler, get a Treasure, recast Gravecrawler with it. Soultrader is the Zombie that Gravecrawler needs. Drains: Cauldron of Essence, Al Bhed Salvagers and Sephiroth also give the life back; Marionette Apprentice and Agent of the Iron Throne don't, and Agent only works while Meren is in play.
2. **Warren Soultrader + Stridehangar Automaton or Quina + a drain.** Each Treasure brings a Thopter or a Frog, which is the next sacrifice. Nadier's Nightblade works as the drain here too.
3. **Pitiless Plunderer + a free outlet + Gravecrawler, Stridehangar or Quina + a drain.** Outlets: Carrion Feeder, Ashnod's Altar. With Gravecrawler you need another Zombie (Carrion Feeder is one). Reassembling Skeleton works with Ashnod's Altar or Soultrader as the outlet.
4. **Ashaya + Badgermole Cub, Toph, the Blind Bandit or Earthbending Student + a free outlet + a drain.** With Ashaya out first, the earthbender is a land, so it earthbends itself and comes back each time it dies. This is the backup when Soultrader and Plunderer are both gone.

## Numbers

**Clock: T7 decap / T7 table (lab 2026-12-23)**, against blockers and no other interaction. `scripts/braids_lab.py --solo`, 15,000 games per row.

| Opponents | Decap / table | Won by T6 | T7 | T8 | T10 |
|---|---|---|---|---|---|
| Blockers only | T7 / T7 | 29% | 53% | 70% | 87% |
| 35% removal each round, 35% chance a loop is answered | T9 / T9 | 11% | 25% | 41% | 67% |
| 60% / 60% | T12 / T12 | 4% | 10% | 18% | 37% |
| Blockers only, **plus Final Parting** (measured before Earthbending Student) | T7 / T7 | 31% | 56% | 73% | 89% |

**If a key card is gone for the whole game** (share won by T10, 15,000 games):

| Gone | Blockers only | 35% removal |
|---|---|---|
| Nothing | 87% | 67% |
| Pitiless Plunderer | 86% | 67% |
| Gravecrawler | 83% | 60% |
| Warren Soultrader | 74% | 49% |
| Soultrader and Plunderer | 65% | 38% |
| Soultrader and Plunderer, in a version without Ashaya | under 2% | under 1% |

- The first version, with every card on the original wish list, was also T7 / T7, with 68% by T8.
- **Smoothness:** a mulligan in 41% of games (the first is free), 0.24 colour-stuck turns a game.
- **Weak spot:** in 38% of games that reach turn 8 the hand is down to one card or none.
- **Not simulated:** graveyard hate (this deck's worst matchup), our own creatures dying in combat, creatures in opponents' graveyards, and any credit for removal, Spore Frog, Heroic Intervention outside a loop turn, or Toxic Deluge. It has not been raced against the measured pod.

**Bracket 3:** `deck_doctor --bracket 3 --combos` passes: 100 legal cards; Demonic Tutor, Entomb and The One Ring as the three Game Changers, none of them fast mana; 27 complete combos, none with two cards. The card limits are met, but it is quick for the bracket (29% by T6 against blockers alone), so tell the pod.

## What it costs

**Nothing.** Every card is owned. Hermit Druid is missing from the 2026-12-18 Moxfield export, but the user has it in hand. Buried Alive came out of Curse of the Scarab, whose final list no longer runs it.

**Worth buying: Final Parting (€0.21)**, Scryfall 2026-11-23, for Dark Matter Manipulator: 73% by T8 instead of 70%. The one owned copy is in Forced Liquidation.

**Warren Soultrader** comes out of Curse of the Scarab, whose list dropped him on 2026-12-23. Leave Zero-Sum Game's copy where it is.

## What replaced the cards that weren't found

| Missing | In its place | Note |
|---|---|---|
| Final Parting | Invasion of Ikoria | Puts a non-Human piece straight into play |
| Diabolic Tutor | The Creation of Avacyn | Finds any card, two turns later |
| Guardian Project | Birthing Ritual | A creature into play at the end step; the sacrifice feeds Meren |
| Eternal Witness | Emeritus of Abundance | Meren returning her prepares Regrowth again |
| Twilight Diviner (on loan) | Hermit Druid | A land a turn, and fills the graveyard. Diviner tested slightly slower, so there is no need to swap her back in |
| Bastion of Remembrance | Agent of the Iron Throne | Needs Meren in play |
| Zulaport Cutthroat | Dark Matter Manipulator | One mana, mills three |
| Undead Augur | Malevolent Rumble | |
| Vile Entomber | Town Greeter | |
| Village Rites | Ripples of Undeath | |
| Bojuka Bog | Boggart Trawler | A land that can also be graveyard hate, and Meren can reuse it |
| Nurturing Peatland | Vernal Fen | A Swamp Forest, so Farseek, Nature's Lore and Verdant Catacombs find it |

By choice: Studious First-Year for Rampant Growth, Demonic Tutor for Worldly Tutor.

**Second pass, same evening** (user: too many outlets and payoffs for the fodder, and too much resting on one card): Altar of Dementia became Reassembling Skeleton, Grave Pact became Toph, the Blind Bandit, and Morbid Opportunist became Earthbending Student. Turns from T6 with an outlet but nothing to sacrifice fell from 40% to 33%, and wins by T10 without Soultrader and Plunderer rose from 58% to 65%. Beast Within turned up and is back in.

## Tested and left out

Change in wins by T8, averaged over the blockers-only and 35% removal rows (`scripts/slot_test.py`, 8,000–10,000 games).

- **Other earthbenders:** Bumi, Eclectic Earthbender and Earth Kingdom General make the Ashaya loop for more mana. Toph, Earthbending Master, Avatar Kyoshi, Earthbender, Earth Village Ruffians and Beifong's Bounty Hunters do not make it.
- **Teacher's Pest and Endrek Sahr:** level on speed, more fodder, but no help to the backup loop.
- **Pet cards, left out by the user on 2026-12-24:** Toph, Earthbending Master (her landfall experience counts for Meren) for Midnight Reaper costs about 0.7 points by T8. Grave Researcher for Midnight Reaper costs about nothing. Both together, for Midnight Reaper and Phyrexian Arena, cost about a point.
- **Cutting Ashaya:** about a point faster by T8, but leaves almost nothing when Soultrader and Plunderer are gone.
- **Timeless Witness:** in the previous version; made room for Buried Alive (+3.2), the best cut of nine tried.
- **Grave Researcher:** 0.5 points behind Ripples of Undeath. The best pick for a longer game.
- **Victimize, Dread Return, Viscera Seer, Corpse Augur, Wight of the Reliquary, Regrowth, Braids:** 0.7 to 1.0 behind Malevolent Rumble.
- **Sméagol:** 1.6 behind Malevolent Rumble.
- **Obscuring Haze:** the lab cannot value it. Spore Frog with Meren already does the job every turn; Haze is the first card to bring in against combat decks.
- **Worldly Tutor for The One Ring:** 0.7 faster by T8, but no better by T10 and it leaves the hand emptier.

## Why these cards

- **Tutors are the biggest lever after Soultrader.** The deck wins when it finds the third piece; more sacrifice outlets and more draw did little.
- **Kokusho and Gary are both in by preference** (user, 2026-12-23). Kokusho took Yahenni's slot at no measurable cost.
- **Mikaeus was tested and left out:** six mana, 1–2 points slower, and the only copy is in Curse of the Scarab.
- **Viscera Seer was tested and makes no measurable difference here,** so it stays out.
- **Fallback drains** if one goes missing: Mirkwood Bats, Arnyn, Plague Belcher, Massacre Girl, Most Wanted.
- **Never run Young Necromancer and Altar of Dementia together:** they are a two-card loop, which Bracket 3 forbids.

## Pilot notes (judgment, from card text and lab traces)

- **Keep** three or four lands, or two with a mana creature. A tutor is better than a third drain.
- **Protect Soultrader, Gravecrawler, Carrion Feeder and Plunderer.** Hold Heroic Intervention for the loop turn.
- **An earthbent land is fodder:** sacrifice it and the land comes back tapped, as a plain land. With Badgermole Cub it also taps for an extra {G}.
- **Birthing Ritual and Meren both trigger at the end step.** Let Meren resolve first: the creature she returns can then be the Ritual sacrifice. Something sacrificed to the Ritual is too late for her this turn.
- **Buried Alive usually gets Gravecrawler, Soultrader and a drain creature.**
- **Invasion of Ikoria can't fetch Humans** (Plunderer, Toph, Earthbending Student, Marionette Apprentice, Salvagers, Sephiroth, Yawgmoth). For Soultrader it costs five mana.
- **Hermit Druid is safe:** with 23 basics he mills a few cards at a time, not the library.
- **Watch your life with Soultrader and Marionette Apprentice:** she drains but gives no life back.
- **Midnight Reaper must draw and costs life on every Gravecrawler loop.** Sacrifice it first.
- **Into graveyard hate,** lead with the Stridehangar and Quina loops, which don't use the graveyard.

## Before building

- [ ] Pull the cards marked **(check)**. They are free in the export but not confirmed by hand.
- [ ] Pull Warren Soultrader from Curse of the Scarab.
- [ ] Buy or proxy Final Parting (optional).
- [ ] Add Hermit Druid to Moxfield and take a fresh export.
- [ ] Pick the final name.
- [ ] If promoted: a registry entry and `BRACKET_TARGETS` = 3, a Summary, and the opponent-facing labs (`workflows/WF_New_Deck.md`).

## Pull sheet

### Creature (33)
- [ ] 1 Al Bhed Salvagers
- [ ] 1 Ashaya, Soul of the Wild
- [ ] 1 Badgermole Cub
- [ ] 1 Birds of Paradise
- [ ] 1 Carrion Feeder
- [ ] 1 Dark Matter Manipulator
- [ ] 1 Delighted Halfling
- [ ] 1 Earthbending Student **(check)**
- [ ] 1 Emeritus of Abundance // Regrowth
- [ ] 1 Gravecrawler
- [ ] 1 Gray Merchant of Asphodel
- [ ] 1 Grim Servant
- [ ] 1 Haywire Mite
- [ ] 1 Hermit Druid
- [ ] 1 Kokusho, the Evening Star
- [ ] 1 Marionette Apprentice
- [ ] 1 Meren of Clan Nel Toth
- [ ] 1 Midnight Reaper
- [ ] 1 Nadier's Nightblade
- [ ] 1 Pitiless Plunderer
- [ ] 1 Quina, Qu Gourmet
- [ ] 1 Sakura-Tribe Elder
- [ ] 1 Reassembling Skeleton **(check)**
- [ ] 1 Satyr Wayfinder
- [ ] 1 Sephiroth, Fabled SOLDIER // Sephiroth, One-Winged Angel
- [ ] 1 Spore Frog
- [ ] 1 Stitcher's Supplier
- [ ] 1 Stridehangar Automaton
- [ ] 1 Studious First-Year // Rampant Growth
- [ ] 1 Toph, the Blind Bandit
- [ ] 1 Town Greeter **(check)**
- [ ] 1 Warren Soultrader **(Scarab)**
- [ ] 1 Yawgmoth, Thran Physician

### Instant (5)
- [ ] 1 Beast Within
- [ ] 1 Dina's Guidance
- [ ] 1 Entomb
- [ ] 1 Heroic Intervention
- [ ] 1 Putrefy

### Sorcery (10)
- [ ] 1 Buried Alive
- [ ] 1 Demonic Tutor
- [ ] 1 Diabolic Intent
- [ ] 1 Farseek
- [ ] 1 Increasing Ambition
- [ ] 1 Malevolent Rumble **(check)**
- [ ] 1 Nature's Lore
- [ ] 1 Reanimate
- [ ] 1 Toxic Deluge
- [ ] 1 Unmarked Grave

### Artifact (7)
- [ ] 1 Arcane Signet
- [ ] 1 Ashnod's Altar
- [ ] 1 Cauldron of Essence
- [ ] 1 Skullclamp
- [ ] 1 Sol Ring
- [ ] 1 Talisman of Resilience
- [ ] 1 The One Ring

### Battle (1)
- [ ] 1 Invasion of Ikoria // Zilortha, Apex of Ikoria

### Enchantment (7)
- [ ] 1 Agent of the Iron Throne
- [ ] 1 Animate Dead
- [ ] 1 Birthing Ritual
- [ ] 1 Defense of the Heart
- [ ] 1 Phyrexian Arena
- [ ] 1 Ripples of Undeath
- [ ] 1 The Creation of Avacyn

### Land (14)
- [ ] 1 Boggart Trawler // Boggart Bog **(check)**
- [ ] 1 Boseiju, Who Endures
- [ ] 1 Command Tower
- [ ] 1 Deathcap Glade
- [ ] 1 Desert of the Glorified
- [ ] 1 Fabled Passage
- [ ] 1 Llanowar Wastes
- [ ] 1 Overgrown Tomb
- [ ] 1 Prismatic Vista
- [ ] 1 Tranquil Thicket
- [ ] 1 Verdant Catacombs
- [ ] 1 Vernal Fen **(check)**
- [ ] 1 Wastewood Verge
- [ ] 1 Woodland Cemetery

### Basic Land (23)
- [ ] 11 Forest
- [ ] 12 Swamp

# Proposal: Burn Rate (Ashling, Rekindled)

*Status: **LIVE, undecided, 2026-12-30.** Not built. The name is a suggestion.*

**The name:** burn rate is how fast a company spends its money. Ashling is the fire, and the deck spends all its mana on something huge every turn.

| | Owned v4 | Upgraded v4 |
|---|---|---|
| List | `decks/considering/ashling-bigspells-owned-v4-20261230.txt` | `decks/considering/ashling-bigspells-upgraded-v4-20261230.txt` |
| Cost | €0 | about €11 (five cards) |
| Bracket | 4 | 4 |
| Game Changers | 6/6, no fast-mana ones | the same six |
| Clock, goldfish | **T7 first kill / T8 table** | **T7 / T7** |
| Clock, two mana kept up | T7 / T8 | T7 / T7 |
| Clock, 30% answers | T9 / T10 | T8 / T9 |

Clock: T7 decap / T8 table owned, T7 / T7 upgraded (lab 2026-12-30, `scripts/ash_matchup_lab.py`). Game Changers: Cyclonic Rift, Fierce Guardianship, Force of Will, Jeska's Will, Mana Drain, Rhystic Study. One extra-turn card (Expropriate), no infinite combos.

## Why

Alex asked for a deck on the 2-4-7 curve, after Tomer's Ashling deck from MTGGoldfish: **Ashling on turn 2, a four-drop on turn 3, a seven-drop on turn 4.**

Ashling makes that curve herself. On turn 3 you pay {U} to flip her, and her Rimebound side makes two mana of one colour, then and at the start of each of your first main phases. That mana only casts spells with mana value 4 or more, so the deck runs few cheap cards.

## How it plays

- **T2:** Ashling. Discard a card to draw one if the hand needs it.
- **T3:** flip her and cast a four-drop. A mana rock is best: Thran Dynamo, Hedron Archive, Stonespeaker Crystal, Firemind Vessel or Chandra, Torch of Defiance. Twinflame Travelers doubles Ashling's mana from the next turn.
- **T4 on:** one huge spell a turn. Improvisation Capstone, Aminatou's Augury, One with the Multiverse, Sunbird's Invocation and Expropriate all lead to more free spells, extra permanents or extra turns.
- **Finish:** big fliers and stolen creatures. Manaform Hellkite and Caldera Pyremaw turn every big spell into damage, and Insurrection borrows everyone's creatures for one attack.
- **Protection:** six counterspells, two of them free, plus Cyclonic Rift and Blasphemous Act.

The four-drops are the engine: 20 in the owned list, 18 in the upgraded one. **Keep that count when swapping cards.**

## Lab results

`scripts/ash_matchup_lab.py --trials 12000`:

| | Owned | Upgraded |
|---|---:|---:|
| First player dead by T7 / T8 | 60 / 86% | **75 / 91%** |
| Table dead by T7 / T8 / T9 | 26 / 62 / 85% | **60 / 81 / 91%** |
| Table dead by T8, two mana kept up | 58% | **78%** |
| Table dead by T8, 80% of attacks blocked | 38% | **76%** |
| Table dead by T8, 30% answers | 20% | **40%** |
| Measured pod, first kill (rank among 20 decks) | 86% (8th) | **89% (4th)** |
| Measured pod, whole table | 77% (7th) | **85% (3rd)** |
| Worst pod matchup, first kill: Hidetsugu and Kairi | 69% | **75%** |
| Ur-Dragon race | 94% | **96%** |
| Four-player games against our own decks (25% is even) | 27% (9th) | **42% (4th)** |

The curve, from `scripts/ash_fair_lab.py --trials 12000 --seed 31`:

| | Owned | Upgraded |
|---|---:|---:|
| Four-drop by T3 | 71% | 67% |
| 7+ mana on T4 | 57% | 57% |

Differences under about 2 points are noise.

- **The buys mostly add resilience.** With 80% of attacks blocked, the owned list falls to a T9 table kill, while the upgraded one stays at T7.
- **Our three fastest decks stay ahead** in the four-player games: Foreign Aid, Gold Standard and Collateral Damage. The Grand Design is left out of that field because it is coming apart.

**What these labs cannot see:**
- The 30% answer rate is a guess. Each turn, the first spell with mana value 5 or more is countered 30% of the time.
- Politics, and opponents picking on the biggest threat.
- Some small benefits, such as Ashling's Command copying Twinflame Travelers, The Emperor of Palamecia's flipped side, and Archmage Emeritus drawing from copies. Don't cut those cards on lab results alone.

An independent audit on 2026-12-30 found rules errors that made the first version of the lab too fast. They are fixed and covered by `tests/test_ash_fair_regression.py`. The first owned list was really a T9 table kill, not T8.

## The buys

| Out | In | Price (Scryfall 2026-12-25) |
|---|---|---:|
| 1 Mountain | Omniscience | €5.18 |
| Skyline Despot | Prismari, the Inspiration | €3.68 |
| Relm's Sketching | Apex of Power | €1.25 |
| Archmage Emeritus | Swarm Intelligence | €0.38 |
| Dig Through Time | Abstract Performance | €0.20 |

Omniscience is the first one to buy.

## Tried and turned down

- **The two-creature combo.** The first drafts were built around Peregrine Drake and Deadeye Navigator, plus spells that cheat them into play. None of the Ashling lists we compared does this. With one piece exiled the deck slowed to T11, and the plan kept out Etali, Manaform Hellkite and the other big creatures.
- **Cutting four-mana rocks.** The audit suggested it. Cutting weaker cards was just as fast and kept the curve, so the rocks stay.
- **Magma Opus and Combustible Gearhulk:** replaced by Sunbird's Invocation and Jeska's Will.
- **Flash Photography:** worth about 1–2 points of speed in the owned list. Alex preferred to keep The Emperor of Palamecia.
- **Chandra, Chill of Compliance:** no measurable gain. She costs three, so Ashling's mana can't cast her.
- **Chandra, Hope's Beacon (€2.37):** a decent six-drop, but not a clear enough gain to buy.

## Open questions

1. **The Grand Design has to come apart first.** Six cards here are fully committed to active decks until then: Force of Will, Rhystic Study, Cyclonic Rift, Swan Song, City of Brass and Reflecting Pool. Alex confirmed on 2026-12-30 that it is coming apart, but the repo still lists it as active.
2. **Chandra, Torch of Defiance is provisional.** Alex owns one, and `PROP_Zuko_Cast_From_Exile.md` uses it too. A separate session is checking which deck needs her more. A second copy is about €1.73. Without her, go back to Shantotto, Tactician Magician (owned) or Dig Through Time (upgraded).
3. **Sunbird's Invocation and the last spare Jeska's Will** are also wanted by the Bello draft (Fixed Assets, on another branch).
4. **Cascade Bluffs and Mana Geyser** were left out because their second copies look like a double count in the collection export. If a second copy turns up, either can go back in for a basic land. It barely changes the speed.

## If it is accepted

1. Take The Grand Design apart in the repo: archive its list and Summary, and update `Deck_Index.md` and `Collection_Master_Status.md`.
2. Move the chosen list to `decks/burn-rate-<date>.txt`, and point the deck registry and `ash_matchup_lab.py` at it.
3. Write the deck Summary from `TPL_Deck_Summary.md`, with a Conversion Check score.
4. Add the roster clock and the matchup rows, and bake the deck page.
5. Rebuild DeckSafe and make a pull sheet.

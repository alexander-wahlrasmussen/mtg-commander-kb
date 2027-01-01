# Proposal: Climate Change (Ashling, Rekindled)

*Status: **LIVE, undecided, 2026-12-30; upgraded list rebuilt as v6 on 2027-01-01.** Not built. Alex picked the name.*

**The name:** Ashling flips between fire and ice.

| | Owned v4 | Upgraded v6 |
|---|---|---|
| List | `decks/considering/ashling-bigspells-owned-v4-20261230.txt` | `decks/considering/ashling-bigspells-upgraded-v6-20270101.txt` |
| Cost | €0 | about €20 (nine cards) |
| Bracket | 4 | 4 |
| Game Changers | 6/6 | **1: Jeska's Will** |
| Clock, goldfish | **T7 first kill / T8 table** | **T7 / T7** |
| Clock, two mana kept up | T7 / T8 | T7 / T7 |
| Clock, 80% of attacks blocked | T8 / T9 | T7 / T7 |
| Clock, 30% answers | T9 / T10 | T8 / T10 |

Clock: T7 decap / T8 table owned, T7 / T7 upgraded (lab 2027-01-01, `scripts/ash_matchup_lab.py`). The owned list's Game Changers: Cyclonic Rift, Fierce Guardianship, Force of Will, Jeska's Will, Mana Drain, Rhystic Study. One extra-turn card (Expropriate). The upgraded list has a two-card combo (Dualcaster Mage), so it is Bracket 4 only.

## Why

Alex asked for a deck on the 2-4-7 curve, after Tomer's Ashling deck from MTGGoldfish: **Ashling on turn 2, a four-drop on turn 3, a seven-drop on turn 4.**

Ashling makes that curve herself. On turn 3 you pay {U} to flip her, and her Rimebound side makes two mana of one colour, then and at the start of each of your first main phases. That mana only casts spells with mana value 4 or more, so the deck runs few cheap cards.

## How it plays

- **T2:** Ashling. Discard a card to draw one if the hand needs it.
- **T3:** flip her and cast a four-drop. A mana rock is best: Thran Dynamo, Hedron Archive, Stonespeaker Crystal, Firemind Vessel or Chandra, Torch of Defiance. Twinflame Travelers doubles Ashling's mana from the next turn.
- **T4 on:** one huge spell a turn. Improvisation Capstone, Aminatou's Augury, One with the Multiverse, Sunbird's Invocation and Expropriate all lead to more free spells, extra permanents or extra turns.
- **Finish, upgraded list:** cast Twinflame, Kindle the Inner Flame or Electroduplicate on any creature, then flash in **Dualcaster Mage** to copy it onto herself. Each copy copies the spell again: endless hasty attackers, all three opponents dead. It costs 5–7 mana, and Ashling's mana can pay for Kindle.
- **Finish, both lists:** big fliers and stolen creatures. Manaform Hellkite and Caldera Pyremaw turn every big spell into damage, and Insurrection borrows everyone's creatures for one attack.
- **Protection:** six counterspells, two of them free, plus Blasphemous Act and either Cyclonic Rift (owned) or Hullbreaker Horror (upgraded).

The four-drops are the engine: 20 in the owned list, 18 in the upgraded one. **Keep that count when swapping cards.**

## Why the upgraded list changed

Built with `WF_Build_A_Deck.md` (2027-01-01), which starts from how the deck wins.

**1. A compact ending (v5).**
- **The old win was spread thin.** v4 had no single ending, and the owned list spends about 80 mana per win. Based Deck Department budgets about 15 in Bracket 4.
- **Better cards around the same win did nothing.** Two tutors on their own moved the v4 table kill by 0–4 points, and three more big spells didn't help either.
- **Changing the win did.** Dualcaster Mage plus three interchangeable copy spells takes six slots with its two finders, and ends about 60% of games.
- **Nothing big was cut.** All 14 creatures, every four-mana rock and 18 four-drops stayed. If Dualcaster is gone, the big-spell plan still wins.

**2. One Game Changer instead of six (v6).** Alex asked why there were so many. Cutting Jeska's Will costs about 5 points. Cutting any of the other five costs 0–2, which is noise, and their replacements suit Ashling better. All six cards coming in are free copies.

| Out | In | Why |
|---|---|---|
| Rhystic Study | Sakashima of a Thousand Faces | A four-drop that copies flipped Ashling and switches off the legend rule: two more mana every turn. |
| Force of Will | Commandeer | Free if you exile two blue cards, and it steals a noncreature spell. |
| Fierce Guardianship | Flare of Denial | Flipped Ashling is blue: sacrifice her to counter any spell for free. |
| Mana Drain | Transcendent Dragon | A flash flier that counters a spell, then casts it for you. |
| Cyclonic Rift | Hullbreaker Horror | A 7/8 with flash that bounces something every time you cast a spell. |
| Heat Shimmer *(not a Game Changer)* | Kindle the Inner Flame | The same combo piece, but Ashling's mana can pay for it. |

| Table dead | v4 | v5 | v6 |
|---|---:|---:|---:|
| Game Changers | 6 | 6 | **1** |
| By T7 / T8 | 49 / 68% | 61 / 78% | 58 / 76% |
| By T8, 80% of attacks blocked | 57% | 73% | 70% |
| By T8, 30% answers | 32% | 42% | 37% |
| Four-player games against our own decks | 33% (7th) | 40% (5th) | 39% (5th) |
| Usable answer in hand by T6 | 34% | 34% | **24%** |

**What v6 gives up is early defence.** The Dragon costs six and the Horror seven, which is slow against combos that go off around T6–7. If that hurts in real games, put Fierce Guardianship back over Flare of Denial first.

**The thin slot is Dualcaster herself:** one copy, and only Curse-Marred Demon finds her. Solve the Equation finds only the copy spells. Imperial Recruiter would be a second finder (€9.50, both copies in use).

**Collateral Damage runs the same Dualcaster kill,** so the two decks can end games the same way.

### Hullbreaker Horror loops

Worked out from the card text, not simulated, and a bonus rather than the plan. Each artifact spell you cast lets the Horror bounce the other rock, after you tap it for mana.

- **Horror + Sol Ring + Thran Dynamo:** the two rocks make five mana and cost five, so you can cast them forever, but you gain no mana. It needs a payoff: **Manaform Hellkite** makes a hasty 4/4 flier on every Dynamo.
- **Horror + Omniscience + any two rocks that enter untapped:** the rocks are free, so the mana is endless too.
- Commander Spellbook lists Horror + Sol Ring alone, but that entry also needs a permanent you can cast for one colourless mana. This deck has none.

## Lab results

`scripts/ash_matchup_lab.py --trials 12000`:

| | Owned v4 | Upgraded v6 |
|---|---:|---:|
| First player dead by T7 / T8 | 60 / 86% | **75 / 90%** |
| Table dead by T7 / T8 / T9 | 25 / 60 / 82% | **58 / 76 / 85%** |
| Table dead by T8, two mana kept up | 56% | **72%** |
| Table dead by T8, 80% of attacks blocked | 34% | **70%** |
| Table dead by T8, 30% answers | 19% | **37%** |
| Measured pod, first kill (rank among 20 decks) | 86% (9th) | **88% (8th)** |
| Measured pod, whole table | 75% (9th) | **80% (6th)** |
| Worst pod matchup, first kill: Hidetsugu and Kairi | 68% | **74%** |
| Ur-Dragon race | 92% | **93%** |
| Four-player games against our own decks (25% is even) | 23% (10th) | **39% (5th)** |

The curve, from `scripts/ash_fair_lab.py --trials 12000 --seed 31`:

| | Owned v4 | Upgraded v6 |
|---|---:|---:|
| Four-drop by T3 | 70% | 69% |
| 7+ mana on T4 | 56% | 59% |

Differences under about 2 points are noise.

- **Four of our decks stay ahead** in the four-player games: Foreign Aid, Gold Standard, Collateral Damage and Creative Destruction, though the last two are about level with v6. The Grand Design is left out of that field because it is coming apart.

**What these labs cannot see:**
- The 30% answer rate is a guess. Each turn, the first spell with mana value 5 or more is countered 30% of the time, and each Dualcaster attempt is stopped 30% of the time.
- Politics, and opponents picking on the biggest threat.
- Dualcaster and the copy spells used for value. Copying Aminatou's Augury is a fine play, but the lab gives it nothing.
- Hullbreaker Horror's bounce and loops. The lab sees only a 7/8 body.
- Some small benefits, such as Ashling's Command copying Twinflame Travelers, and The Emperor of Palamecia's flipped side. Don't cut those cards on lab results alone.

**Corrections, 2027-01-01.** The numbers published on 2026-12-30 were too good, mostly for the upgraded list. The lab never made you lose for drawing from an empty library, and it counted copied Insurrections as extra attacks. Corrected, upgraded v4 kills the table on **T8, not T7**. An audit on 2026-12-30 had already found other rules errors. All of them are covered by `tests/test_ash_fair_regression.py`.

## The buys

Prices are Scryfall, 2026-12-25. "In" and "out" are against the owned list.

**First, the big spells (about €10):**

| Out | In | Price |
|---|---|---:|
| 1 Mountain | Omniscience | €5.18 |
| Skyline Despot | Prismari, the Inspiration | €3.68 |
| Relm's Sketching | Apex of Power | €1.25 |
| Archmage Emeritus | Abstract Performance | €0.20 |

**Then the ending (about €9).** You own one of each, but those copies are in other decks:

| Out | In | Price | Your copy is in |
|---|---|---:|---|
| Arcane Signet | Dualcaster Mage | €3.66 | Collateral Damage |
| Arcane Bombardment | Twinflame | €1.50 | Collateral Damage |
| Dig Through Time | Electroduplicate | €0.56 | Collateral Damage |
| Consult the Star Charts | Solve the Equation | €3.02 | Lightning War |
| Plan the Heist | Curse-Marred Demon | €0.61 | Creative Destruction |

**And six free swaps:** the five Game Changer swaps above, plus Splatter Technique out for Kindle the Inner Flame.

Omniscience is the first one to buy. Buy the five ending cards together: the finders do nothing without the combo.

## Tried and turned down

- **The two-creature combo deck.** Combos are fine here; a deck with only two creatures wasn't (Alex, 2027-01-01). The first drafts were built around Peregrine Drake and Deadeye Navigator, plus spells that cheat them into play. None of the Ashling lists we compared does this. With one piece exiled the deck slowed to T11, and the plan kept out Etali, Manaform Hellkite and the other big creatures.
- **Swarm Intelligence:** in v4, cut from v5. It was worth about 2 points at most.
- **Cutting four-mana rocks.** The audit suggested it. Cutting weaker cards was just as fast and kept the curve, so the rocks stay.
- **Magma Opus and Combustible Gearhulk:** replaced by Sunbird's Invocation and Jeska's Will.
- **Flash Photography:** worth about 1–2 points of speed in the owned list. Alex preferred to keep The Emperor of Palamecia.
- **Chandra, Chill of Compliance:** no measurable gain. She costs three, so Ashling's mana can't cast her.
- **Chandra, Hope's Beacon (€2.37):** a decent six-drop, but not a clear enough gain to buy.

## Open questions

1. **The Grand Design has to come apart first.** The owned list takes six cards from active decks until then: Force of Will, Rhystic Study, Cyclonic Rift, Swan Song, City of Brass and Reflecting Pool. The upgraded list needs only the last three. Alex confirmed on 2026-12-30 that it is coming apart, but the repo still lists it as active.
2. **Chandra, Torch of Defiance is provisional.** Alex owns one, and `PROP_Zuko_Cast_From_Exile.md` uses it too. A separate session is checking which deck needs her more. A second copy is about €1.73. Without her, go back to Shantotto, Tactician Magician (owned) or Dig Through Time (upgraded).
3. **Sunbird's Invocation and the last spare Jeska's Will** are also wanted by the Bello draft (Fixed Assets, on another branch).
4. **Cascade Bluffs and Mana Geyser** were left out because their second copies look like a double count in the collection export. If a second copy turns up, either can go back in for a basic land. It barely changes the speed.

## If it is accepted

1. Take The Grand Design apart in the repo: archive its list and Summary, and update `Deck_Index.md` and `Collection_Master_Status.md`.
2. Move the chosen list to `decks/climate-change-<date>.txt`, and point the deck registry and `ash_matchup_lab.py` at it.
3. Write the deck Summary from `TPL_Deck_Summary.md`, with a Conversion Check score.
4. Add the roster clock and the matchup rows, and bake the deck page.
5. Rebuild DeckSafe and make a pull sheet.

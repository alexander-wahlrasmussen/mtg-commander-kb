# Forced Liquidation rebuild: let Kefka do the liquidating

*Status: **LIVE, undecided** (drafted 2027-01-01). List: `decks/considering/forced-liquidation-rebuild-20270101.txt`. Deck Doctor passes: 100 cards, legal, Bracket 4, 5 of 6 Game Changers. Six cards to buy, about €3. Built with `workflows/WF_Build_A_Deck.md`.*

## In short

**Half of the win is printed on the commander, and we never used it.** Kefka flips for {8}. Flipped, he says: whenever an opponent loses life during your turn, you draw that many cards. Psychosis Crawler says: whenever you draw a card, each opponent loses 1 life. One card drawn on your turn then kills the table.

| Table dead by | T6 | T7 | T8 | T9 | Median |
|---|---|---|---|---|---|
| Current list, as we've played it | 3% | 13% | 37% | 60% | T9 |
| **Current list, using the flip** | 13% | 39% | 67% | 82% | T8 |
| **Rebuild** | 28% | **67%** | **88%** | 95% | **T7** |

Clock: T7 decap / T7 table, goldfish (lab `scripts/kfk_rebuild_lab.py`, 2027-01-01, 20,000 games each, one pilot for all three lists).

**The middle row costs nothing.** The sleeved deck already holds Crawler and the commander.

## The worksheet

- **The deck wins by** flipping Kefka with one payoff in play.
- **Kefka's part:** engine early (each opponent discards, you draw), half the win late.
- **Whole-win mana:** 5 (Kefka) + 8 (flip) + 5 or 3 (payoff) = 16 to 18. That's over the 15-mana Bracket 4 guide, so the deck needs ramp that makes 8.
- **The one slot:** a payoff. Two cards fill it, and eight tutors find the first.

| Payoff | Mana | How it wins |
|---|---|---|
| **Psychosis Crawler** | 5 | Any draw starts it: a cantrip, Commander's Sphere, Kefka connecting, or your next draw step. Kills in at most 40 draws. |
| **Magmakin Artillerist** (€0.22) | 3 | Discard down to seven at end of turn: 1 damage, draw 3, discard 3, and so on. 1 + 3 + 9 + 27 = 40 damage for 39 cards. |

Commander Spellbook lists both: [2384-6574](https://commanderspellbook.com/combo/2384-6574/) and [6428-6574](https://commanderspellbook.com/combo/6428-6574/).

## How it plays

- **Turns 1 to 3:** mana. The deck has 16 rocks and rituals, including Thran Dynamo and Hedron Archive.
- **Turns 3 to 5:** Kefka. He strips a card from each hand and draws you about three.
- **Turns 5 to 7:** find a payoff. Keep wheeling if you have draw punishers out.
- **The big turn:** flip, then draw a card. The flip also makes each opponent sacrifice a permanent.
- **If the loop is stopped:** the wheel burn is still there, just thinner. Flipped Kefka also makes one punisher plus a wheel draw about 20 cards.

## The swap (15 spells, 5 lands)

| Out | Why |
|---|---|
| **Cursed Totem** | **It stops creatures' activated abilities: ours.** It shuts off Kefka's flip, Jace's Archivist and Magus of the Wheel. |
| **Thought Vessel, Reliquary Tower** | No maximum hand size means no discard chain. |
| Megrim, Liliana's Caress, Waste Not, Dark Deal, Nicol Bolas | The discard half-plan. |
| Displacer Kitten, Aether Channeler | The backup combo that assembles in about 1% of games. Frees a Game Changer slot. |
| Niv-Mizzet, Parun | UUURRR, and the loop runs out of library before it kills three players. |
| Glint-Horn Buccaneer | Also loops, but needs about 117 cards to deal 40. Artillerist does it in 39. |
| Peer into the Abyss, Ob Nixilis, Deadly Tempest, Ruby Medallion | Expensive, or no help towards {8}. |

| In | Job | Cost |
|---|---|---|
| **Magmakin Artillerist** | Second payoff | buy €0.22 |
| Transit Mage, Brainspoil (transmute), Scour for Scrap, Diabolic Tutor | Find Crawler. Scour also returns it from the graveyard. | buy €1.83 |
| Reckless Handling | Finds Crawler for 2 | owned, but in Gold Standard (€0.20) |
| Thran Dynamo, Hedron Archive, Fellwar Stone, Liquimetal Torque, Prismatic Lens, Jeska's Will | Pay the {8} | free copies |
| Fierce Guardianship, Malakir Rebirth | Protect the win | free copies |
| Dispel | Protect the win | buy €0.61 |
| Morphic Pool, Training Center, Shipwreck Marsh, Haunted Ridge, Sulfurous Springs | Replace Reliquary Tower and four basics | free copies |

Coloured sources go from U24 / B20 / R18 to **U28 / B25 / R22**, and the deck needs fewer coloured symbols. Prices are Scryfall, 2027-01-01. Free copies are by the 2026-12-25 export, so check them in hand. Coldsteel Heart was in the first draft, but the only copy is in The Dark Lord's Army; Liquimetal Torque measures the same. Don't use Thought Vessel: with no hand limit, the Artillerist discard kill stops working.

## What opponents can do about it

Table dead by T8:

| | Current, as played | Current + flip | Rebuild |
|---|---|---|---|
| Nobody interferes | 37% | 67% | **88%** |
| 2 mana kept up for protection | 32% | 53% | **77%** |
| No attack ever connects | 34% | 51% | **72%** |
| First payoff destroyed on arrival | 18% | 19% | **59%** |
| Kefka killed in response to the flip | 37% | 28% | **47%** |

- **Artillerist is the best card in the swap.** With Crawler alone, the "payoff destroyed" row was 27%.
- **Killing Kefka in response is the best answer.** You lose 8 mana and a turn. Lightning Greaves or Swiftfoot Boots stop most of it, so have one on first.
- **Flipped Kefka can kill you.** His draws aren't optional. Keep about 15 cards in the library, and don't wheel into punishers unless it wins.
- **Once the discard chain starts, you can't stop it.** Count first. With everyone at 40, discarding 1 card needs 39 in the library, 4 needs 48, 5 needs 60, 6 needs 72. **Avoid 2 or 3:** they need 78 and 117. Play or keep a card to change the number.

## What you'd be giving up

- **The deck changes character.** In May you chose Kefka's front side as the engine, with the win not depending on him. This build still uses the front side early, but 98% of its fast wins need the flip.
- **It's a commander combo deck now**, so it will draw more removal onto Kefka.
- **Less wheel burn.** If you never flip Kefka, this list kills the table by T8 in 28% of games, against 37% for the current one.

## Tested and left out

- **Fabricate (€6.44) and Training Grounds (€5.08):** 3 to 4 points by T7 together. Optional.
- **Niv-Mizzet, the Firemind:** no gain when a payoff is destroyed.
- **Notion Thief** is still in but adds almost nothing here. It's the first cut if you want a slot back.

## Limits of the lab

Colours aren't modelled, which flatters the current list more. Nobody else is racing or wiping the board. The two "answer" rows allow exactly one removal spell. The older lab (`kfk_clock_lab.py`, T9/T10) uses a more cautious pilot, so compare rows within this page, not across labs. There is no pod win rate for the rebuild yet.

## If you say yes

1. Free test first: play the current deck with the flip in mind, minus Cursed Totem.
2. Then move the list to `decks/` with today's date, archive the old one, and point the registry and pod model at the new lab.
3. Rewrite the Summary. It currently says Kefka is "not a combo linchpin", and its T8/T9 clock is out of date (T9/T10 since 2026-07-02).

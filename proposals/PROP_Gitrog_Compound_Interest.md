# PROP: Compound Interest (The Gitrog Monster)

**Status:** PIPELINE, turned down as boring (2026-12-23); kept for the record. Name provisional. Bracket 4 (6 Game Changers, one of them
fast mana; Gitrog + Dakmor Salvage is a two-card combo, so it cannot be Bracket 3).
**List:** `decks/considering/compound-interest-gitrog-20261222.txt`
**Clock:** T7 decap / T7 table (lab 2026-12-22, `scripts/grave_clock_lab.py`); 25% by T5, 49% by T6.
**Search behind it:** `analysis/Black_Graveyard_Aristocrats_Search_2026-12-22.md`

## The kill

The Gitrog Monster draws a card whenever a land goes to your graveyard. Dakmor Salvage is a land with
dredge 2. With any free "discard a card" outlet:

1. Discard Dakmor. Gitrog triggers; replace that draw with dredge: mill two, Dakmor returns to hand.
2. Repeat. Every mill that hits a land banks an extra draw.
3. When Gaea's Blessing is milled, the graveyard shuffles back in. Keep going until you have banked more
   draws than cards in library, then draw the whole deck.
4. Lotus Petal, Songs of the Damned, Skirge Familiar, Exsanguinate for 40+.

**Do not take real draws before step 3** unless the library count is odd (one draw fixes the parity).
Drawing Blessing instead of milling it is the main way to fizzle.

## How it plays

| Turns | Plan |
|---|---|
| 1-3 | ramp, then a discard outlet (ten in the list, nine cost 1-2 mana) |
| 2-4 | find Dakmor: Entomb, Unmarked Grave, Crop Rotation, Expedition Map, Sylvan Scrying and others |
| 4-6 | cast Gitrog. With an outlet and Dakmor ready you win **that turn**, before anyone untaps |
| otherwise | Gitrog draws extra cards from fetch lands and its own upkeep; hold up removal and protection |

Turns with nothing useful to do: 0.4 per game in the lab.

## Weak points

- **Graveyard hate.** Exiling Dakmor with the draw trigger on the stack ends the combo for good.
- **Removal on Gitrog** pushes the median to T10. Protection: Malakir Rebirth, Heroic Intervention,
  Snakeskin Veil, Royal Treatment.
- **Gaea's Blessing drawn early** (12-21% of games). Ulamog, the Infinite Gyre fixes most of it: 70% by T7
  and 94% by T10, for about EUR 30.

## Cost

About EUR 6: fourteen unowned cards (EUR 3.64) plus second copies of Songs of the Damned, Syr Konrad and
Exsanguinate (EUR 2.75). Prices from `buy_list.py`, 2026-12-22.

This assumes Crystal Sickness is dismantled, which frees Chrome Mox, Lotus Petal, Entomb and Street
Wraith. Without those four the deck still medians T7 (63% by T7).

**Overlap:** Creative Destruction also runs Gitrog and Dakmor Salvage, as a value engine. A second copy
of each is owned and free.

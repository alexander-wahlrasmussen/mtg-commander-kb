# Zero-Sum Game — Tutor Package (2026-12-06)

**Status: LIVE proposal, not bought.** The user is not buying these now (2026-12-06). Nothing here is in the sleeved list.

**Deck:** Zero-Sum Game (`decks/zero-sum-game-20261206.txt`), Witherbloom, the Balancer — Golgari (BG). 3/3 Game Changers (Necropotence, Vampiric Tutor, Demonic Tutor).
**Candidate list:** `decks/considering/zero-sum-game-tutor-pkg-20261206.txt` (Deck Doctor: 100 cards, legal, in colour, 3/3 GC).
**Lab:** `scripts/wb_clock_lab.py --mode ext` (40k, seed 20260611, paired seeds; canonical model after the 2026-12-06 refit).

---

## The swap

| Out | In | Mana | Why this cut | Owned? | Price (indicative) |
|---|---|---|---|---|---|
| Corpse Dance | **Diabolic Tutor** | {2}{B}{B} | Buyback recursion, not part of any kill line | No | ~€1.10 |
| Hornet Queen | **Final Parting** | {3}{B}{B} | 7-drop token maker; tokens are already plentiful | Own 1, but it's in Forced Liquidation | ~€0.21 |
| Mirkwood Bats | **Behold the Beyond** | {5}{B}{B} | Aristocrat drain; ignition is already saturated | No | ~€0.85 |

**Total ≈ €2.2.** Prices are Scryfall's 2026-11-23 snapshot; check at order time. None of the three is a Game Changer (`REF_Game_Changers_List.md`, checked unanchored incl. the Removed section), so the deck stays 3/3.

Card text (read via `card_lookup.py`, 2026-12-06):
- **Diabolic Tutor** — search for any card, put it into your hand. Two generic, so it costs {B}{B} once Witherbloom is out with 2+ creatures.
- **Final Parting** — search for two cards: one to hand, one to graveyard. Three generic shrink under affinity; the graveyard card is unused by this deck.
- **Behold the Beyond** — discard your hand, then search for **three** cards. Five generic shrink to {B}{B} with Witherbloom and 5+ creatures. Best cast when your hand holds no combo piece: it fetches a blood-half, a vito-half and Chain of Smog in one go.

## What it buys (lab, % of games where the whole table is dead by each turn)

| | T5 | T6 | T7 | T8 | T9 | T10 | T12 | Median | Never by T12 |
|---|---|---|---|---|---|---|---|---|---|
| Current list (with Tooth and Nail) | 20 | 36 | 50 | 61 | 70 | 76 | 85 | T7 | 15% |
| **+ this package** | **23** | **43** | **59** | **70** | **79** | **84** | **91** | **T7** | **9%** |
| Variant: Stinging Study instead of Behold | 23 | 43 | 59 | 71 | 79 | 85 | 91 | T7 | 9% |

- **The median stays T7 but the curve fills in:** +9 points by T7, and the games that never close drop from 15% to 9%. The deck is limited by *finding* its combo, so finders are what move it.
- **Stinging Study** (draw 8 for {4}{B}; it reads Witherbloom's mana value even from the command zone) performs the same as Behold the Beyond but costs ~€14, so Behold is the pick.
- **Single cards** (each one-for-one vs Corpse Dance): Diabolic Tutor is the best single (+4 by T7), then Final Parting / Stinging Study (+3), Behold / Eldritch Evolution (+2).
- **Ramp is flat:** Enduring Vitality, Badgermole Cub and Priest of Titania from the same lists add ≤2 points. Not worth slots.

## Caveats

- **The cuts are judgment, not lab output.** Corpse Dance is invisible to the lab. Hornet Queen and Mirkwood Bats do help start the loop when attacks are blocked, so cutting them costs a little there.
- **No opposing interaction is modelled**, so read the numbers as the difference between lists, not a promise about real games.
- **Behold the Beyond discards your hand.** The lab only casts it when no combo piece is in hand; pilot it the same way.

## Where it came from

The creator's own Witherbloom lists, 2026-12-06 (`decks/considering/witherbloom-cedh-ext-20261206.txt`, `witherbloom-budget-ext-20261206.txt`; the videos themselves couldn't be read). Those decks use Witherbloom as a cost-reduction engine rather than the Exquisite Blood loop, and their cEDH list runs 10 Game Changers. Their transferable idea is the tutor density. Nine of their cards were tested in our deck:

- **Tooth and Nail** was the best single swap. You owned a free copy, so it was **applied 2026-12-06** (−Springheart Nantuko → `zero-sum-game-20261206.txt`): with entwine it puts Bloodthirsty Conqueror + Vito onto the battlefield, so one card is the whole loop. Clock T8 → T7.
- This proposal is the next three.

## To apply later

1. Buy Diabolic Tutor + Behold the Beyond, plus a second Final Parting (or move the copy from Forced Liquidation and check that deck's role for it first).
2. Copy `decks/considering/zero-sum-game-tutor-pkg-20261206.txt` to `decks/zero-sum-game-<date>.txt`; archive the old list to `archive/old_decklists/`.
3. Re-run `python scripts/wb_clock_lab.py --mode clock` and update the Summary clock, `analysis/pod_gauntlet_clocks.json`, the golden snapshot (`tests/test_clock_golden.py --update`), and re-bake the dashboard.
4. Repoint the lab pins (`wb_clock_lab.py`, `delay_lab.py`, `lock_lab.py` and the other `wb_*` labs) to the new list, and point `EXT_CUT`/`EXT_PKG_CUTS` in `wb_clock_lab.py` at cards still in the deck.

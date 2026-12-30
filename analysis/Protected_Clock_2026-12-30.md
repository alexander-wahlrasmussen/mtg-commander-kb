# Protected clock: goldfish vs a protected win (2026-12-30)

**Source:** YouTube `cdWDlzqrew8`, Based Deck Department, "You're Probably Upgrading Your Decks Wrong". I read the full transcript on 2026-12-30.

**The question:** the video tunes a deck with four dials (win conditions, speed, reliability, interaction). Which of its points should change how we build?

## Verdict

| Video point | What our own tests say | Action |
|---|---|---|
| A 5-mana win you protect with a counterspell is a 7-mana win | True where the kill is cast from hand: Foreign Aid loses two turns, and Collateral Damage, Zero-Sum Game and Lightning War lose about one. Combat decks lose almost nothing. | **Modelled for the whole roster** (below); principle added |
| Burst mana that costs a card is weak when the win isn't cheap | True in Collateral Damage. Chrome Mox, Mana Vault and Grim Monolith play like Swamps by T7; Sol Ring doesn't. | Principle added. No swap now: cut these three first if room is needed |
| Start with the cost of the win | Weak link here: win-line mana against the one-opponent clock, Spearman +0.36 over 20 decks | None |
| 8 to 12 copies of an effect to see it early | The arithmetic holds: 12 copies by T2 is 66% on the play, 9 by T5 is 67% | None, already our practice |

## The protected clock

`scripts/protected_clock.py --trials 4000` (seed 20261230; data in `analysis/protected_clocks.json`). Each deck's own clock lab plays a game as a goldfish until its first lethal turn. The same shuffle is then replayed with 1 or 2 mana kept unspent from that turn on.

"Protection in hand" is the share of kills where the deck has naturally drawn something costing 2 or less that works. *Counterspell* means it beats a counterspell aimed at the kill. *Any* adds cards that save the board from removal.

Medians are one opponent dead / whole table dead.

| Deck | Goldfish | 1 mana up | 2 mana up | One opponent dead by T7: goldfish → 2 up | Protection in hand: counterspell / any |
|---|---|---|---|---|---|
| Foreign Aid | T5 / T5 | T6 / T6 | T7 / T7 | 86% → 58% | 44% / 60% |
| Collateral Damage | T7 / T7 | T8 / T8 | T8 / T8 | 57% → 38% | 48% / 55% |
| Zero-Sum Game | T7 / T7 | T8 / T8 | T9 / T9 | 50% → 37% | 12% / 12% |
| Lightning War | T8 / T9 | T8 / T10 | T9 / T10 | 42% → 33% | 70% / 70% |
| Forced Liquidation | T9 / T10 | T9 / T10 | T9 / T10 | 22% → 17% | 61% / 65% |
| Croak and Dagger | T8 / T8 | T8 / T8 | T8 / T8 | 37% → 30% | 67% / 67% |
| Gold Standard | T6 / T6 | T6 / T6 | T6 / T6 | 93% → 91% | 30% / 30% |
| The Genome Project | T7 / T8 | T7 / T8 | T7 / T8 | 82% → 77% | 41% / 49% |
| Afterlife Insurance | T7 / T7 | T7 / T8 | T7 / T8 | 55% → 51% | 0% / 13% |
| The Replication Crisis | T7 / T11 | T7 / T11 | T7 / T11 | 60% → 58% | 57% / 68% |
| The Grand Design | T9 / never | T9 / never | T9 / never | 12% → 10% | 46% / 53% |
| Lorehold Spirits | T8 / T10 | T8 / T10 | T8 / T10 | 44% → 42% | 14% / 35% |
| The Exile's Return | T8 / T10 | T8 / T10 | T8 / T11 | 48% → 45% | 43% / 58% |
| Eldrazi Stampede Chaos | T9 / T11 | T9 / T12 | T9 / T12 | 22% → 20% | 0% / 14% |
| Radiation Sickness | T7 / T10 | T7 / T10 | T7 / T10 | 61% → 59% | 45% / 52% |
| Ms. Bumbleflower | T8 / T11 | T8 / T11 | T8 / T11 | 34% → 32% | 44% / 58% |
| Mass Production | T7 / T10 | T7 / T10 | T7 / T10 | 58% → 57% | 0% / 23% |
| Creative Destruction (2026-12-30 rebuild) | T7 / T7 | T7 / T7 | T7 / T7 | 74% → 71% | 13% / 23% |
| The Dark Lord's Army | T7 / T9 | T7 / T9 | T7 / T9 | 68% → 66% | 49% / 62% |
| Curse of the Scarab | T8 / T10 | T8 / T10 | T8 / T10 | 37% → 37% | 45% / 52% |

### What it shows

- **Foreign Aid pays the most.** Its kill is one 6-mana spell, so two spare mana cost two turns: T5 becomes T7. It has an answer to a counterspell in 44% of its kills.
- **Zero-Sum Game is the most exposed combo deck.** Protection costs it about a turn (T7 to T9 at the median, 0.9 turns on average), and it has something to protect with in only 12% of kills. Veil of Summer is its only counterspell answer in the table. Delighted Halfling also makes its commander uncounterable, which isn't counted.
- **Collateral Damage loses one turn,** T7 to T8.
- **Lightning War loses half a turn on average** and has the best cover on the roster (70%).
- **Gold Standard barely moves.** Its median sits on the line between T5 and T6 (50% by T5), so treat T5 and T6 as the same result. By T7 it still kills in 91% of games.
- **Combat decks can hold mana for free.** By the kill turn the board is already out. The cost there is the card, not the mana.
- **Three decks have no cheap answer to a counterspell:** Mass Production, Eldrazi Stampede Chaos and Afterlife Insurance. They hold a removal shield in only 13 to 23% of kills.

### How far to trust it

- **Checked:** the goldfish half matches every deck's committed clock to within 2 points at every turn. With all land and rock mana frozen, all 20 decks slow down, so the hold reaches every lab. A separately written version for Foreign Aid and Collateral Damage gave the same medians.
- **Still missing:** blockers, removal, wipes and the opponents' own clocks. This closes one gap between goldfish and reality, not all of them. `scripts/resilience_lab.py` and `scripts/pod_gauntlet.py` cover others.
- **Only lands and rocks are held.** Treasures and rituals stay spendable, which flatters decks that win off them.
- **Cover is rough.** It ignores cantrips and tutors (too low), and colours, discards and card conditions such as Pyroblast needing a blue spell (too high).
- **Prices are for our own turn.** Force of Negation is free only on someone else's turn, so it counts as 3 mana here.
- **Replication Crisis** is measured on its lab's pinned 2026-06-22 list, one card behind the live deck.

## Fast mana in Collateral Damage

`scripts/cd_fast_mana_lab.py --trials 10000` (seed 5550000, paired games). Change in kill chance, in points, with Chrome Mox's imprint cost charged:

| Swap | by T5 | by T7 | by T8 |
|---|---|---|---|
| *As listed* | *17.9%* | *54.5%* | *68.0%* |
| Chrome Mox → Swamp | −0.3 ±0.3 | +0.5 ±0.3 | +0.5 ±0.3 |
| Mana Vault → Swamp | −0.2 ±0.2 | −0.1 ±0.3 | −0.1 ±0.3 |
| Grim Monolith → Swamp | +0.1 ±0.2 | +0.4 ±0.3 | +0.4 ±0.2 |
| Sol Ring → Swamp | −1.9 ±0.3 | −1.2 ±0.3 | −1.0 ±0.3 |
| Chrome Mox → Demonic Tutor | +1.2 ±0.3 | +2.9 ±0.4 | +2.8 ±0.4 |
| Grim Monolith → Demonic Tutor | +1.3 ±0.3 | +2.6 ±0.4 | +2.3 ±0.3 |
| Chrome Mox → Diabolic Tutor | −0.5 ±0.3 | +0.8 ±0.4 | +1.1 ±0.4 |
| Grim Monolith → Diabolic Tutor | −0.2 ±0.2 | +0.5 ±0.3 | +0.7 ±0.3 |

The deck is short of cards, not mana, so finding a piece beats casting it sooner. Demonic Tutor is the only swap worth having, but all 4 owned copies are in decks (Afterlife Insurance, Forced Liquidation, The Dark Lord's Army, Zero-Sum Game), and Diabolic Tutor is unowned and close to flat. **No swap recommended now.** Colours are ignored, so the Swamps' black mana earns no credit.

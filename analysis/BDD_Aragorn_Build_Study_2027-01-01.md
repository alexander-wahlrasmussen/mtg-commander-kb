# How Based Deck Department builds: one commander, five brackets (2027-01-01)

**Sources:** YouTube `cdWDlzqrew8`, "You're Probably Upgrading Your Decks Wrong" (full transcript read), and his five Aragorn, the Uniter lists on Archidekt, read 2027-01-01: [B1](https://archidekt.com/decks/29050327), [B2](https://archidekt.com/decks/12909909), [B3](https://archidekt.com/decks/29025419), [B4](https://archidekt.com/decks/29400283), [B5](https://archidekt.com/decks/28719964). He still edits them. His [Meren B3](https://archidekt.com/decks/9298397) and [Witherbloom B4](https://archidekt.com/decks/23060293) lists were used as a cross-check.

The video's four dials were covered in `Protected_Clock_2026-12-30.md`. This looks at the lists themselves: what he keeps, what he swaps, and what that means for ours.

## The five lists

Role counts use his own category tags. Mana value (MV) is the average over nonland cards.

| | B1 | B2 | B3 | B4 | B5 |
|---|---|---|---|---|---|
| Average MV | 3.16 | 2.44 | 2.06 | 1.98 | 1.82 |
| Ramp: cards / MV | 15 / 2.7 | 14 / 1.9 | 13 / 1.9 | 12 / 1.4 | 15 / 1.0 |
| Interaction: cards / MV | 13 / 2.7 | 20 / 2.5 | 20 / 1.8 | 18 / 1.7 | 20 / 1.7 |
| ...costing 1 or less | 2 | 0 | 8 | 11 | 14 |
| Draw / tutors | 15 / 1 | 17 / 0 | 12 / 9 | 11 / 11 | 9 / 10 |
| Red spells (Aragorn's damage) | 14 | 32 | 16 | 8 | 8 |
| Two-card combos (Commander Spellbook) | not checked | 0 | 0 | 10 | 3 |
| Game Changers | 0 | 0 | 3 | 6 | 14 |
| Nonland cards kept from the list below | | 2 | 27 | 36 | 47 |

## Six habits worth copying

1. **Change the win, keep the frame.** From B3 to B4 he replaces all 7 win conditions and keeps all 9 tutors, plus just over half the nonland cards overall. The tutors simply find new targets.
2. **Choose the win's card types first, then the tutors.** In B3 the engine is a damage creature plus a card-draw enchantment. In B4, 9 of his 10 combos are one enchantment plus one creature. So the same 5 creature tutors and 4 enchantment tutors serve both decks.
3. **Combo pieces should do a job on their own.** Bloom Tender, Faeburrow Elder and Selvala are ramp until Freed from the Real or Pemmin's Aura makes them infinite mana.
4. **Build several lines from few cards.** 11 pieces make those 10 combos.
5. **Synergy is for slow games, efficiency for fast ones.** In B2, 17 of 23 interaction cards are red, so removal also deals Aragorn's 3 damage. In B4 none are: Swords to Plowshares beats an on-theme charm.
6. **Interaction gets cheaper, not more numerous.** 18 to 20 cards from B2 up, but the average cost falls by a third.

(The "23" in habit 5 uses our tagger, which counts a few more cards as interaction than he does.)

## Can the deck find its own win?

`scripts/win_reach.py` turns habits 2 and 4 into a check. A slot's **reach** is its copies plus the tutors that can fetch one. "Complete by T7" is how often the cards drawn by turn 7 make a whole win line, ignoring mana. 20,000 games each.

| Deck | Complete by T7 | Thinnest slot in the main line | Lab: table dead by T7 |
|---|---|---|---|
| Collateral Damage | 74% | counter source, reach 9 | 57% |
| Zero-Sum Game | 71% | blood half, reach 12 | 50% |
| *His Aragorn B3 (draw engine, not a kill)* | 60% | damage creature, reach 9 | |
| Afterlife Insurance | 58% | Warren Soultrader, reach 12 | 51% |
| *His Aragorn B4* | 48% | Food Chain or Aluren, reach 5 | |
| Croak and Dagger | 29% | Aetherflux Reservoir, reach 3 | 36% |
| Forced Liquidation | 15% | Notion Thief and Psychosis Crawler, reach 4 | 13% |

- **It ranks our five decks almost exactly as their clock labs do** (Spearman 0.9, but only five decks).
- **Our three best already find their wins more often than his B4.** They need this lesson least. His B4 figure is low because it leaves out the infinite-mana lines, and tutors that find other tutors.
- **Forced Liquidation is the clearest gap.** Its one-wheel kill needs two single creatures, with three tutors to find them. Rebuilt around Kefka's own flip in `proposals/Forced_Liquidation_Rebuild_2027-01-01.md`.
- **Croak and Dagger looks worse than it is.** Glarb digs through the library every turn, which this ignores.
- **Zero-Sum Game's weakness is habit 3.** By our rough tagger, none of its 9 win pieces does another job.

**Matching types is worth a lot.** On his enchantment-plus-creature lines, his tutor mix completes a line in 37% of games by T7, against 19% with nine creature tutors. Adding the creature-plus-creature line (Birgi and Grinning Ignus) turns that around: nine creature tutors reach 52%, his mix 48%. So the rule is to match the tutors to the pieces, not to split them evenly.

The method is written up as a build procedure in `workflows/WF_Build_A_Deck.md`.

## Ours beside his

Same tagger on both, so these differ slightly from the table above.

| | Average MV | Interaction MV | Interaction costing 1 or less |
|---|---|---|---|
| His B2 | 2.39 | 2.62 | 0 |
| His B3 | 2.00 | 1.91 | 7 |
| His B4 | 1.97 | 1.81 | 10 |
| Our 17 Bracket 4 decks (median) | 2.81 | 2.62 | 4 |

**Our Bracket 4 decks pay his Bracket 2 prices for interaction.** That isn't automatically wrong. He budgets for about 15 mana in a B4 game, and most of ours kill on T7 to T9.

**It matters in four decks.** Chance of one opponent dead by T7 with 1 mana held, against 2 (from `protected_clocks.json`):

| Deck | 1 held | 2 held | Gain from one-mana protection |
|---|---|---|---|
| Foreign Aid | 74% | 58% | 16 points |
| Collateral Damage | 49% | 38% | 11 |
| Zero-Sum Game | 45% | 37% | 8 |
| Lightning War | 38% | 33% | 5 |
| The other 16 | | | 0 to 3 |

Combat decks have the board out already, so cheaper interaction gains them almost nothing on the kill turn.

## Swaps this points to

**Proposals only. Nothing is applied.** `scripts/protection_swap_lab.py`, 6,000 paired games. "Protected kill" means one opponent dead by T7, with protection naturally drawn and the mana there to cast it.

### Foreign Aid: −Unexplained Absence, +Orim's Chant

| | Goldfish by T7 | Protected kill by T7 (beats a counterspell) |
|---|---|---|
| As listed | 86.3% | 27.8% |
| **+ Orim's Chant** | 86.3% | **34.0%** |
| + Orim's Chant and Silence (−Grasp of Fate too) | 86.3% | 39.6% |

- **Cost:** nothing. The export shows two free copies of Orim's Chant. Silence is unowned, about €8.55.
- **The cut is a judgment.** Unexplained Absence is the dearest spot removal at 4 mana. The lab ignores removal, so it can't price the loss.
- **Orim's Chant stops one opponent, not three.** The lab counts it in full, so 34% is generous when two players hold counterspells.
- **Rule of Law blocks it.** With your own Rule of Law out, you can't cast Chant and Dack in the same turn.
- Grand Abolisher is free too, but it's a creature, so Dack could reveal it and give it away.

### Zero-Sum Game: three slots

| | Goldfish by T7 | Beats a counterspell | Beats a counterspell or saves a creature |
|---|---|---|---|
| As listed | 49.8% | 4.7% | 4.7% |
| −Hornet Queen +Sylvan Safekeeper | 49.8% | 4.7% | 8.8% |
| −Hornet Queen +Autumn's Veil | 49.8% | 8.8% | 8.8% |
| −Hornet Queen, Tendershoot Dryad +Sylvan Safekeeper, Collective Resistance | 49.5% | 4.6% | 11.8% |
| **All three, −Cabal Ritual +Autumn's Veil** | 49.4% | **8.4%** | **14.8%** |

- **Cost:** about €0.60 for Autumn's Veil (unowned). One Sylvan Safekeeper and three Collective Resistance are free. Prices are from our 2026-12-25 card data.
- **Speed is unchanged,** also when attacks are blocked (33.8% to 33.6%).
- **Sylvan Safekeeper is from his Witherbloom list.** It is reusable, and Chord of Calling, Finale of Devastation and Nature's Rhythm can find it, which the lab doesn't count.
- **The creature shields don't protect Exquisite Blood or Sanguine Bond,** and they don't stop a counterspell. Only Veil of Summer and Autumn's Veil do that, and Autumn's Veil only against blue and black.
- **It is still thin.** About one protected kill in seven by T7.
- **Overlap:** `proposals/Zero_Sum_Game_Tutor_Package_2026-12-06.md` also cuts Hornet Queen. If you do both, the tutors need another slot.

## Where I wouldn't follow him

- **Cutting win-line mana as the first lever.** In our roster that cost only weakly tracks speed (Spearman +0.36, 2026-12-30).
- **Cheaper interaction everywhere.** See the table above: 16 of 20 decks wouldn't notice.

## How far to trust it

- His lists show what he built, not how they perform. We haven't simulated them.
- The swap lab counts natural draws only, so real protection rates are higher, and it ignores colours.
- **Mirkwood Bats looked like a free cut in Zero-Sum Game, but the clock lab never models it.** Treated as a card that always starts the loop, it is worth at most about 2 points when attacks are blocked.
- The export can be wrong about what is free. Check the physical cards before swapping.

# External Kefka combo list vs Forced Liquidation (2026-12-27)

The user pasted a budget Kefka, Court Mage list from a video (`2h-rzYyBp2M`) and asked whether it is stronger and cheaper than Forced Liquidation. **Both hold.** The video itself could not be opened (YouTube is blocked from the session), so nothing here rests on the creator's claims. An older $100 Kefka list and primer are in `../archive/proposals/Kefka_External_Build.md`; it differs from this one, mainly in having no Hoarding Broodlord line.

List: `../decks/considering/kefka-combo-ext-20261227.txt` (100 cards, all legal, in colour). Every nonland card was read from the oracle dump.

## Result

| | External combo list | Forced Liquidation |
|---|---|---|
| Decap / table median | **T7 / T7** | T9 / T10 |
| One opponent dead by T6 / T7 / T8 | 47% / 66% / 79% | 8% / 21% / 42% |
| Whole table dead by T6 / T7 / T8 | 47% / 66% / 79% | 4% / 13% / 27% |
| Never by T12 (table) | 3% | 18% |
| Counterspells / instant removal | 10 / 9 | 6 / 7 |
| Can disrupt a T7 combo (no Abolisher / Abolisher out) | 78% / 22% | 72% / 24% |
| Pod gauntlet P(win) | **72%** | 38% |
| Game Changers | 0 | 4 |
| Retail, cheapest English printings | €128 | €395 |

- Clock: external list T7 decap / T7 table (`kefka_combo_lab.py`, lab 2026-12-27, 20k trials).
- Clock: Forced Liquidation T9 decap / T10 table (`kfk_clock_lab.py`, 40k trials, harvested in `pod_gauntlet_clocks.json`).
- Gauntlet: `pod_gauntlet.py` race at Abolisher 0.3, decap clock, with the external list's answers scored in `delay_lab.py`. Across fast/slow pods and Abolisher 0–0.6 the external list stays at 61–84% and Forced Liquidation at 25–57%.

## How the external list wins (share of kills)

1. **Hoarding Broodlord (47%).** Buried Alive, Final Parting, Lively Dirge or Kefka's own discard bins it, and Persist or Necromancy returns it. It finds Saw in Half; sawing the Broodlord finds Burnt Offering and Pinnacle Monk, which loop with Saw for endless mana, then a looped Lightning Bolt. Two mana after Broodlord lands is enough. `find_combos.py` misses the loop because the list says "Pinnacle Monk", not the full double-faced name.
2. **Dualcaster Mage + Electroduplicate (23%)**, 6 mana, needs another creature to target.
3. **Rionya + Combat Celebrant (12%)**, 8 mana, splittable over two turns.
4. **Dualcaster + Ghostly Flicker with Kefka (9%).**
5. **Dualcaster + Saw in Half (9%).** The copies have no haste, so it wins a turn later.

## Stress tests (table kill by T6 / T7 / T8)

| | T6 | T7 | T8 | Median |
|---|---|---|---|---|
| Base | 47 | 66 | 79 | T7 |
| Without Broodlord (graveyard hate) | 32 | 54 | 70 | T7 |
| Without every Dualcaster line | 42 | 60 | 72 | T7 |
| +2 mana on every kill | 32 | 54 | 71 | T7 |
| Only goes off with a counterspell held up | 28 | 49 | 66 | T8 |

## Limits

- Both clocks are goldfish: no blockers, no removal. The combos lean on creatures, so one instant at the right moment stops most of them. Forced Liquidation spreads its damage over several permanents and wheels, so one removal spell hurts it less (judgement, not measured).
- The two labs share mulligans and generic mana but have separate pilots. Treat the gap as about two turns, not to the decimal.
- The external list has about 2 real draw spells. Without Kefka it relies on tutors.
- The combos win on our own turn, so Grand Abolisher does not stop them either. That was Forced Liquidation's main selling point.

## Cost to build here (collection CSV 2026-12-25)

- 28 cards have no available copy at all: about €43 (Misdirection €11, Insatiable Avarice €5, Hoarding Broodlord €5). A Lightning Bolt is owned but sits in Gold Standard.
- 27 more are owned or proxied, but every copy is in another active deck: about €40 to duplicate. **13 of them are in Collateral Damage**, including Dualcaster Mage, Electroduplicate, Lively Dirge and Wishclaw Talisman.
- The rest are free once Forced Liquidation is taken apart. Only one Kefka is owned.

## Found on the way

`../decks/Forced_Liquidation_Summary.md` still states T8 / T9. The lab has said T9 / T10 since the 2026-07-02 fix. Not changed here.

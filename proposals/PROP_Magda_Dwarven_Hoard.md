# Proposal: "Dwarven Hoard": Magda, Brazen Outlaw (mono-R Treasure loop combo)

*Status: **PIPELINE, BUY DECIDED 2026-11-28**. The user picked the **hybrid** list, together with the tuned Great Goblin (`PROP_Great_Goblin_Collateral_Damage.md`). Nothing is ordered or built yet. The combined shopping list is `../analysis/Buy_List_Magda_and_Great_Goblin_2026-11-28.txt` (`scripts/buy_list.py`).*

| List | Role |
|---|---|
| `decks/considering/dwarven-hoard-magda-hybrid-free-20261128.txt` | **Recommended.** The external shell plus our turbo speed package. Simpler to pilot, faster, and pulls no cards from active decks. |
| `decks/considering/dwarven-hoard-magda-external-20261128.txt` | Budget Pub Stomper's "Magda Budget Comp 2026" (YouTube `2XtkdPyWWdo`, guide `l-C0QXRWx7k`). More engaging, slower. |

The evidence and full tables are in `../analysis/Magda_External_Budget_Eval_2026-11-28.md`. That doc covers the clock, the roster overlay, the hybrid build, the play analysis, the turn-by-turn traces, English-only prices and the video check. How Magda was picked is in `../analysis/Hobbit_Candidate_Bakeoff_2026-11-23.md`.

## The deck

The two lists share 90 of 100 cards.
- **Engine:** Magda makes a Treasure whenever a Dwarf becomes tapped. Vehicles, Drum, tap-lands, Bloodboiler and Dermotaxi tap Dwarves for free.
- **Assembly:** sacrifice 5 Treasures to fetch Clock of Omens, then loop it with an artifact Dwarf (Universal Automaton, Torque, Coating, Mimic and others). That gives infinite tapped Treasures, which means infinite Magda fetches.
- **Finish:**
  - **Hybrid:** fetch Grinding Station, which mills the table. One card.
  - **External:** Maskwood Nexus → Xorn → Skarrgan Hellkite pings. Three fetches. Riot must be the +1/+1 counter.
  - **Both** keep the Golem + Nexus + Vehicle loop and Magda the Hoardmaster tokens as backups.
- **Interaction:** both run the same instant-speed suite (Pyrokinesis, Thunderclap, Galvanic, Bolt, REB, Flare, Return the Favor, Ricochet Trap and others). The external list adds Thorn, Statue, Flute, Miner, Spine and Hearse.

**Legality (deck_doctor, 2026-11-28):** both are 100 cards, all legal, **0/3 Game Changers**, mono-R. Card text for every differing card and every kill piece was read on 2026-11-28.

## Numbers (labs 2026-11-28, after the tap-engine fix)

| | Hybrid (recommended) | External $100 |
|---|---|---|
| **Clock** | **Clock: T5 decap / T5 table (lab 2026-11-28)** · 52% by T5, 93% by T7 | **Clock: T6 decap / T6 table (lab 2026-11-28)** · 36% by T5, 83% by T7 |
| Roster overlay (`magda_meta_lab`) | RACE 89% / INTER 88%, **#1 of 18**, favoured 17/17; glass stress 70% | RACE 82% / INTER 81%, #1 of 18, favoured 17/17; glass stress 64% |
| Interaction P(disrupt at T7) | about 75% (same instant suite) | about 75% + 6 stax/hate permanents |
| Play profile (`magda_play_lab`) | **Simpler.** One-card finish, tighter clock (sd 1.28), its extra decisions are tutors | **More engaging.** About 0.6 more turns per game, 2× the table-read decisions, 3× the stax permanents; harder finish |
| Price (English printings, `deck_price_en.py`) | €218 retail · **€93 to buy** (54 cards) · 0 contended | €116 retail · **€92 to buy** (57 cards) · 1 contended (War Room) |
| Game Changer slots | 3 free; Vault + Jeska's Will + Tomb is worth only about +2pp | 3 free |

Labs, all in `../scripts/`: `hob_clock_lab.py --mode magda_hybrid|magda_ext|hybrid_gc`, `magda_meta_lab.py`, `magda_play_lab.py [--turns|--mull]`, `deck_price_en.py`. The tap-engine fix is pinned by `../tests/test_magda_tap_engine_regression.py`.

## Pilot notes (from the creator's guide; both lists)

- **Keep:** 2+ lands, a Dwarf or artifact Dwarf, ideally a tapper. Ship 1-landers, even strong ones. Red mana is fine: 96% of games have a hard red source by T2.
- **Typical game:** Magda T2, Vehicles and artifact bodies T3–T4, then sacrifice 5 Treasures for Clock at T5–T6.
- **Don't go off main phase.** Hold the assembled loop and win at instant speed: at an opponent's end step, or in response to removal on Magda or someone else's win. Keep a spare 5-Treasure fetch to replace an answered piece.
- **The hybrid still runs the Hellkite line.** Learn it for a table where milling fails, for example an Eldrazi titan's shuffle.

## Before building

- [ ] Fresh Moxfield export, then re-run `buy_list.py` on both new lists (see the Goblin proposal). Ownership is as of 2026-07-11. Shared with the Goblin build: Red Elemental Blast and Springleaf Drum (one spare copy each, so buy one more), plus Metallic Mimic, Lightning Bolt and Ricochet Trap (unowned, so buy two).
- [ ] **Tell the pod:** this is cEDH speed (T5) against a roster that tops out at T8.
- [ ] If promoted: a registry entry, a Summary from `TPL_Deck_Summary.md`, and the opponent-facing labs (pod_gauntlet / delay_lab).

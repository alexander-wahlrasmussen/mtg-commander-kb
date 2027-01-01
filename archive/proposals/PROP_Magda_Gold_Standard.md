# Proposal: "Gold Standard": Magda, Brazen Outlaw (mono-R Treasure loop combo)

*Status: **BUILT, promoted 2026-12-20** as Gold Standard — list `../../decks/gold-standard-20261220-223731.txt`, Summary `../../decks/Gold_Standard_Summary.md`. History: **PIPELINE, BUY DECIDED 2026-11-28**. The user picked the **hybrid** list, together with the tuned Great Goblin (`PROP_Great_Goblin_Collateral_Damage.md`). Nothing is ordered or built yet. The combined shopping list is `../../analysis/Buy_List_Magda_and_Great_Goblin_2026-11-28.txt` (`scripts/buy_list.py`).*

*Named 2026-12-20: **Gold Standard** (working name was "Dwarven Hoard"; the `dwarven-hoard-*` list files keep their names).*

*Updated 2026-12-05: **build list is now `decks/gold-standard-20261220-223731.txt` (was the considering list dwarven-hoard-magda-hybrid-zhu-20261205)**. The Eldrazi Zhulodok rebuild takes Roaming Throne, Inventors' Fair and Blast Zone. They are replaced by owned, free Storm-Kiln Artist, Treasure Vault and a Mountain. The buy list is unchanged (re-checked with `buy_list.py`'s ownership logic: the same 120 cards). Clock cost is about 3 points by T5; see "After the Zhulodok rebuild" below.*

| List | Role |
|---|---|
| `decks/gold-standard-20261220-223731.txt` (was the considering list dwarven-hoard-magda-hybrid-zhu-20261205) | **Build this one.** The hybrid with the three Zhulodok-contended cards swapped for free substitutes. Pulls no cards from active decks. |
| `decks/considering/dwarven-hoard-magda-hybrid-free-20261128.txt` | The hybrid as first recommended (superseded 2026-12-05: needs Throne / Fair / Blast Zone, now in Eldrazi Stampede). The external shell plus our turbo speed package. |
| `decks/considering/dwarven-hoard-magda-hybrid-hate-20261205.txt` | Optional: the build list −Storm-Kiln Artist −Strike It Rich +Spine of Ish Sah +Disruptor Flute. A wash in this pod; keep in mind if the pod speeds up. |
| `decks/considering/dwarven-hoard-magda-external-20261128.txt` | Budget Pub Stomper's "Magda Budget Comp 2026" (YouTube `2XtkdPyWWdo`, guide `l-C0QXRWx7k`). More engaging, slower. |

The evidence and full tables are in `../../analysis/Magda_External_Budget_Eval_2026-11-28.md`. That doc covers the clock, the roster overlay, the hybrid build, the play analysis, the turn-by-turn traces, English-only prices and the video check. How Magda was picked is in `../../analysis/Hobbit_Candidate_Bakeoff_2026-11-23.md`.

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

**Fetching after combat (lab 2026-11-30):** Attack with the Dwarves first, then fetch again in main phase 2. With that pass the hybrid is **52→61% by T5 and 95% by T7**, and the external list is 36→47% by T5. Both medians are unchanged (T5 / T6), so the ranking holds. See `hob_clock_lab.py --mode video_levers`.

Labs, all in `../../scripts/`: `hob_clock_lab.py --mode magda_hybrid|magda_ext|hybrid_gc|video_levers`, `magda_meta_lab.py`, `magda_play_lab.py [--turns|--mull]`, `deck_price_en.py`. The tap-engine fix is pinned by `../tests/test_magda_tap_engine_regression.py`.

## Pilot notes (from the creator's guide; both lists)

- **Keep:** 2+ lands, a Dwarf or artifact Dwarf, ideally a tapper. Ship 1-landers, even strong ones. Red mana is fine: 96% of games have a hard red source by T2.
- **Typical game:** Magda T2, Vehicles and artifact bodies T3–T4, then sacrifice 5 Treasures for Clock at T5–T6.
- **Don't go off main phase.** Hold the assembled loop and win at instant speed: at an opponent's end step, or in response to removal on Magda or someone else's win. Keep a spare 5-Treasure fetch to replace an answered piece.
- **The hybrid still runs the Hellkite line.** Learn it for a table where milling fails, for example an Eldrazi titan's shuffle.
- **Fetch after combat too (+9pp by T5).** Magda's fetch has no timing restriction. Dwarves that attack become tapped, so each one pays a Treasure. If combat pushes you to 5, fetch the missing loop piece in main phase 2. Don't stop at the pre-combat fetch.
- **High-Speed Hoverbike is a flash crew outlet.** At an opponent's end step, flash it in and crew with the untapped Dwarves. That turns 3 Treasures into 5 and a fetch before your untap step, which an opponent reading your board won't expect.

## Video check (2026-11-30): Nitpicking Nerds, "7 Commanders That Win Immediately"

YouTube `xvpp5r3xe6k`, Magda segment. The full table is in `../../analysis/Video_Levers_Nitpicking_Nerds_2026-11-30.md`. Card text was read for every named card.
- **Already in the hybrid:** Dwarven Grunt (a vanilla 1/1 mountainwalker; it taps by attacking), Axgard Cavalry, High-Speed Hoverbike, Roaming Throne and Maskwood Nexus. The video backs the list.
- **Adopted (pilot pattern, no card change):** fetch at instant speed, including after combat. Worth +9pp by T5; see the pilot notes above.
- **Tested and rejected:**
  - **Ancient Copper Dragon**, the video's first fetch. It adds +0–1pp on the hybrid and +2–3pp on the external list, and that's an unblocked ceiling.
  - **Terror of the Peaks.** It has no role in the loop.
- **Optional, unmeasured:** Summon: Bahamut. Chapter I destroys up to one nonland permanent when it enters, so Magda can fetch it as a Vindicate at instant speed. It's a flex if a stax piece or Grand Abolisher starts walling the loop. It isn't in the list.

## After the Zhulodok rebuild (2026-12-05)

`hob_clock_lab.py --mode zhulodok_contention`, 20k trials:

| Variant | Median | ≤T5 | ≤T6 | ≤T7 |
|---|---|---|---|---|
| Hybrid as first listed | T5 | 52% | 79% | 93% |
| **Build list (free substitutes)** | T6 | **49%** | 77% | 92% |
| External | T6 | 36% | 64% | 83% |

**Clock: T6 decap / T6 table (lab 2026-12-05)**, with 49% by T5 (the median is just under the T5 line). Buying Inventors' Fair back (about €13) restores the T5 median (50%); Roaming Throne (about €39) adds only about 2 points. Neither is on the buy list.

**Does the external list's hate matter?** Measured 2026-12-05 (`magda_meta_lab.py --fetch floor|bank`): credited properly, with Magda fetching Spine or Flute at instant speed, the external list's interaction rises from 75% to 84–89%. But its roster win rate stays at 81% (build list: 87%), and vs the real pod it goes 96% → 97% (build list 98%). Magda is the fastest deck at every table here, so the speed package beats the hate. Full write-up: `../../analysis/Magda_External_Budget_Eval_2026-11-28.md`, last section.

## Before building

- [ ] Fresh Moxfield export, then re-run `buy_list.py` on both new lists (see the Goblin proposal). Ownership is as of 2026-07-11. Shared with the Goblin build: Red Elemental Blast and Springleaf Drum (one spare copy each, so buy one more), plus Metallic Mimic, Lightning Bolt and Ricochet Trap (unowned, so buy two).
- [ ] **Tell the pod:** this is cEDH speed (T5) against a roster that tops out at T8.
- [ ] If promoted: a registry entry, a Summary from `TPL_Deck_Summary.md`, and the opponent-facing labs (pod_gauntlet / delay_lab).

# Proposal: "Collateral Damage": The Great Goblin (BR Redcap-persist / Goblin-pile combo)

*Name confirmed 2026-12-20: **Collateral Damage**. Build list since 2026-12-06: `decks/collateral-damage-20261220.txt` (was the considering list great-goblin-owned-gc-20261206) (see `../../analysis/BPS_Second_Deck_Dack_Brago_TBW_2026-12-06.md`).*

*Status: **BUILT, promoted 2026-12-20** as Collateral Damage — list `../../decks/collateral-damage-20261220.txt` (the owned-GC list), Summary `../../decks/Collateral_Damage_Summary.md`. History: **PIPELINE, BUY DECIDED 2026-11-28**. The user picked Magda hybrid + this tuned Goblin as the next two builds. Nothing is ordered or built yet.*

| List | Role |
|---|---|
| `decks/considering/great-goblin-tuned-20261128.txt` | **The build.** Budget Pub Stomper's list with 12 lab-tested swaps. |
| `decks/considering/great-goblin-ext-20261128.txt` | The source list: Budget Pub Stomper, "The Great Goblin Budget deck" (YouTube `f3B-1IG10sI`). |

The evidence and full tables are in `../../analysis/BPS_Alternatives_vs_Magda_2026-11-28.md`, section "Tuned Great Goblin". The combined shopping list for this deck and Magda is `../../analysis/Buy_List_Magda_and_Great_Goblin_2026-11-28.txt`, produced by `../../scripts/buy_list.py`.

## The deck

The Great Goblin: "Whenever you put one or more counters on a Goblin, Orc, or Army you control, The Great Goblin deals 2 damage to target opponent." It also has a death trigger: "Whenever another Goblin, Orc, or Army you control dies, exile the top card of your library. You may play it until the end of your next turn." Card text for every kill piece and every added card was read on 2026-11-28.

**Kill lines.** All are infinite, so decap = table.
- **GG + Murderous Redcap + a counter source** (Metallic Mimic naming Goblin, Thran Vigil, or Gev):
  1. Redcap's ETB targets Redcap itself, and persist returns it.
  2. The +1/+1 counter cancels the -1/-1 counter, so it can persist again.
  3. Every return puts counters on a Goblin, so GG pings for 2.
  - No sac outlet needed. This is the main line, about 40% of kills.
- **Redcap + a free sac outlet + a counter source:** no commander needed. The outlet is Skirk Prospector, Sling-Gang, Chirurgeon, Goblin Bombardment or Viscera Seer, and Redcap's ETB does the damage.
- **GG + Putrid Goblin + an outlet + a counter source.**
- **Goblin Recruiter pile:** stack Conspicuous Snoop, Torch Courier and Kiki-Jiki. Sacrifice a Goblin, and GG's death trigger exiles Snoop. Snoop casts Courier off the top and borrows Kiki's ability, giving infinite hasty Snoops. **Doomsday** builds the same pile.
- **Dualcaster Mage + Twinflame / Electroduplicate / Heat Shimmer:** infinite hasty copies.
- **Kiki-Jiki + Zealous Conscripts:** Conscripts' ETB untaps Kiki.

**Tutors** (the deck is limited by finding pieces): Grim Tutor, Diabolic Intent, Wishclaw, Imperial Recruiter, Goblin Matron, Boggart Harbinger, Moggcatcher, Mausoleum Secrets, Lively Dirge, Shred Memory and Dimir Machinations (transmute).

**Protection:** Tibalt's Trickery, Red Elemental Blast, Untimely Malfunction, Imp's Mischief, Ricochet Trap and Undying Evil. **Conqueror's Flail** also matters: while equipped, opponents can't cast spells during your turn.

**Legality (deck_doctor, 2026-11-28):** 100 cards, all legal, **0/3 Game Changers**, BR. "Commander not recognised" is the usual warning for a list in `considering/`.

## Numbers (labs 2026-11-28)

| | Tuned (the build) | Source list |
|---|---|---|
| **Clock** | **Clock: T7 decap / T7 table (lab 2026-11-28)** · 33% by T6, 51% by T7, 4% never by T14 | Clock: T8 decap / T8 table (lab 2026-11-28) · 38% by T7, 10% never |
| Combo answered once, P(kill ≤T8) | 38% | 24% |
| Commander killed twice, P(kill ≤T8) | 54% | 33% |
| **Vs the measured pod** (weighted) | **80%**: Acererak 89 / Ur-Dragon 75 / H&K 66 / Henzie 90 | 70% |
| Price (English printings) | €154 retail · €55 unowned + €69 second copies | €88 retail · €52 + €16 |

How to read these:
- The two-deck combined buy is about **€222**: Magda hybrid plus this deck, with shared cards counted once. See the buy list.
- The labs are a goldfish with no fair combat damage, so the never-kill tail is pessimistic. Compare the numbers to the other candidates, not to the roster rows (roster top 4 vs the pod: 85–89%).
- Labs, all in `../../scripts/`: `bps_clock_lab.py --mode goblin_tuned`, `resilience_lab.py --decks goblin,goblin_tuned`, `magda_meta_lab.py --pod --cands goblin,goblin_tuned`.

## Pilot notes (judgment, from the lab traces and card text)

- **Keep:** 2+ lands and either a tutor or two pieces of one line. GG on T3 is the normal start. The deck grinds through GG's death-exile, Skullclamp on Goblin tokens and Gorbag while it tutors.
- **Lead with the line that doesn't need GG** (Redcap + outlet + counter source) when the table has spot removal up. Save GG lines for when it has survived a turn cycle.
- **Equip Conqueror's Flail before going off** if you can spare {2}. It shuts off counters and instant-speed removal on your turn, though not abilities.
- **Hold Goblin Recruiter** for the turn it wins. Kiki must still be in the library for the Snoop pile.

## Before building

- [ ] Fresh Moxfield export, then re-run `python scripts/buy_list.py decks/considering/dwarven-hoard-magda-hybrid-free-20261128.txt decks/considering/great-goblin-tuned-20261128.txt`. Ownership is as of 2026-07-11.
- [ ] **Imperial Recruiter is already short:** you own 1, and Exile's Return and Replication Crisis both list it. The buy list adds one copy for this deck. Buy a second copy, or proxy one, to fix the existing shortfall.
- [ ] If promoted: a registry entry, a Summary from `TPL_Deck_Summary.md`, and the opponent-facing labs.

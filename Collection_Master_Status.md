# Collection Master Status

Cross-deck collection rollup — what's owned, deployed, and shared across decks (DeckSafe snapshot). Deck *contents* are ground-truthed by each `.txt`; this is the collection-wide view.

Last updated: **2026-07-11 (real DeckSafe run, 17 decks).**
Source: `collection/moxfield_haves_2026-07-11-0716Z.csv` — DeckSafe run against the 17 active digitized decks.

> **2026-07-17 — Mass Production physical assembly caught 4 PHANTOM CSV copies.** Angel of Invention,
> Avenger of Zendikar, Birds of Paradise, Skyclave Apparition: the CSV claims a free spare, the physical pull
> found none (all real copies sleeved in other decks). **Moxfield counts need correcting.** Swapped for
> Akroma's Will, Akroma's Memorial, Ilysian Caryatid, Stroke of Midnight (all free-verified); new ground truth
> `decks/mass-production-owned-20260717.txt`; clock medians held T7/T10 (re-labbed).
> **2026-07-11 (later) — Mass Production (Baylen) built + promoted: a NEW 17th seat, no retirement.**
> **Mass Production** (Baylen, the Haymaker, Naya go-wide tokens, 15/20) is **built and promoted to the roster** —
> `decks/mass-production-owned-20260711.txt`, **DeckSafe-verified 100% owned with ZERO contention** (built
> exclusively from free copies — `owned − deployed ≥ 1` for every card at build time; the premium draft that
> double-booked ~25 deployed cards is archived to `archive/old_decklists/mass-production-20260711.txt`).
> Rebuilt `collection/deck_safe_collection.xlsx`: **17 decks, 15 at 100%** — gaps unchanged (**Croak and Dagger
> 92%**, the 8 Glarb-Inevitable combo buys predating this CSV; **This Bunny 98%**, Intruder Alarm + Approach).
> Shared copies owed unchanged: **Purphoros, Aetherflux Reservoir, Willowrush Verge, Imperial Recruiter** (−1
> each). Zero-surplus shared cards now **136** (up from 119 — the swarm shell re-tightens ramp/land staples;
> moving Mass Production's cards to another deck now requires the tracker).
>
> **2026-07-11 — Creative Destruction built + Earthbend the Meta retired + fresh Moxfield export.**
> **Creative Destruction** (Hearthhull, the Worldseed, Jund, 15/20) is **built and promoted to the roster** —
> `decks/creative-destruction-20260711.txt`, **DeckSafe-verified 100% owned** (precon + free pool + the Earthbend
> retirement pool; zero further buys). **Earthbend the Meta** (Toph, Naya, 17/20) is **retired** into that seat — its
> `.txt`+summary are archived to `archive/old_decklists/`, its pool redistributed in the teardown-swap pass (Lorehold +4,
> Exile's Return +2). **Net roster: 16 decks** (Earthbend's Naya seat → the Jund Creative Destruction). Rebuilt
> `collection/deck_safe_collection.xlsx`: **16 decks, 14 at 100%** — the gaps are **Croak and Dagger (92%)** (the 8
> Glarb-Inevitable combo buys still predate this CSV) and **This Bunny Goes to Market (98%)** (Intruder Alarm, Approach
> of the Second Sun). Shared 2nd copies still owed: **Purphoros** (new — Creative Destruction / Lorehold / Exile's all
> want it, own 2), Aetherflux Reservoir, Willowrush Verge, Imperial Recruiter. *(Triumph of the Hordes stays off the
> list — with Earthbend gone only Radiation needs it.)*
>
> **2026-07-08 — DeckSafe re-run (this replaces the 06-30/07-08 "as-if-bought" planning markers).**
> **Zero-Sum Game** and **Forced Liquidation** are now **physically assembled and DeckSafe-verified 100% owned**
> (their final cards were sourced by **dismantling Diminishing Returns** — 10 cards → Zero-Sum, Lightning Greaves →
> Forced Liquidation; the rest of DR returned to the pool). **Diminishing Returns is retired** — its `.txt`+summary
> are archived to `archive/old_decklists/` and it is out of the tracked set. Roster is now **16 decks, 15 at 100%**;
> the only gap is **Croak and Dagger (92%)** — the 8 "Glarb Inevitable" combo buys still predate this CSV — plus four
> shared cards owed a 2nd copy (Aetherflux Reservoir, Triumph of the Hordes, Willowrush Verge, Imperial Recruiter).

> **2026-07-03 DeckSafe re-run (xlsx only):** rebuilt `collection/deck_safe_collection.xlsx`
> against the 2026-06-25 CSV after the Bumbleflower **quiet-exits swap**
> (`this-bunny-goes-to-market-20260703.txt`: −Misleading Signpost −Sin −Rewind → +Intruder Alarm
> +Approach of the Second Sun +Wizard Class). New unowned demand: **Intruder Alarm** (≈ €2.84) +
> **Approach of the Second Sun** (≈ €2.79) — 2-card buy ≈ €6 *(indicative, Scryfall 2026-07-03)*;
> Wizard Class owned. The prose tables below are otherwise unchanged from the last full pass.

---

## Collection snapshot

| Stat | Value |
|---|---|
| Unique cards owned | 3,128 |
| Total copies owned | 6,851 |
| Digitized decks tracked | 16 |
| Decks at 100% owned | 14 of 16 (Croak and Dagger 92%, This Bunny Goes to Market 98%) |
| Cards with insufficient copies | 14 unique / 14 copies |
| Shared cards (2+ decks) | 237 |

---

## Per-deck completion

Decks with `.txt` files in `decks/` and tracked by DeckSafe. Completion is physical ownership — a shared card counts for whichever deck holds it. Percentages are the 2026-07-11 DeckSafe run.

| Deck                      | Commander                   | % Complete | Notes                              |
| ------------------------- | --------------------------- | ---------- | ---------------------------------- |
| Creative Destruction      | Hearthhull, the Worldseed   | 100%       | **Built & physically assembled 2026-07-11** (precon + free pool + Earthbend retirement pool); DeckSafe-verified. Purphoros is a zero-surplus share (own 2; Lorehold + Exile's also want it) |
| Croak and Dagger          | Glarb, Calamity's Augur     | 92%        | 8 short — the Glarb Inevitable topdeck-combo buys (Ancient Cellarspawn, Emergent Ultimatum, Fortune Teller's Talent, Insidious Dreams, One with the Multiverse, Scheming Symmetry, The Reality Chip, Tidal Barracuda) predate this CSV |
| Crystal Sickness          | Golbez, Crystal Collector   | 100%       | —                                  |
| Curse of the Scarab       | The Scarab God              | 100%       | —                                  |
| Eldrazi Stampede Chaos    | Zhulodok, Void Gorger       | 100%       | **Rebuilt 2026-08-08** (Wanderer → colorless Zhulodok; all 100 free-pool-verified; Temur shell incl. Craterhoof/Ghalta/green ramp returned to the free pool — shared-card rows below predate the rebuild) |
| Forced Liquidation        | Kefka, Court Mage           | 100%       | **Physically assembled 2026-07-08** (final card — Lightning Greaves — from the DR teardown); DeckSafe-verified |
| Lightning War             | Fire Lord Azula             | 100%       | —                                  |
| Lorehold Spirits          | Quintorius, History Chaser  | 100%       | —                                  |
| Radiation Sickness        | The Wise Mothman            | 100%       | —                                  |
| The Dark Lord's Army      | Sauron, the Dark Lord       | 100%       | —                                  |
| The Exile's Return        | Fire Lord Zuko              | 100%       | Imperial Recruiter is a zero-surplus share with Replication Crisis (own 1, both want it) |
| The Genome Project        | Kuja, Genome Sorcerer       | 100%       | Aetherflux Reservoir is a zero-surplus share with Croak and Dagger |
| The Grand Design          | Atraxa, Grand Unifier       | 100%       | —                                  |
| The Replication Crisis    | Satya, Aetherflux Genius    | 100%       | −Strionic +Imperial Recruiter (`-20260630.txt`); 2nd Recruiter copy owed (shared with Exile's Return) |
| This Bunny Goes To Market | Ms. Bumbleflower            | 98%        | 2 short — the quiet-exits buys (Intruder Alarm, Approach of the Second Sun) still predate this CSV |
| Zero-Sum Game             | Witherbloom, the Balancer   | 100%       | **Physically assembled 2026-07-08** (10 cards from the DR teardown); DeckSafe-verified |

### Retired / dismantled (not tracked by DeckSafe)

| Deck                | Commander                 | Note |
| ------------------- | ------------------------- | ---- |
| Earthbend the Meta  | Toph, the First Metalbender | **Retired 2026-07-11** — torn down; card pool redistributed in the teardown-swap pass (Lorehold +4, Exile's Return +2), lands-matter core reserved for the queued Creative Destruction (Hearthhull) seat, remainder returned to pool; `.txt`+summary archived |
| Diminishing Returns | Teysa Karlov              | **Dismantled 2026-07-08** — donor for Zero-Sum Game (10 cards) + Forced Liquidation (Lightning Greaves); cards returned to pool, `.txt`+summary archived |
| Peace Offering      | Ms. Bumbleflower          | **Dismantled 2026-06-13** — redundant 2nd Bumbleflower (This Bunny is active); cards returned to pool |
| The Loam Cycle      | Teval, the Balanced Scale | **Dismantled 2026-06-08** — decklist archived 2026-06-11; cards returned to pool |

---

## Decks without digital decklists

These appear in `Deck_Index.md` but have no `.txt` in `decks/`. Not tracked by DeckSafe — collection completeness unknown.

| Deck                 | Commander              |
| -------------------- | ---------------------- |
| Divine Constellation | Sythis, Harvest's Hand |

---

## Shopping list

The 14 cards short across the full demand pool (2026-07-11 run, 16 decks). The bulk is Croak and Dagger's combo package; the rest are the two This Bunny quiet-exits cards plus zero-surplus 2nd/3rd copies of cards shared across decks (you own one/two, more decks want it). *(Triumph of the Hordes stays off the list — with Earthbend retired only Radiation demands it, covered by the owned copy.)*

| Card                    | Need | Have | Decks                                          |
| ----------------------- | ---- | ---- | ---------------------------------------------- |
| Purphoros, God of the Forge | 1 | 2   | Creative Destruction, Lorehold Spirits, The Exile's Return (own 2, 3 want it) |
| Ancient Cellarspawn     | 1    | 0    | Croak and Dagger                               |
| Emergent Ultimatum      | 1    | 0    | Croak and Dagger                               |
| Fortune Teller's Talent | 1    | 0    | Croak and Dagger                               |
| Insidious Dreams        | 1    | 0    | Croak and Dagger                               |
| One with the Multiverse | 1    | 0    | Croak and Dagger                               |
| Scheming Symmetry       | 1    | 0    | Croak and Dagger                               |
| The Reality Chip        | 1    | 0    | Croak and Dagger                               |
| Tidal Barracuda         | 1    | 0    | Croak and Dagger                               |
| Intruder Alarm          | 1    | 0    | This Bunny Goes To Market (quiet-exits 07-03)  |
| Approach of the Second Sun | 1 | 0    | This Bunny Goes To Market (quiet-exits 07-03)  |
| Aetherflux Reservoir    | 2    | 1    | Croak and Dagger, The Genome Project           |
| Willowrush Verge        | 2    | 1    | Eldrazi Stampede Chaos, Radiation Sickness     |
| Imperial Recruiter      | 2    | 1    | The Exile's Return, The Replication Crisis     |

See full Shopping List tab in `collection/deck_safe_collection.xlsx` or the [Google Sheet](https://docs.google.com/spreadsheets/d/1UjtdLELu2PzlvE99_r1vbvzPb22Vmi0qVBpo6nnt6UY).

---

## Zero-surplus shared cards (physical swap required to play both decks)

Cards where owned copies exactly equal demand across multiple decks — physically moving them between decks to play simultaneously. Not a collection gap, but a logistics note. **119** cards sit at zero surplus (2026-07-11 run, 16 decks — up from 95: Creative Destruction shares many lands/ramp staples with the roster, re-tightening copies Earthbend's retirement had freed); top instances by deck count:

| Card                       | Copies | # Decks |
| -------------------------- | ------ | ------- |
| Counterspell               | 7      | 7       |
| Deadly Rollick             | 7      | 7       |
| Swan Song                  | 7      | 7       |
| Chaos Warp                 | 6      | 6       |
| Force of Negation          | 6      | 6       |
| Otawara, Soaring City      | 6      | 6       |
| Black Market Connections   | 5      | 5       |
| Cyclonic Rift              | 5      | 5       |
| Dark Ritual                | 5      | 5       |
| Agadeem's Awakening        | 4      | 4       |
| Demonic Tutor              | 4      | 4       |
| Haunted Ridge              | 4      | 4       |
| Luxury Suite               | 4      | 4       |

Full zero-surplus list is in the Shared Cards tab of the spreadsheet.

---

## Maintenance

- Re-run DeckSafe after any decklist change or new Moxfield export (see `WF_Deck_Safe_Collection.md`).
- Archive the old Moxfield CSV to `archive/` rather than deleting.
- Update this file after each DeckSafe run — the spreadsheet is the source of truth, this file is the human-readable summary.

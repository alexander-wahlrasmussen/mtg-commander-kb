# scripts/ — index

Local working tooling: Scryfall lookups, deck validation, the Monte-Carlo sim
stack, the per-deck kill-turn labs, the pod/meta models, and the dashboard
back-end. **Not synced to the Claude Project** (the sync script skips `scripts/`).

Discipline (inherited by every lab): clock curves are **unblocked goldfish
ceilings**, disruption is *availability* not effectiveness, and the durability
tiebreak / `T_grind` are judgment. Read the ranking and the gaps, not the second
decimal. Clock claims in Summaries must cite a lab run — see CLAUDE.md and
`reference/REF_The_Conversion_Check.md`.

**`deck_registry.py` is the single source of truth** for per-deck static metadata
(name, stem, commander, CC score, and the `lab` pointer → which lab script clocks
that deck). When in doubt about which script belongs to which deck, read the
registry, not the filename.

---

## Naming convention

| Pattern | Meaning |
|---|---|
| `<abbr>_clock_lab.py` | Per-deck kill-turn goldfish (decap + table clock). |
| `<abbr>_speed_lab.py` | Per-deck speed / before-after kill-window analysis. |
| `*_lab.py` (no deck abbr) | A cross-roster model (pod, meta, dragon, lock, delay…). |

Deck abbreviations are **not always initials** (`bmf` = Bumbleflower, `cos` =
Curse of the Scarab, `dla` = Dark Lord's Army, `ebm` = Earthbend the Meta,
`esc` = Eldrazi Stampede Chaos, `hsh` = Hashaton, `kfk` = Kefka, `yrk` = Yuriko).
The per-deck tables below give the full mapping.

---

## Shared / canonical tooling

| Script | Does |
|---|---|
| `deck_registry.py` | Single source of truth for per-deck static metadata + lab pointers. |
| `deck_sim.py` | Monte-Carlo consistency + combo-assembly simulator (not a rules engine). |
| `win_reach.py` | Can a deck find its own win? Copies + tutors for each slot of each win line, and how often a full line is drawn by T5/T7/T9. Ignores mana, so it compares builds and is not a clock. Used by `WF_Build_A_Deck.md`; add a deck's slots to its `LINES`. |
| `speed_lab_core.py` | Shared harness the per-deck speed/clock labs build on. |
| `clock_lab_template.py` | Copy to start a new `<deck>` kill-turn lab. |
| `card_lookup.py` | Look up Scryfall oracle data + rulings by card name (`--fuzzy`); shows Tagger function-tags when the index exists. |
| `update_scryfall_data.py` | Download the latest Scryfall oracle-cards + rulings bulk data. |
| `update_tag_index.py` | Build the Scryfall Tagger function-tag index (`otag:`) → `collection/oracle-tags.json`. |
| `find_combos.py` | Check a full decklist for combos via Commander Spellbook. |
| `availability_check.py` | Check a candidate decklist against ownership + deployed decks. |
| `unlock_optimizer.py` | Rank cross-deck card contention and one-purchase unlocks. |
| `collection_by_tag.py` | Group the owned collection by Scryfall function-tag → `collection/collection_by_tag.md` (deck-building shortlist: "what ramp/draw do I own?"). Derived, deterministic; `--tags ramp,draw` filtered stdout; gap-fill cuts `--color`, `--exclude-deck`, `--max-cmc`, `--permanents`, `--no-lands`. |
| `sync_to_project.py` | Flatten the KB into `_sync_drop/` for Claude Project upload. |
| `build-collection.ps1` | Build the DeckSafe collection from the latest Moxfield export. |
| `validate.py` | Read-only linter for the KB hard rules (100 cards, bracket limits…). |
| `clock_check.py` | Flag Summary `Clock:` citations that drifted from the labs. |
| `lint_links.py` | Flag broken intra-repo file references in the markdown corpus. |
| `keep_spec.py` | Generate per-deck mulligan KEEP specs. |
| `report.py` | One deck's full scouting profile across every framework + oracle. |
| `tier_list.py` | Composite tier list across the three measured rankings. |

## Pod & meta models (cross-roster)

| Script | Does |
|---|---|
| `pod_gauntlet.py` | P(beat the recurring archenemy pod), per deck. |
| `pod_championship.py` | Crown a champion of the 16 active decks. |
| `self_meta_lab.py` | Quantify the self-meta ranking (roster as its own field). |
| `delay_lab.py` | Answer-availability ("counter-clock") vs the pod's combo turn. |
| `protected_clock.py` | Every deck's kill clock replayed with 1–2 mana kept up to protect the win, beside the goldfish; `--write` refreshes `analysis/protected_clocks.json`, which Deck Doctor prints. A new active deck needs an entry in its `ADAPTERS`. |
| `protection_swap_lab.py` | Swap a slot for a protection card and count the kills that come with protection drawn and paid for (Foreign Aid, Zero-Sum Game). |
| `interaction_meta_lab.py` | Interaction / durability overlay oracle. |
| `lock_lab.py` | Persistent-lock availability (the honest "opponent-clock tax"). |
| `framework_bakeoff.py` | Grade deck-evaluation frameworks against the outcome oracle. |
| `game_log.py` | Record real pod-game outcomes (Layer-2 ground truth). |
| `kill_tree.py` | Render a deck's kill lines as a Mermaid decision tree. |

## Dragon matchup (the archenemy's fair deck)

| Script | Does |
|---|---|
| `vs_dragon_roster_lab.py` | Per-deck P(win) vs the Ur-Dragon fair-board deck, all 16 decks. |

## Per-deck kill-turn labs — active roster

| Deck (commander) | Script(s) |
|---|---|
| The Genome Project (Kuja) | `gp_clock_lab.py` |
| Radiation Sickness (The Wise Mothman) | `rs_clock_lab.py` |
| Eldrazi Stampede Chaos (Zhulodok) | `zhu_clock_lab.py` |
| The Exile's Return (Fire Lord Zuko) | `er_speed_lab.py` |
| The Replication Crisis (Satya) | `rc_speed_lab.py` |
| Lightning War (Fire Lord Azula) | `lw_clock_lab.py`, `lw_combo_lab.py` |
| Croak and Dagger (Glarb) | `glarb_inevitable_lab.py` |
| Afterlife Insurance (Meren) | `braids_lab.py` (`--mode clock` = the deck's clock; `--solo` adds blockers, removal and loop answers), `slot_test.py` (what each slot is worth) |
| Curse of the Scarab (The Scarab God) | `cos_clock_lab.py` |
| Ms. Bumbleflower | `bmf_clock_lab.py` |
| Zero-Sum Game (Witherbloom) | `wb_clock_lab.py`, `wb_storm_lab.py` |
| The Grand Design (Atraxa) | `gd_clock_lab.py` |
| The Dark Lord's Army (Sauron) | `dla_ring_lab.py` (`--mode clock` = the deck's clock; also compares Sauron builds: Ring, blockers, colours, wipes; `--race` for the pod race), `dla_play_lab.py` (what each turn does: working / mana / waiting / nothing), `dla_resilience_lab.py` (Army removal, no attacks, Sauron countered or killed, wipes, a mixed pod), `dla_tune_lab.py` (paired swap tuner: same shuffles, scored on normal, countered and mixed games; `--blank` values every slot) |
| Lorehold Spirits (Quintorius) | `lor_clock_lab.py` |
| Collateral Damage (fast-mana slots) | `cd_fast_mana_lab.py` (paired: each fast-mana card vs a Swamp or a tutor, Chrome Mox's imprint charged; clock itself is `bps_clock_lab.py`) |

## Per-deck kill-turn labs — candidates / proposals (not built)

| Candidate (commander) | Script |
|---|---|
| Insider Trading (Yuriko) | `yrk_clock_lab.py` |
| Forced Liquidation (Kefka — internal burn) | `kfk_clock_lab.py` |
| Forced Liquidation rebuild (Kefka's flip loops) | `kfk_rebuild_lab.py` (one pilot plays the current list and the rebuild; `--answer`, `--blocked`, `--hold`, `--slots`) |
| Winota, Joiner of Forces | `winota_clock_lab.py` |

## Removed labs (still in git history)

Removed 2026-12-21, because the deck was retired, dropped or rebuilt, or because a
one-off question about a current deck had been answered. Docs that cite
them keep their numbers. To get one back, find the commit that deleted it and check
out the version before it:

    git log --diff-filter=D --oneline -- scripts/dr_clock_lab.py
    git checkout <commit>~1 -- scripts/dr_clock_lab.py

| Deck | Lab |
|---|---|
| Calamity Tax and the Glarb rebuild options | `ct_speed_lab`, `glarb_compare_lab`, `glarb_hybrid_clock_lab`, `glarb_iso_clock_lab`, `ext_glarb_vs_calamity_lab`, `vs_dragon_lab` |
| Eldrazi Stampede, Maelstrom Wanderer version | `esc_clock_lab` |
| Diminishing Returns | `dr_clock_lab` |
| Earthbend the Meta | `ebm_clock_lab` |
| Berta, Najeela, Sephiroth, Yawgmoth, Hashaton candidates | `berta_clock_lab`, `naj_clock_lab`, `sephiroth_clock_lab`, `yawgmoth_clock_lab`, `hsh_clock_lab` |
| Zero-Sum Game: Diminishing Returns raid, token rebuild and mana engine questions | `wb_raid_lab`, `wb_rebuild_vs_dragon`, `wb_mana_engine_lab` |
| Creative Destruction: the list before 2026-12-30, and choosing between the candidate lists | `ws_clock_lab`, `ws_combo_lab`, `ws_place` |
| The Grand Design: before/after, ramp and proposed-combo questions | `gd_speed_lab`, `gd_ramp_lab`, `gd_combo_lab` |
| Lightning War: one-cast burn wipe (replaced by `lw_clock_lab`) | `lw_speed_lab` |
| Gold Standard: external vs hybrid list | `magda_play_lab` |
| Whole roster: mulligan vs card draw (use `deck_sim.py --flow` per deck) | `smoothness_sweep` |
| 2026-06-25 buy list (replaced by `buy_list.py`) | `assemble_buy_list` |
| Crystal Sickness (removed 2026-12-25) | `cs_clock_lab` |

When a lab is removed, add it here and to `REMOVED_LABS` in `lint_links.py`.

## Dashboard back-end (React front-end lives in `../ui/`)

| Script | Does |
|---|---|
| `dashboard_server.py` | Serves the built React app (`../ui/dist`) + the live `/api/*` sim endpoints. Run `cd ui && npm run build` first. |
| `dashboard_export.py` | Bake the sim results to static JSON (`../ui/public/data`) for no-backend hosting (GitHub Pages). |
| `ui_screenshot.py` | Render the React app with Playwright and shoot each tab (`--url`, `?static=1` for no backend). |

## Data files (not scripts)

- `sim_profiles.json` — per-deck sim configuration consumed by the labs.
- `game_results.jsonl` — written by `game_log.py`; read by `framework_bakeoff.py` (gitignored if absent).

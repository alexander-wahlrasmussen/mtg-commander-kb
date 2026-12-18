# CLAUDE.md — Commander Deck Knowledge Base

Instructions for Claude Code operating in this repository.

---

## What this repo is

A structured knowledge base for a Magic: The Gathering Commander collection. Markdown-first, no build system. The outputs are files — decklists, summaries, reference docs — consumed by a separate tool repo and uploaded to a Claude Project for chat sessions.

Related repo: the DeckSafe collection builder lives at `C:\Users\Alex\Projects\MTGDecks` (Windows) / `~/Projects/MTGDecks` (macOS). Set `$DECKSAFE_REPO` to the correct path for the current machine.

---

## File naming — mandatory conventions

| Pattern | Category | Folder | Example |
|---|---|---|---|
| `REF_*.md` | Reference docs — stable, rarely change | `reference/` | `reference/REF_Game_Changers_List.md` |
| `WF_*.md` | Workflow docs — repeatable procedures | `workflows/` | `workflows/WF_Deck_Audit.md` |
| `TPL_*.md` | Templates — skeletons for generated docs | `templates/` | `templates/TPL_Deck_Summary.md` |
| `*_Summary.md` | Deck summary — one per active deck | `decks/` | `decks/The_Genome_Project_Summary.md` |
| `<deck-kebab>-YYYYMMDD*.txt` | Decklist — dated, Moxfield-format | `decks/` | `decks/the-genome-project-20260510.txt` |
| `Deck_Index.md`, `Collection_Master_Status.md` | Top-level state dashboards | repo root | — |

Do not rename files outside this convention without being asked. `REF_`/`WF_`/`TPL_` docs live in the folders above (bare filenames elsewhere in this doc resolve to them); the sync script flattens everything into one namespace for the Claude Project, so filenames must remain globally unique across all folders — collisions error the sync.

---

## Ground truth hierarchy

When file contents conflict, trust this order:

1. **`.txt` decklist** — actual current deck state. Highest trust.
2. **`*_Summary.md`** — commentary on the decklist.
3. **`Collection_Master_Status.md`** — cross-deck state.
4. **README, CLAUDE.md, memory** — lowest trust.

If a summary and decklist disagree on what cards are in a deck, the `.txt` wins.

---

## Hard rules when editing decklists

- **Read every card before recommending it — and before *writing about* it.** Use the local Scryfall data — do not pattern-match from the name, art, or memory. Run `python scripts/card_lookup.py "Card Name"` (or `--fuzzy` for partial names) to get oracle text, type line, color identity, and legality. Read the commander's full text before acting on the deck *or drafting a proposal/strategy doc about it* — proposals are not exempt; the Hashaton 2026-05-02 incident showed that an entire commander proposal can read as internally coherent while resting on hallucinated card text. Card-text misreads have been the most frequent source of bad recommendations. Non-negotiable for UB sets and any unfamiliar card. Refresh the data with `python scripts/update_scryfall_data.py` when a new set releases. If Scryfall data isn't available, say so explicitly and refuse to draft from memory rather than guessing.
- **Verify cross-deck availability before recommending a swap or addition.** A card in the Moxfield collection may be physically deployed in another deck. Check `collection/deck_safe_collection.xlsx` (Shared Cards / Shopping List tabs) or grep `decks/*.txt` for the card name. High-value staples (counterspells, tutors, fast mana, premium removal) are the most likely to already be in use.
- **Never modify a `.txt` decklist without bumping the date in the filename.** The dated filename is the version history. If you change `the-exiles-return-20260417-194010.txt`, rename it `the-exiles-return-<today>.txt` and move the old version to `archive/old_decklists/`.
- **Never declare a card unowned without checking `REF_Reskin_Aliases.md` first.** Universes Beyond cards print under different names; the alias table resolves them.
- **Never assume Game Changer status.** Always check `REF_Game_Changers_List.md`. The list changes. Doubling Season is not a GC. Deflecting Swat was removed in October 2025; Mana Drain, Entomb, Mox Opal and Mox Amber were added in December 2026.
- **Respect the deck's target bracket** (`BRACKET_TARGETS` in `scripts/deck_registry.py`; candidates default to 4). Bracket 3: max 3 Game Changers, none of them fast mana, no two-card combos. Bracket 4: max 6 Game Changers, max 3 of them fast mana. If an edit would break a limit, flag it and stop — don't silently make a cut or change the target.
- **Decks must be exactly 100 cards** (99 main + 1 commander). Count before committing a decklist change.
- **Kill-window claims must cite a simulation or be flagged unverified.** Five speed labs falsified five hand-estimated goldfish windows — all optimistic (2026-06-08/09). Don't write or keep a turn-window claim in a Summary/proposal without a `scripts/*_speed_lab.py` (or `deck_sim.py`) run backing it, or an explicit *(unverified)* flag. Format: `Clock: Tx–y decap / Tz table (lab YYYY-MM-DD)` — see "Verification rule" in `REF_The_Conversion_Check.md`. Decap and table are different clocks; state both.

---

## Deck folder layout

`decks/` is **flat**. Decklists and summaries sit alongside each other directly in the folder, not in per-deck subfolders. The DeckSafe tool reads `--deck-dir ./decks/` and expects `.txt` files directly there.

```
decks/
├── the-genome-project-20260510.txt
├── The_Genome_Project_Summary.md
├── considering/        # Candidate decks for completability analysis
└── proxy/             # Generated by DeckSafe — do not manually edit
```

Move superseded `.txt` files to `archive/old_decklists/` before committing a new version.

---

## Running the sync script

Flattens the repo into `_sync_drop/` for Claude Project upload:

```bash
# Everything
python scripts/sync_to_project.py --all

# Only changed files since a ref
python scripts/sync_to_project.py --since HEAD~5

# Dry run
python scripts/sync_to_project.py --dry-run
```

`_sync_drop/` is gitignored. Don't commit it.

---

## Running the DeckSafe tool

Builds the master collection spreadsheet from the Moxfield CSV and all decklists:

```bash
python $DECKSAFE_REPO/deck_safe_collection_builder.py \
  collection/moxfield_haves_YYYYMMDDHHMMZ.csv \
  --deck-dir ./decks/ \
  -o collection/deck_safe_collection.xlsx
```

Output `collection/deck_safe_collection.xlsx` is committed. See `WF_Deck_Safe_Collection.md` for full invocation options.

---

## What not to do

- Do not create per-deck subfolders under `decks/` — flat only.
- Do not edit files in `_sync_drop/` — it's a generated build artifact.
- Do not modify `REF_The_Conversion_Check.md` or `REF_Game_Changers_List.md` without being explicitly asked — these are authoritative reference docs.
- Do not silently restructure filenames or folders. Naming is load-bearing for the sync script and the Claude Project.
- Do not resolve a card as unowned, add a purchase recommendation, or edit a shopping list without completing the reskin alias check first.

---

## Key reference docs (read before acting on a deck)

- `reference/REF_The_Conversion_Check.md` — the 20-point scoring framework
- `reference/REF_Game_Changers_List.md` — authoritative GC list
- `reference/REF_Reskin_Aliases.md` — UB alias mappings
- `reference/REF_Domain_Principles.md` — hard-won lessons, card text gotchas
- `reference/REF_Bracket_3_House_Rules.md` — explicit house rules for Bracket 3 and Bracket 4 decks
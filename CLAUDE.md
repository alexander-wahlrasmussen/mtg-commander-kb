# CLAUDE.md — Commander Deck Knowledge Base

A Magic: The Gathering Commander collection, kept as files: decklists, deck summaries, reference docs, the labs that measure the decks, and a dashboard that publishes the results. `README.md` is the map of folders, docs and workflows. This file holds the rules.

---

## Ground truth hierarchy

When files conflict, trust this order:

1. **`.txt` decklist** — the actual deck. If a Summary disagrees about what's in a deck, the `.txt` wins.
2. **`*_Summary.md`** — commentary on the decklist.
3. **`Collection_Master_Status.md`** — cross-deck state.
4. **README, CLAUDE.md, memory** — lowest trust.

Per-deck facts the tools use (name, commander, score, lab, target bracket) live in `scripts/deck_registry.py`.

---

## Hard rules

**Cards**

- **Read every card before recommending it or writing about it**, the deck's commander first. Run `python scripts/card_lookup.py "Card Name"` (`--fuzzy` for partial names); never work from the name, art or memory. This covers proposals and strategy docs too: misread cards are the most common cause of bad recommendations here. If Scryfall data is missing, run `python scripts/update_scryfall_data.py`. If you still can't get it, say so and don't draft from memory.
- **Never call a card unowned, recommend buying it, or edit a shopping list without checking `REF_Reskin_Aliases.md`.** Universes Beyond cards print under different names.
- **Check availability before recommending a swap or addition.** An owned card may be sleeved in another deck. Use `python scripts/free_pool.py` (owned minus deployed), or grep `decks/*.txt`. Counterspells, tutors, fast mana and premium removal are the likeliest to be taken.
- **Never assume Game Changer status.** Check the Full List in `REF_Game_Changers_List.md` every time; it changes, and a hit under "Cards Removed" is not a current one.

**Decklists**

- **Exactly 100 cards**: 99 plus the commander.
- **Respect the deck's target bracket** (`BRACKET_TARGETS` in `scripts/deck_registry.py`; candidates default to 4). Bracket 3: max 3 Game Changers, none of them fast mana, no two-card combos. Bracket 4: max 6 Game Changers, max 3 of them fast mana. If an edit would break a limit, flag it and stop. Don't quietly make a cut or change the target.
- **Never change a decklist without bumping the date in its filename.** The dated name is the version history. Move the old file to `archive/old_decklists/`, then run `python scripts/lint_links.py`, because docs and labs cite lists by filename.
- **Run `python scripts/deck_doctor.py <deck>` after any change.** It checks size, legality, colours, Game Changers and house rules.

**Claims**

- **A kill-turn claim must cite a simulation or be marked *(unverified)*.** The first five hand estimates we tested were all wrong, and all too optimistic. Format: `Clock: Tx–y decap / Tz table (lab YYYY-MM-DD)`. Decap and table are different clocks; state both. See "Verification rule" in `REF_The_Conversion_Check.md`.

---

## File conventions

| Pattern | What | Folder |
|---|---|---|
| `REF_*.md` | Reference docs, rarely change | `reference/` |
| `WF_*.md` | Repeatable procedures | `workflows/` |
| `TPL_*.md` | Templates | `templates/` |
| `PROP_*.md` | New-deck proposals | `proposals/` |
| `*_Summary.md` | One per active deck | `decks/` |
| `<deck-kebab>-YYYYMMDD*.txt` | Decklist, Moxfield format | `decks/` |

- Docs cite files by bare name, so keep filenames unique and don't rename or move files without being asked. When you do move one, fix every reference in the same commit.
- `decks/` is flat: no per-deck subfolders, because DeckSafe and the scripts read `decks/*.txt` directly. Un-built lists go in `decks/considering/`. `decks/proxy/` is generated; don't edit it.
- Finished or dropped proposals go to `archive/proposals/`.
- Don't modify `REF_The_Conversion_Check.md` or `REF_Game_Changers_List.md` unless explicitly asked.

---

## Common commands

```bash
python scripts/deck_doctor.py <deck>       # health check for one deck (--all for the roster)
python scripts/validate.py                 # repo-wide rules
python scripts/lint_links.py               # broken file references
python -m pytest -m "not golden"           # fast tests; run after changing scripts/
python -m pytest                           # adds the lab clock tests (needs Scryfall data)
```

`hooks/pre-commit` runs the relevant checks on staged decklists and scripts. Install it once per clone with `python scripts/install_hooks.py`.

**Rebuild the collection spreadsheet** after a decklist change or a new Moxfield export. The builder is in a separate repo: `C:\Users\Alex\Projects\MTGDecks` on Windows, `~/Projects/MTGDecks` on macOS. Set `$DECKSAFE_REPO` to that path. The output is committed; options are in `WF_Deck_Safe_Collection.md`.

```bash
python $DECKSAFE_REPO/deck_safe_collection_builder.py \
  collection/moxfield_haves_YYYY-MM-DD-HHMMZ.csv \
  --deck-dir ./decks/ \
  -o collection/deck_safe_collection.xlsx
```

---

## Read before you act

| Before you… | Read |
|---|---|
| Recommend anything for a deck | `REF_Domain_Principles.md`, `REF_Bracket_3_House_Rules.md` (covers Bracket 4 too) |
| Score a deck | `REF_The_Conversion_Check.md`, `WF_Deck_Audit.md` |
| Build or rebuild a deck | `WF_Build_A_Deck.md` |
| Add a deck to the roster | `WF_New_Deck.md` |
| Write or change a lab | `WF_Kill_Window_Lab.md`, `scripts/README.md` |
| Change the dashboard | `dashboard/README.md`, `DESIGN.md`, `PRODUCT.md` |

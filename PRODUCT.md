# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Users

- **The owner (primary).** Builds and tunes a Magic: The Gathering Commander collection and uses the dashboard as a lab bench: gauntlet and championship results, kill-turn clocks, matchups, the tier list, the Doctor triage board, the Auto-Brewer leaderboard.
- **The playgroup (pod).** Opens the deck pages to see what is in a deck and how it plays: the decklist, the game plan, the kill lines, the rulings that are easy to miss. They are not interested in the lab, scoring or tooling views.
- Borrowers who pilot a deck use the same deck pages as the pod.

## Product Purpose

The visual front end of the knowledge base and its simulations. It shows the numbers the labs produce (no simulation logic lives in the UI) and gives each active deck a living reference page that replaced the old printed pilot primers. Success: the owner can read results at a glance, and a pod member can learn a deck well enough to play against it or pilot it.

## Positioning

Every claim on the page comes from this collection's own simulations and decklists: dated `.txt` lists are ground truth, and clocks and win rates come from the lab scripts, not hand estimates.

## Operating Context

- Used about equally at a desk (analysis between games) and on a phone at the table (quick lookups during play).
- Currently hosted as static files on GitHub Pages: baked JSON in `ui/public/data/`, with an optional live local API (`scripts/dashboard_server.py`). Content changes reach the site only after a re-bake and commit.
- Stack: Vite + React + TypeScript in `ui/`, hand-rolled SVG charts, components documented in Storybook.

## Capabilities and Constraints

- Tabs: Home, Decks, per-deck page, Collection, Wishlist, Gauntlet, Clocks/Labs, Locks, Championship, Tier List, Matchups, Doctor, Auto-Brewer.
- Deck pages: full 100-card list (by role or by type), mana curve, composition, kill-tree ladder, Don't-Miss Rulings, mulligan drill, card image previews on hover or tap, copy the list.
- **Collection stays private.** Ownership and collection data never appears on the public site.
- **Numbers come from labs.** The UI never states a kill turn, win rate or clock the simulations did not produce. Screening-grade figures (Auto-Brewer) are labelled as such.
- Terminology: decap clock vs table clock, Game Changers (max 3 in a Bracket 3 deck, 6 in a Bracket 4 deck), bracket, pod.

## Evidence on Hand

- Real data for all active decks in `ui/public/data/` (roster, gauntlet, clocks, matchups, tier list, doctor, per-deck JSON).
- Deck Summaries in `decks/*_Summary.md` supply game plans, kill lines and rulings.
- No testimonials, users or external claims; none should be invented.

## Product Principles

1. Lab truth over hand estimates: show what was measured, flag what was not.
2. Two audiences, two depths: the pod needs "what's in it and how it plays"; the owner needs the analysis.
3. Works the same at a desk and on a phone at the table.
4. Private stays private: nothing about ownership leaves the machine.

---
version: 1
slug: "ui-src-app-panels-deckpage-tsx"
primary_target: "ui/src/app/panels/DeckPage.tsx"
related_targets: ["ui/src/app/panels/Home.tsx","ui/src/app/panels/Decks.tsx","ui/src/app/App.tsx"]
---

# The whole dashboard: Decks, Compare, every deck page, and the Lab

Mode: Operate (deck pages are read at the table, on a phone, mid-game; the Lab at a desk).
Replaces "The Archive" (2026-12-06), which the user called "fairly ugly" on 2026-12-24.

## Direction contract

THESIS: Every deck is a box on the shelf, wrapped in its commander's painting and dyed one colour taken from the commander. Magic's own art does the decorating, so the interface doesn't have to. It refuses fantasy-UI costume (gold double rules, small-caps lettering, ornaments) and the grey-with-one-accent dashboard.

OWN-WORLD: A dark felt-green neutral shell. Each deck has a hand-picked dye (hue and strength from the commander, not the background) that colours its box label on Decks, its thumbnail row on Compare, and the entire deck page: ground, header, panels, chart bars. Lightness is fixed per role, so contrast holds whatever the hue. Source Serif 4, heavy and tight, for names, titles, turn figures and prose; the device's own sans for controls, lists, tables and labels. Real mana symbols. Soft 10px corners, no borders where tone can separate.

STORY: A pod member spots the deck by its painting, opens it, and at a glance has its kill turns, how it wins and how to stop it. The owner reads the Lab in the same material, quieter.

FIRST VIEWPORT: Deck page, desktop: a full-width band in the deck's dye; name at 64px serif on the left with commander, mana symbols, bracket and Game Changers, and the two kill turns as large figures at its foot; the painting fills the right half to the band's edges. Phone: painting across the top, then the same text; section tabs and How it wins start above the fold. Decks, desktop: four boxes across, painting above, dyed label below; phone: one box per row, painting left, label right.

FORM: Position 5 on the grounded list (deck boxes on a shelf). seed:32b462b5b1588cfc. The user delegated the choice ("Why don't you give it a spin and add some taste?"), so no decision page was shown.

Signature: the dye. Opening a deck re-colours the whole interface to its painting. Motion: the painting uncovers once on arrival (700ms, exponential ease-out); hover only brightens a box; reduced motion removes both.

FINISH: unreviewed and undocumented is unfinished; this build ends with the finish review, the verdict, DESIGN.md, and every shipping raster carrying its provenance

## Constraints

- Legibility floors (user, 2026-12-06): pod-page text 18px, nothing a player reads under 15px, controls at least 48px, no italics for content.
- Art is hot-linked from Scryfall, never committed; each page that shows it names the artists.
- Ownership data never appears on the public build.

---
version: 1
slug: "ui-src-app-panels-deckpage-tsx"
primary_target: "ui/src/app/panels/DeckPage.tsx"
related_targets: ["ui/src/app/panels/Home.tsx","ui/src/app/panels/Decks.tsx","ui/src/app/App.tsx"]
---

# Pod pages: Home, Compare and every deck page

Mode: Operate (read at the table, on a phone, mid-game). The Lab is a separate, plain owner tool and is out of this world.

## Direction contract

THESIS: Each deck is a volume in the pod's archive: one framed, legible page that tells you how it wins and how to beat it. It refuses the deckbuilder-site default of card-image grids and stat sidebars, and the old newsprint broadsheet.

OWN-WORLD: Ink-dark ground (#14111a) with vellum text (#ede5d0); antique gold (#d2ae66) for frames, rules, figures and small marks (links, GC badge), never for running text. Marcellus SC for headings at 20px and up, Source Serif 4 for everything read, at 18px with 1.6 line height. Thin gold double-rule frames with small corner marks. Each deck's colour identity tints the field inside its frame. "How it wins" sits on lifted vellum-tinted panels (day), "How to beat it" on a deeper ink panel (night). No italics for anything a player must read. Every control (nav, buttons, sort, select) is at least 48px tall; card-name rows in the decklist are 38px so the 100-card list stays scannable.

STORY: A pod member opens a deck mid-game and within a glance knows its kill turns, how it wins and how to stop it; they jump straight to the decklist or rulings and read them at arm's length in dim light.

FIRST VIEWPORT: Phone 390 wide: a slim header with the logo and Decks/Compare; the deck's framed head (name in Marcellus 36px, commander, colour pips and identity, archetype, bracket and Game Changers), tinted by its colours; two framed kill-turn figures (T8 kills one player / T9 kills the table) at 46px; then sticky section tabs, with How it wins starting above the fold.

FORM: seed: none (pinned). "we try and make secrets of strixhaven or edge of eternities in aesthetics" then, approving the recommended Strixhaven sketch (.impeccable/mocks/decision/strixhaven.html): "Yeah let's also make sure to increase the legibility a bit as people will for sure read it mid game (myself as well)." Built from the locked Strixhaven "Archive" sketch with the per-deck colour tint (from Eternities) and the day/night split (from Lorwyn); the drop cap and "Lesson" labels are cut.

Signature: the colour-tinted frame. It is one form at three scales: the deck head, the deck rows on Home, and the favicon/logo. Motion: the deck head's four gold corner marks settle inward once on arrival (600ms, exponential ease-out); nothing else moves; reduced motion removes it.

FINISH: unreviewed and undocumented is unfinished; this build ends with the finish review, the verdict, DESIGN.md, and every shipping raster carrying its provenance

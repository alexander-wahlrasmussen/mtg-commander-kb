---
name: The Pod Gauntlet
description: A framed reference volume for every deck in the pod, read on a phone mid-game; plus the owner's plain Lab.
colors:
  ink-ground: "#14111a"
  ink-raised: "#1c1822"
  day-vellum-panel: "#251f1c"
  night-ink: "#0e0c15"
  night-panel-top: "#171530"
  night-panel-bottom: "#110f22"
  night-line: "#b0a6d6"
  night-mark: "#b3a8dc"
  vellum: "#ede5d0"
  vellum-2: "#cdc3ac"
  vellum-3: "#a99f8c"
  antique-gold: "#d2ae66"
  verdict-green: "#a6c98f"
  verdict-ember: "#eb977b"
  decap-blue: "#8fb0d8"
  mana-w: "#e8d9a6"
  mana-u: "#4479bd"
  mana-b: "#6a5184"
  mana-r: "#c9563b"
  mana-g: "#57934f"
  mana-c: "#8e8574"
  pip-w: "#ece0bd"
  pip-u: "#3f74b5"
  pip-b: "#3d3049"
  pip-r: "#c0513a"
  pip-g: "#4e8a4a"
  pip-c: "#9a917f"
  lab-paper: "#f6f6f4"
  lab-surface: "#ffffff"
  lab-ink: "#18181b"
  lab-ink-2: "#4b4b52"
  lab-ink-3: "#63636b"
  lab-teal: "#0b6478"
typography:
  display:
    fontFamily: "Marcellus SC, Source Serif 4, Georgia, serif"
    fontSize: "36px"
    fontWeight: 400
    lineHeight: 1.08
    letterSpacing: "0.04em"
  page-title:
    fontFamily: "Marcellus SC, Source Serif 4, Georgia, serif"
    fontSize: "32px"
    fontWeight: 400
    lineHeight: 1.12
    letterSpacing: "0.03em"
  headline:
    fontFamily: "Marcellus SC, Source Serif 4, Georgia, serif"
    fontSize: "24px"
    fontWeight: 400
    lineHeight: 1.2
    letterSpacing: "0.05em"
  title:
    fontFamily: "Marcellus SC, Source Serif 4, Georgia, serif"
    fontSize: "20px"
    fontWeight: 400
    lineHeight: 1.2
    letterSpacing: "0.05em"
  figure:
    fontFamily: "Source Serif 4, Georgia, serif"
    fontSize: "46px"
    fontWeight: 500
    lineHeight: 1
    fontFeature: "lnum, tnum"
  lead:
    fontFamily: "Source Serif 4, Georgia, serif"
    fontSize: "20px"
    fontWeight: 400
    lineHeight: 1.55
  body:
    fontFamily: "Source Serif 4, Georgia, Times New Roman, serif"
    fontSize: "18px"
    fontWeight: 400
    lineHeight: 1.6
  control:
    fontFamily: "Source Serif 4, Georgia, serif"
    fontSize: "17px"
    fontWeight: 400
    lineHeight: 1.3
  small:
    fontFamily: "Source Serif 4, Georgia, serif"
    fontSize: "16px"
    fontWeight: 400
    lineHeight: 1.4
  meta:
    fontFamily: "Source Serif 4, Georgia, serif"
    fontSize: "15px"
    fontWeight: 400
    lineHeight: 1.4
  lab-body:
    fontFamily: "system-ui, -apple-system, Segoe UI, Roboto, sans-serif"
    fontSize: "14.5px"
    fontWeight: 400
    lineHeight: 1.5
  lab-figure:
    fontFamily: "IBM Plex Mono, ui-monospace, Consolas, monospace"
    fontSize: "14.5px"
    fontWeight: 400
rounded:
  none: "0px"
  card-image: "12px"
spacing:
  frame-inset: "5px"
  row: "38px"
  tap: "48px"
  gutter: "20px"
  measure: "68ch"
components:
  frame:
    backgroundColor: "{colors.ink-raised}"
    rounded: "{rounded.none}"
  deck-head:
    backgroundColor: "{colors.ink-raised}"
    textColor: "{colors.vellum}"
    typography: "{typography.display}"
    padding: "26px 22px 22px"
  kill-figure:
    backgroundColor: "{colors.ink-raised}"
    textColor: "{colors.vellum}"
    typography: "{typography.figure}"
    padding: "12px 14px"
  panel-day:
    backgroundColor: "{colors.day-vellum-panel}"
    textColor: "{colors.vellum}"
    typography: "{typography.body}"
    padding: "20px 16px 18px"
  panel-night:
    backgroundColor: "{colors.night-panel-top}"
    textColor: "{colors.vellum}"
    typography: "{typography.body}"
    padding: "20px 16px 18px"
  button:
    backgroundColor: "{colors.ink-ground}"
    textColor: "{colors.vellum}"
    typography: "{typography.control}"
    rounded: "{rounded.none}"
    padding: "0 18px"
    height: "{spacing.tap}"
  segment:
    textColor: "{colors.vellum-2}"
    typography: "{typography.control}"
    padding: "0 16px"
    height: "{spacing.tap}"
  section-tab:
    textColor: "{colors.vellum-2}"
    typography: "{typography.control}"
    padding: "0 11px"
    height: "52px"
  decklist-row:
    textColor: "{colors.vellum}"
    height: "{spacing.row}"
  gc-badge:
    textColor: "{colors.antique-gold}"
    typography: "{typography.meta}"
    padding: "0 6px"
  pip:
    size: "13px"
    rounded: "50%"
  pip-large:
    size: "16px"
    rounded: "50%"
---

# Design System: The Pod Gauntlet

## Overview

**Creative North Star: "The Archive"**

Every deck is a volume in the pod's archive. Each one gets a single framed page that says how it wins and how to beat it, read at arm's length, on a phone, in a dim room, in the middle of a game. The world is ink-dark ground, vellum text and antique gold linework. Gold draws the structure (frames, rules, corner marks, figures) and never sets the reading. The only colour that varies by deck is its colour identity, which glows inside its frame as a tint.

Legibility is the main constraint and the world gives way to it. Body text is 18px at 1.6 line height, nothing a player reads is under 15px, the display face appears only at 20px and up, and content is never italic. Every control is a 48px target. Density comes from structure (sections, rules, sticky tabs), never from smaller type.

The system has two surfaces. **The Archive** covers the pod pages: Home (the roster), Compare (a sortable table) and every deck page, under `html[data-world="archive"]`. **The Lab** is the owner's bench under `html[data-world="lab"]`. It is deliberately plain, with system sans, neutral paper, one teal accent and IBM Plex Mono figures. It sits outside the world and none of the Archive's rules apply to it. The shell switches the attribute by route. Archive tokens remap the Lab's legacy variable names (`--paper`, `--ink`, `--acc`, ...), so shared pieces such as load errors and the progress bar pick up whichever world is active.

**Key Characteristics:**
- Ink-dark ground, vellum text, antique gold only as linework and figures.
- One signature form: the tinted gold double-rule frame, used at three scales.
- The deck's colour identity tints the field inside its frame.
- "How it wins" sits on a warm day panel; "How to beat it" sits on an indigo night panel.
- Square corners everywhere; depth comes from rules and tone, not shadows.
- One authored motion: the deck head's corner marks settle into place.

## Colors

A low-light palette: warm-black ink, parchment-coloured text, one antique gold, and the five mana colours kept for identity.

### Primary
- **Antique Gold** (antique-gold): frame outer rules (at 55% alpha), inner rules and hairlines (at 26%), corner marks, the gold ornament rule, the active-tab underline, focus rings, kill-turn "T" prefixes, quantities and CMC figures, curve bars, links, and the Game Changer badge. It holds 8.9:1 on the ground, but it never sets a paragraph.

### Secondary
- **Night Lavender** (night-line at 42% alpha for the outer rule, 20% for the inner; night-mark for the diamond bullets): the night panel's linework, standing in for gold so "How to beat it" reads as the opposing side.
- **Mana tints** (mana-w/u/b/r/g/c): the deck's colours, mixed at 28% (55% on Home seals, 32% at the frame's two ends) into a 105° gradient inside a tinted frame. A mono deck tints one colour; five colours fill all five stops.
- **Pip fills** (pip-w/u/b/r/g/c): solid colour-identity dots, each ringed in gold. Black gets a darker inner ring so it stays visible on ink.

### Tertiary
- **Verdict Green / Verdict Ember** (verdict-green, verdict-ember): the mulligan trainer's agree/disagree verdicts, and nothing else.
- **Decap Blue** (decap-blue): the decap series in the lab-notes chart, paired with gold for the table series.

### Neutral
- **Ink Ground** (ink-ground): the page, with a faint oxblood glow (rgba(98,58,52,0.42)) radiating from the top edge.
- **Ink Raised** (ink-raised): the field of every frame.
- **Day Vellum Panel** (day-vellum-panel): the warm panel behind "How it wins".
- **Night Panel** (night-panel-top → night-panel-bottom, vertical gradient): the panel behind "How to beat it". Night Ink (night-ink) backs card-image previews.
- **Vellum / Vellum 2 / Vellum 3** (14.6:1, 10.6:1 and 6.9:1 on ground): primary text, secondary text, and least-emphasis text such as notes and captions. All three are body-legible. Plain rules are vellum at 12% alpha, and decklist row dividers drop to 5%.
- **Lab** (lab-paper, lab-surface, lab-ink 1–3, lab-teal): the Lab's plain light theme. It is never mixed into Archive pages.

### Named Rules
**The Gold Is Linework Rule.** Gold draws frames, rules, marks and figures, and marks links and short tags. It never sets running text. If a sentence is gold, it is wrong.

**The Identity Tint Rule.** The only colour that varies between decks is the deck's own colour identity, inside its frame. No deck gets an invented brand colour.

## Typography

**Display Font:** Marcellus SC (with Source Serif 4, Georgia fallback)
**Body Font:** Source Serif 4, variable 200–900 (with Georgia, Times New Roman)
**Label/Mono Font:** IBM Plex Mono, used in the Lab only

**Character:** Marcellus SC carries the inscription: deck names and section heads in carved small caps, lightly tracked (0.03–0.05em). Source Serif 4 handles all the reading, with optical sizing on. Figures use lining, tabular numerals. Both faces are self-hosted under the OFL. Plex Mono is inlined as base64 for the Lab.

### Hierarchy
- **Display** (Marcellus 400, 36px, 48px from 760px, 1.08): deck names in the deck head.
- **Page title** (Marcellus 400, 32px, 40px from 760px, 1.12): Home and Compare headings.
- **Headline** (Marcellus 400, 24px, 1.2, 0.05em): section heads, followed by a gold rule that fades out to the right.
- **Title** (Marcellus 400, 20px, 0.04–0.05em): kill-line names, decklist group names, trainer and lab-notes heads. Deck names in roster rows are 22–24px and in Compare rows 21px.
- **Figure** (Source Serif 500, 46px, 54px from 760px, 1, tabular lining): the two kill turns, with a 24px gold "T".
- **Lead** (20px, 1.55): the opening paragraph of a section.
- **Body** (18px, 1.6, max 68ch): all running text.
- **Control** (17px): nav, tabs, buttons, select, table cells, decklist rows (17.5px).
- **Small** (16px) / **Meta** (15px): secondary facts, captions, notes. 15px is the floor.

### Named Rules
**The Fifteen Floor Rule.** Nothing a player reads on a pod page is smaller than 15px. Body is 18px at 1.6.

**The Twenty-Up Rule.** Marcellus SC appears only at 20px and above. Anything smaller is set in Source Serif.

**The Upright Rule.** No italics for anything a player must read. Emphasis is weight 600 in a brighter vellum, or gold for figures.

## Layout

The layout is phone-first, with desktop from 760px. Page content sits in a 1080px column with a 20px gutter on phones. The deck page narrows to 860px and running text caps at 68ch. The header is 56px (64px on desktop) and sticky. On phones, a deck page lets the header scroll away and pins only its section tabs (52px targets, horizontally scrollable, no visible scrollbar). On desktop the tabs pin under the header. Sections space 26px apart, and their scroll margin clears the pinned bars.

Every control is at least 48px tall. Decklist rows are 38px so all 100 cards stay scannable, in one column on phones and two columns from 760px. Compare collapses to labelled stacked rows under 760px, with a sort select in place of header buttons. The mulligan hand grid steps 2 → 4 → 7 columns at 560px and 860px. Kill-turn figures always sit side by side.

## Elevation & Depth

The pod pages are flat. Depth comes from tone (ground → raised → day/night panels), from the double rule, and from a faint top-edge glow on the page. The one shadow belongs to the floating card-image preview, because it genuinely lifts above the page.

### Shadow Vocabulary
- **Card preview lift** (`box-shadow: 0 14px 36px rgba(0, 0, 0, 0.6)`): the hover/tap card-image preview only.
- **Pip ring** (`box-shadow: 0 0 0 1.5px rgba(210,174,102,0.55)`): this is a ring drawn with box-shadow, not elevation.

### Named Rules
**The Rule-Not-Shadow Rule.** Surfaces separate by rules and tone. A shadow means something is floating above the page, and only the card preview floats.

## Shapes

Every corner is square (0px): frames, panels, buttons, selects, segments. The only rounded shapes are the 12px card-image preview, which matches a real card, and the circular mana pips. The signature silhouette is the double rule: a 1px outer rule at gold-55%, a 1px inner rule inset 5px at gold-26% (3px on small seals), and four small gold corner marks (16px, or 10px on seals) that sit 3px outside the corners. Diamonds recur as the ornament's centre, the logo's heart and the night-panel bullets.

## Components

### Frame (signature)
A gold double-rule frame whose field is tinted by the deck's colours. It is one form at three scales:
- **Deck head** (26/22px padding, 34/40px from 760px): name, ornament rule, commander, pips and identity, facts separated by gold middots.
- **Home seal** (52×64px): a tinted frame at 55% strength holding the deck's pips.
- **Logo and favicon** (`GauntletMark`, `favicon.svg`): a double-framed volume with a five-colour field and a gold diamond.

Untinted frames hold the kill-turn figures and the mulligan trainer.

**Motion:** on arrival, the deck head's four corner marks settle 5px inward from 20% opacity (600ms, cubic-bezier(0.16, 1, 0.3, 1)). This is the world's one authored motion. `prefers-reduced-motion` removes it. Elsewhere, only 200ms colour/background state transitions run.

### Day and Night Panels
- **Day** ("How it wins"): the warm vellum panel with a single gold-26% rule. Kill lines inside it are divided by vellum hairlines, each with a 20px Marcellus name, an optional gold "main line" marker beside the name, and a clock line.
- **Night** ("How to beat it"): an indigo gradient panel with a lavender double rule (inset 5px). The section-head rule turns lavender, and bullets become small rotated lavender diamonds.

### Buttons
- **Shape:** square (0px), at least 48px tall, 18px side padding, 17px Source Serif.
- **Default:** transparent with a gold-55% border and vellum text.
- **Primary:** gold at 20% fill, weight 600.
- **Hover:** gold at 10% fill (hover-capable devices only). **Focus:** 2px gold outline, 3px offset.

### Segmented control
A gold-55% bordered group of 48px buttons divided by gold-26% rules. The pressed segment gets a gold-16% fill, vellum text and weight 600.

### Navigation
- **Header:** brand mark and wordmark (17px/600) on the left, Decks / Compare on the right. Links are 17px vellum-2. The current link turns vellum with a 2px gold underline.
- **Section tabs:** the same treatment at 52px targets, with the current tab at weight 600. The focus outline is inset.

### Mana Pips
13px dots (16px large, 9px in seals) with a 1.5px gold ring and 5px gaps. Each has an aria-label naming the colours. Fills use the pip palette, not the tint palette.

### Decklist
38px rows at 17.5px. Quantity is a gold figure. Card names that preview on tap carry a dotted gold underline. Group heads are 20px Marcellus with a tabular count. The Game Changer badge is a 15px/600 gold "GC" in a gold-55% box. The mana curve uses gold-gradient bars with 15px counts.

### Compare table
Header sort buttons are 48px, with a chevron mark that turns gold when active. Kill-turn cells are 19px gold/600. Deck names are 21px Marcellus. Hovering a row applies a gold-5% wash.

## Do's and Don'ts

### Do:
- **Do** set every pod-page paragraph in Source Serif 4 at 18px/1.6 in vellum, capped at 68ch.
- **Do** frame a deck's identity with the tinted double-rule frame, built from `Frame` with the deck's pips, and keep it at one of its three scales.
- **Do** make every control at least 48px tall, and keep decklist rows at 38px.
- **Do** put "how it wins" content on the day panel and "how to beat it" content on the night panel.
- **Do** use gold for rules, marks, figures, links and short tags, and vellum for everything read.
- **Do** honour `prefers-reduced-motion` for any new motion. The corner-mark settle should stay the only authored motion.

### Don't:
- **Don't** set anything a player reads below 15px, or Marcellus SC below 20px.
- **Don't** italicise content.
- **Don't** set paragraphs or sentences in gold.
- **Don't** put a kicker or eyebrow label (a small tag line) above a heading. Headings stand alone, followed only by their gold rule.
- **Don't** round frames, panels or controls, and don't add shadows to surfaces.
- **Don't** bring Archive styling into the Lab, or Lab styling (system sans, teal, mono) into pod pages.
- **Don't** give a deck any colour except its own colour identity.

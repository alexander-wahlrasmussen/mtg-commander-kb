---
name: The Pod Gauntlet
description: A shelf of deck boxes, each wrapped in its commander's painting and dyed one colour from it; read on a phone mid-game.
colors:
  ground: "#0b1914"
  raised: "#14241e"
  raised-2: "#1e3029"
  dye: "#29473b"
  dye-2: "#36584b"
  mark: "#58b292"
  tone: "#95e0c3"
  text: "#f2f0e9"
  text-2: "#ccc9c0"
  text-3: "#a9a69e"
  good: "#86d489"
  warn: "#f7c15f"
  bad: "#fa897b"
  chart-blue: "#338ced"
  chart-orange: "#e76624"
  chart-teal: "#00a888"
  chart-amber: "#d28e05"
  chart-pink: "#e24d8b"
  chart-green: "#0aac23"
  chart-violet: "#9887ef"
  chart-coral: "#eb6263"
typography:
  display:
    fontFamily: '"Source Serif 4", Georgia, "Times New Roman", serif'
    fontSize: "38px"
    fontWeight: 750
    lineHeight: 1.02
  page-title:
    fontFamily: '"Source Serif 4", Georgia, "Times New Roman", serif'
    fontSize: "36px"
    fontWeight: 750
    lineHeight: 1.06
  headline:
    fontFamily: '"Source Serif 4", Georgia, "Times New Roman", serif'
    fontSize: "28px"
    fontWeight: 750
    lineHeight: 1.1
  title:
    fontFamily: '"Source Serif 4", Georgia, "Times New Roman", serif'
    fontSize: "21px"
    fontWeight: 700
    lineHeight: 1.25
  figure:
    fontFamily: '"Source Serif 4", Georgia, "Times New Roman", serif'
    fontSize: "58px"
    fontWeight: 750
    lineHeight: 0.86
  lead:
    fontFamily: '"Source Serif 4", Georgia, "Times New Roman", serif'
    fontSize: "21px"
    fontWeight: 400
    lineHeight: 1.5
  body:
    fontFamily: '"Source Serif 4", Georgia, "Times New Roman", serif'
    fontSize: "18px"
    fontWeight: 400
    lineHeight: 1.6
  control:
    fontFamily: 'system-ui, -apple-system, "Segoe UI", Roboto, sans-serif'
    fontSize: "16px"
    fontWeight: 500
    lineHeight: 1
  list:
    fontFamily: 'system-ui, -apple-system, "Segoe UI", Roboto, sans-serif'
    fontSize: "17px"
    fontWeight: 400
    lineHeight: 1.3
  meta:
    fontFamily: 'system-ui, -apple-system, "Segoe UI", Roboto, sans-serif'
    fontSize: "15px"
    fontWeight: 400
    lineHeight: 1.45
  lab-body:
    fontFamily: 'system-ui, -apple-system, "Segoe UI", Roboto, sans-serif'
    fontSize: "15px"
    fontWeight: 400
    lineHeight: 1.5
  lab-small:
    fontFamily: 'system-ui, -apple-system, "Segoe UI", Roboto, sans-serif'
    fontSize: "13px"
    fontWeight: 400
    lineHeight: 1.45
rounded:
  sm: "7px"
  md: "10px"
  pill: "99px"
spacing:
  xs: "4px"
  sm: "8px"
  md: "12px"
  lg: "16px"
  xl: "24px"
  xxl: "32px"
  gutter: "20px"
  tap: "48px"
components:
  deck-box:
    backgroundColor: "{colors.dye}"
    textColor: "{colors.text}"
    rounded: "{rounded.md}"
  deck-box-hover:
    backgroundColor: "{colors.dye-2}"
  deck-head:
    backgroundColor: "{colors.dye}"
    textColor: "{colors.text}"
    typography: "{typography.display}"
  beat-panel:
    backgroundColor: "{colors.dye}"
    textColor: "{colors.text}"
    rounded: "{rounded.md}"
  button:
    backgroundColor: "{colors.raised-2}"
    textColor: "{colors.text}"
    typography: "{typography.control}"
    rounded: "{rounded.sm}"
    height: "{spacing.tap}"
  button-primary:
    backgroundColor: "{colors.text}"
    textColor: "{colors.ground}"
    typography: "{typography.control}"
    rounded: "{rounded.sm}"
    height: "{spacing.tap}"
  gc-badge:
    backgroundColor: "{colors.dye}"
    textColor: "{colors.text}"
    typography: "{typography.meta}"
    rounded: "{rounded.pill}"
  decklist-row:
    textColor: "{colors.text}"
    typography: "{typography.list}"
    height: "38px"
---

# Design System: The Pod Gauntlet

## Overview

**Creative North Star: "The Shelf"**

Every deck is a box on a shelf, wrapped in its commander's painting and dyed one colour taken from the commander. The home page is the shelf. Opening a box dyes the whole interface: header, page, panels, scrollbar and the phone's browser bar. The painting and the dye carry the personality, so everything else stays quiet.

It is read at arm's length, on a phone, in a dim room, in the middle of a game. Legibility comes first and the look gives way to it.

There are two surfaces, set by `data-world` on `<html>`. **Pod pages** (`pod`) are Home, Compare and every deck page. **The Lab** (`lab`) is the owner's bench: same tokens and type, undyed, denser.

**Key Characteristics:**
- The commander's painting is the only picture, and it is always large enough to recognise.
- One dye per deck: a hue and a strength. Every surface tone derives from it, and lightness is fixed but for a small lift on gold.
- Heavy Source Serif 4 for names, titles, turn figures and prose; the system sans for controls, lists and tables.
- Real mana symbols, never coloured dots.
- No gold, frames, ornament, kickers or tracked capitals.
- The Lab shares the same world, undyed and in denser type.

## Colors

Dark, because the room is. The frontmatter hexes are the undyed sage; on a dyed element the same tokens take the deck's hue. The source of truth is `ui/src/theme/tokens.css`, in OKLCH.

### Primary
- **Dye** (dye, dye-2 on hover): box labels, the deck head, the "How to beat it" panel, the band that opens the decklist, each deck's cell on Compare, the selected segment.
- **Mark** (mark): bars and meters. **Tone** (tone): links, the current-tab underline, focus rings.

### Neutral
- **Ground, Raised, Raised 2**: page, panels, hover or selected.
- **Text, Text 2, Text 3**: bone rather than white, about 15:1, 10:1 and 7:1 on the ground.
- **Lines**: bone at 11% for dividers, 24% under headers.

### Status and charts
- **Good, Warn, Bad**: verdicts and states only, always with a word.
- **Chart hues** (chart-*): eight, in fixed order, checked for colour-blind separation on the raised tone. Heatmaps run red to grey to blue.

### Named Rules
**The Dye Rule.** A dye is a hue and a strength, --h and --c. Set data-dye with them on an element and use the derived tokens. Never write a deck's colour as a literal. Surfaces keep a fixed lightness, which is what keeps text readable at every hue. The one exception is --l, which may lift the dye itself from 0.37 to at most 0.43 for a gold commander, because dark gold is only brown.

**The Painting Rule.** Text never sits on a painting. The painting gets its own area and the words sit on the dye beside or below it. Any page that shows art credits the artists.

**The Entity Colour Rule.** In charts a colour belongs to a deck and stays with it when others are added or removed. Eight hues at most, never cycled; further lines stay grey until picked.

## Typography

**Display and prose:** Source Serif 4, variable, self-hosted. **Controls and data:** the system sans.

The serif at 700 to 750, slightly tightened, gives names the weight of print on a box. The same face at 400 sets the reading. Figures are lining and tabular.

### Hierarchy
- **Display** (38px, larger from 760px): the deck's name on its page.
- **Page title** (36px, larger from 760px): Home and Compare.
- **Figure** (58px): the two kill turns, with a smaller, quieter "T".
- **Headline** (28px) and **Title** (19 to 22px): sections, kill lines, card groups.
- **Lead** (21px) and **Body** (18px at 1.6, capped at 66ch): prose.
- **Control** (16px), **List** (17px), **Meta** (15px): the system sans.
- **Lab**: 13 to 16px, headings to 32px.

### Named Rules
**The Fifteen Floor Rule.** Nothing a player reads on a pod page is under 15px, and running prose is 18px or more. The Lab may go to 13px.

**The Upright Rule.** No italics for content. Emphasis is weight, or a brighter text tone.

## Layout

Phone first. Content sits in a 1320px column with a 20px gutter (36px from 760px), and the logo, deck title and body share the same left edge. The shelf goes from full-width rows with the painting on the left (phones) to three columns at 860px and four at 1140px. On a phone the deck head puts the painting on top; on desktop it bleeds off the right edge.

On phones the site header scrolls away on deck pages and only the section tabs stay. Under 980px Compare keeps its table but shows only the deck and its two kill turns, one short dyed row each under a pinned header; sorting by a hidden column shows its value under the deck's name. Lab tables scroll sideways inside themselves; the page never does.

## Elevation & Depth

**The Flat Rule.** Surfaces separate by tone and hairlines. Only the floating card preview casts a shadow.

- **Card preview** is the one floating element, so it has the one deep shadow.

## Shapes

10px corners on boxes, panels and cards; 7px on controls; pills for tags. The Pod Gauntlet mark is four deck boxes around a table, one of them dyed.

## Components

### Deck box (signature)
Painting above (beside, on phones), dye below with name, commander, plan, the two kill turns and mana symbols. The whole box is the link. Hover lifts the dye to dye-2 and scales the painting slightly.

### Deck head
Full-bleed dye with the painting on the right. Name, commander, plan, colours, bracket, Game Changers "n of limit", then the two kill turns with a line saying what they measure.

### How to beat it
The one dyed panel in the body, so the opponent's side is found at a glance.

### How it wins
Two or three ways to win. The first carries the "main line" tag and is the route that wins most often in the lab, not the fastest.

### Meters
A percentage bar is always drawn against 100, never against the leader.

### Buttons and segments
At least 48px tall on pod pages. The primary button is bone on dark and appears once per view. The chosen segment is filled with the dye.

### Decklist
Opens with a full-width band in the deck's dye holding the commander, the controls and the mana curve, so the lower half of the page still belongs to its deck. Then 38px rows in columns by role or type. A card shows on hover, tap (the whole row) or keyboard focus, and a tapped card stays until the next tap or scroll. Rulings come before the list, so nobody scrolls past 100 cards to settle a rule. Game Changers carry a "GC" pill.

### Charts
Hand-drawn SVG. Lines have a crosshair tooltip. More than eight series draw in grey and the reader picks which to colour. On phones, bar labels sit above their bars.

### Motion
One entrance: a deck page's painting uncovers over 700ms as it opens. Everything else is a state change: 200 to 250ms colour, 600ms painting scale. `prefers-reduced-motion` removes them.

## Do's and Don'ts

### Do:
- **Do** build a deck's surfaces from dyeProps(slug, pips), or dyePage while its page is open.
- **Do** pick a new deck's dye from the commander itself (skin, armour, clothes, fire), not from the background, and add it to DYE in podKit.tsx. Matching the commander matters more than differing from other decks. Without one it falls back to its colour identity.
- **Do** put text only in text or text-2 on a dye; text-3 is for the ground and raised tones.
- **Do** keep every pod-page control at least 48px tall and decklist rows at 38px.
- **Do** hot-link art and mana symbols from Scryfall and credit the artist.
- **Do** draw mana codes in rules text as symbols, with mana() from podKit.tsx.
- **Do** say in words what a colour says: verdicts and states carry a label.

### Don't:
- **Don't** put text over a painting or add a gradient to make it fit.
- **Don't** add gold, double rules, corner marks, small capitals or a label above a heading.
- **Don't** set anything a player reads below 15px, or italicise content.
- **Don't** use a deck's dye for a chart series, or a chart hue for a surface.
- **Don't** use emojis or invented glyphs as icons.
- **Don't** show ownership or collection data in the public build.

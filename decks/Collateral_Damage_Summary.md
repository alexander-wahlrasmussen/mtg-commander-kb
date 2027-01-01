# Collateral Damage — The Great Goblin

## Quick Reference

| Field | Value |
|---|---|
| **Commander** | The Great Goblin ({1}{B/R}{B/R}, 3/2 Legendary Creature — Goblin Noble) |
| **Colors** | Rakdos (BR) |
| **Archetype** | Goblin combo — a persist loop off the commander, with a tutor suite and five backup infinites |
| **Pitch** | The Great Goblin deals 2 damage to an opponent whenever a Goblin you control gets a counter. So Murderous Redcap with Metallic Mimic out shoots itself, persists back with a fresh counter and pings again, forever. Eleven tutors find that loop or one of its backups, including the Kiki-Jiki and Dualcaster Mage copy loops. |
| **Bracket** | 4: three fast-mana Game Changers and several two-card infinites (Dualcaster Mage + Twinflame, Kiki-Jiki + Zealous Conscripts, Murderous Redcap + Metallic Mimic and others). No MLD, no extra turns. |
| **Game Changers** | Mana Vault, Chrome Mox, Grim Monolith (3 of 6; fast mana 3 of 3) |
| **Conversion Check** | **16/20 (4/5/3/4)** · audited 2026-12-20 from the list (pre-pod; re-audit after first games) |
| **Kill Window** | Clock: **T7 decap / T7 table** (lab `bps_clock_lab.py --mode goblin_owned_gc`, 2026-12-20) — every line is infinite and kills the whole table at once; 38% of games by T6. |
| **Status** | Promoted 2026-12-20; all bought cards in hand (Kiki-Jiki arrived 2026-12-25). **Short one Imperial Recruiter:** you own 2 and Exile's Return and Replication Crisis use both. Ground truth: `decks/collateral-damage-20261220.txt`. Proposal: `archive/proposals/PROP_Great_Goblin_Collateral_Damage.md`. |

-----

## Commander Rules Text

> **The Great Goblin** {1}{B/R}{B/R} — Legendary Creature — Goblin Noble 3/2
> Whenever you put one or more counters on a Goblin, Orc, or Army you control, The Great Goblin deals 2 damage to target opponent.
> Whenever another Goblin, Orc, or Army you control dies, exile the top card of your library. You may play it until the end of your next turn.

- **The damage trigger is the main kill.** Any loop that keeps putting counters on a Goblin becomes 2 damage per trip.
- **The death trigger is the card engine.** Every Goblin that dies (tokens included) exiles a card you can play, which keeps a sacrifice-heavy deck stocked.
- **The commander is the main line's payoff, not a must-have.** Three of the backup infinites don't need The Great Goblin at all.

-----

## What the Deck Does

Collateral Damage is a Goblin pile that tutors for an infinite combo. Its main line is the commander plus Murderous Redcap plus a source of +1/+1 counters (Metallic Mimic naming Goblin, Thran Vigil or Gev, Scaled Scorch). Redcap's enter trigger shoots itself, persist brings it back with a -1/-1 counter, the counter source adds a +1/+1 counter, and the two cancel, so it can persist again. Each return puts a counter on a Goblin, and The Great Goblin pings an opponent for 2. Eleven tutors (Grim Tutor, Diabolic Intent, Imperial Recruiter, Goblin Matron and more) and three fast-mana Game Changers find and pay for it. While it digs, Goblin tokens, Skullclamp and the commander's death trigger keep cards flowing.

-----

## Kill Lines

**Line 1 — The Great Goblin + Murderous Redcap + a counter source (primary, 42% of kills):** with Metallic Mimic (naming Goblin), Thran Vigil or Gev out, Redcap enters, shoots itself, and persists back. The +1/+1 counter cancels the -1/-1 counter, so it persists again, forever. Every return puts a counter on a Goblin: 2 damage to an opponent each time. No sacrifice outlet needed.

**Line 2 — Goblin Recruiter pile (21%):** Goblin Recruiter stacks Conspicuous Snoop, Torch Courier and Kiki-Jiki on top of the library. Sacrifice a Goblin: The Great Goblin's death trigger exiles Snoop, and you cast it. Snoop casts Torch Courier off the top for haste and borrows Kiki-Jiki's ability while Kiki is the top card, making hasty Snoop copies without end. Sacrifice them to Sling-Gang Lieutenant or Goblin Bombardment. **Doomsday** builds the same pile (6% of kills).

**Line 3 — Dualcaster Mage + Twinflame, Electroduplicate or Heat Shimmer (14%, no commander):** cast the copy spell on a creature, then flash in Dualcaster Mage in response to copy it, targeting Dualcaster. Each new Dualcaster copies the spell again: as many hasty Dualcasters as you like.

**Line 4 — The Great Goblin + Putrid Goblin + a sacrifice outlet + a counter source (14%):** the same persist loop with Putrid Goblin, sacrificed to Skirk Prospector, Goblin Chirurgeon, Sling-Gang Lieutenant, Viscera Seer or Goblin Bombardment.

**Line 5 — Kiki-Jiki + Zealous Conscripts (3%, no commander):** a Conscripts copy untaps Kiki-Jiki, which copies Conscripts again: as many hasty 3/3s as you like.

**Line 6 — Murderous Redcap + a sacrifice outlet + a counter source (no commander):** Redcap's enter trigger aims at an opponent each time instead. Mayhem Devil adds 1 damage per sacrifice to any loop.

-----

## Kill Window

- **Goldfish:** Clock **T7 decap / T7 table** (lab `scripts/bps_clock_lab.py --mode goblin_owned_gc`, 20k trials, on `collateral-damage-20261220.txt`, 2026-12-20). Kill by T5 19%, T6 38%, T7 55%, T8 68%, T10 85%; 3% never in 14 turns. Every line is infinite, so decap equals table.
- **Not modelled:** fair combat damage from the Goblins (which sells it short), colours, and Chrome Mox's imprint cost (counted as a free rock, which flatters it).
- **Through interaction:** commander killed once → T8, the kill answered once → T9, a wipe on T6 → T9 (`resilience_lab.py`, 2026-12-06, on the tuned list before the Game Changers went in). Against the measured pod: about 81% (`magda_meta_lab.py --pod`, 2026-12-06).

-----

## Conversion Check — 16/20 (audited 2026-12-20)

Scored from the list per `reference/REF_The_Conversion_Check.md`. Four judged axes; the clock is measured. Pre-pod — re-audit after first games.

| Axis | Score | Rationale |
|---|---|---|
| **Core Loop** | **4/5** | A clear Goblin-sacrifice identity: about 20 Goblins and outlets feed the commander's two triggers. Off 5 because the combo pieces are a set of separate lines more than one repeating engine. |
| **Kill Reliability** | **5/5** | Six infinite lines (three without the commander), eleven tutors to find them, and each line kills the table the turn it's assembled. |
| **Durability** | **3/5** | Commander-independent lines and the death-trigger card flow help, but a wipe costs about two turns in the lab and the creature-based combos are fragile to removal. |
| **Interaction** | **4/5** | 13 pieces, mostly instants: Fatal Push, Long Goodbye, Fire Covenant, Abrade, Pyroblast, the redirects (Imp's Mischief, Ricochet Trap, Untimely Malfunction) and Tibalt's Trickery. Off 5 because it has little for enchantments and leans on the stack. |

**Reading:** solid foundation; Durability is the lowest axis.

-----

## Durability

A board wipe hurts: the combos are creatures, and the lab puts a T6 wipe at about two turns of delay (T7 → T9). But the deck isn't commander-dependent. Dualcaster Mage, Kiki-Jiki + Zealous Conscripts and Redcap + an outlet win without The Great Goblin, and Lively Dirge and Undying Evil bring pieces back. The commander costs 3, so recasting it is cheap.

-----

## Interaction Package

**13 pieces total.** Removal: 6 — Fatal Push, Long Goodbye, Fire Covenant, Abrade, Goblin Cratermaker, Boggart Trawler (graveyard). Counters and redirects: 5 — Pyroblast, Tibalt's Trickery, Imp's Mischief, Ricochet Trap, Untimely Malfunction. Protection: 2 — Undying Evil, Flare of Duplication (copies a key spell). Instant speed: 11 of 13.

-----

## Known Weaknesses

- **Finding-gated.** The deck needs to tutor for two or three pieces; a slow hand with no tutor stalls until T8 or later.
- **Graveyard hate.** Rest in Peace exiles anything that would go to a graveyard, which stops persist from returning Redcap and Putrid Goblin, which kills Lines 1, 4 and 6.
- **Wipes cost about two turns.**
- **Imperial Recruiter is short a copy.** Until a third is bought or proxied, one of this deck, Exile's Return and Replication Crisis plays without it.

-----

## Don't-Miss Rulings

- **Persist only returns a creature with no -1/-1 counter on it.** The loop works because the +1/+1 counter and the -1/-1 counter cancel as soon as they're both on Redcap, leaving no counters.
- **Entering with counters counts as putting counters on it.** Redcap entering with Metallic Mimic's +1/+1 counter, or persist's -1/-1 counter, triggers The Great Goblin.
- **Murderous Redcap deals damage equal to its power when the trigger resolves.** With the Mimic counter it's a 3/3 dealing 3 to itself, which is lethal; on later loops it's 2/2 and deals 2.
- **Metallic Mimic must name Goblin as it enters.** It only affects creatures that enter after it.
- **Conspicuous Snoop has the top card's activated abilities only while that card is on top.** Keep Kiki-Jiki on top; casting Torch Courier off the top must come first.
- **Dualcaster Mage must be flashed in while the copy spell is still on the stack.** A token copy's trigger then copies the original spell again.
- **Chrome Mox needs a nonland, nonartifact card from hand to make coloured mana.**

-----

## Decklist (100 cards)

### Commander (1)
- The Great Goblin

### Combo — Persist Loop (5)
- Murderous Redcap
- Putrid Goblin
- Metallic Mimic
- Thran Vigil
- Gev, Scaled Scorch

### Combo — Copy Loops (6)
- Dualcaster Mage
- Twinflame
- Electroduplicate
- Heat Shimmer
- Kiki-Jiki, Mirror Breaker
- Zealous Conscripts

### Combo — Goblin Pile (4)
- Goblin Recruiter
- Conspicuous Snoop
- Torch Courier
- Doomsday

### Sacrifice Outlets & Payoffs (6)
- Goblin Bombardment
- Goblin Chirurgeon
- Mayhem Devil
- Skirk Prospector
- Sling-Gang Lieutenant
- Viscera Seer

### Tutors (11)
- Grim Tutor
- Diabolic Intent
- Wishclaw Talisman
- Imperial Recruiter
- Goblin Matron
- Boggart Harbinger
- Moggcatcher
- Mausoleum Secrets
- Lively Dirge
- Shred Memory
- Dimir Machinations

### Goblin Bodies (5)
- _____ Goblin
- Goblin Instigator
- Goblin Warchief
- Mogg Fanatic
- Mogg War Marshal

### Card Advantage (4)
- Braids, Arisen Nightmare
- Deadly Dispute
- Gorbag of Minas Morgul
- Skullclamp

### Mana (14)
- Mana Vault *(GC)*
- Chrome Mox *(GC)*
- Grim Monolith *(GC)*
- Sol Ring
- Arcane Signet
- Rakdos Signet
- Talisman of Indulgence
- S.H.I.E.L.D. Spy Satellite
- Springleaf Drum
- Dark Ritual
- Brightstone Ritual
- Battle Hymn
- Infernal Plunge
- Songs of the Damned

### Interaction (13)
- Abrade
- Boggart Trawler
- Fatal Push
- Fire Covenant
- Flare of Duplication
- Goblin Cratermaker
- Imp's Mischief
- Long Goodbye
- Pyroblast
- Ricochet Trap
- Tibalt's Trickery
- Undying Evil
- Untimely Malfunction

### Lands (31)
- 11 Mountain
- 10 Swamp
- Blackcleave Cliffs
- Command Tower
- Dragonskull Summit
- Exotic Orchard
- Foreboding Ruins
- Graven Cairns
- Peat Bog
- Shadowblood Ridge
- Sulfurous Springs
- Tainted Peak

-----

## Piloting Notes (for borrowers)

- **Keep:** 2+ lands and either a tutor or two pieces of one line. The Great Goblin on T3 is the normal start.
- **Lead with a line that doesn't need the commander** (Dualcaster, Kiki + Conscripts, Redcap + outlet) when the table has removal up. Save commander lines for when it has survived a turn cycle.
- **Hold Goblin Recruiter** for the turn it wins, and keep Kiki-Jiki in the library for the Snoop pile.
- **S.H.I.E.L.D. Spy Satellite** is a reskin of Fellwar Stone: the physical card is Fellwar Stone.

-----

## Changelog

- **2026-12-20:** Promoted to the active roster as **Collateral Damage**. The list is the considering list great-goblin-owned-gc-20261206 unchanged, saved as `collateral-damage-20261220.txt`. Clock re-run on the new file: T7 / T7.
- **2026-12-06:** Owned Game Changers in: +Mana Vault, +Chrome Mox, +Grim Monolith; −Conqueror's Flail, −Goldhound, −Thrum of the Vestige. Red Elemental Blast swapped for the owned Pyroblast (Gold Standard keeps the only REB). 80% → 81% against the pod; median still T7.
- **2026-11-28:** Tuned from Budget Pub Stomper's $100 list (YouTube `f3B-1IG10sI`) with 12 lab-tested swaps. See `analysis/BPS_Alternatives_vs_Magda_2026-11-28.md`.

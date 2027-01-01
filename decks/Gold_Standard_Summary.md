# Gold Standard — Magda, Brazen Outlaw

## Quick Reference

| Field | Value |
|---|---|
| **Commander** | Magda, Brazen Outlaw ({1}{R}, 2/1 Legendary Creature — Dwarf Berserker) |
| **Colors** | Mono-red (R) |
| **Archetype** | Treasure-loop combo — Dwarves tap for Treasure, five Treasures fetch the loop, a one-card artifact finish |
| **Pitch** | Magda makes a Treasure every time one of your Dwarves becomes tapped, and five Treasures fetch any artifact. The deck fetches Clock of Omens to loop an artifact Dwarf for endless Treasures, then Grinding Station turns those Treasures into milling every opponent's library away. |
| **Bracket** | 4. Its cards meet Bracket 3's limits (0 Game Changers, no two-card combos; every infinite needs Magda plus two cards), but at a T5 median it is too fast for a Bracket 3 table. No MLD, no extra turns. |
| **Game Changers** | None (0 of 6; fast mana 0 of 3) |
| **Conversion Check** | **16/20 (5/4/3/4)** · audited 2026-12-20 from the list (pre-pod; re-audit after first games) |
| **Kill Window** | Clock: **T5 decap / T5 table** (lab `hob_clock_lab.py --mode magda_hybrid_zhu`, 2026-12-21) — the loop kills the whole table at once; 51% of games by T5, 78% by T6. |
| **Status** | Promoted 2026-12-20; 100% owned (Magda, Brazen Outlaw arrived 2026-12-25). Ground truth: `decks/gold-standard-20261220-223731.txt`. Proposal: `archive/proposals/PROP_Magda_Gold_Standard.md`. |

-----

## Commander Rules Text

> **Magda, Brazen Outlaw** {1}{R} — Legendary Creature — Dwarf Berserker 2/1
> Other Dwarves you control get +1/+0.
> Whenever a Dwarf you control becomes tapped, create a Treasure token.
> Sacrifice five Treasures: Search your library for an artifact or Dragon card, put that card onto the battlefield, then shuffle.

- **The Treasure trigger is the engine.** Attacking, crewing a Vehicle, Springleaf Drum, Holdout Settlement and Survivors' Encampment all tap Dwarves, and Magda is a Dwarf herself.
- **The fetch is the tutor.** It puts the card straight onto the battlefield and has no timing restriction, so it works after combat and at instant speed.
- **Magda is the combo linchpin.** Every infinite line needs her on the battlefield. She costs 2, so recasting her is cheap.

-----

## What the Deck Does

The deck turns tapping into Treasure. About 25 Dwarves, artifact Dwarves and changelings get tapped by Vehicles, Springleaf Drum and the creature-tap lands, and Magda makes a Treasure each time. At five Treasures Magda fetches **Clock of Omens**. Clock taps an artifact Dwarf plus a Treasure to untap the Dwarf, and the tap makes a new Treasure, so the loop never runs dry: it produces as many tapped Treasures as you like, which means as many Magda fetches as you like. The usual finish is one more fetch: **Grinding Station** untaps whenever an artifact enters, so every new Treasure lets it sacrifice an artifact and mill three, and it mills every opponent's library out. Xorn and Skarrgan Hellkite (through Maskwood Nexus) and the Battered Golem loop are backups for a table where milling won't work.

-----

## Kill Lines

**Line 1 — Clock of Omens loop + Grinding Station (primary, 98% of kills):** Magda + Clock of Omens + any artifact Dwarf (Universal Automaton, Adaptive Automaton or Metallic Mimic naming Dwarf, a changeling artifact, or Magda made an artifact by Liquimetal Coating or Liquimetal Torque). Tap the Dwarf and a Treasure for Clock to untap the Dwarf; Magda makes a Treasure each time. With endless Treasures, fetch Grinding Station: each new Treasure untaps it, so it mills three per artifact until every library is empty. **Single points:** Magda and Clock of Omens (Sculpting Steel can copy Clock).

**Line 2 — Maskwood Nexus → Xorn → Skarrgan Hellkite (backup for when milling fails):** With the loop running, fetch Maskwood Nexus. Every creature card you own is now every creature type, so Magda's "artifact or Dragon" fetch can grab Xorn and Skarrgan Hellkite as Dragons. Xorn adds an extra Treasure to each Treasure you make, so the loop now makes mana as well as Treasures. Hellkite needs a +1/+1 counter from riot, then {3}{R} deals 2 damage at a time to any target, so the spare mana pings the table to death.

**Line 3 — Battered Golem + Maskwood Nexus + a Vehicle (2% of kills):** Battered Golem untaps whenever an artifact enters and is a Dwarf under Nexus. Crew a Vehicle with it, Magda makes a Treasure, the Treasure untaps it, repeat. Same endless Treasures without Clock of Omens.

**Line 4 — Magda, the Hoardmaster (grind backup):** sacrifice three Treasures for a 4/4 flying, hasty Scorpion Dragon, at sorcery speed. With the loop running, that's as many hasty fliers as you want. With no loop, it turns a pile of Treasure into a clock.

-----

## Kill Window

- **Goldfish:** Clock **T5 decap / T5 table** (lab `scripts/hob_clock_lab.py --mode magda_hybrid_zhu`, 200k trials, on `gold-standard-20261220-223731.txt`, 2026-12-21). Kill by T4 18%, T5 51%, T6 78%, T7 93%, T8 98%; 0% never in 14 turns. Every kill is infinite, so decap equals table.
- **Fetching after combat (lab 2026-11-30, `--mode video_levers`):** attacking Dwarves tap for Treasure, so a second fetch in main phase 2 adds about 9 points by T5 on the pre-Zhulodok list. That's a piloting habit, not a card.
- **Not modelled:** colours (mono-red, so near-free), blockers, and opposing removal. Milling counts as an immediate kill, but in a real game the mill wins when each opponent next draws.
- **Through interaction:** commander killed once → T6, the kill answered once → T7 (`resilience_lab.py`, 2026-12-06, on the pre-rename hybrid list). Against the measured pod: about 98% (`magda_meta_lab.py --pod`, 2026-12-05). #1 of the roster at every table modelled.

-----

## Conversion Check — 16/20 (audited 2026-12-20)

Scored from the list per `reference/REF_The_Conversion_Check.md`. Four judged axes; the clock is measured. Pre-pod — re-audit after first games.

| Axis | Score | Rationale |
|---|---|---|
| **Core Loop** | **5/5** | The loop is the deck: about 15 Dwarves, 11 artifact Dwarves or type-setters, 7 Vehicles and tappers, plus the creature-tap lands all feed one engine (tap a Dwarf → Treasure → fetch). |
| **Kill Reliability** | **4/5** | Three infinite lines and a Treasure-to-dragon grind backup, online in one turn from five Treasures. Held off 5 because every line runs through Magda. |
| **Durability** | **3/5** | Magda costs 2 and recasts quickly (commander killed once costs about one turn in the lab), and wipes cost little because the deck rebuilds from cheap Dwarves. But the engine is all creatures and artifacts, and it has no recursion beyond Buried Ruin and Goblin Engineer. |
| **Interaction** | **4/5** | 16 pieces, almost all instants: burn and creature removal, artifact removal, Red Elemental Blast, the redirects (Ricochet Trap, Return the Favor) and Pithing Needle. Off 5 because it has only one counterspell, and only Wild Magic Surge answers an enchantment. |

**Reading:** solid foundation; Durability is the lowest axis because the deck is Magda-gated.

-----

## Durability

A board wipe costs Gold Standard less than it costs most decks: Magda and the Dwarves cost 1–2 each, the Vehicles survive creature wipes, and in `resilience_lab.py` a wipe on T6 leaves the median kill turn unchanged. The real weak point is Magda herself. With her gone there is no Treasure engine and no fetch, so the deck recasts her (2 more each time) and rebuilds. Losing Clock of Omens to artifact removal moves the deck to Sculpting Steel or the Battered Golem line, and Buried Ruin or Goblin Engineer can bring Clock back.

-----

## Interaction Package

**16 pieces total.** Burn / creature removal: 9 — Lightning Bolt, Galvanic Blast, Abrade, Thunderclap, Pyrokinesis, Stoke the Flames, Bottle-Cap Blast, Pyrite Spellbomb, Zoyowa's Justice. Artifact removal: Mogg Salvage (and Abrade's other mode). Any permanent: Wild Magic Surge. Counter / redirect: 4 — Red Elemental Blast, Ricochet Trap, Return the Favor, Redirect Lightning (moves removal off Magda or Clock of Omens). Static: Pithing Needle. Instant speed: 14 of 16.

-----

## Known Weaknesses

- **Magda-gated.** Every infinite needs her. Kill her in response to the fetch and the turn is over.
- **Mill is not instant.** Grinding Station wins when opponents next draw, so a shuffle effect (an Eldrazi titan) or a win on their turn can beat it. That's why the Hellkite line is in the deck.
- **Artifact hate.** Collector Ouphe and Stony Silence shut off artifacts' activated abilities, which stops Clock of Omens, Grinding Station and Treasure mana at once (Magda's own fetch still works).
- **It's a cEDH-speed deck in a pod that tops out around T7–8.** Tell the pod before it lands.

-----

## Don't-Miss Rulings

- **Magda triggers on "becomes tapped", not on tapping for mana.** A Dwarf that's already tapped doesn't trigger again, and Magda doesn't tap Dwarves herself; you need an attack, a crew cost or a tap outlet (official ruling).
- **The Treasures from the loop are tapped only if the effect says so.** Magda's Treasures enter untapped, which is what lets Clock of Omens keep using one each time round.
- **Clock of Omens taps two untapped artifacts.** One is the artifact Dwarf (that tap is the trigger), the other can be any untapped artifact, including a Treasure.
- **Maskwood Nexus works on cards in your library.** "Creature cards you own that aren't on the battlefield" are every creature type, so Xorn and Skarrgan Hellkite are Dragons to Magda's fetch.
- **Skarrgan Hellkite's ping needs a +1/+1 counter.** Choose the counter for riot, not haste, or the activated ability is off.
- **Grinding Station needs an artifact to sacrifice each time.** Each Treasure both untaps it (by entering) and pays for the next activation.
- **Fetch after combat.** Attacking taps your Dwarves, so each attacker pays a Treasure. If combat gets you to five, fetch the missing piece in main phase 2.

-----

## Decklist (100 cards)

### Commander (1)
- Magda, Brazen Outlaw

### Dwarves (16)
- Axgard Cavalry
- Bloodfire Dwarf
- Dwarven Armorer
- Dwarven Bloodboiler
- Dwarven Grunt
- Dwarven Scorcher
- Dwarven Trader
- Enslaved Dwarf
- Gimli of the Glittering Caves
- Glóin, Dwarf Emissary
- Liberated Dwarf
- Magda, the Hoardmaster
- Plundering Barbarian
- Spark Mage
- Dori, Bearer of Friends
- Óin the Brave

### Artifact Dwarves & Type-Setters (11)
- Universal Automaton
- Adaptive Automaton
- Barkform Harvester
- Bloodline Pretender
- Firdoch Core
- Liquimetal Coating
- Liquimetal Torque
- Metallic Mimic
- Mirror of the Forebears
- Proteus Machine
- Three Tree Mascot

### Combo — Loop & Finishers (8)
- Clock of Omens
- Grinding Station
- Maskwood Nexus
- Battered Golem
- Sculpting Steel
- Xorn
- Skarrgan Hellkite
- Ancient Copper Dragon

### Vehicles & Tap Outlets (7)
- Clown Car
- Dermotaxi
- Flywheel Racer
- High-Speed Hoverbike
- Lifecraft Engine
- Smuggler's Copter
- Springleaf Drum

### Mana & Treasure (6)
- Sol Ring
- Arcane Signet
- Simian Spirit Guide
- Rite of Flame
- Strike It Rich
- Great Train Heist

### Tutors, Card Flow & Utility (4)
- Goblin Engineer
- Reckless Handling
- Reckless Impulse
- Gogo, Mysterious Mime

### Interaction (16)
- Abrade
- Bottle-Cap Blast
- Galvanic Blast
- Lightning Bolt
- Mogg Salvage
- Pithing Needle
- Pyrite Spellbomb
- Pyrokinesis
- Red Elemental Blast
- Redirect Lightning
- Return the Favor
- Ricochet Trap
- Stoke the Flames
- Thunderclap
- Wild Magic Surge
- Zoyowa's Justice

### Lands (31)
- 24 Mountain
- Barbarian Ring
- Buried Ruin
- Holdout Settlement
- Mutavault
- Survivors' Encampment
- Treasure Vault
- Urza's Saga

-----

## Piloting Notes (for borrowers)

- **Keep:** 2+ lands and a Dwarf or artifact Dwarf, ideally with a tapper (a Vehicle or Springleaf Drum). Ship one-landers, even strong ones.
- **Typical game:** Magda on T2, Vehicles and artifact bodies on T3–T4, sacrifice five Treasures for Clock of Omens on T5–T6.
- **Don't go off in your main phase if you can wait.** Hold the assembled loop and win at instant speed: at an opponent's end step, or in response to removal on Magda or someone else's win. Keep a spare five Treasures to replace an answered piece.
- **High-Speed Hoverbike has flash.** At an opponent's end step, flash it in and crew it with untapped Dwarves: that's an extra Treasure per crewing Dwarf before your untap.
- **Learn the Hellkite line** for a table where milling fails.

-----

## Changelog

- **2026-12-21:** Clock restated as T5 / T5; no card changed. The T6 / T6 figure came from a 20k-trial run that landed on the 50% line at T5; 200k trials give 51% by T5.
- **2026-12-20 (later):** −Storm-Kiln Artist −Professional Face-Breaker −1 Mountain, +Óin the Brave +Dori, Bearer of Friends +Ancient Copper Dragon. Neither missing card could be found; Óin and Dori are cheaper Dwarves to tap for Magda, and Ancient Copper Dragon is a Magda-fetchable Dragon added for fun. Clock held T6 / T6 (50% by T5, was 49%). The lab doesn't model Storm-Kiln's magecraft Treasures or Face-Breaker's card flow, so the swap is probably a small real downgrade; swap them back if they turn up. List: `gold-standard-20261220-223731.txt`.
- **2026-12-20:** −Flare of Duplication +Redirect Lightning (only one physical Flare; it stays in Collateral Damage). Redirect Lightning protects Magda and Clock of Omens. Clock held T6 / T6; P(disrupt the pod combo) on T6 72% → 74%. List: `gold-standard-20261220-212549.txt`.
- **2026-12-20:** Promoted to the active roster as **Gold Standard** (working name "Dwarven Hoard"). The list is the considering list dwarven-hoard-magda-hybrid-zhu-20261205 unchanged, saved as `gold-standard-20261220.txt`. Clock re-run on the new file: T6 / T6, unchanged.
- **2026-12-05:** The Eldrazi Zhulodok rebuild took Roaming Throne, Inventors' Fair and Blast Zone; replaced by the owned Storm-Kiln Artist, Treasure Vault and a Mountain. Clock T5 → T6 median (52% → 49% by T5).
- **2026-11-28:** Hybrid list picked: Budget Pub Stomper's $100 Magda shell plus a turbo speed package. See `analysis/Magda_External_Budget_Eval_2026-11-28.md`.

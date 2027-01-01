# The Dark Lord's Army — Sauron, the Dark Lord

## Quick Reference

| Field | Value |
|---|---|
| **Commander** | Sauron, the Dark Lord ({3}{U}{B}{R}, 7/6 Legendary Creature — Avatar Horror) |
| **Colors** | Grixis (UBR) |
| **Archetype** | Ring-tempt combat — an evasive Orc Army and nine Nazgûl |
| **Pitch** | Every spell your opponents cast grows your Orc Army. When the Army connects, the Ring tempts you, and Sauron trades the cards left in your hand for four new ones. The nine Nazgûl grow with every tempt, so the deck keeps hitting harder while it keeps drawing. |
| **Bracket** | 4 (6 of 6 Game Changers, none of them fast mana). No combos, no MLD, no extra turns. |
| **Game Changers** | Cyclonic Rift, Demonic Tutor, Fierce Guardianship, Jeska's Will, Mana Drain, Orcish Bowmasters (6 of 6; fast mana 0 of 3) |
| **Conversion Check** | **18/20 (5/4/4/5)** · audited 2026-12-21 from the list (re-audit after first games) |
| **Kill Window** | Clock: **T7 decap / T9 table** without blockers, like every lab here (lab 2026-12-22, `dla_ring_lab.py --mode clock`). Against normal blockers: T8 / T10, with T9 right on the line (50%). |
| **Status** | Rebuilt 2026-12-21 from owned cards, €0; assembled; Izzet Signet replaced by Coldsteel Heart 2026-12-22. Ground truth: `decks/the-dark-lords-army-20261222.txt`. |

-----

## Commander Rules Text

> **Sauron, the Dark Lord** {3}{U}{B}{R} — Legendary Creature — Avatar Horror 7/6
> Ward—Sacrifice a legendary artifact or legendary creature.
> Whenever an opponent casts a spell, amass Orcs 1.
> Whenever an Army you control deals combat damage to a player, the Ring tempts you.
> Whenever the Ring tempts you, you may discard your hand. If you do, draw four cards.

- **Amass** is the free part: three opponents casting spells grow the Army before your next turn.
- **The Army trigger** is why evasion matters. An Army that connects is a tempt.
- **The draw-four** triggers on every tempt, wherever it comes from. With Sauron out, a Nazgûl reads "three mana: draw four".
- He is the engine, not a combo piece. The Nazgûl, Call of the Ring and the smaller Army makers work without him, more slowly.

-----

## What the Deck Does

The Dark Lord's Army turns Ring temptations into cards and board size. Sauron grows an Orc Army whenever an opponent casts a spell; Brotherhood Regalia, Minas Morgul and the utility lands make it hard to block; and each time it connects, the Ring tempts you. Every tempt lets you discard your hand and draw four, and puts a +1/+1 counter on every Wraith. You empty your hand first, attack, then spend the four new cards after combat. Discarded cards aren't wasted: Archfiend of Ifnir shrinks opposing creatures, Monument to Endurance drains and makes Treasure, and Wonder gives the whole team flying from the graveyard. With Sauron out, the lab sees about two tempts and three spells per turn.

-----

## Kill Lines

**Line 1 — The Army connects (primary):** Sauron plus an Army plus one source of evasion: Brotherhood Regalia, Minas Morgul, Rogue's Passage, The Black Gate, Shizo (once the Army is the Ring-bearer), or trample from Orcish Siegemaster. It kills one opponent, then the next. Berserkers' Onslaught makes each attack hit twice, so it also tempts twice. About three quarters of the deck's damage is combat (lab). **Single point:** Sauron, for the draw-four.

**Line 2 — The Nazgûl swarm (works without Sauron):** every tempt puts a counter on every Wraith once per Nazgûl you control, so three Nazgûl each grow by three. They enter with a tempt of their own, and Call of the Ring tempts every upkeep. Wonder in the graveyard gives them flying if you control an Island. This is the plan when Sauron is countered.

**Line 3 — All Will Be One:** each time you put counters on a creature, it deals that much damage. A tempt with four Nazgûl is sixteen damage, and every amass adds more. It needs no attack, so it finishes players behind a wall of blockers.

**Line 4 — Three at a time:** once the Ring has tempted you four times, each hit from the Ring-bearer costs every opponent 3 life. Monument to Endurance does the same once per turn when you discard. Sheoldred adds 2 for each card an opponent draws.

-----

## Kill Window

- **Goldfish:** Clock **T7 decap / T9 table** without blockers (lab 2026-12-22, `scripts/dla_ring_lab.py --mode clock`, 40k trials). First opponent dead by T7 68%, T8 89%; table by T8 36%, T9 73%, T10 90%. This is the figure to compare with other decks.
- **Against normal blockers: T8 / T10** (same lab and run). First opponent dead by T7 44%, T8 72%, T9 88%; table by T9 50%, T10 75%, T12 94%. T9 is right on the line, so expect the table to die on T9 or T10.
- **Through interaction** (with blockers, `dla_ring_lab.py` and `dla_resilience_lab.py`, 2026-12-22): first Sauron countered → T9 / T11. Board wipe on T6 → T9 / T11. A mixed pod (some counterspells, removal, one possible wipe, 2 mana held up) → table dead by T12 in about 65% of games.
- **Against a T6–7 combo player:** kills them in time in about 39–45% of games while holding up 2 mana, so plan to counter that deck, not outrun it.
- **Against the pod combo model** (no blockers, like every deck's row): P(win) 64%, #4 of 20, up from 24% (`pod_gauntlet.py`, 2026-12-22).
- **Assumes** opponents cast 6 spells and draw 4 cards per turn cycle. A slow table (3 and 3) changes little: T8 / T10, with the table dead by T9 in 41% of games instead of 50%. The lab does not count damage you take.

-----

## Conversion Check — 18/20 (audited 2026-12-21)

Scored from the list per `reference/REF_The_Conversion_Check.md`. Four judged axes; the clock is measured. The previous list scored 19/20.

| Axis | Score | Rationale |
|---|---|---|
| **Core Loop** | **5/5** | Evasion → connect → tempt → draw four → recast. More than 25 cards serve it, and a tempt is available from 9 Nazgûl, Call of the Ring, Uruk-hai Berserker and four other cards, not only from Sauron. |
| **Kill Reliability** | **4/5** | The Army, the Nazgûl and All Will Be One are separate threats, and the table never survives past T14 in the lab. Off 5 because three quarters of the damage is combat, so a fog or a lock on attacking stops most of it. |
| **Durability** | **4/5** | The Army comes back on the next opposing spell, and the draw-four refills the hand after a wipe. Off 5 because the reanimation package is gone: Agadeem's Awakening is the only way to get creatures back, and a countered Sauron costs about a turn. |
| **Interaction** | **5/5** | 17 pieces, 13 at instant speed, four of them free with Sauron out or off-turn. Covers spells, creatures, enchantments and any permanent. |

**Reading:** Elite. The limits are combat reliance and how much runs through Sauron.

-----

## Durability

A wipe takes the Army and the Nazgûl, but not the engine: Sauron makes a new Army on the next opposing spell, and any tempt draws a fresh four. In the lab, a wipe on T6 moves the clock from T8 / T10 to T9 / T11. A countered or killed Sauron costs about the same; the four rocks that make two or three mana help pay for the recast. The deck is weakest when the Army is removed every single turn: then the table dies by T12 in only about 44% of games.

-----

## Interaction Package

**17 pieces total**, plus Lazotep Plating to protect the board. Counters and redirects: 7 — Counterspell, Mana Drain, Force of Negation, Fierce Guardianship, Swan Song, Saruman's Trickery, Deflecting Swat. Removal: 6 — Go for the Throat, Deadly Rollick, Chaos Warp, Claim the Precious, Feed the Swarm, Fell the Profane. Bounce: Sink into Stupor, Cyclonic Rift. Wipes: Toxic Deluge, Blasphemous Act (and Rift overloaded). Instant speed: 13 of 17. Otawara and Archfiend of Ifnir add a little more.

-----

## Known Weaknesses

- **A countered Sauron.** It costs about a turn, and on turns 4–6 about 6–11% of turns then have nothing to do.
- **Turn 2.** About 17% of turn 2s have no play and no answer to hold up.
- **Anything that stops attacks.** With attacks shut off from T6, the table is dead by T12 in under 10% of games.
- **The draw-four discards held counterspells.** An answer is still in hand after about 30% of turns with Sauron out.
- **Our own wipes hurt.** Toxic Deluge and Blasphemous Act kill the Nazgûl too.
- **Graveyard hate** turns Wonder off. Nothing else needs the graveyard.

-----

## Don't-Miss Rulings

- **Any tempt triggers Sauron, even with no other creature.** The Ring can tempt you when you control no creature, and "whenever the Ring tempts you" still triggers.
- **Empty your hand before you connect.** The draw-four discards whatever is left, so cast what you can first and keep mana for the new cards.
- **Berserkers' Onslaught means two tempts per connection.** The Army deals damage twice, and you draw four between the two hits.
- **Brotherhood Regalia equips for {1} to a legendary creature.** Your Ring-bearer is legendary, so make the Army your Ring-bearer first.
- **Lightning Greaves gives shroud.** You can't target that creature either, so equip Regalia or use Minas Morgul before Greaves.
- **You only have one Army.** Amass Zombies and amass Orcs put counters on the same creature, and it becomes both types.
- **Minas Morgul makes its target a Wraith for good.** The shadow counter stays, so the creature also grows with every Nazgûl trigger. It can only block creatures with shadow.
- **Monument to Endurance has three modes, once each per turn.** Discarding three or more cards gives you all of them; extra discards do nothing.
- **Proft's Eidetic Memory counts cards you drew before it arrived.** But if you haven't drawn a second card by the start of combat, it doesn't trigger.
- **Agadeem's Awakening returns creatures with different mana values.** It can bring back only one Nazgûl.

-----

## Decklist (100 cards)

### Commander (1)
- Sauron, the Dark Lord

### Ring Temptations (12)
- 9 Nazgûl
- Call of the Ring
- Sauron's Ransom
- Uruk-hai Berserker

### Army Builders (4)
- Dreadhorde Invasion
- March from the Black Gate
- Mauhúr, Uruk-hai Captain
- Orcish Bowmasters  *(GC)*

### Evasion & Haste (4)
- Brotherhood Regalia
- Lightning Greaves
- Orcish Siegemaster
- Wonder

### Payoffs & Multipliers (6)
- All Will Be One
- Archfiend of Ifnir
- Berserkers' Onslaught
- Monument to Endurance
- Proft's Eidetic Memory
- Sheoldred, the Apocalypse

### Card Flow (3)
- Black Market Connections
- Night's Whisper
- Palantír of Orthanc

### Tutors (2)
- Demonic Tutor  *(GC)*
- Ringsight

### Counterspells & Redirects (7)
- Counterspell
- Deflecting Swat
- Fierce Guardianship  *(GC)*
- Force of Negation
- Mana Drain  *(GC)*
- Saruman's Trickery
- Swan Song

### Removal & Wipes (8)
- Blasphemous Act
- Chaos Warp
- Claim the Precious
- Cyclonic Rift  *(GC)*
- Deadly Rollick
- Feed the Swarm
- Go for the Throat
- Toxic Deluge

### Protection (1)
- Lazotep Plating

### Ramp & Rocks (15)
- Arcane Signet
- Coldsteel Heart
- Dark Ritual
- Dimir Signet
- Fellwar Stone
- Inherited Envelope
- Jeska's Will  *(GC)*
- Lotus Petal
- Prismatic Lens
- Relic of Sauron
- Sol Ring
- Talisman of Dominance
- Thought Vessel
- Thran Dynamo
- Worn Powerstone

### Lands (37)
- Agadeem's Awakening
- Barad-dûr
- Blood Crypt
- Bloodstained Mire
- Command Tower
- Crumbling Necropolis
- Dragonskull Summit
- Drowned Catacomb
- Exotic Orchard
- Fabled Passage
- Fell the Profane // Fell Mire
- Haunted Ridge
- 3 Island
- Luxury Suite
- Minas Morgul, Dark Fortress
- Morphic Pool
- 2 Mountain
- Otawara, Soaring City
- Polluted Delta
- Rogue's Passage
- Scalding Tarn
- Shipwreck Marsh
- Shizo, Death's Storehouse
- Sink into Stupor // Soporific Springs
- Steam Vents
- Sulfur Falls
- 4 Swamp
- The Black Gate
- Training Center
- Undercity Sewers
- Watery Grave

-----

## Piloting Notes (for borrowers)

**Mulligan.** Looking for **three or four lands, a mana rock, and something to do on turn 3** (a Nazgûl, Call of the Ring, March from the Black Gate). Sauron on turn 5 is the goal; the lab gets there in about 58% of games.

- **Keep:** two or more rocks with lands, even without a payoff. The deck draws plenty once Sauron lands.
- **Toss:** no-land hands, and hands of five-drops with no rock.

**Each turn with Sauron out.**

1. Cast what you can from your hand.
2. Give the Army evasion and attack the player it can kill soonest.
3. When the Ring tempts you, choose whether to discard. If you hold a counterspell you need this turn cycle, keep the hand.
4. Spend the new cards in your second main phase.

**Threats & timing.**

- **Wait for counter backup before casting Sauron** if a blue player has mana up and you aren't under pressure.
- **Hold interaction for the fast combo player.** This deck doesn't win that race on its own.
- **Discard Wonder** as soon as you control an Island. It does its work from the graveyard.

-----

## Changelog

- **2026-12-22 (later):** −Izzet Signet, +Coldsteel Heart. The collection export listed one Izzet Signet too many, and both real copies are in other decks. Name red with Coldsteel Heart unless you are short of another colour. Speed is unchanged within a point; the table clock against blockers sits on the 50% line at T9 and now reads T10. Equipment was tested in the Proft's Eidetic Memory slot (`dla_tune_lab.py`): Shadowspear and Whispersilk Cloak tie it, Mask of Memory is slightly slower. Proft's stays.
- **2026-12-22:** No card changes. Lab figures re-run after a fix to the card index: Demonic Tutor had been simulated as a four-mana creature. The table clock against normal blockers moves from T10 to T9, by about one point; the clock without blockers holds.
- **2026-12-21:** Rebuilt as "The Nine": 32 cards out, 32 in, all owned. Out: the drain, sacrifice and reanimation packages. In: five more Nazgûl, evasion, discard payoffs and more mana. Against normal blockers the clock went from T10 / T12 to T8 / T9. Evidence: `archive/proposals/PROP_Dark_Lords_Army_The_Nine.md`.
- **2026-06-30:** −Sensei's Divining Top, +Dauthi Voidwalker.

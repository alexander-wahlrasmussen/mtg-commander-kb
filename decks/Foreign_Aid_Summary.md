# Foreign Aid — Dack Fayden, Helping Hand

## Quick Reference

| Field | Value |
|---|---|
| **Commander** | Dack Fayden, Helping Hand ({4}{W}{W}, 4/6 Legendary Creature — Human Advisor) |
| **Colors** | Mono-white (W) |
| **Archetype** | Stax into a one-card combo — tax and lock pieces, ramp to six, then one resolved Dack wins |
| **Pitch** | Casting Dack Fayden gives each opponent one of your creatures, but their enter-the-battlefield abilities stay yours, and every creature in the deck either blinks Dack again or sends cards back to you. One resolved Dack chains into Restoration Angel and Felidar Guardian blinking each other forever, and Radiant Solar ventures into the dungeon on every loop until it drains the table. |
| **Bracket** | 4, because Restoration Angel + Felidar Guardian is a two-card infinite. 0 Game Changers. No MLD, no extra turns. |
| **Game Changers** | None (0 of 6; fast mana 0 of 3) |
| **Conversion Check** | **16/20 (4/4/3/5)** · audited 2026-12-20 from the list (pre-pod; re-audit after first games) |
| **Kill Window** | Clock: **T5 decap / T5 table** (lab `bps_clock_lab.py --mode dack`, 2026-12-20) — the chain kills the whole table at once; 66% of games by T5. |
| **Status** | Promoted 2026-12-20; cards bought and in hand. Ground truth: `decks/foreign-aid-20261220.txt`. **Before sleeving:** goldfish the chain by hand for several reveal orders; the rules trace is plausible but not exhaustively verified. Evidence: `analysis/BPS_Second_Deck_Dack_Brago_TBW_2026-12-06.md`. |

-----

## Commander Rules Text

> **Dack Fayden, Helping Hand** {4}{W}{W} — Legendary Creature — Human Advisor 4/6
> When Dack Fayden enters, reveal cards from the top of your library until you reveal X creature cards, where X is the number of opponents you have. Put those creature cards onto the battlefield, then shuffle. They're goaded for the rest of the game. For each of those permanents, choose a different opponent. Each opponent gains control of the permanent for which they were chosen.

- **In a four-player pod, X is 3:** three creatures come off the top, one goes to each opponent, and they're goaded.
- **The trick:** those creatures entered under your control, so their enter-the-battlefield triggers are yours, even though the opponents now control the creatures.
- **Dack is the whole combo.** Every kill line starts with his enter trigger. He's not a value engine; he's the win.

-----

## What the Deck Does

Foreign Aid is a stax deck with a one-card win. Rule of Law, Deafening Silence, Damping Sphere, Thorn of Amethyst, Charitable Levy and Cursed Totem slow everyone else down while 17 rocks ramp to Dack's six mana (five with Pearl Medallion). The deck runs only nine creatures, and every one is a blinker, an exile-until-it-leaves creature or Radiant Solar. So whatever three Dack reveals, each one either blinks Dack again (another reveal), exiles one of the given-away creatures so it comes back to you later, or ventures into the dungeon. The chain ends in a loop that blinks forever: Restoration Angel and Felidar Guardian blink each other, and with Radiant Solar on your side every blink ventures, which drains the table through Lost Mine of Phandelver. Before Dack, the deck spends its turns casting lock pieces and protection for the Dack turn.

-----

## Kill Lines

**Line 1 — Dack resolves → blink chain + Radiant Solar (primary, 90% of kills):** Dack's three creatures enter under your control. Felidar Guardian or Restoration Angel blinks Dack (another three creatures); Flickerwisp, Fiend Hunter, All-Fates Stalker and Werefox Bodyguard exile creatures, which then return under their owner's control: yours. Once Restoration Angel and Felidar Guardian are both on your side, they blink each other forever. With Radiant Solar on your side, every nontoken creature that enters ventures, and each trip through Lost Mine of Phandelver's Dark Pool makes each opponent lose 1 life. **Single point:** Dack must resolve.

**Line 2 — Dack resolves → Abdel Adrian infinite mana → hard-cast Radiant Solar (10% of kills):** if Solar is in hand instead of the library, Abdel Adrian plus a blinker gives infinite mana and tokens. Abdel exiles your rocks until he leaves; each blink returns them untapped and Abdel exiles them again. Tap them for mana each time round, then cast Solar off the infinite mana and loop as above.

**Line 3 — Recast or re-blink Dack (the fallback):** if Dack is countered, he goes back to the command zone and recasts for 8 (T8 in the resilience lab). If his trigger is stopped or the reveals run dry, he stays on the battlefield, and a Restoration Angel or Felidar Guardian drawn later blinks him for a fresh reveal.

-----

## Kill Window

- **Goldfish:** Clock **T5 decap / T5 table** (lab `scripts/bps_clock_lab.py --mode dack`, 20k trials, on `foreign-aid-20261220.txt`, 2026-12-20). Kill by T3 6%, T4 38%, T5 66%, T6 79%, T7 87%, T8 91%; 0% never in 14 turns. The kill is infinite, so decap equals table.
- **The lab counts "Dack resolves" as the kill.** It models the mana (including Lotus Bloom's suspend, Basalt Monolith, Remote Farm and Pearl Medallion), not each reveal order. The trace was checked along several orders but not all.
- **Through interaction:** a counter on Dack → T8 (recast at 8); commander removal and a wipe on T6 don't slow it, because it wins the moment Dack resolves (`resilience_lab.py`, 2026-12-06). Against the measured pod: about 97% (`magda_meta_lab.py --pod`, 2026-12-06). Ties Gold Standard for #1 of the roster.

-----

## Conversion Check — 16/20 (audited 2026-12-20)

Scored from the list per `reference/REF_The_Conversion_Check.md`. Four judged axes; the clock is measured. Pre-pod — re-audit after first games.

| Axis | Score | Rationale |
|---|---|---|
| **Core Loop** | **4/5** | A clear identity: lock the table, ramp, resolve Dack. The nine creatures and 17 rocks all serve it. Off 5 because the loop itself is only the nine creatures, and the deck does nothing else to win. |
| **Kill Reliability** | **4/5** | One cast wins through wipes and commander removal, and the chain has two exits (Solar from the library, or Abdel mana into Solar from hand). Off 5 because both exits need the same single spell to resolve, and the chain is long to route in paper. |
| **Durability** | **3/5** | Nothing on board needs to survive, so wipes and spot removal barely matter. But a counterspell on Dack costs about three turns (recast at 8), a Stifle on his trigger leaves him waiting for a blinker, and the deck has no second plan. |
| **Interaction** | **5/5** | 36 pieces of every kind: 10 lock and tax pieces, 8 cast protections (Mana Tithe, Reprieve, Bilbo's Gambit, Calamity's Wake and more), 10 spot removal, 4 artifact/enchantment removal, 4 wipes. Most are cheap and instant. |

**Reading:** solid foundation; Durability is the lowest axis because the deck is one card deep.

-----

## Durability

Foreign Aid shrugs off most of what hurts other decks. Board wipes and creature removal hit nothing that matters, because the win comes from the command zone the moment Dack resolves. What hurts is a counterspell, which sends Dack back to the command zone for a recast at 8, or a Stifle on his trigger, which leaves him on the battlefield waiting for a blinker. The deck's answer is to make Dack's turn safe: Mandate of Peace in combat (opponents can't cast spells for the rest of the turn), Calamity's Wake (no noncreature spells this turn, and Dack is a creature), and Mana Tithe, Reprieve or Bilbo's Gambit against the counterspell itself.

-----

## Interaction Package

**36 pieces total.** Lock and tax: 10 — Rule of Law, Deafening Silence, Damping Sphere, Thorn of Amethyst, Charitable Levy, Cursed Totem, Pithing Needle, Disruptor Flute, Karn, the Great Creator, Paladin Class. Cast protection: 8 — Mana Tithe, Reprieve, Bilbo's Gambit, Calamity's Wake, Mandate of Peace, Apostle's Blessing, Restoration Magic, Surge of Salvation. Spot removal: 10 — Swords to Plowshares, Path to Exile, Get Lost, March of Otherworldly Light, Soul Partition, Unexpectedly Absent, Unexplained Absence, Grasp of Fate, Touch the Spirit Realm, Warping Wail. Artifact/enchantment removal: 4 — Abolish, Disenchant, Heliod's Intervention, Seal of Cleansing. Wipes: 4 — Day of Judgment, Split Up, Vanquish the Horde, Out of Time.

-----

## Known Weaknesses

- **One card deep.** Counter Dack and the recast costs 8; Stifle his trigger and he needs a blinker to try again. (Removing Dack in response does nothing: the trigger still resolves.)
- **Its own locks bind it too.** Rule of Law and Deafening Silence limit your own spells on the Dack turn; plan the sequence.
- **Demanding to pilot in paper.** The chain is a long sequence of triggers with choices at each reveal. Practise it before a pod night.
- **Two T5 combo decks in one pod.** With Gold Standard on the roster, the pod gets two cEDH-speed decks. Tell them.
- **Watch the bracket list.** Session notes from the 2026-12-14 bracket update say WotC named Dack Fayden, Helping Hand as a possible future ban or Game Changer; that isn't in `REF_Game_Changers_List.md` yet. Check it at each update.

-----

## Don't-Miss Rulings

- **The given-away creatures' enter triggers are yours.** They entered under your control before the opponents gained them, so you choose the targets.
- **"Returns under its owner's control" means yours.** Flickerwisp, Fiend Hunter, All-Fates Stalker, Werefox Bodyguard and Touch the Spirit Realm all bring a creature back to its owner, so exiling a given-away creature steals it back.
- **Restoration Angel only blinks a non-Angel creature you control.** It can blink Dack or Felidar Guardian, not Radiant Solar (an Angel).
- **Felidar Guardian blinks any other permanent you control**, so it can blink a rock for mana or Abdel Adrian.
- **Radiant Solar counts nontoken creatures entering under your control.** Tokens from Abdel don't venture; Felidar and Restoration Angel do.
- **Goaded creatures must attack each combat, and not you if they can.** The three given-away creatures pressure the other opponents.
- **Calamity's Wake stops noncreature spells only.** Cast it first; Dack is a creature spell and still resolves.
- **Mandate of Peace can only be cast during combat.** It ends the combat, and opponents can't cast spells for the rest of the turn, so cast Dack in the second main phase.
- **Bilbo's Gambit needs a spell to target.** Use it on an opponent's counterspell, not before Dack.
- **Killing Dack in response doesn't stop the reveal.** His enter trigger resolves without him.

-----

## Decklist (100 cards)

### Commander (1)
- Dack Fayden, Helping Hand

### Chain Creatures (9)
- Abdel Adrian, Gorion's Ward
- All-Fates Stalker
- Bronzebeak Foragers
- Felidar Guardian
- Fiend Hunter
- Flickerwisp
- Radiant Solar
- Restoration Angel
- Werefox Bodyguard

### Mana Rocks & Ramp (17)
- Sol Ring
- Arcane Signet
- Basalt Monolith
- Bucknard's Everfull Purse
- Coalition Relic
- Component Pouch
- Everflowing Chalice
- Fellwar Stone
- Jeweled Amulet
- Liquimetal Torque
- Lotus Bloom
- Mind Stone
- Pearl Medallion
- Serum Powder
- Tooth of Ramos
- Vibranium Dynamo
- Worn Powerstone

### Lock & Tax (10)
- Charitable Levy
- Cursed Totem
- Damping Sphere
- Deafening Silence
- Disruptor Flute
- Karn, the Great Creator
- Paladin Class
- Pithing Needle
- Rule of Law
- Thorn of Amethyst

### Cast Protection (8)
- Apostle's Blessing
- Bilbo's Gambit
- Calamity's Wake
- Mana Tithe
- Mandate of Peace
- Reprieve
- Restoration Magic
- Surge of Salvation

### Spot Removal (10)
- Get Lost
- Grasp of Fate
- March of Otherworldly Light
- Path to Exile
- Soul Partition
- Swords to Plowshares
- Touch the Spirit Realm
- Unexpectedly Absent
- Unexplained Absence
- Warping Wail

### Artifact & Enchantment Removal (4)
- Abolish
- Disenchant
- Heliod's Intervention
- Seal of Cleansing

### Board Wipes (4)
- Day of Judgment
- Out of Time
- Split Up
- Vanquish the Horde

### Utility (3)
- Apple of Eden, Isu Relic
- Sevinne's Reclamation
- Soul-Guide Lantern

### Lands (34)
- 24 Plains
- Blast Zone
- Buried Ruin
- Crystal Vein
- Great Hall of the Citadel
- Monumental Henge
- Razorgrass Ambush
- Remote Farm
- Ruins of Trokair
- Scavenger Grounds
- Untaidake, the Cloud Keeper

-----

## Piloting Notes (for borrowers)

- **Keep:** lands and rocks that reach six mana by T5. A lock piece is a bonus. Serum Powder lets you trade a bad hand for a new one.
- **Before Dack:** play the lock pieces that hurt the table more than you (Damping Sphere, Thorn, Charitable Levy), and hold up Mana Tithe or Reprieve.
- **The Dack turn:** the safest line is Mandate of Peace during combat, then Dack in your second main phase: opponents can't cast spells for the rest of the turn. Calamity's Wake does the same against noncreature spells. Hold Mana Tithe, Reprieve and Bilbo's Gambit for a counterspell; Bilbo's with the gift promised also stops anyone casting it again.
- **Route the reveals:** blink Dack while you can, steal Restoration Angel and Felidar Guardian back, and get Radiant Solar on your side.
- **Vibranium Dynamo** is a reskin of Thran Dynamo: the physical card is Thran Dynamo.

-----

## Changelog

- **2026-12-20:** Promoted to the active roster as **Foreign Aid**. The list is the considering list dack-fayden-ext-20261206 (Budget Pub Stomper's $100 list, YouTube `8Dt0vm1hSkA`) unchanged, saved as `foreign-aid-20261220.txt`. Clock re-run on the new file: T5 / T5.
- **2026-12-06:** Picked as a build beside Magda and The Great Goblin. See `analysis/BPS_Second_Deck_Dack_Brago_TBW_2026-12-06.md`.

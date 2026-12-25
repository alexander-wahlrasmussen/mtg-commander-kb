# Croak and Dagger — Glarb, Calamity's Augur

## Quick Reference

| Field | Value |
|---|---|
| **Commander** | Glarb, Calamity's Augur ({B}{G}{U}, 2/4 Frog Wizard Noble) |
| **Colors** | Sultai (BUG) |
| **Archetype** | Topdeck combo-control / inevitability — free Sensei's Top loop → counter-immune burst, with a lands combo and a Torment grind behind it |
| **Pitch** | Glarb lets you see your top card and play lands and big spells from the top of your library; the deck loops Sensei's Divining Top off the top until it has drawn everything, and Aetherflux Reservoir turns the loop into a lethal burst. If Top is gone, Springheart Nantuko copies a land without limit instead. |
| **Bracket** | 4, because of the fourth Game Changer and one two-card infinite (Sensei's Divining Top + Fortune Teller's Talent at level 3). No MLD, no extra turns. |
| **Game Changers** | Bolas's Citadel, Fierce Guardianship, Mana Drain, Seedborn Muse (4 of 6; fast mana 0 of 3) |
| **Conversion Check** | **18/20 (5/5/4/4)** · audited 2026-07-01, axes re-checked after the 2026-12-14 swaps |
| **Kill Window** | Clock: **T8 decap / T8 table** (lab `glarb_inevitable_lab.py`, 2026-12-21) — the loop kills the whole table at once. Counter-immune Aetherflux payoff; a protection piece is drawn by T7 in ~80% of games. With Top exiled all game: table ~T13; exiled just as you go off, a median of 7–9 more turns. |
| **Status** | Built — eight-swap rebuild 2026-12-14 on the 2026-07-01 combo shell. Ground truth: `decks/croak-and-dagger-20261214.txt`. **To sleeve, if not done yet:** Mystic Forge and Etherium Sculptor, freed when Crystal Sickness was taken apart (2026-12-25). |

-----

## Commander Rules Text

Glarb, Calamity's Augur {B}{G}{U}
Legendary Creature — Frog Wizard Noble (2/4)

- Deathtouch
- You may look at the top card of your library any time.
- You may play lands and cast spells with mana value 4 or greater from the top of your library.
- {T}: Surveil 2.

Glarb is the deck's **dig + big-spell engine**, not the combo linchpin. His surveil 2 (a free tap ability, untapped every opponent's turn by Seedborn Muse) sculpts the top of the library toward the combo pieces; his top-cast clause casts Citadel, Mystic Forge, Reservoir and the other MV4+ cards straight off the top at their normal cost, which is a card saved each time. He is **not** the loop enabler himself — his top-cast is restricted to MV4+, and Sensei's Top is MV1, so the Top-recast loop runs off the cards that can cast Top from the library (Bolas's Citadel / Mystic Forge / The Reality Chip / Fortune Teller's Talent). He costs only 3 mana, so he recasts trivially at 5, 7, 9 after removal.

-----

## What the Deck Does

The deck assembles a loop that draws its whole library, then converts it into a counter-immune burst. **Sensei's Divining Top** ({T}: draw a card, then put Top on top of the library) is the core; a **top-caster** lets you recast Top off the library and do it again. The loop has to be **free** to go off, and there are two ways to get there:

- **Bolas's Citadel** casts Top for 1 life. With **Aetherflux Reservoir** out, each cast gains back at least that much.
- **Mystic Forge, The Reality Chip or Fortune Teller's Talent** (level 2) cast Top for {1}, so they need a **cost-reducer**: Geist of Saint Thalia, Etherium Sculptor, Savvy Trader, or the Talent's own level 3. A free loop draws the library, so it finds its own payoff.

The payoff is **Aetherflux Reservoir** (gain 1 life for each spell cast this turn, then "Pay 50 life: 50 damage to any target," an *ability* that a counterspell can't stop). **Laboratory Maniac** is the spare: it wins off the same loop if Reservoir is gone. Urza's Saga, Trinket Mage, Muddle the Mixture, Insidious Dreams and Scheming Symmetry find the pieces, fed by Glarb's surveil, Sylvan Library and Oracle of Mul Daya.

Behind it is a **second combo that doesn't touch Top**: Springheart Nantuko on a land that Ba Sing Se has turned into a creature, plus Lotus Cobra or Nissa, makes as many lands as you like. Underneath both sits the old grind shell — 38 lands, Cabal Coffers + Urborg, and **Torment of Hailfire** — plus a full counter suite and **Tidal Barracuda** to protect the kill.

-----

## Kill Lines

**Line 1 — Aetherflux loop (primary, combo):** Sensei's Divining Top + **Bolas's Citadel** + **Aetherflux Reservoir**; or Top + Mystic Forge / The Reality Chip / Fortune Teller's Talent L2 + a cost-reducer (Geist of Saint Thalia / Etherium Sculptor / Savvy Trader), which draws the library and finds Reservoir on the way. Every Top cast gains more life than the last; then **Pay 50: deal 50 to any target** at each opponent in turn. Median **T8**, and it kills the whole table.
**Line 2 — Springheart Nantuko landfall (combo, needs no Top):** earthbend a land with Ba Sing Se ({2}{G}, {T}, sorcery speed), bestow Springheart Nantuko on it ({1}{G}), then play a land with Lotus Cobra or Nissa, Resurgent Animist out. Cobra or Nissa makes one mana, the new land taps for one, and that pays for another copy. The lands all end up tapped, so the mana arrives **next turn**: Torment of Hailfire, or Finale of Devastation for 10 or more. With **both** Cobra and Nissa it makes extra mana, so it can win on the spot with a finisher in hand, and Dryad Arbor can replace the earthbent land. With **Aesi** out, every land draws a card, which lets Laboratory Maniac win.
**Line 3 — Laboratory Maniac (backup payoff):** the free Top loop (or the Aesi version of Line 2) draws the library; cast Maniac, then draw once more. Covers a lost Reservoir, **not** a lost Top.
**Line 4 — Torment of Hailfire (grind backup):** X=12+ off ~14 mana via Cabal Coffers + Urborg — a board-independent table drain when neither combo comes together.
**Line 5 — Ancient Cellarspawn drain (fallback):** each free Top cast drains 1, so one trip through the library kills about one opponent, not the table.

-----

## Kill Window

- **Goldfish:** Clock **T8 decap / T8 table** (lab `scripts/glarb_inevitable_lab.py --mode clock`, 40k trials, on `croak-and-dagger-20261214.txt`, 2026-12-21). Table kill by T6 12%, T7 35%, T8 60%, T9 77%, T10 87%; 2% never in 14 turns.
- **The old list was slower than this page used to say.** The 2026-07-01 lab scored the Top loop as free with any top-caster and put surveilled cards into hand. Under the corrected rules that list is **T11 / T11** (22% by T8), not T9 / T9 (`--mode compare`).
- **If Top is exiled:** the Nantuko combo is the plan. With Top gone from turn one, the table dies by T8 in 7% of games, T10 27%, T12 49%, T14 67% (median T13, `--mode exiled`). The old list had no combo left. Nantuko costs the main clock nothing: 60% by T8 with or without it.
- **If Top is exiled as you go off,** it hurts more, because your tutors are already spent. The next combo takes a median of **9 more turns**, and 32% of games find none by T20. Keeping the Nantuko pieces when you surveil cuts that to **7 turns** and 13%, for about 2 points of speed by T8 (`--mode midgame`). These count combos only; recursion and a plain big Torment make the real wait somewhat shorter.
- **If Reservoir is exiled:** Laboratory Maniac keeps the median at T8 (52% by T8).
- **Two rules the headline skips, like the other roster labs:** needing the right colours (51% by T8 instead of 60%) and the turn-1 draw multiplayer games have (68%). With both on it is back to 60%, so T8 stands (`--mode realism`).
- **Not modelled:** opposing interaction (which flatters it); Cabal Coffers, Seedborn Muse's extra surveils and graveyard recursion (which sell it short).
- **Through interaction:** at least one protection piece is drawn by T7 in ≈ **80%** of games (87% by T10): Fierce Guardianship / Force of Negation / Pact / Swan Song / Mana Drain / Muddle the Mixture / Veil / Tidal Barracuda and the free removal. Pod standing: `pod_gauntlet.py` P(beat the T6–7 combo pod) ≈ **41%** (pure race 30%).

-----

## Conversion Check — 18/20 (audited 2026-07-01, re-checked 2026-12-14)

Scored from the list per `reference/REF_The_Conversion_Check.md`. Four judged axes; the clock is measured. The 2026-12-14 swaps were re-checked axis by axis and none moved: the deck is faster and has a second combo, but Core Loop and Kill Reliability were already at 5.

| Axis | Score | Rationale |
|---|---|---|
| **Core Loop** | **5/5** | Glarb top-casting + Sensei's Top + four interchangeable top-casters and three cost-reducers, with Seedborn Muse / Valley Floodcaller untapping Glarb for more surveils. Losing any one of them leaves a working version, **except Top itself**, which the loop can't do without. |
| **Kill Reliability** | **5/5** | Median T8 with 98% of games closing inside 14 turns. The payoff is **counter-immune** (Aetherflux's activated ability) with Laboratory Maniac as its spare, a second combo avoids Top entirely, and Torment of Hailfire is the board-independent floor. |
| **Durability** | **4/5** | 38 lands survive every wipe, Glarb recasts for 3, and Muldrotha / Noxious Revival / Savvy Trader / Timeless Witness rebuild the engine. Docked from 5: the combo pieces are removable permanents, the cheapest reducers are 1/2 creatures that die to any sweeper, and exiling Top mid-game costs a median of 7–9 turns. |
| **Interaction** | **4/5** | 6 counterspells (3 free) + Tidal Barracuda soft-lock + removal (Beast Within, Deadly Rollick, Force of Vigor, Meathook, Toxic Deluge, Venser) + Veil. The swaps traded two sweepers for a counter that doubles as a tutor, so it leans a little further toward protecting its own combo than policing the table. |

**Reading:** Structurally excellent (18/20). The limiting axes are Durability and Interaction: the combo is fragile to targeted removal, softened by redundancy, the Nantuko backup and the Torment floor.

-----

## Durability

Board wipe on turn 7? The 38-land base and Cabal Coffers survive it and Glarb recasts for 3 mana. A creature wipe takes Geist, Sculptor, Cobra and Nissa, but leaves Top, Citadel, Mystic Forge and Reservoir in play. Muldrotha replays a combo permanent from the yard every turn, Noxious Revival puts any card back on top, Savvy Trader re-buys a permanent from the graveyard, and Timeless Witness returns a card to hand.

**The single point of failure is Sensei's Top.** Destroyed or discarded, it comes back through the recursion above. **Exiled**, it is gone, and the plan becomes the Nantuko landfall combo: find Ba Sing Se, Nantuko, and Cobra or Nissa. You can usually dodge the exile: in response to removal, tap Top to draw, and it goes back on top of the library instead. Graveyard hate shuts the recursion off but leaves both combos working.

-----

## Interaction Package

**14 pieces total.** Counters: 6 — Fierce Guardianship (free), Force of Negation (free), Pact of Negation (free), Mana Drain, Swan Song, Muddle the Mixture (instants and sorceries only; also transmutes for a 2-drop combo piece). Removal / sweepers: 6 — Beast Within, Deadly Rollick (free), Force of Vigor (free), The Meathook Massacre, Toxic Deluge, Venser Shaper Savant. Protection / soft-stax: 2 — Tidal Barracuda (opponents can't cast on your turn), Veil of Summer. Instant speed: the counters + Deadly Rollick / Force of Vigor / Beast Within / Venser are all instant, and Seedborn Muse means you hold them up without skipping development.

-----

## Known Weaknesses

- **Exiling Sensei's Top.** About 99% of goldfish kills run through it. The Nantuko backup is real but slow: a median of 7–9 turns after losing Top mid-game. Guard Top first.
- **Removal in response to the Top activation.** Tapping Top is how you dodge removal, so the dangerous window is when Top is *already* tapped with its draw on the stack. Combo behind Tidal Barracuda or a counter.
- **The cost-reducers are small creatures.** Geist and Etherium Sculptor die to any sweeper or ping, and without one, only Bolas's Citadel loops for free.
- **The Nantuko combo gives the table a turn.** With one of Cobra or Nissa the lands enter and stay tapped until your next untap. Removal on the enchanted land, Cobra or Nissa in the middle of it stops the loop.
- **Life-payment risk.** Bolas's Citadel costs life equal to mana value. Sequence Reservoir before deep digging when you can.
- **Telegraphed.** Top plus a top-caster on the board screams combo. Combo on your own turn and don't announce it.
- **Graveyard hate** (Rest in Peace, Dauthi Voidwalker) shuts off Noxious Revival, Muldrotha and Savvy Trader. Answers: Force of Vigor, Beast Within, Boseiju.

-----

## Don't-Miss Rulings

- **The Top loop isn't free by default.** Mystic Forge, The Reality Chip and Fortune Teller's Talent still pay Top's {1}. You need Geist of Saint Thalia, Etherium Sculptor, Savvy Trader or Talent level 3 to make it free; only Bolas's Citadel does it alone, for 1 life. **Glarb can't recast Top** (his top-cast needs mana value 4 or greater).
- **Sensei's Top can dodge removal.** Tap it in response: you draw a card and Top goes on top of your library. If Top leaves the battlefield *while that ability is on the stack*, you still draw, but Top stays in the zone it moved to.
- **Stop the loop before you draw from an empty library** unless Laboratory Maniac is on the battlefield.
- **Aetherflux Reservoir** gains "1 life for **each** spell you've cast **this turn**" (the nth cast gains n), and **"Pay 50 life"** is an activated ability: counterspells can't stop it, and it hits *one* target per activation. It doesn't trigger on its own cast.
- **Springheart Nantuko must be cast from hand with bestow** to be attached. Put onto the battlefield by a tutor, it arrives as a plain creature and does nothing for the combo.
- **Choose the Nantuko land carefully:** nonlegendary, and one that doesn't enter tapped (Bayou, not Hedge Maze). The copies are ordinary lands, not creatures. Put the Cobra or Nissa trigger on the stack so it resolves **before** Nantuko's.
- **Ba Sing Se** enters tapped unless you control a basic, and the deck runs one Forest, so play it a turn early. Earthbend is sorcery speed and lasts; do it ahead of time if you have spare mana.
- **Urza's Saga** finds only cards with a *printed cost* of {0} or {1}: Sensei's Top or Sol Ring. It arrives on chapter III, two turns after you play it.
- **Fortune Teller's Talent level 2** works only once you've cast a spell that turn. Cast something from hand first.
- **Bolas's Citadel** casts from the top cost **life equal to mana value** (not mana). Watch your life total.
- **Tidal Barracuda** stops opponents casting on your turn, but also lets **any** player cast at flash speed, so opponents gain flash on **their** turns. Combo on your own turn.
- **Ancient Cellarspawn** drains only when **mana spent < mana value**: 1 per free Top cast, nothing when you pay the {1}.
- **Emergent Ultimatum** finds three **monocolored** cards and an opponent shuffles one back. Top, Mystic Forge and Reservoir are **colorless**, so it can't find them; it can find Citadel, The Reality Chip, Fortune Teller's Talent and the cost-reducers.
- **Green Sun's Zenith** finds only green creatures (Lotus Cobra, Nissa, Savvy Trader). Chord of Calling and Finale of Devastation also reach The Reality Chip, Geist, Sculptor and Laboratory Maniac.
- **Seedborn Muse** untaps Glarb and all your lands on **every** opponent's turn — surveil and hold up counters without skipping development.
- **Valley Floodcaller** gives your noncreature spells flash **and** untaps Glarb (a Frog) on each noncreature cast — chain surveils in a single turn.

-----

## Decklist (100 cards)

### Commander (1)
- Glarb, Calamity's Augur

### Game Changers (4)
- Bolas's Citadel  *(GC)*
- Fierce Guardianship  *(GC)*
- Mana Drain  *(GC)*
- Seedborn Muse  *(GC)*

### Combo — Loop & Top-Casters (4)
- Sensei's Divining Top
- Mystic Forge
- Fortune Teller's Talent
- The Reality Chip

### Combo — Cost-Reducers (3)
- Geist of Saint Thalia
- Etherium Sculptor
- Savvy Trader

### Combo — Payoffs (3)
- Aetherflux Reservoir
- Laboratory Maniac
- Ancient Cellarspawn

### Combo — Landfall Backup (1)
- Springheart Nantuko

### Combo — Tutors (4)
- Insidious Dreams
- Emergent Ultimatum
- Scheming Symmetry
- Trinket Mage

### Creature Tutors (3)
- Green Sun's Zenith
- Chord of Calling
- Finale of Devastation

### X-Drain / Grind Backup (1)
- Torment of Hailfire

### Extra Land Drops (4)
- Exploration
- Azusa, Lost but Seeking
- Oracle of Mul Daya
- Icetill Explorer

### Landfall / Ramp Payoffs (4)
- Aesi, Tyrant of Gyre Strait
- Lotus Cobra
- Nissa, Resurgent Animist
- Lumra, Bellow of the Woods

### Land Tutors / Ramp (10)
- Farseek
- Nature's Lore
- Three Visits
- Skyshroud Claim
- Hour of Promise
- Open the Way
- Tempt with Discovery
- Pir's Whim
- Sowing Mycospawn
- Omenpath Journey

### Mana Acceleration (2)
- Sol Ring
- Birds of Paradise

### Card Advantage / Engine (2)
- Sylvan Library
- Valley Floodcaller

### Recursion (4)
- Agadeem's Awakening
- Noxious Revival
- Muldrotha, the Gravetide
- Timeless Witness

### Counterspells (4)
- Force of Negation
- Muddle the Mixture
- Pact of Negation
- Swan Song

### Removal / Interaction (6)
- Beast Within
- Deadly Rollick
- Force of Vigor
- The Meathook Massacre
- Toxic Deluge
- Venser, Shaper Savant

### Protection (2)
- Tidal Barracuda
- Veil of Summer

### Lands (38)
- Alchemist's Refuge
- Ba Sing Se
- Bayou
- Bloodstained Mire
- Bojuka Bog
- Boseiju, Who Endures
- Breeding Pool
- Cabal Coffers
- Command Tower
- Dryad Arbor
- Flooded Strand
- Forest
- Golgari Rot Farm
- Hedge Maze
- Horizon of Progress
- Marsh Flats
- Maze of Ith
- Minamo, School at Water's Edge
- Mistrise Village
- Misty Rainforest
- Otawara, Soaring City
- Overgrown Tomb
- Polluted Delta
- Scalding Tarn
- Shifting Woodland
- Talon Gates of Madara
- Tropical Island
- Undercity Sewers
- Underground Mortuary
- Underground Sea
- Urborg, Tomb of Yawgmoth
- Urza's Cave
- Urza's Saga
- Verdant Catacombs
- Vesuva
- Windswept Heath
- Wooded Foothills
- Yavimaya, Cradle of Growth

-----

## Piloting Notes (for borrowers)

**Mulligan.** What matters is finding the pieces: keep 2–4 lands with a way toward the pieces — Glarb castable on curve, Sensei's Top (or Urza's Saga or Trinket Mage to find it), a cost-reducer, or a tutor. Ramp-heavy hands are also keepable (they power the Torment/Coffers backup). Toss no-land spell hands and hands with a payoff but no engine behind it. The deck's redundancy does the finding: in testing, mulliganing for the plan barely sped the combo up, and it cost protection spells you'd rather be holding. Mulligan clearly dead hands once; keep reasonable sixes.

- **Keep:** Glarb + fixing; Top + a top-caster or cost-reducer; Urza's Saga with other lands.
- **Toss:** spell-heavy no-land hands; a lone payoff with no dig.

**Threats & timing.**

- **Combo on your own turn** behind Tidal Barracuda (opponents locked out) + a held counter. The kill (Aetherflux's ability) can't be countered, but the *enabler/payoff* can be removed in response, so protect the setup.
- **Find Top first, then a cost-reducer, then a top-caster.** With those three you don't need Reservoir in hand: the loop draws it.
- **Don't split your tutors.** Chase the Top combo unless Top is gone or you already hold most of the Nantuko pieces. Splitting them cost about 7 points by turn 8 in testing.
- **Keep Nantuko pieces when you surveil** (Springheart Nantuko, Ba Sing Se, Lotus Cobra, Nissa, Torment of Hailfire) if the table is likely to exile Top. It costs almost no speed and makes the backup about two turns faster.
- **Top got exiled?** Go for Ba Sing Se (any land tutor), Springheart Nantuko (Muddle the Mixture), and Lotus Cobra or Nissa (Green Sun's Zenith, Chord, Finale). Hold a land drop to start it.
- **Don't dig yourself to death** with Bolas's Citadel — get Reservoir online first if you can.
- **Protect Top above everything else**, and answer graveyard hate with Force of Vigor / Beast Within / Boseiju when you need the recursion.
- **When the combo bricks, pivot to grind:** 38 lands + Coffers + Urborg → Torment of Hailfire X=12+ is board-independent and cares about none of the pod's creature removal.
- **Seedborn Muse means you never choose** between holding counters and developing — do both.

-----

## Changelog

- **2026-12-21:** **Lab audit; no card changes.** The clock holds at T8/T8 (one point lower by T8: Fortune Teller's Talent now needs a spell cast that turn first). Corrected the cost of losing Top: "about five turns" assumed it was gone from turn one; exiled as you go off, it is a median of 7–9. Against the Ur-Dragon the deck is now scored on its own clock instead of the retired grind list's (91% → 94%, `vs_dragon_roster_lab.py`).
- **2026-12-14:** **Now Bracket 4** after WotC's bracket update. Mana Drain became a Game Changer, so the deck runs 4 of 6. No card changes.
- **2026-12-14:** **Eight swaps to make the Top loop actually free and to survive losing Top** (`croak-and-dagger-20261214.txt`; the 2026-07-01 list is archived). −Tatyova, Benthic Druid +Geist of Saint Thalia · −Three Tree City +Urza's Saga · −Massacre Wurm +Mystic Forge · −Planar Genesis +Etherium Sculptor · −Culling Ritual +Laboratory Maniac · −Archon of Cruelty +Trinket Mage · −Reanimate +Muddle the Mixture · −One with the Multiverse +Springheart Nantuko. GCs unchanged (3/3). Lab rewritten: the old one scored the loop as free when it wasn't, so the old list's T9/T9 was really T11/T11; the new list is **T8/T8**. With Top exiled the deck goes from no combo to table ~T13. Also corrected here: Cellarspawn doesn't kill the table, Green Sun's Zenith can't find Cellarspawn or The Reality Chip, and Emergent Ultimatum can't find colorless cards. Mystic Forge and Etherium Sculptor come out of Crystal Sickness (one copy of each).
- **2026-07-01:** **Promoted the "Glarb Inevitable" topdeck-combo rebuild to the roster** (`croak-and-dagger-20260701.txt`), replacing the grind-fortress lands build (`…20260623-215731`, archived). −13 (Demonic Tutor, Gray Merchant, Kokusho, Rite of Replication, Submerge, V.A.T.S., Crucible of Worlds, Life from the Loam, Splendid Reclamation, Ramunap Excavator, Titania's Command, Spore Frog, Blossoming Tortoise) / +13 (Bolas's Citadel, Sensei's Divining Top, Aetherflux Reservoir, Ancient Cellarspawn, One with the Multiverse, Fortune Teller's Talent, The Reality Chip, Savvy Trader, Emergent Ultimatum, Insidious Dreams, Tidal Barracuda, Tatyova, Scheming Symmetry). Only GC change: Demonic Tutor → Bolas's Citadel (still 3/3). Clock T13→T9 (lab `glarb_inevitable_lab.py`); CC 18 re-scored (5/4/4/5 → 5/5/4/4); P(beat pod) ~7–8% → ~27–31%. Trade-off: vs Ur-Dragon ~88% → ~78% (the retained Torment grind covers the ~10% brick, so likely ~83–85%). Reconciled the candidate to a legal 100 by restoring Tempt with Discovery (the proposal's Out list was 13; the candidate had over-cut it, leaving 99).

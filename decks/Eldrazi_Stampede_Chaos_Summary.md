# Eldrazi Stampede Chaos — Zhulodok, Void Gorger

## Quick Reference

| Field | Value |
|---|---|
| **Commander** | Zhulodok, Void Gorger ({5}{C}, 7/4 Legendary Creature — Eldrazi) |
| **Colors** | Colorless (C) — 100% colorless, Wastes-based |
| **Archetype** | Big-mana Eldrazi ramp / double-cascade Timmy — every 7+ MV spell from hand is three spells |
| **Pitch** | Ramp on rocks and Eldrazi lands to Zhulodok, then every 7+ mana colorless spell cast from hand cascades twice — a titan plus two free spells, every turn; annihilator titans focus-fire one player, and Summon: Bahamut's Mega Flare and Glaring Fleshraker chip close the table. |
| **Bracket** | 4. Fast mana, plus one incidental two-card infinite (documented below). No MLD, no extra turns. |
| **Game Changers** | Ancient Tomb, Mana Vault, The One Ring (3 of 6; fast mana 2 of 3) |
| **Conversion Check** | **15/20 (4/4/4/3)** · audited 2026-08-08 |
| **Kill Window** | Clock: **T9 decap / T11 table** (lab `zhu_clock_lab.py` 2026-12-05) |
| **Status** | assembling (2026-12-05 physical-build swaps) — `eldrazi-stampede-chaos-20261205.txt` |

**2026-08-08 REBUILD:** the Temur Maelstrom Wanderer build was converted to full colorless
Zhulodok on user direction ("lean fully into the cascade Timmy style"). The Wanderer-era
Summary, list, and lab (`esc_clock_lab.py`) are historical — old list in
`archive/old_decklists/eldrazi-stampede-chaos-20260306-133311.txt`. Freed Temur cards
(Craterhoof, Ghalta, Etali, all green ramp, Temur lands, etc.) returned to the free pool.

-----

## Commander Rules Text

Zhulodok, Void Gorger — verified via `card_lookup.py` 2026-08-08:

> Colorless spells you cast **from your hand** with mana value **7 or greater** have
> "Cascade, cascade."

Key mechanics (official rulings, all in local data):

1. **Two separate cascade triggers** per qualifying spell. Each exiles from the top until it
   hits a nonland card with MV **strictly less** than the spell's MV; you may cast it **free**.
   The first cascade's spell resolves before the second cascade exiles.
2. **From hand only.** Cascade hits are cast from exile → they do **not** re-cascade.
   Mystic-Forge-style top-casting or madness casts would not cascade either.
3. **Alternative costs don't change MV.** A spell cast for {0} via Darksteel Monolith, or
   Not of This World for its {7}-reduction, still has its printed MV → still double-cascades.
4. Once the qualifying spell is announced, killing Zhulodok does **not** stop the cascades.
5. Cascade-cast cards with {X} in cost: X = 0 (Kozilek's Command flips as a weak scry/draw).

Zhulodok is a pure engine commander — the deck functions as an Eldrazi ramp pile without
him, but he is what turns every bomb into three. He's also a 7-power body: three connects
is 21 commander damage.

-----

## What the Deck Does

The deck ramps on colorless rocks and Eldrazi lands to 6-7 mana, lands Zhulodok, and then
every titan cast from hand becomes three spells: the titan plus two free cascade hits.
Because the deck is 100% colorless, every one of its 26 MV≥7 spells qualifies, and every
sub-7 hit is live — a free mana rock accelerates the next bomb, a free interaction piece
protects it, a free engine piece compounds it. Cost reducers (It That Heralds the End,
Urza's Incubator, Conduit of Ruin, Eye of Ugin) pull titan casts a turn or two forward, and
Glaring Fleshraker + Ugin, Eye of the Storms convert every cast into table-wide chip damage
and free removal. The kill is combat overwhelm — annihilator titans focus-fire — with
Summon: Bahamut's Mega Flare (total MV of your other permanents to **each** opponent) as a
non-combat table close that regularly exceeds 40 in a board of 10-13 MV permanents.

-----

## Kill Lines

**Line 1 — Titan double-cascade focus-fire (primary):** Zhulodok + any MV≥7 titan from hand.
Cast trigger value (Ulamog exiles two permanents / Kozilek draws four) + two free cascade
hits, then 7-13 power swings focus one opponent; annihilator strips their board as it
connects. Engine-online → decap in 1-2 swings. No single must-have card — 26 payload
spells fill the same slot.

**Line 2 — Summon: Bahamut Mega Flare (table):** Saga chapter IV (three turns after cast)
deals damage equal to the total MV of your **other** permanents to **each opponent**.
Titans on board make this 30-60 to the table simultaneously — the deck's board-state
"win button" that ignores blockers. Flag: it is telegraphed three turns out; wipes on the
saga don't stop it (damage counts permanents at IV, and the saga itself is a 9/9 flier).

**Line 3 — Ulamog, the Ceaseless Hunger exile-mill (backup):** each attack exiles the
defending player's top 20. Two swings remove half a library; kills through pillow-fort
boards that blank combat damage math. Slow but uncounterable inevitability.

-----

## Kill Window

- **Goldfish:** Clock decap **T9** / table **T11** (lab `scripts/zhu_clock_lab.py`,
  2026-08-08, 40k trials, seed 20260808): decap 7% T6 / 23% T7 / 48% T8 / 71% T9 / 84% T10;
  table 12% T9 / 30% T10 / 72% T12. Never-in-14: decap 1% / table 8%.
- **Through interaction:** slower *(unverified — goldfish only; no blockers/disruption model)*.

Vs the Wanderer build (decap T8 / table T12, `esc_clock_lab` 2026-06-13): the rebuild is
~1 turn slower to first blood (no haste static on the commander; titans are sick a turn)
and ~1 turn faster to clear the table (Fleshraker/Ugin chip + Mega Flare hit all three
opponents at once). The lab's mana floor counts all lands as 1 — six lands here really tap
for 2 (Ancient Tomb, Eldrazi Temple, Temple of the False God, Shrine of the Forsaken Gods,
Ugin's Labyrinth, Crystal Vein) — so the true curve leans slightly *faster* than stated.
Against the T6-7 pod combo decks this still does not race: T≤7 decap is 23%.

-----

## Conversion Check — 15/20 (audited 2026-08-08)

Scored from the list per `reference/REF_The_Conversion_Check.md`. Four judged axes; the
clock is measured.

| Axis | Score | Rationale |
|---|---|---|
| **Core Loop** | **4/5** | "Ramp → Zhulodok → every bomb is three spells" is denser and more machined than the Wanderer build: 26/62 nonland cards are payload, 18 are mana, 4 are reducers, and 100% colorless means zero dead cascade colors. Not 5: the chaining is still probabilistic (random cascade hits), no tutor web. |
| **Kill Reliability** | **4/5** | Three distinct lines; payload redundancy is extreme (any titan = the kill). Mega Flare is a non-combat table close. Not 5: everything is board-based and telegraphed; a timely wipe before the swing resets it. |
| **Durability** | **4/5** | Ulamogs indestructible, Defiler ward-2-permanents, Sire ward-7-life, Breaker hexproof-from-each-color; Gyre/Butcher self-shuffle from the yard; All Is Dust is fully one-sided (our board is colorless); Spine of Ish Sah recurs; Buried Ruin. Commander is cheap enough to re-deploy. Not 5: mass **exile** (Farewell) still ends us; targeted recursion is thin. |
| **Interaction** | **3/5** | More real answers than the old build — Kozilek's Command (instant, scalable exile), Warping Wail, All Is Dust, two Ugins, Spine, Cityscape, Devourer, Thought-Knot, O-Stone, Blast Zone, Void Winnower's even-MV lock, Kozilek GD's discard-counter. Not 4: nearly all of it is sorcery-speed or riding 7-10 MV spells; no cheap hard counter; a stack-based combo still resolves. |

**Reading:** Solid-plus. The limiting axis is Interaction — same structural gap as before,
now colorless-shaped instead of missing-counterspells-with-blue-shaped.

-----

## Durability

After a wipe on T7: both classic Ulamogs are indestructible and survive damage/destroy
wipes outright; the rest of the ramp shell (rocks survive creature wipes) usually re-deploys
a titan within 1-2 turns, and every re-cast from hand re-cascades. Kozilek, Butcher of
Truth and Ulamog, the Infinite Gyre shuffle the graveyard back in from anywhere, so mill
and yard-hate are near-blank. All Is Dust after an opposing wipe is a one-sided reset the
colored decks cannot follow. Mass exile (Farewell) is the real out — no recursion recovers
exiled titans, and The One Ring/rocks go with it. Re-threaten time: ~2 turns normal, 1 turn
with Darksteel Monolith online (a free 7+ cast per turn from hand).

-----

## Interaction Package

**13 pieces total.** Removal: 9 — Kozilek's Command (instant, exile MV≤X), Warping Wail
(exile p/t≤1), Spine of Ish Sah, Cityscape Leveler (cast+attack), Devourer of Destiny,
Ulamog IG (cast: destroy any permanent), Ulamog CH (cast: exile two), Ugin EotS (every
colorless spell exiles a colored permanent — repeatable), Ugin SD (+2 ping / −X sweep).
Wipes: 3 — All Is Dust (one-sided), Oblivion Stone, Blast Zone. Counters: 2 — Warping Wail
(sorceries only), Kozilek GD discard-counter (MV-match). Protection: Not of This World
(free-ish vs anything targeting a 7-power creature). Locks: Void Winnower (opponents can't
cast OR block with even MV). Instant speed: ~30% (Command, Wail, NotW, O-Stone/Blast Zone
activations).

-----

## Game Changer Slots

**3 / 3 used** — verified against `REF_Game_Changers_List.md` (current as of 2026-02-09)
on 2026-08-08.

1. **Ancient Tomb** — carried over.
2. **Mana Vault** — carried over.
3. **The One Ring** — NEW. The best colorless draw engine in the game; protection-from-
   everything turn on ETB.

Checked and NOT GCs: Ugin the Spirit Dragon, Urza's Saga, Mystic Forge, Basalt Monolith,
Cavern of Souls, Mox Opal. **Grim Monolith and Chrome Mox are GCs and were excluded by the
cap** (Chrome Mox is also dead here — it imprints for colors). *(Note: the per-deck table
inside REF_Game_Changers_List.md still shows the Wanderer-era 2/3 row — that file is
no-touch without explicit ask; row needs updating.)*

-----

## Bracket Compliance

- **Game Changers:** 3 of 6. Two are fast mana (Ancient Tomb, Mana Vault), of 3 allowed.
- **Infinite combos:** **One incidental 2-card infinite: Basalt Monolith + Forsaken
  Monument = infinite {C}** (found via `find_combos.py` 2026-08-08). No damage/win outlet
  in the 99 — it casts the rest of your hand a turn early. Allowed in
  Bracket 4, not in Bracket 3; both cards independently earn their slots.
- **Extra turns:** None. (Emrakul, the Promised End *gives* the mindslaved opponent an
  extra turn — a cost, not a take.)
- **Mass land denial:** None. All Is Dust doesn't touch lands (lands are colorless).
- **Bracket-4-in-spirit:** annihilator, Void Winnower lock, Mindslaver-style turn theft
  (Emrakul PE) — offensive but pod-sanctioned.

-----

## Pod Fit

1. **Robust to spot removal** — 26 interchangeable bombs; killing Zhulodok only delays
   (cascades already announced still resolve; recast at 8 still castable).
2. **Vulnerable to mass exile** (Farewell) and to being raced — T≤7 decap 23% does not
   beat the pod's T6-7 combo decks. Same posture as the old build.
3. **Grand Abolisher barely matters** — the deck was never counterspell-reliant; its
   answers are sorcery-speed anyway. The pod's Abolisher-backed combo turn is answered
   only by pre-emptive Thought-Knot / Void Winnower / Ugin exile.
4. **Strong vs creature aggro and stax-lite** — huge wards/indestructible bodies; All Is
   Dust resets colored boards for free; colorless mana base blanks Blood Moon-class hate.
5. **Politically loud** — annihilator + Void Winnower draws the table. Expect focus fire.

-----

## Known Weaknesses

- **Does not race combo.** T9 decap median vs the pod's T6-7 combo window; interaction is
  sorcery-speed. Thought-Knot/Winnower must land early or the deck is a spectator.
- **Telegraphed.** Every threat is 7+ mana at sorcery speed; wipes held for the swing turn
  cost it 2+ turns (only partially modeled — goldfish).
- **Mass exile is unrecoverable.** Farewell/exile wipes bypass indestructible, wards, and
  the self-shuffle clauses.
- **Cascade whiffs exist.** ~1/3 of the 73 sub-7-or-land cards are lands/situational; a
  cascade can flip a Scroll Rack when you needed a body. (One-third of hits being free
  rocks is also why the deck compounds — variance is the price of the Timmy.)
- **The One Ring's life drain** is real in grindy games the deck sometimes plays.
- **Coveted Jewel can be stolen** — an unblocked attacker takes it plus three cards.
  Deliberate chaos-Timmy include; feed it to the table knowingly.

-----

## Don't-Miss Rulings

All verified via `card_lookup.py` + official rulings 2026-08-08.

- **Cascade needs MV *strictly less* + from-hand + colorless.** A 7-drop cascades into
  mana value 6 or less only. Cascade hits are cast from exile, so they do **not**
  cascade again. Emrakul, the World Anew cast for its madness cost is cast from exile,
  so it doesn't cascade either.
- **Roaming Throne (naming Eldrazi) does NOT double cast triggers or Zhulodok's cascades**
  — those abilities belong to the *spell on the stack*, not a creature on the
  battlefield. It DOES double triggers from creatures on the battlefield: annihilator,
  Ulamog, the Ceaseless Hunger's attack trigger, Fleshraker's Spawn-and-damage trigger,
  and enters- and leaves-the-battlefield triggers.
- **Lithoform Engine DOES copy cascade triggers** (any triggered ability on the
  stack) — {2}{T} for a third free spell off a titan.
- **Vanquisher's Banner (name Eldrazi) draws on cascade hits too** — cascade *casts*
  the free spell, so each Eldrazi creature hit is a cast trigger. A titan from hand can
  draw 2-3.
- **Darksteel Monolith's {0} cast still cascades** — alternative cost, printed MV, from
  hand. One free double-cascade every turn.
- **Not of This World usually costs {0}** protecting a 7-power creature — and if hardcast
  from hand for {7} it double-cascades at instant speed.
- **Conduit of Ruin's tutor-to-top vs cascade:** a topped 10-drop is *skipped and bottomed*
  by a smaller spell's cascade (10 ≥ 7). Draw the topped card first, or cascade before
  tutoring.
- **All Is Dust sacrifices colored permanents only** — this deck's whole board survives,
  and so do all lands (they're colorless) and opponents' colorless artifacts and Eldrazi.
- **Ulamog, the Ceaseless Hunger does NOT self-shuffle** (Gyre and Butcher do). Once
  exiled/milled it's gone — hardcast it, don't loot it.
- **Eldrazi Temple's {C}{C} is Eldrazi-spells/abilities only** — it won't pay for Ugin,
  The One Ring, or rocks. Ugin's Labyrinth needs a 7+ colorless card imprinted (retrievable
  later); Shrine of the Forsaken Gods needs 7 lands and pays colorless spells only.
- **Cavern of Souls names Eldrazi** — uncounterable titans, but no protection for the
  Ugins (planeswalkers), All Is Dust, or artifacts.
- **Kozilek, the Great Distortion's refill is cast-trigger** (fewer than seven in hand →
  draw up to seven); the discard-counter needs an exact-MV card in hand.
- **Void Winnower:** opponents can't cast *or block with* even-MV — remember zero is even
  (blanks most counterspells at 2/4 and token blockers).

-----

## Decklist (100 cards)

Ground truth: `decks/eldrazi-stampede-chaos-20261205.txt`.

### Commander (1)

- Zhulodok, Void Gorger

### Payload — colorless MV≥7, all double-cascade from hand (26)

- All Is Dust · Artisan of Kozilek · Bane of Bala Ged · Breaker of Creation · Cityscape
  Leveler · Darksteel Monolith · Devourer of Destiny · Emrakul, the Promised End ·
  Emrakul, the World Anew · It That Betrays · Kozilek, Butcher of Truth · Kozilek, the
  Great Distortion · Not of This World · Pathrazer of Ulamog · Portal to Phyrexia ·
  Sandstone Oracle · Sire of Seven Deaths · Spawnbed Protector · Spine of Ish Sah ·
  Summon: Bahamut · Ugin, Eye of the Storms · Ugin, the Spirit Dragon · Ulamog, the
  Ceaseless Hunger · Ulamog, the Defiler · Ulamog, the Infinite Gyre · Void Winnower

### Support creatures & tribal engines (7)

- Anticausal Vestige · Conduit of Ruin · Crashing Drawbridge · Glaring Fleshraker ·
  It That Heralds the End · Roaming Throne · Thought-Knot Seer

### Interaction (3)

- Kozilek's Command · Oblivion Stone · Warping Wail

### Draw & engines (5)

- Coveted Jewel · Lithoform Engine · Scroll Rack · The One Ring *(GC)* ·
  Vanquisher's Banner *(naming Eldrazi)*

### Haste & protection (2)

- Lightning Greaves · Swiftfoot Boots

### Cost reducer (1)

- Urza's Incubator *(naming Eldrazi)*

### Ramp — rocks & dorks (13)

- Basalt Monolith · Everflowing Chalice · Gilded Lotus · Hedron Archive · Mana Vault *(GC)* ·
  The Mightstone and Weakstone · Mind Stone · Ornithopter of Paradise · Palladium Myr ·
  Sol Ring · Thought Vessel · Thran Dynamo · Worn Powerstone

### Ramp — fetch & doubling (5)

- Burnished Hart · Expedition Map · Forsaken Monument · Solemn Simulacrum · Wayfarer's Bauble

### Lands (37)

- 10 Wastes
- Ancient Tomb *(GC)* · Ash Barrens · Blast Zone · Bonders' Enclave · Buried Ruin ·
  Cavern of Souls · Crystal Vein · Darksteel Citadel · Eldrazi Temple · Eye of Ugin ·
  Inventors' Fair · Myriad Landscape · Path of Ancestry ·
  Reliquary Tower · Rogue's Passage · Sanctum of Ugin · Scavenger Grounds · Shrine of the
  Forsaken Gods · Temple of the False God · Tomb of the Spirit Dragon · Ugin's Labyrinth ·
  Urza's Mine · Urza's Power Plant · Urza's Saga · Urza's Tower · Urza's Workshop ·
  Zhalfirin Void

-----

## Piloting Notes (for borrowers)

**Mulligan.** Keep a hand with two or more mana rocks (or lands that make two mana, like
Ancient Tomb and Eldrazi Temple) plus any big Eldrazi. What this deck runs short of is mana,
not threats — with 26 big spells you will draw them — so mulligan hands that can't reach
6–7 mana by turn 4 or 5. The trap keep is 4 lands and 3 titans with no rocks.

**Sequencing.** Zhulodok first at 6 — never lead a titan into an empty board when one more
turn makes it three spells. Cast the BIGGEST affordable payload first (bigger MV = better
cascade ceiling). Hold Not of This World up once a titan is on board. Conduit of Ruin's
top-tutor: take the draw before cascading, or the topped titan gets bottomed.

**Threats & timing.** You cannot race the combo decks — disrupt instead: Thought-Knot
their key turn, land Void Winnower (their even-MV counters and combo pieces go blank),
Ugin EotS eats a colored piece per cast. Expect focus fire once annihilator triggers start;
Breaker/Sire/wards make single-target answers terrible against you — the table's out is a
wipe, so bait it before committing the second titan. All Is Dust is YOUR wipe — it costs
you nothing; cast it the turn before the alpha, not after theirs.

-----

## Changelog

- **2026-12-05:** **Physical-build swaps** (cards not found / contended at sleeve-up):
  −3 Wastes −Mikokoro → +Urza's Tower/Mine/Power Plant/Workshop (all free; Expedition Map
  now finds the missing Tron piece; Workshop counts Urza's Saga, needs 3+ artifacts);
  −Ultima, Origin of Oblivion → +Ornithopter of Paradise (cheaper ramp);
  −Strionic Resonator (both copies deployed elsewhere) → +Vanquisher's Banner naming
  Eldrazi (draws on cascade casts). Lab re-run 40k: **decap T9 / table T11 held**
  (none of the six in/out cards except Ornithopter-as-rock is modelled — quality swap,
  not a speed claim). List `eldrazi-stampede-chaos-20261205.txt`; 20260808 archived.
- **2026-08-08:** **FULL REBUILD — Maelstrom Wanderer (Temur) → Zhulodok, Void Gorger
  (100% colorless), user-directed cascade-Timmy conversion.** All 99 verified free
  (`free_pool.py --check`; 7 first-draft conflicts swapped out: Sensei's Top→Scroll Rack,
  Skullclamp→Sandstone Oracle, Akroma's Memorial→Crashing Drawbridge, Mystic
  Forge→Pathrazer, War Room→Mikokoro, Command Beacon+Gemstone Caverns→Wastes 12-13).
  GC 3/3: +The One Ring; Grim Monolith excluded by cap. New lab `zhu_clock_lab.py`
  (40k, seed 20260808): **decap T9 / table T11**; esc_clock_lab retired to historical
  (pinned to archived list). Registry commander/lab/cc updated; delay_lab answer spec
  re-derived (Kozilek's Command only); lock_lab pin updated. Incidental Basalt Monolith +
  Forsaken Monument infinite {C} documented (no outlet in 99; pod-sanctioned). Rules
  research: Roaming Throne does NOT double cast/cascade triggers (CR 109.2) — kept for
  battlefield triggers only. Pod-overlay oracles (pod_gauntlet / framework_bakeoff /
  self_meta / vs_dragon / finisher_mixture / kb_content kill-trees) still hold
  Wanderer-era harvests — re-harvest pending. During the availability pass a `free_pool.py`
  bug was found and fixed: Scryfall art-series entries shadowed 1,048 real cards
  (regression-tested).

- **2026-06-13 (Wanderer era, historical):** esc_clock_lab falsified "Goldfish T6-8" —
  decap T8 / table T12. See archived Summary in git history for the full Wanderer-era
  record (audits 2026-05-08/16).

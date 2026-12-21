# Kill trees — a deck's win lines as a decision diagram

Backlog #4. Each tree reads top-to-bottom as the decision a pilot actually makes:
**try the fastest available kill line; if its pieces aren't assembled, fall to the
next.** The lines, their pieces, and their clocks come straight from the deck's
`*_clock_lab.py` (KILL CHECKS, cheapest-first) and its audited Summary — this is
pure visualization, not a new model.

Leaf colours: 🩷 **combo** (deterministic/loop) · 💙 **table** (all-opponent
drain/poison) · 🧡 **combat** (focus-fire one opponent = decap) · 💚 **enabler**
(tutor/reset that feeds another line). The dashed lane is an **always-on**
background clock that ticks regardless of which line you assemble.

Styling is **dark-theme-safe**: every node sets an explicit text colour, so the
diagrams stay legible under a dark viewer (e.g. gruvbox in Obsidian) where nodes
otherwise inherit a light foreground and wash out, as well as on GitHub light/dark.

Generate with `python scripts/kill_tree.py <deck>` (`--list` for encoded decks,
`--all` for every one); the `.mmd` files here are the output. GitHub renders the
fenced ` ```mermaid ` blocks below natively; the Mermaid Chart tool validated them.
All **17 active decks** are encoded (the 4 detailed showcases below, then the rest);
the dashboard deck pages render the same ladders natively.

---

## Radiation Sickness — The Wise Mothman

Five lines that nearly all kill the **whole table at once** (the rad/drain engine
hits every opponent), so decap and table converge — and a passive rad drain that
closes on its own around T10 even if no combo lands.

```mermaid
flowchart TD
    classDef root fill:#3c3836,color:#fbf1c7,stroke:#fabd2f,stroke-width:3px;
    classDef ask fill:#ebdbb2,color:#1d2021,stroke:#7c6f64,stroke-width:1.5px;
    classDef combo fill:#f5b8d6,color:#1d2021,stroke:#b16286,stroke-width:2px;
    classDef table fill:#aed1f0,color:#1d2021,stroke:#458588,stroke-width:2px;
    classDef combat fill:#fec07c,color:#1d2021,stroke:#d65d0e,stroke-width:2px;
    classDef enabler fill:#b8e6a0,color:#1d2021,stroke:#689d6e,stroke-width:2px;
    classDef bg fill:#cbe8b8,color:#1d2021,stroke:#689d6e,stroke-width:1.5px,stroke-dasharray:5 4;
    classDef stall fill:#d5c4a1,color:#3c3836,stroke:#928374,stroke-width:1.5px;

    S(["The Wise Mothman resolved<br/>rad counters tick every opponent's main phase"]):::root
    S --> A1{"Mindcrank + Bloodchief Ascension<br/>(3 quest counters live)"}:::ask
    A1 -- assembled --> K1["<b>infinite mill → drain loop</b><br/>⏱ table T7"]:::combo
    A1 --> A2{"Simic Ascendancy reaches<br/>20 growth counters"}:::ask
    A2 -- assembled --> K2["<b>win at your upkeep</b><br/>⏱ table T8–9"]:::combo
    A2 --> A3{"Triumph of the Hordes<br/>+ a wide creature board"}:::ask
    A3 -- assembled --> K3["<b>+1/+1, trample & INFECT → 10 poison</b><br/>⏱ table T8"]:::table
    A3 --> A4{"counter-grown creatures connect<br/>(fallback)"}:::ask
    A4 -- assembled --> K4["<b>focus one opponent</b><br/>⏱ decap T7"]:::combat
    A4 -- not yet --> STALL["keep ticking rad + stacking counters —<br/>the passive drain closes ~T10"]:::stall
    BG[["rad counters + proliferate<br/>(Vorinclex / Tekuthal / Inexorable Tide)"]]:::bg
    BG -. always on .-> KBG["<b>all-opponent rad drain</b><br/>⏱ table ~T10"]:::table
```

## Diminishing Returns — Teysa Karlov

Five distinct closing lines, all routed through Teysa (every death trigger fires
twice) — one deterministic loop, three drains, a reset, plus a tutor that can
fetch the missing piece of any of them. The table clock is slow (T12+): this deck
disrupts and grinds, it doesn't race.

```mermaid
flowchart TD
    classDef root fill:#3c3836,color:#fbf1c7,stroke:#fabd2f,stroke-width:3px;
    classDef ask fill:#ebdbb2,color:#1d2021,stroke:#7c6f64,stroke-width:1.5px;
    classDef combo fill:#f5b8d6,color:#1d2021,stroke:#b16286,stroke-width:2px;
    classDef table fill:#aed1f0,color:#1d2021,stroke:#458588,stroke-width:2px;
    classDef combat fill:#fec07c,color:#1d2021,stroke:#d65d0e,stroke-width:2px;
    classDef enabler fill:#b8e6a0,color:#1d2021,stroke:#689d6e,stroke-width:2px;
    classDef bg fill:#cbe8b8,color:#1d2021,stroke:#689d6e,stroke-width:1.5px,stroke-dasharray:5 4;
    classDef stall fill:#d5c4a1,color:#3c3836,stroke:#928374,stroke-width:1.5px;

    S(["Teysa Karlov online<br/>every death trigger fires TWICE"]):::root
    S --> A1{"Gravecrawler + Phyrexian Altar<br/>+ a sac outlet"}:::ask
    A1 -- assembled --> K1["<b>infinite deaths → drain (deterministic)</b><br/>⏱ table T9+"]:::combo
    A1 --> A2{"Gray Merchant of Asphodel<br/>+ heavy black devotion"}:::ask
    A2 -- assembled --> K2["<b>ETB drain ×2</b><br/>⏱ table"]:::table
    A2 --> A3{"Kokusho, the Evening Star<br/>+ a sac outlet"}:::ask
    A3 -- assembled --> K3["<b>5-drain ×2 each death cycle</b><br/>⏱ table"]:::table
    A3 --> A4{"Living Death<br/>(mass reanimation)"}:::ask
    A4 -- assembled --> K4["<b>refill board → re-fire every death</b><br/>⏱ reset → table"]:::table
    A4 --> A5{"Razaketh, the Foulblooded<br/>+ fodder to sacrifice"}:::ask
    A5 -- assembled --> K5["<b>tutor the missing piece of any line</b><br/>⏱ enabler"]:::enabler
    A5 --> A6{"wide token board swings<br/>(fallback)"}:::ask
    A6 -- assembled --> K6["<b>focus one opponent</b><br/>⏱ decap T9"]:::combat
    A6 -- not yet --> STALL["grind deaths — the table drain is slow (T12+);<br/>this deck disrupts, it doesn't race"]:::stall
```

## The Genome Project — Kuja, Genome Sorcerer

A **race leader** (decap T7 / table T8, lab `gp_clock_lab.py`). Unlike the combat
decks, Kuja's Wizard tokens ping **every opponent** on each noncreature cast, so
decap and table converge off the *same* ping clock instead of diverging. There's
no passive lane — pings need casts — so the ladder is an escalation: stack
multipliers for a one-spell kill, or chain cheap spells; the combat leaf is a
minor fallback, not a separate slow clock.

```mermaid
flowchart TD
    classDef root fill:#3c3836,color:#fbf1c7,stroke:#fabd2f,stroke-width:3px;
    classDef ask fill:#ebdbb2,color:#1d2021,stroke:#7c6f64,stroke-width:1.5px;
    classDef combo fill:#f5b8d6,color:#1d2021,stroke:#b16286,stroke-width:2px;
    classDef table fill:#aed1f0,color:#1d2021,stroke:#458588,stroke-width:2px;
    classDef combat fill:#fec07c,color:#1d2021,stroke:#d65d0e,stroke-width:2px;
    classDef enabler fill:#b8e6a0,color:#1d2021,stroke:#689d6e,stroke-width:2px;
    classDef bg fill:#cbe8b8,color:#1d2021,stroke:#689d6e,stroke-width:1.5px,stroke-dasharray:5 4;
    classDef stall fill:#d5c4a1,color:#3c3836,stroke:#928374,stroke-width:1.5px;

    S(["Kuja resolved — Wizard tokens ping EVERY opponent on each noncreature cast<br/>transforms to Trance Kuja (×2 ALL Wizard damage) at 4 Wizards"]):::root
    S --> A1{"Trance Kuja + City on Fire (×3 all dmg)<br/>and/or Harmonic Prodigy / Roaming Throne"}:::ask
    A1 -- assembled --> K1["<b>12–16+ damage per opponent per spell → one or two casts kill the table</b><br/>⏱ table T7"]:::combo
    A1 --> A2{"Trance Kuja + 4 Wizard tokens<br/>(Birgi / Storm-Kiln refund the mana)"}:::ask
    A2 -- assembled --> K2["<b>8 dmg per opponent per noncreature cast → ~5 cheap casts</b><br/>⏱ table T8"]:::table
    A2 --> A3{"stocked graveyard + Mizzix's Mastery<br/>(Dawn Warriors' Legacy) or Underworld Breach"}:::ask
    A3 -- assembled --> K3["<b>recast every i/s from the yard — each a REAL cast = full pings</b><br/>⏱ table T7–8"]:::combo
    A3 --> A4{"mana flood (Mana Geyser / Neheb / Jeska's Will)<br/>or 50 life via Aetherflux Reservoir"}:::ask
    A4 -- assembled --> K4["<b>board-independent table drain / 50-life laser</b><br/>⏱ table (backup)"]:::table
    A4 --> A5{"Trance Kuja + a Wizard board<br/>(Trance doubles Wizard power) (fallback)"}:::ask
    A5 -- assembled --> K5["<b>focus one opponent</b><br/>⏱ decap T7"]:::combat
    A5 -- not yet --> STALL["build Wizards toward the 4-count transform & stock the yard —<br/>pings need CASTS (no passive drain), so dig for a multiplier + a cheap chain"]:::stall
```

## The Replication Crisis — Satya, Aetherflux Genius

A **race leader** on the decap clock (T7) but with the clock **diverging** hard —
table is T10+ — because every line is combat-gated on Satya connecting. Two fast
alpha lines (infinite combats; Brudiclad conversion), a token-flood, a disruption
line, and a slow value grind as the fallback. The whole tree rests on protecting a
3/5: that's the deck's defining vulnerability, surfaced in the stall.

```mermaid
flowchart TD
    classDef root fill:#3c3836,color:#fbf1c7,stroke:#fabd2f,stroke-width:3px;
    classDef ask fill:#ebdbb2,color:#1d2021,stroke:#7c6f64,stroke-width:1.5px;
    classDef combo fill:#f5b8d6,color:#1d2021,stroke:#b16286,stroke-width:2px;
    classDef table fill:#aed1f0,color:#1d2021,stroke:#458588,stroke-width:2px;
    classDef combat fill:#fec07c,color:#1d2021,stroke:#d65d0e,stroke-width:2px;
    classDef enabler fill:#b8e6a0,color:#1d2021,stroke:#689d6e,stroke-width:2px;
    classDef bg fill:#cbe8b8,color:#1d2021,stroke:#689d6e,stroke-width:1.5px,stroke-dasharray:5 4;
    classDef stall fill:#d5c4a1,color:#3c3836,stroke:#928374,stroke-width:1.5px;

    S(["Satya attacking — each attack makes a free token COPY of a nontoken<br/>creature you control + {E}{E} · EVERY line needs Satya to connect"]):::root
    S --> A1{"Sword of Feast and Famine on Satya<br/>+ Aggravated Assault"}:::ask
    A1 -- assembled --> K1["<b>combat untaps all lands → infinite combats → infinite tokens + ETBs</b><br/>⏱ decap T6–7"]:::combo
    A1 --> A2{"Brudiclad + a token pile<br/>+ a fat Satya copy (Inferno Titan)"}:::ask
    A2 -- assembled --> K2["<b>convert every token into the bomb → lethal alpha (no infinite needed)</b><br/>⏱ decap T7"]:::combat
    A2 --> A3{"Adeline + Anointed Procession"}:::ask
    A3 -- assembled --> K3["<b>~6 humans per attack + doubled Satya token → wide alpha swing</b><br/>⏱ decap T7–8"]:::combat
    A3 --> A4{"Satya copies Zealous Conscripts<br/>(+ Strionic Resonator / Aggravated Assault)"}:::ask
    A4 -- assembled --> K4["<b>steal the pod's best permanents, one per combat</b><br/>⏱ disrupt → decap"]:::enabler
    A4 --> A5{"repeated ETB copies (Inferno Titan ping,<br/>Cloudblazer draw, Skyclave exile) (fallback)"}:::ask
    A5 -- assembled --> K5["<b>grind the pod out over 3–4 combats</b><br/>⏱ table T10+"]:::table
    A5 -- not yet --> STALL["Satya must survive as a 3/5 through combat — protect her<br/>(Greaves / Boots / Slip Out the Back) and hold for a safe swing"]:::stall
```

## Lorehold Spirits — Quintorius, History Chaser

Spirit go-wide off Quintorius's −4 alpha, a Purphoros table-ping line, and the Reveillark / Karmic Guide / Goblin Bombardment loop as the combo.

```mermaid
flowchart TD
    classDef root fill:#3c3836,color:#fbf1c7,stroke:#fabd2f,stroke-width:3px;
    classDef ask fill:#ebdbb2,color:#1d2021,stroke:#7c6f64,stroke-width:1.5px;
    classDef combo fill:#f5b8d6,color:#1d2021,stroke:#b16286,stroke-width:2px;
    classDef table fill:#aed1f0,color:#1d2021,stroke:#458588,stroke-width:2px;
    classDef combat fill:#fec07c,color:#1d2021,stroke:#d65d0e,stroke-width:2px;
    classDef enabler fill:#b8e6a0,color:#1d2021,stroke:#689d6e,stroke-width:2px;
    classDef bg fill:#cbe8b8,color:#1d2021,stroke:#689d6e,stroke-width:1.5px,stroke-dasharray:5 4;
    classDef stall fill:#d5c4a1,color:#3c3836,stroke:#928374,stroke-width:1.5px;

    S(["Quintorius (planeswalker) resolved<br/>each time cards LEAVE your graveyard → a 3/2 Spirit (one per event)"]):::root
    S --> A1{"Quintorius −4 (ready ~1 turn after landing) + 4+ Spirits<br/>(Akroma's Will / anthems pile on)"}:::ask
    A1 -- assembled --> K1["<b>Spirits gain double strike + vigilance → lethal alpha across the table</b><br/>⏱ table T7–9"]:::combat
    A1 --> A2{"Purphoros + Anointed Procession<br/>+ a recursion turn (3 events)"}:::ask
    A2 -- assembled --> K2["<b>2→4 dmg to EACH opp per Spirit ETB → ~12 to each opp passively</b><br/>⏱ table T7–9"]:::table
    A2 --> A3{"Moonshaker Cavalry ETB<br/>+ a wide Spirit board (Procession / Patchwork)"}:::ask
    A3 -- assembled --> K3["<b>all creatures gain flying + a counter → one-turn lethal swing on one opp</b><br/>⏱ decap T7–9"]:::combat
    A3 --> A4{"Reveillark + Karmic Guide + Goblin Bombardment<br/>+ a ≤2-power creature in yard"}:::ask
    A4 -- assembled --> K4["<b>unbounded sac loop → arbitrary GB damage + arbitrary Spirits</b><br/>⏱ table T7–8"]:::combo
    A4 --> A5{"Patchwork Banner + Balefire Liege + Tocasia's Welcome<br/>(Quintorius & Moonshaker down) (fallback)"}:::ask
    A5 -- assembled --> K5["<b>anthem + 3-per-RW-cast chip → 3–4 turn grindout</b><br/>⏱ table T9–11"]:::table
    A5 -- not yet --> STALL["run Quintorius +1 to fill the yard + dig; deploy recursion + a multiplier —<br/>every recursion event is a Spirit, so build toward the −4 alpha"]:::stall
```

## Earthbend the Meta — Toph, the First Metalbender

Lands-matter: Scute Swarm + Purphoros table ping, Triumph infect, and All Will Be One counter-burn — decap and table both land in the T7–9 window.

```mermaid
flowchart TD
    classDef root fill:#3c3836,color:#fbf1c7,stroke:#fabd2f,stroke-width:3px;
    classDef ask fill:#ebdbb2,color:#1d2021,stroke:#7c6f64,stroke-width:1.5px;
    classDef combo fill:#f5b8d6,color:#1d2021,stroke:#b16286,stroke-width:2px;
    classDef table fill:#aed1f0,color:#1d2021,stroke:#458588,stroke-width:2px;
    classDef combat fill:#fec07c,color:#1d2021,stroke:#d65d0e,stroke-width:2px;
    classDef enabler fill:#b8e6a0,color:#1d2021,stroke:#689d6e,stroke-width:2px;
    classDef bg fill:#cbe8b8,color:#1d2021,stroke:#689d6e,stroke-width:1.5px,stroke-dasharray:5 4;
    classDef stall fill:#d5c4a1,color:#3c3836,stroke:#928374,stroke-width:1.5px;

    S(["Toph resolved — your nontoken artifacts are LANDS (each artifact ETB is a landfall)<br/>end step earthbends a land into a 0/0+counters creature"]):::root
    S --> A1{"Scute Swarm at 6+ lands + Purphoros<br/>(+ Impact Tremors / Cathars' Crusade)"}:::ask
    A1 -- assembled --> K1["<b>each landfall copies Scute → 2 dmg to EACH opp per body → 20+ to each opp</b><br/>⏱ table T7–9"]:::table
    A1 --> A2{"Triumph of the Hordes<br/>+ 3 earthbent lands at 4+ counters"}:::ask
    A2 -- assembled --> K2["<b>+1/+1, trample & INFECT → 10 poison kills regardless of life</b><br/>⏱ table T7–9"]:::table
    A2 --> A3{"All Will Be One + amplifier suite<br/>(Hardened Scales / Earth Crystal / Doubling Season)"}:::ask
    A3 -- assembled --> K3["<b>each +1/+1 counter placed → that much to ONE opp; earthbend 2 = 12+</b><br/>⏱ decap T7–9"]:::combat
    A3 --> A4{"Toph, Greatest Earthbender (double strike)<br/>+ 3–4 earthbent lands (8–24 each)"}:::ask
    A4 -- assembled --> K4["<b>land-creatures swing for lethal double-strike damage on one opp</b><br/>⏱ decap T7–9"]:::combat
    A4 --> A5{"Moraug + multiple land drops<br/>+ double-strike land-creatures (fallback)"}:::ask
    A5 -- assembled --> K5["<b>3–5 extra combat phases → lethal through accumulated steps on one opp</b><br/>⏱ decap T7–9"]:::combat
    A5 -- not yet --> STALL["ramp + animate lands each end step, stacking counters under the amplifier suite —<br/>the deck doesn't tutor, so dig for a finisher while Scute snowballs"]:::stall
```

## The Exile's Return — Fire Lord Zuko

The Zuko counter-stack commander-damage line is the real clock (decap T8); the Hellkite Charger + Sozin's Comet infinite-combats is the rare marquee (table T10).

```mermaid
flowchart TD
    classDef root fill:#3c3836,color:#fbf1c7,stroke:#fabd2f,stroke-width:3px;
    classDef ask fill:#ebdbb2,color:#1d2021,stroke:#7c6f64,stroke-width:1.5px;
    classDef combo fill:#f5b8d6,color:#1d2021,stroke:#b16286,stroke-width:2px;
    classDef table fill:#aed1f0,color:#1d2021,stroke:#458588,stroke-width:2px;
    classDef combat fill:#fec07c,color:#1d2021,stroke:#d65d0e,stroke-width:2px;
    classDef enabler fill:#b8e6a0,color:#1d2021,stroke:#689d6e,stroke-width:2px;
    classDef bg fill:#cbe8b8,color:#1d2021,stroke:#689d6e,stroke-width:1.5px,stroke-dasharray:5 4;
    classDef stall fill:#d5c4a1,color:#3c3836,stroke:#928374,stroke-width:1.5px;

    S(["Fire Lord Zuko resolved<br/>each cast-from-exile + each permanent entering from exile puts +1/+1 on EACH creature you control"]):::root
    S --> A1{"blink + cast-from-exile engine running<br/>(Panharmonicon doubles enters-events) → Zuko 7+ power"}:::ask
    A1 -- assembled --> K1["<b>counter-pumped board + 21 Zuko commander damage in ~3 swings</b><br/>⏱ decap T7–8"]:::combat
    A1 --> A2{"Hellkite Charger + Sozin's Comet<br/>(firebending 5 on all; only Diabolic Intent finds either)"}:::ask
    A2 -- assembled --> K2["<b>20R combat income pays Hellkite's 5RR → infinite extra combats → table</b><br/>⏱ table T10"]:::combo
    A2 --> A3{"The Legend of Roku III → Avatar Roku<br/>(4/4 firebending 4)"}:::ask
    A3 -- assembled --> K3["<b>attacks for 4R, funds dragon-token activations — backup when blink is down</b><br/>⏱ decap T11+"]:::combat
    A3 --> A4{"Sun Titan attacks → return a ≤MV3 permanent<br/>(+ a blink piece to re-loop it) (fallback)"}:::ask
    A4 -- assembled --> K4["<b>rebuild the engine every attack → grind out, very durable post-wipe</b><br/>⏱ decap (slow/durable)"]:::enabler
    A4 -- not yet --> STALL["land an impulse-draw or blinker, then a doubler (Panharmonicon) / repeating blink<br/>(Teleportation Circle, Airbender Ascension, Norin) — pile counters until Zuko swings"]:::stall
```

## Zero-Sum Game — Witherbloom, the Balancer

The Exquisite Blood lifeloop is commander-INDEPENDENT (table T9), with a Chain of Smog two-card drain and the slower affinity infinite as resilience.

```mermaid
flowchart TD
    classDef root fill:#3c3836,color:#fbf1c7,stroke:#fabd2f,stroke-width:3px;
    classDef ask fill:#ebdbb2,color:#1d2021,stroke:#7c6f64,stroke-width:1.5px;
    classDef combo fill:#f5b8d6,color:#1d2021,stroke:#b16286,stroke-width:2px;
    classDef table fill:#aed1f0,color:#1d2021,stroke:#458588,stroke-width:2px;
    classDef combat fill:#fec07c,color:#1d2021,stroke:#d65d0e,stroke-width:2px;
    classDef enabler fill:#b8e6a0,color:#1d2021,stroke:#689d6e,stroke-width:2px;
    classDef bg fill:#cbe8b8,color:#1d2021,stroke:#689d6e,stroke-width:1.5px,stroke-dasharray:5 4;
    classDef stall fill:#d5c4a1,color:#3c3836,stroke:#928374,stroke-width:1.5px;

    S(["go wide cheaply (dorks / Bitterblossom / Saprolings)<br/>Witherbloom's instant/sorcery affinity discounts your tutors & rituals<br/>(the primary lifeloop is commander-INDEPENDENT)"]):::root
    S --> A1{"a blood-half (Exquisite Blood / Bloodthirsty Conqueror)<br/>+ a vito-half (Vito / Sanguine Bond / Enduring Tenacity / Defiant Bloodlord)<br/>+ any life event (combat, Cauldron Familiar, a sac)"}:::ask
    A1 -- assembled --> K1["<b>the loop drains the whole table one player at a time, at instant speed</b><br/>⏱ table T9"]:::combo
    A1 --> A2{"Chain of Smog + Witherbloom Apprentice<br/>(no board, no commander needed)"}:::ask
    A2 -- assembled --> K2["<b>target yourself → infinite magecraft copies → 1–2 to each opp per copy</b><br/>⏱ table"]:::combo
    A2 --> A3{"Witherbloom + 4+ creatures + Sprout Swarm<br/>(or Lab Rats + Phyrexian Altar) + Witherbloom Apprentice"}:::ask
    A3 -- assembled --> K3["<b>infinite free casts → magecraft drains the table</b><br/>⏱ table (later)"]:::combo
    A3 --> A4{"Razaketh, the Foulblooded + tokens to sacrifice"}:::ask
    A4 -- assembled --> K4["<b>2 life + a token each → tutor the missing loop piece at instant speed</b><br/>⏱ enabler"]:::enabler
    A4 --> A5{"Bitterblossom fliers + Tendershoot + Hornet Queen<br/>(fallback)"}:::ask
    A5 -- assembled --> K5["<b>focus one opponent — irrelevant as a clock, real as loop ignition</b><br/>⏱ decap T12+"]:::combat
    A5 -- not yet --> STALL["build a token board (affinity discounts + sac fodder + ignition) and dig<br/>with the tutors for a blood-half + a vito-half — the loop is the deck"]:::stall
```

## Curse of the Scarab — The Scarab God

The Scarab God upkeep drain is the always-on table lane (~T11); Gray Merchant burst and lord-pumped combat are the faster decap (~T8).

```mermaid
flowchart TD
    classDef root fill:#3c3836,color:#fbf1c7,stroke:#fabd2f,stroke-width:3px;
    classDef ask fill:#ebdbb2,color:#1d2021,stroke:#7c6f64,stroke-width:1.5px;
    classDef combo fill:#f5b8d6,color:#1d2021,stroke:#b16286,stroke-width:2px;
    classDef table fill:#aed1f0,color:#1d2021,stroke:#458588,stroke-width:2px;
    classDef combat fill:#fec07c,color:#1d2021,stroke:#d65d0e,stroke-width:2px;
    classDef enabler fill:#b8e6a0,color:#1d2021,stroke:#689d6e,stroke-width:2px;
    classDef bg fill:#cbe8b8,color:#1d2021,stroke:#689d6e,stroke-width:1.5px,stroke-dasharray:5 4;
    classDef stall fill:#d5c4a1,color:#3c3836,stroke:#928374,stroke-width:1.5px;

    S(["The Scarab God resolved (~T5)<br/>flood the board with Zombies (tribal + tokens + reanimation)<br/>Zombie count drives drain, draw & combat"]):::root
    S --> A1{"Gray Merchant of Asphodel ETB<br/>(devotion 6–10; recur via Reanimate / Necromancy / Scarab activated)"}:::ask
    A1 -- assembled --> K1["<b>each opponent loses your black devotion on ETB; recurs for repeat bursts</b><br/>⏱ table (fastest non-combo)"]:::table
    A1 --> A2{"Warren Soultrader + Gravecrawler + Plague Belcher<br/>(Rule 0)"}:::ask
    A2 -- assembled --> K2["<b>sac/recast Gravecrawler loop → each cycle drains 1; up to 39 at 40 life</b><br/>⏱ table T8+"]:::combo
    A2 --> A3{"Rooftop Storm + Necroduality + Diregraf Colossus"}:::ask
    A3 -- assembled --> K3["<b>empty a Zombie hand for free → 12+ Zombies → 12+ Scarab drain next upkeep</b><br/>⏱ table T9–10"]:::table
    A3 --> A4{"lord-pumped Zombies (Death Baron / Warchief / Mikaeus)<br/>+ Cyclonic Rift (overload) clears blockers (fallback)"}:::ask
    A4 -- assembled --> K4["<b>focus-fire one opponent with a 4/4+ wide board</b><br/>⏱ decap T8"]:::combat
    A4 -- not yet --> STALL["grow the Zombie count + draw (Kindred Discovery); the upkeep drain is passive<br/>inevitability — board wipes feed the yard for Living Death, so don't fear them"]:::stall
    BG[["a wide Zombie board live"]]:::bg
    BG -. always on .-> KBG["<b>each opponent loses X = Zombies you control, every upkeep (no mana/attack)</b><br/>⏱ table ~T11"]:::table
```

## Ms. Bumbleflower — Ms. Bumbleflower

Plural quiet exits (2026-07-03 package): the Intruder Alarm loop (table on assembly), a Reprieve-shortcut Approach of the Second Sun (table T9–10), the Jolrael full-hand alpha (decap T8), and Willbreaker theft — close-mixture 60% combat / 32% Approach / 8% Alarm.

```mermaid
flowchart TD
    classDef root fill:#3c3836,color:#fbf1c7,stroke:#fabd2f,stroke-width:3px;
    classDef ask fill:#ebdbb2,color:#1d2021,stroke:#7c6f64,stroke-width:1.5px;
    classDef combo fill:#f5b8d6,color:#1d2021,stroke:#b16286,stroke-width:2px;
    classDef table fill:#aed1f0,color:#1d2021,stroke:#458588,stroke-width:2px;
    classDef combat fill:#fec07c,color:#1d2021,stroke:#d65d0e,stroke-width:2px;
    classDef enabler fill:#b8e6a0,color:#1d2021,stroke:#689d6e,stroke-width:2px;
    classDef bg fill:#cbe8b8,color:#1d2021,stroke:#689d6e,stroke-width:1.5px,stroke-dasharray:5 4;
    classDef stall fill:#d5c4a1,color:#3c3836,stroke:#928374,stroke-width:1.5px;

    S(["Ms. Bumbleflower online (~T3–4)<br/>each spell you cast: an opp draws, +1/+1 counter (+flying) on a creature;<br/>the 2nd cast each turn → you draw two"]):::root
    S --> A1{"Intruder Alarm + Shrieking Drake / Whitemane Lion + any repeatable dork<br/>+ the commander"}:::ask
    A1 -- assembled --> K1["<b>each self-bounce recast = a Bumbleflower trigger (mana-neutral) → "target opponent<br/>draws" iterated: the table draws out on the spot (Lion = instant speed)</b><br/>⏱ table on assembly (8% of closes)"]:::combo
    A1 --> A2{"Approach of the Second Sun — 2nd cast from HAND = win<br/>(Reprieve bounces your own 1st cast back to hand: win checks CAST, not resolved)"}:::ask
    A2 -- assembled --> K2["<b>cast #1 at 7 mana → redraw it (7th from top; the engine draws 2–4/turn)<br/>or Reprieve-split (9 mana, then 7) — protected by the counter suite</b><br/>⏱ table T9–10 (32% of closes)"]:::combo
    A2 --> A3{"Jolrael, Mwonvuli Recluse + a full hand + a board<br/>(Cats / payoff creatures / stolen bodies)"}:::ask
    A3 -- assembled --> K3["<b>Jolrael's 4GG pump sets your team to X/X (X = cards in hand) → 8–12-power alpha</b><br/>⏱ decap T8"]:::combat
    A3 --> A4{"Willbreaker + aim Bumbleflower's counter at an opp's creature each cast"}:::ask
    A4 -- assembled --> K4["<b>steal a creature every spell (it flies in that turn) → swing with their own board</b><br/>⏱ decap (grindy)"]:::combat
    A4 --> A5{"Wizard Class lvl 3 + Fathom Mage"}:::ask
    A5 -- assembled --> K5["<b>every draw → counter on Fathom → may draw → draw the library at will<br/>(find an exit; Jolrael X = huge)</b><br/>⏱ enabler"]:::enabler
    A5 --> A6{"pile +1/+1 counters & flying on one carrier each cast (fallback)"}:::ask
    A6 -- assembled --> K6["<b>a single evasive counter-grown threat flies over</b><br/>⏱ decap T8+ (slowest)"]:::combat
    A6 -- not yet --> STALL["out-value the table — chain cantrips for the 2nd-cast draw-two, deploy draw payoffs,<br/>hold up the deep counter/removal suite; close from dominance via whichever quiet exit assembles<br/>(mixture 60% combat / 32% Approach / 8% Alarm — lab 2026-07-03)"]:::stall
```

## Eldrazi Stampede Chaos — Zhulodok, Void Gorger

Rebuilt 2026-08-08 as colorless Zhulodok: every titan cast from hand cascades twice. Titan focus-fire is the decap (T9); Summon: Bahamut's Mega Flare and Glaring Fleshraker chip close the table (T11, `zhu_clock_lab.py`).

```mermaid
flowchart TD
    classDef root fill:#3c3836,color:#fbf1c7,stroke:#fabd2f,stroke-width:3px;
    classDef ask fill:#ebdbb2,color:#1d2021,stroke:#7c6f64,stroke-width:1.5px;
    classDef combo fill:#f5b8d6,color:#1d2021,stroke:#b16286,stroke-width:2px;
    classDef table fill:#aed1f0,color:#1d2021,stroke:#458588,stroke-width:2px;
    classDef combat fill:#fec07c,color:#1d2021,stroke:#d65d0e,stroke-width:2px;
    classDef enabler fill:#b8e6a0,color:#1d2021,stroke:#689d6e,stroke-width:2px;
    classDef bg fill:#cbe8b8,color:#1d2021,stroke:#689d6e,stroke-width:1.5px,stroke-dasharray:5 4;
    classDef stall fill:#d5c4a1,color:#3c3836,stroke:#928374,stroke-width:1.5px;

    S(["Zhulodok resolved — every colorless spell with MV 7+ cast from HAND cascades twice<br/>(each titan is three spells: the titan plus two free hits that cost less)"]):::root
    S --> A1{"Zhulodok + any MV 7+ titan from hand<br/>(26 payload spells fill the slot; no single must-have card)"}:::ask
    A1 -- assembled --> K1["<b>cast trigger (Ulamog exiles two permanents) + two free cascade hits → 7–13 power focuses one opponent; annihilator strips their board</b><br/>⏱ decap T9"]:::combat
    A1 --> A2{"Summon: Bahamut cast from hand (MV 9 → double cascade)<br/>and kept until chapter IV, three turns later"}:::ask
    A2 -- assembled --> K2["<b>Mega Flare: damage equal to the total MV of your other permanents to EACH opponent → a board of titans deals 30–60 to the table</b><br/>⏱ table T11"]:::table
    A2 --> A3{"Glaring Fleshraker on board"}:::ask
    A3 -- assembled --> K3["<b>every colorless creature that enters (cascade hits included) deals 1 to each opponent → chip that softens the whole table</b><br/>⏱ chip (table)"]:::enabler
    A3 --> A4{"Ulamog, the Ceaseless Hunger attacking<br/>(fallback)"}:::ask
    A4 -- assembled --> K4["<b>each attack exiles the defender's top 20 cards → mills through boards that blank combat</b><br/>⏱ slow backup"]:::combat
    A4 -- not yet --> STALL["ramp on rocks and Eldrazi lands toward the next 7+ cast — It That Heralds the End takes {1} off each titan,<br/>Darksteel Monolith casts one colorless spell from hand for {0} each turn (it still double-cascades)"]:::stall
```

## The Dark Lord's Army — Sauron, the Dark Lord

An evasive Orc Army and nine Nazgûl: every connection tempts, draws four and grows the Wraiths. All Will Be One finishes without attacking.

```mermaid
flowchart TD
    classDef root fill:#3c3836,color:#fbf1c7,stroke:#fabd2f,stroke-width:3px;
    classDef ask fill:#ebdbb2,color:#1d2021,stroke:#7c6f64,stroke-width:1.5px;
    classDef combo fill:#f5b8d6,color:#1d2021,stroke:#b16286,stroke-width:2px;
    classDef table fill:#aed1f0,color:#1d2021,stroke:#458588,stroke-width:2px;
    classDef combat fill:#fec07c,color:#1d2021,stroke:#d65d0e,stroke-width:2px;
    classDef enabler fill:#b8e6a0,color:#1d2021,stroke:#689d6e,stroke-width:2px;
    classDef bg fill:#cbe8b8,color:#1d2021,stroke:#689d6e,stroke-width:1.5px,stroke-dasharray:5 4;
    classDef stall fill:#d5c4a1,color:#3c3836,stroke:#928374,stroke-width:1.5px;

    S(["Sauron, the Dark Lord on the battlefield — every opponent spell grows the Orc Army,<br/>and every time the Ring tempts you, you may discard your hand and draw four"]):::root
    S --> A1{"An Army plus evasion:<br/>Brotherhood Regalia, Minas Morgul, Rogue's Passage or The Black Gate"}:::ask
    A1 -- assembled --> K1["<b>the Army connects → the Ring tempts → draw four → repeat; one opponent dies first, then the next</b><br/>⏱ decap T7 / table T9 without blockers, T8 / T10 with them"]:::combat
    A1 --> A2{"Two or more Nazgûl and a few tempts<br/>(Wonder in the graveyard gives everyone flying)"}:::ask
    A2 -- assembled --> K2["<b>every tempt grows every Wraith; the swarm attacks beside the Army, with or without Sauron</b><br/>⏱ same clock; the backup when Sauron is countered"]:::combat
    A2 --> A3{"All Will Be One with Nazgûl or an Army<br/>(each counter placement is damage)"}:::ask
    A3 -- assembled --> K3["<b>a tempt with four Nazgûl is sixteen counters and sixteen damage, with no attack needed</b><br/>⏱ finishes players combat can't reach"]:::table
    A3 --> A4{"Monument to Endurance or the Ring's fourth ability"}:::ask
    A4 -- assembled --> K4["<b>each discarded hand or Ring-bearer hit costs every opponent 3 life</b><br/>⏱ adds to every line"]:::enabler
    A4 -- not yet --> STALL["deploy mana and Ring cards, keep a counterspell up, and let opponents' spells grow the Army"]:::stall
    BG[["Call of the Ring, a new Nazgûl or an Army connection<br/>(anything that makes the Ring tempt you)"]]:::bg
    BG -. always on .-> KBG["<b>a fresh hand of four, and a +1/+1 counter on every Wraith</b><br/>⏱ every turn once Sauron is out"]:::enabler
```

## Lightning War — Fire Lord Azula

Best-line: the Reiterate + Seething Song combo (table T9) raced against the X-burn / pinger chip on one game; Banefire deletes the counter-wall.

```mermaid
flowchart TD
    classDef root fill:#3c3836,color:#fbf1c7,stroke:#fabd2f,stroke-width:3px;
    classDef ask fill:#ebdbb2,color:#1d2021,stroke:#7c6f64,stroke-width:1.5px;
    classDef combo fill:#f5b8d6,color:#1d2021,stroke:#b16286,stroke-width:2px;
    classDef table fill:#aed1f0,color:#1d2021,stroke:#458588,stroke-width:2px;
    classDef combat fill:#fec07c,color:#1d2021,stroke:#d65d0e,stroke-width:2px;
    classDef enabler fill:#b8e6a0,color:#1d2021,stroke:#689d6e,stroke-width:2px;
    classDef bg fill:#cbe8b8,color:#1d2021,stroke:#689d6e,stroke-width:1.5px,stroke-dasharray:5 4;
    classDef stall fill:#d5c4a1,color:#3c3836,stroke:#928374,stroke-width:1.5px;

    S(["Fire Lord Azula attacking — every spell you cast that combat is COPIED<br/>(3× with Twinning Staff); she only needs to be DECLARED as an attacker, not connect"]):::root
    S --> A1{"Reiterate + Seething Song (infinite red mana)<br/>or Narset's Reversal + Frantic Search / Turnabout / Storm-Kiln"}:::ask
    A1 -- assembled --> K1["<b>infinite mana/draw → Torment of Hailfire / multikicked Comet Storm = dead table</b><br/>⏱ table T9"]:::combo
    A1 --> A2{"Azula attacking + an X-finisher (Crackle / Comet Storm)<br/>doubled by Twinning Staff / Galvanic Iteration"}:::ask
    A2 -- assembled --> K2["<b>Crackle X=3 ×Twinning = 45 to each opp; chip from Guttersnipe / Vivi pingers</b><br/>⏱ table T11 / decap T10"]:::table
    A2 --> A3{"Banefire X≥5 (uncounterable, can't be prevented)<br/>copied by Azula + a flash enabler"}:::ask
    A3 -- assembled --> K3["<b>delete the counter-wall player — ignores countermagic</b><br/>⏱ decap"]:::combat
    A3 --> A4{"flash enabler + Yawgmoth's Will / Past in Flames / Invoke Calamity<br/>(replay the yard in Azula's combat)"}:::ask
    A4 -- assembled --> K4["<b>every replayed spell copied → 40+ damage (non-infinite, dies to gy hate)</b><br/>⏱ table (fragile backup)"]:::enabler
    A4 -- not yet --> STALL["tutor toward one loop piece + a sink and kill on YOUR turn<br/>(Abolisher can't stop a kill cast in your own combat); burn doubles as removal — delete Grand Abolisher on sight"]:::stall
```

## The Grand Design — Atraxa, Grand Unifier

Craterhoof is the working finisher (decap T9, tutorable); Defense of the Heart cheats it in, Razaketh chains to it, and Finale X≥10 is the late ceiling.

```mermaid
flowchart TD
    classDef root fill:#3c3836,color:#fbf1c7,stroke:#fabd2f,stroke-width:3px;
    classDef ask fill:#ebdbb2,color:#1d2021,stroke:#7c6f64,stroke-width:1.5px;
    classDef combo fill:#f5b8d6,color:#1d2021,stroke:#b16286,stroke-width:2px;
    classDef table fill:#aed1f0,color:#1d2021,stroke:#458588,stroke-width:2px;
    classDef combat fill:#fec07c,color:#1d2021,stroke:#d65d0e,stroke-width:2px;
    classDef enabler fill:#b8e6a0,color:#1d2021,stroke:#689d6e,stroke-width:2px;
    classDef bg fill:#cbe8b8,color:#1d2021,stroke:#689d6e,stroke-width:1.5px,stroke-dasharray:5 4;
    classDef stall fill:#d5c4a1,color:#3c3836,stroke:#928374,stroke-width:1.5px;

    S(["Atraxa cast — ETB reveals top 10, take one of each card type (nets 5–7 cards)<br/>fuels reanimation + flicker + Birthing Pod creature chain"]):::root
    S --> A1{"Craterhoof Behemoth + a board<br/>(hardcast 8, or Pod / Defense / reanimate / Finale X≥8 cheat it in)"}:::ask
    A1 -- assembled --> K1["<b>ETB haste: creatures gain TRAMPLE + +X/+X → overrun (reliably decaps; table slower)</b><br/>⏱ decap T9"]:::combat
    A1 --> A2{"Defense of the Heart resolves<br/>(any opponent has 3+ creatures at your upkeep)"}:::ask
    A2 -- assembled --> K2["<b>free: search 2 creatures onto battlefield (Craterhoof straight to play → immediate kill)</b><br/>⏱ decap T9"]:::enabler
    A2 --> A3{"Razaketh reanimated (Reanimate ~1 mana)<br/>+ creatures to sacrifice"}:::ask
    A3 -- assembled --> K3["<b>sac fodder, pay 2 life: tutor any card → grab Craterhoof / Finale → kill next turn</b><br/>⏱ decap T10–11"]:::enabler
    A3 --> A4{"Finale of Devastation X≥10 (12 mana, untutorable sorcery)<br/>+ a creature in play"}:::ask
    A4 -- assembled --> K4["<b>+X/+X & haste to all — but no trample, so it FOCUS-FIRES one opponent</b><br/>⏱ decap T11 (~9% of games)"]:::combat
    A4 --> A5{"Atraxa swinging (7/7 flying, vigilance, deathtouch, lifelink)<br/>+ a developed board (fallback)"}:::ask
    A5 -- assembled --> K5["<b>incremental combat — 96% of the deck's decaps; or 21 commander damage</b><br/>⏱ decap T10 / table T12+"]:::combat
    A5 -- not yet --> STALL["build the engine (reanimate a bomb T3–4, cast Atraxa T6–7, or start a Pod chain) —<br/>the deck grinds at sorcery speed; protect the kill turn behind a counter or Teferi (protection is thin)"]:::stall
```

## Crystal Sickness — Golbez, Crystal Collector

Golbez's end-step drain off a binned high-power creature (Dreadnought 12) is the table clock (T13); Urza / Thopter combat decaps ~2 turns sooner.

```mermaid
flowchart TD
    classDef root fill:#3c3836,color:#fbf1c7,stroke:#fabd2f,stroke-width:3px;
    classDef ask fill:#ebdbb2,color:#1d2021,stroke:#7c6f64,stroke-width:1.5px;
    classDef combo fill:#f5b8d6,color:#1d2021,stroke:#b16286,stroke-width:2px;
    classDef table fill:#aed1f0,color:#1d2021,stroke:#458588,stroke-width:2px;
    classDef combat fill:#fec07c,color:#1d2021,stroke:#d65d0e,stroke-width:2px;
    classDef enabler fill:#b8e6a0,color:#1d2021,stroke:#689d6e,stroke-width:2px;
    classDef bg fill:#cbe8b8,color:#1d2021,stroke:#689d6e,stroke-width:1.5px,stroke-dasharray:5 4;
    classDef stall fill:#d5c4a1,color:#3c3836,stroke:#928374,stroke-width:1.5px;

    S(["Golbez online with 8+ artifacts<br/>each end step return a creature from your yard; with 8+ artifacts EACH opponent loses life = its power"]):::root
    S --> A1{"Phyrexian Dreadnought in the yard (12 power)<br/>recur + re-bin for 1 mana each turn"}:::ask
    A1 -- assembled --> K1["<b>12 drain to each opponent every end step → ~4 cycles</b><br/>⏱ table T13"]:::table
    A1 --> A2{"Master of Etherium in the yard<br/>(= your artifact count; reads in graveyard)"}:::ask
    A2 -- assembled --> K2["<b>10+ drain to each opponent, scales with the 8-artifact board</b><br/>⏱ table T13"]:::table
    A2 --> A3{"Tezzeret, Master of the Bridge +2<br/>(X = artifacts, to EACH opponent, once/turn)"}:::ask
    A3 -- assembled --> K3["<b>stacks with Golbez → 20+ life loss per opp per turn</b><br/>⏱ table ~T11"]:::table
    A3 --> A4{"Urza's Construct (= artifacts) / 6+ flying Thopters<br/>(3/3 with Master + Stridehangar)"}:::ask
    A4 -- assembled --> K4["<b>focus-fire one opponent in the air (decap leads by ~2)</b><br/>⏱ decap T11"]:::combat
    A4 --> A5{"Mirrodin Besieged (Phyrexian)<br/>+ 15 artifact cards in YOUR graveyard (fallback)"}:::ask
    A5 -- assembled --> K5["<b>target opponent loses the game each end step (dodges lifegain/fog)</b><br/>⏱ table T13+ (slowest)"]:::table
    A5 -- not yet --> STALL["deploy artifacts toward the 8-count and bin a drain bomb (Dreadnought self-sac / Troll swampcycle / surveil);<br/>refill the hand — the engine is card draw, not the curve"]:::stall
```

## Croak and Dagger — Glarb, Calamity's Augur

The topdeck combo (rebuilt 2026-12-14): a free Sensei's Top loop into Aetherflux Reservoir — a counter-immune table kill (T8). If Top is exiled, the Springheart Nantuko landfall combo takes over, with Torment of Hailfire as the grind backup.

```mermaid
flowchart TD
    classDef root fill:#3c3836,color:#fbf1c7,stroke:#fabd2f,stroke-width:3px;
    classDef ask fill:#ebdbb2,color:#1d2021,stroke:#7c6f64,stroke-width:1.5px;
    classDef combo fill:#f5b8d6,color:#1d2021,stroke:#b16286,stroke-width:2px;
    classDef table fill:#aed1f0,color:#1d2021,stroke:#458588,stroke-width:2px;
    classDef combat fill:#fec07c,color:#1d2021,stroke:#d65d0e,stroke-width:2px;
    classDef enabler fill:#b8e6a0,color:#1d2021,stroke:#689d6e,stroke-width:2px;
    classDef bg fill:#cbe8b8,color:#1d2021,stroke:#689d6e,stroke-width:1.5px,stroke-dasharray:5 4;
    classDef stall fill:#d5c4a1,color:#3c3836,stroke:#928374,stroke-width:1.5px;

    S(["Glarb + Sensei's Divining Top online ({T}: draw a card, put Top back on top)<br/>a top-caster lets you RECAST Top off the library — free with Bolas's Citadel (1 life) or a cost-reducer → draw the deck"]):::root
    S --> A1{"Sensei's Top + Bolas's Citadel, OR + Mystic Forge / Reality Chip / Fortune Teller's Talent level 2<br/>with Geist of Saint Thalia / Etherium Sculptor / Savvy Trader making Top free"}:::ask
    A1 -- assembled --> K1["<b>loop Top → draw the library, find Aetherflux Reservoir → bank life → Pay 50: deal 50 to each opponent<br/>(a counter-immune ability; Laboratory Maniac wins instead if Reservoir is gone)</b><br/>⏱ table T8"]:::combo
    A1 --> A2{"Top gone? Springheart Nantuko bestowed on a land Ba Sing Se earthbent<br/>+ Lotus Cobra or Nissa, Resurgent Animist + a land drop"}:::ask
    A2 -- assembled --> K2["<b>each landfall pays for another copy of the land → unlimited lands, so unlimited mana next turn<br/>→ Torment of Hailfire / Finale of Devastation X≥10, or Aesi draws the deck into Laboratory Maniac</b><br/>⏱ table ~T13 with Top exiled all game"]:::combo
    A2 --> A3{"Urza's Saga and Trinket Mage find Top; Muddle the Mixture finds any 2-drop piece<br/>Insidious Dreams / Scheming Symmetry find anything (to the top of the library)"}:::ask
    A3 -- assembled --> K3["<b>assemble the loop sooner (Chord / Finale fetch the creature pieces; Green Sun's Zenith only the green ones)</b><br/>⏱ enabler → table T8"]:::enabler
    A3 --> A4{"Torment of Hailfire X=12+ (~14 mana via Cabal Coffers + Urborg)<br/>— the board-independent grind backup when neither combo comes together"}:::ask
    A4 -- assembled --> K4["<b>each opponent: 12× lose-3 / sac / discard → lethal table drain</b><br/>⏱ table (backup)"]:::table
    A4 --> A5{"the free Top loop with Ancient Cellarspawn<br/>(1 life per free Top cast)"}:::ask
    A5 -- assembled --> K5["<b>about a library's worth of drain → one opponent, not the table</b><br/>⏱ decap"]:::combat
    A5 -- not yet --> STALL["dig with Glarb surveil 2 + Top + Sylvan toward Top + a top-caster + a cost-reducer;<br/>combo on YOUR turn behind the counter suite + Tidal Barracuda (opponents can't cast on your turn)"]:::stall
```

## Forced Liquidation — Kefka, Court Mage

A wheel cast on your turn feeding static draw-punishers (fires through Grand Abolisher): Notion Thief + Psychosis Crawler is the marquee table kill (T9).

```mermaid
flowchart TD
    classDef root fill:#3c3836,color:#fbf1c7,stroke:#fabd2f,stroke-width:3px;
    classDef ask fill:#ebdbb2,color:#1d2021,stroke:#7c6f64,stroke-width:1.5px;
    classDef combo fill:#f5b8d6,color:#1d2021,stroke:#b16286,stroke-width:2px;
    classDef table fill:#aed1f0,color:#1d2021,stroke:#458588,stroke-width:2px;
    classDef combat fill:#fec07c,color:#1d2021,stroke:#d65d0e,stroke-width:2px;
    classDef enabler fill:#b8e6a0,color:#1d2021,stroke:#689d6e,stroke-width:2px;
    classDef bg fill:#cbe8b8,color:#1d2021,stroke:#689d6e,stroke-width:1.5px,stroke-dasharray:5 4;
    classDef stall fill:#d5c4a1,color:#3c3836,stroke:#928374,stroke-width:1.5px;

    S(["Grixis 'forced draw' punisher shell — static draw/discard punishers in play<br/>the kill is a WHEEL cast on YOUR turn feeding STATICS, so it fires THROUGH Grand Abolisher"]):::root
    S --> A1{"Notion Thief + Psychosis Crawler + any wheel<br/>(Niv-Mizzet, Parun = redundant version)"}:::ask
    A1 -- assembled --> K1["<b>you draw ~28 (your 7 + ~21 redirected) → each opponent loses ~28 AND draws nothing</b><br/>⏱ table T9"]:::table
    A1 --> A2{"2+ opponent-draw punishers (Underworld Dreams / Fate Unraveler / Sheoldred / Ob Nixilis)<br/>+ a wheel · Bloodletter of Aclazotz doubles it"}:::ask
    A2 -- assembled --> K2["<b>each opponent draws 7 → ~14–28 life loss each (lethal-or-bust — never spin on one)</b><br/>⏱ table T9"]:::table
    A2 --> A3{"Peer into the Abyss aimed at one opponent<br/>with a draw-punisher out"}:::ask
    A3 -- assembled --> K3["<b>they draw ~half their library → that much damage + lose half their life</b><br/>⏱ decap T8"]:::combat
    A3 --> A4{"Displacer Kitten + Aether Channeler + Sol Ring + Mana Vault<br/>+ Niv-Mizzet or Psychosis Crawler (all in play)"}:::ask
    A4 -- assembled --> K4["<b>infinite ETB → infinite draw → lethal (Abolisher-proof, commander-independent)</b><br/>⏱ table ~1% by T12 (slow backup)"]:::combo
    A4 -- not yet --> STALL["assemble + protect ~2 punishers to the wheel turn (lethal-or-bust — a half-loaded wheel refuels the pod);<br/>kill Grand Abolisher / draw-deniers on sight, and don't stack Notion Thief with the opponent-draw punishers"]:::stall
```

---

*Adding/refreshing a deck: encode its lab's KILL CHECKS (cheapest-first) into
`KILL_TREES` in `scripts/deck_registry.py` — id, pieces needed, kill, lab clock,
kind — then `python scripts/kill_tree.py --all` (regenerates the `.mmd`) and
re-bake the deck pages (the dashboard reads the same specs via
`kb_content._kill_tree`). Keep the clocks lab-sourced so the picture stays honest.*

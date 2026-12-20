# Bear Market (Beorn the Fierce): stress test (2026-12-07)

**Question.** Do the PROP's numbers hold up? Specifically: is `bm_clock_lab.py` faithful to the card text, how much does the clock fall against real opponents, is the buy ranking right, and do the lists contend with the planned Magda, Dack and Goblin builds?

**Answer.**
- **The headline holds.** After nine model bugs were fixed, the goldfish clock is still **T7 decap / T9 table** for both lists. The free build moved −3 points and the upgraded build −2 points at T6.
- **The clock is fragile.** Against ordinary blockers, upgraded decap-by-T7 falls from 71% to 40%. One removal spell on Beorn takes it to 42%. A wipe before T6 takes it to 14%.
- **Two strong owned cards were missing.** Unnatural Growth and Delighted Halfling are both owned and free. Adding them to either list is a free gain of about 3–4 points.
- **The buy ranking mostly holds.** Triumph of the Hordes is the clear top buy.
- **Availability is clean** against Magda (hybrid-zhu), Dack and the Great Goblin owned-GC list. The free build's one clash, Barkform Harvester (shared with Magda), is cut in v2.

Lab: `scripts/bm_clock_lab.py` with `--mode clock|stress|buys|trace`. The stress figures below are at 10k trials per scenario; the clocks are at 20k.

## 1. Lab fidelity: what was wrong

Every card the model encodes was re-read with `card_lookup.py`. Four games were traced turn by turn (`--mode trace`). The traces reproduce the card text correctly for:
- Beorn's beginning-of-combat Bear conversion and draw-two;
- Kalonian Hydra's counter doubling (counters are doubled again after each attack);
- Craterhoof's X;
- Selvala at X−1 net mana;
- The Earth King's land fetch;
- Triumph's poison.

These were broken and are fixed:

| # | Bug | Direction |
|---|---|---|
| 1 | **Split-card names.** The library carries "Studious First-Year // Rampant Growth" and "Vastlands Scavenger // Bind to Life". The lab matched only the bare front name, so **neither prepared spell ever fired**. | pessimistic |
| 2 | **Earthcraft** gave min(2, creatures−1) mana from creatures that then *also attacked*. The fix follows the card: summoning-sick creatures can pay the cost because it has no {T}, but a creature tapped for it can't attack. Fixed: each sick creature, 0-power Plant, and post-combat non-attacker taps for one mana. | both (cap pessimistic, double use optimistic) |
| 3 | **Haste equipment.** One Boots/Greaves gave haste to two creatures a turn and the equip cost was never paid. The Swiftfoot ruling says one equipment hastes one creature. | optimistic |
| 4 | **Craterhoof and pumps** gave their bonus to creatures cast *after* they resolved, and pumps were cast before the turn's creatures were developed. | mixed |
| 5 | 0/1 Avenger Plants never attacked, even under Craterhoof or Overrun. | pessimistic |
| 6 | Goreclaw's attack trigger applied even when Goreclaw couldn't attack. | optimistic |
| 7 | Garruk's Uprising ignored tokens (the Earth King Bear, Baloths Beasts) and Hydra's entering counters. | pessimistic |
| 8 | The One Ring first drew a turn late, because an artifact can tap the turn it lands. Utopia Sprawl and Wild Growth also produced a turn late. | pessimistic |
| 9 | Triumph's kill check credited the whole poison total against each opponent separately. This only affected the decision of when to cast it; damage itself was dealt correctly. | decision only |

Trample is now tracked per creature. The sources are innate trample, Beorn's counter, Uprising, Surrak, Rancor, Goreclaw, Craterhoof, Triumph, Stampede and Overrun. The blocker model needs this.

**Net effect (20k trials):**

| | before fix | after fix |
|---|---|---|
| free | decap 21 / 59% by T6/T7, race 46% | **18 / 57%, race 44%** |
| upgraded | 36 / 72%, race 57% | **34 / 71%, race 56%** |

The bugs roughly cancel, so the T7/T9 medians hold.

## 2. Opponent-facing resilience (`--mode stress`)

Each scenario applies scripted interaction on the opponents' turn before our turn T. The same seeds are used throughout, so read the deltas.

**Upgraded list, decap by T6 / by T7 / by T8, then the pure race:**

| Scenario | ≤T6 | ≤T7 | ≤T8 | race |
|---|---|---|---|---|
| goldfish | 34 | 71 | 90 | 56% |
| Beorn removed once (cmdr1) | 11 | 42 | 75 | 35% |
| Beorn removed twice | 6 | 27 | 60 | 25% |
| creature wipe before T6 | 8 | 14 | 45 | 19% |
| creature wipe before T7 | 34 | 36 | 50 | 37% |
| light blockers (≤3, toughness 2) | 23 | 56 | 81 | 45% |
| **blockers** (≤6, toughness 3) | 15 | 40 | 66 | 34% |
| heavy blockers (≤9, toughness 4) | 8 | 25 | 49 | 23% |
| blockers + one removal + wipe before T7 | 3 | 3 | 4 | 4% (table ≤T11 41%) |

The free list falls the same way from a lower base: race 44% → 21% against blockers, and 13% after a wipe before T6.

**Reading.**
- **The deck is commander-dependent.** One answer to Beorn costs about 30 points of decap-by-T7. The protection suite (Boots, Greaves, Snakeskin, Heroic Intervention) is modelled and already included in that figure.
- **A wipe resets the game.** It costs 2–3 turns, the same tax the Curse of the Scarab lab found.
- **Blockers hurt less than expected.** Trample is nearly global once Beorn's counters or Uprising are out, so blockers slow the deck by about 1 turn rather than walling it.

**Pod gauntlet** (decap race vs the K_DIST combo turn; `disrupt_class` "none"; PROTECT 0.15, the same band as Mass Production):

| | pure race | P(win), Abolisher 30% | measured-stable blend |
|---|---|---|---|
| upgraded, goldfish | 56% | 59% | 87% |
| upgraded, vs blockers | 34% | 37% | 77% |
| free, goldfish | 44% | 48% | 83% |

Comparators from the harvested clocks, same model: Genome 63/66/89, Radiation 47/60/89, Replication 44/60/88, Mass Production 45/54/85.

The goldfish upgraded list sits in the race-leader band. Against blockers it drops to Eldrazi Stampede territory (21/24/69). The race leaders' clocks are also goldfish, but their kills are mostly not combat, so blockers cost them less.

**Ur-Dragon** (`vs_dragon_roster_lab` model; combat axis, so walled by fliers):
- Upgraded: **56%**. Free: 46%. The sweep ranges from 53% (p_connect .15) to 74% (slower go-live).
- That is above Mass Production (51%) and Replication (48%), and far below Genome and Radiation (99%).
- Mono-G has **no wraths**, one fog (Obscuring Haze) and 3–4 spot removal spells.

**Verdict:** a fine hedge in the fair matchup, not an anti-dragon pick.

## 3. Buy ranking (`--mode buys`, 15k trials, leave-one-out vs a blank free filler)

Deltas are in points, decap ≤T6 / ≤T7 / pure race.

| Buy | removed | verdict |
|---|---|---|
| Triumph of the Hordes | −5.3 / −2.5 / −3.1 | **HOLDS**: the biggest single lever |
| Elvish Mystic, Llanowar Elves | −2.0 / −1.5 / −1.4 each | holds |
| Ayula | −1.9 / −1.4 / −1.3 | holds |
| Fyndhorn Elves, Arbor Elf | −1.7 / −1.3 / −1.2 each | holds; slightly better than the PROP's "+1" |
| Overwhelming Stampede | −1.7 / −0.6 / −0.8 | holds (small) |
| **Werebear** | −0.6 / −0.7 / −0.6 | **WEAK**: about noise. Threshold isn't modelled, and its Bear-ness barely matters next to Beorn's conversion. Cut it from the buy list (€0.06, so harmless either way). |
| The five "core" buys together | −10.1 / −9.0 / −7.8 | holds: the package is real |

**The "flat" candidates** (added in place of Collective Resistance; noise is about ±0.7 points):
- Beorn's Hospitality: +0.2. **Flat, confirmed.**
- Owlbear: +0.7. **Flat, confirmed.**
- Surrak and Goreclaw: +0.9.
- Finale of Devastation: +0.7.
- Green Sun's Zenith: +0.9.
- Overrun: +0.9.
- **Concordant Crossroads: +1.7 decap-by-T7 / +1.4 race. NOT flat.** It is now about as strong as an elf, because the haste-equipment fix removed free haste. The PROP's objection still stands: it also gives the pod's creature combos haste. Leave it out.

## 4. External benchmark

Sources:
- the three most-viewed **bracket-4** Archidekt Beorn lists (11136178 "lumra", 25297762 "Beorn's Bear Bar", 25178046);
- EDHREC (≈7,900 decks).

The Archidekt card lists were partial (very large JSON), so they were used only to find candidates. Every candidate was then read with `card_lookup` and modelled before it was measured.

| Card | In ext. lists / EDHREC | Ours? | Lab (vs blank) | Notes |
|---|---|---|---|---|
| **Unnatural Growth** | lumra; 60% EDHREC | **owned, FREE, missing** | **+1.8 d≤7, +4.3 table≤8** | Doubles power at each combat. The best single card we left out. |
| **Delighted Halfling** | Archidekt bracket-4 | **owned, FREE, missing** | **+2.5 d≤7, +1.9 race** | A fifth 1-mana dork, worth more than any elf buy. Its legendary-spell mana also makes Beorn uncounterable. |
| Natural Order (GC) | two bracket-4 lists | owned, in Creative Destruction | +1.5 / +1.4 | Possible third GC; second copy €15.55. A small gain for the GC slot. |
| Necklace of Girion | 44% EDHREC | unowned €10.98 | +1.8 / +1.1 | Decent, pricey. |
| Bear Umbra | 42% EDHREC | unowned €6.50 | +1.2 / +0.7 | Mostly table speed. |
| Beastmaster Ascension | 32% EDHREC | unowned €3.59 | −0.7 / −0.6 | **Flat** for decap; helps the table clock only. |
| Dancing from Dark to Dawn | bracket-4 lists | unowned €6.02 | +0.1 / −0.1 | **Flat.** |
| Gaea's Cradle, Survival, Ancient Tomb | bracket-4 lists | Cradle unowned (GC); Survival in Mass Production; Tomb in Eldrazi | not run | GC-slot or contended. Not worth chasing at a 2-GC build. |

Cut tests show the cheapest slots in the upgraded list are **Harmonize** (−0.1 when removed) and **Rampaging Baloths** (−0.4). Lightning Greaves also measures flat in the goldfish (+0.1). It stays, because it protects Beorn, and the cmdr1 scenario shows that is the deck's weak point.

## 5. Availability (`free_pool --check`, `buy_list` pooled with Magda hybrid-zhu + Dack + Great Goblin owned-GC)

- **Free:** ALL FREE on its own. Pooled, the only clash is **Barkform Harvester**: one copy, also wanted by Magda (€0.07).
- **Upgraded:** no shared cards. The pooled increment is €18.50, which matches the PROP: five second copies (Triumph, Mystic, Llanowar, Fyndhorn, Arbor) plus Ayula, Werebear and Stampede.
- **v2 lists:** no shared cards. Free-v2 adds **€0**; upgraded-v2 adds **€18.50**.
- Unnatural Growth and Delighted Halfling are in no active deck and no pooled list.

## 6. List changes (new files; roster decks untouched)

| File | Change | Clock (lab 2026-12-07, 20k) | race | vs blockers (race) |
|---|---|---|---|---|
| `bear-market-free-v2-20261207.txt` | −Barkform Harvester, −Hunter's Insight; +Unnatural Growth, +Delighted Halfling | **T7 decap / T9 table**; 22 / 60% by T6/T7 | 47% (was 44%) | 24% |
| `bear-market-upgraded-v2-20261207.txt` | −Harmonize, −Rampaging Baloths; +Unnatural Growth, +Delighted Halfling | **T7 decap / T9 table**; 38 / 74% by T6/T7 | 58% (was 56%) | 36% |

Both v2 lists pass `deck_doctor`: 100 cards, legal, 2/3 Game Changers.

**Bottom line.**
- **Free-v2** is the better €0 build: about +4 points everywhere.
- **Upgraded-v2** is a race-leader-band deck on goldfish (58% race, 88% measured blend).
- Against blockers or a single answer to Beorn, it is mid-pack.
- Its realistic role is a **fast, fragile combat racer**, like Mass Production. It is not a pod-combo answer the way Genome is.

## Model limits (unchanged)

- Generic mana, with colours ignored.
- Damage spills between opponents at full efficiency. The blocker scenarios take part of this back.
- Not modelled: commander damage, Rishkar's counter-mana, Evercoat hideaway, Little Bear, Nykthos devotion, Selvala's draw, and The One Ring's protection.
- The blocker counts and the protection probabilities are priors. Read the deltas.

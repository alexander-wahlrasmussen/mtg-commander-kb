# Proposal: "Bear Market": Beorn the Fierce (mono-G Bear stompy)

*Status: **PIPELINE, candidate 2026-12-07**. The user picked up Beorn the Fierce and asked for the strongest build from free cards, plus 5–10 buys. Nothing is decided or built. The name is provisional.*

| List | Role |
|---|---|
| `decks/considering/bear-market-free-v2-20261207.txt` | **Current free build.** Every card is owned and in no active deck (`free_pool.py --check`: ALL FREE). The original list −Barkform Harvester, −Hunter's Insight, +Unnatural Growth, +Delighted Halfling. |
| `decks/considering/bear-market-upgraded-v2-20261207.txt` | **Current upgraded build**, 8 buys (≈ €18.50). The original list −Harmonize, −Rampaging Baloths, +Unnatural Growth, +Delighted Halfling. |
| `decks/considering/bear-market-free-20261207.txt`, `decks/considering/bear-market-upgraded-20261207.txt` | The originals, superseded by v2. Kept because the lab pins them and the buy ranking below is measured on them. |

Lab: `../scripts/bm_clock_lab.py` (`--mode clock` by default; `stress`, `buys` and `trace` also exist).

> **Stress test 2026-12-07** ([analysis/Bear_Market_Stress_Test_2026-12-07.md](../analysis/Bear_Market_Stress_Test_2026-12-07.md)):
> - Nine lab bugs were fixed; the figures below are the corrected ones. Notably, the prepared spells never fired, and Earthcraft and the haste equipment were each double-counting.
> - **T7 decap / T9 table holds.**
> - Against blockers, upgraded decap-by-T7 falls from 71% to 40% and the pure race from 56% to 34%. One answer to Beorn takes decap-by-T7 to 42%. Ur-Dragon: 56%.
> - Two owned, free cards were missing, **Unnatural Growth** and **Delighted Halfling**. They are added in the v2 lists, worth +3 to +4 points for €0.

## The commander (card text read 2026-12-07)

Beorn the Fierce, {3}{G}{G}, 6/6 trample:
- "Other Bears you control get +2/+2."
- "At the beginning of combat on your turn, put a trample counter on up to one target creature you control. It becomes a Bear in addition to its other types. Then if you control three or more Bears, draw two cards."

Beorn is a Bear himself, so two other Bears turn on the draw-two. Each turn he converts one more creature into a Bear, and the conversion is permanent. **Maskwood Nexus** (free) makes every creature a Bear: a permanent +2/+2 anthem plus a guaranteed draw-two every turn.

## Kill shape (checked before labbing)

A Commander Spellbook query over the whole free green pool found **no combo that uses Beorn**. The owned loops are 3–4-card value engines with no mono-G payoff: Nim Deathmantle + Ashnod's Altar + an ETB creature, and Springheart Nantuko + landfall. So this is a **combat deck**: Beorn's anthem on a wide board of big creatures, closed by Craterhoof Behemoth or a mass pump (Overwhelming Stampede / Return of the Wildspeaker / Predatory Rampage), or by **Triumph of the Hordes** (infect: 10 poison kills, so it needs a quarter of the damage).

**Engines:** Selvala (mana equal to the greatest power), Great Henge, Garruk's Uprising, Goreclaw (−2 on power ≥4), Kalonian Hydra, Earthcraft, Rishkar.

**Tutors:** Worldly Tutor, Fierce Empath (finds Hoof), Vastlands Scavenger's prepared Bind to Life.

**Interaction**, all on your own turn, so it still works through Grand Abolisher:
- Fight and bite: Rocky Rebuke, Ram Through, Signature Slam, Chocobo Kick, Ayula (upgraded).
- Beast Within.
- Artifact/enchantment removal: Nature's Claim, Collective Resistance, Manglehorn, Rampaging Yao Guai, Boseiju.
- Protection: Heroic Intervention, Snakeskin Veil, Obscuring Haze (free with a commander out), Swiftfoot Boots, Lightning Greaves.

**Legality (deck_doctor, both lists):** 100 cards, all legal, mono-G, **2/3 Game Changers: The One Ring, Worldly Tutor.** The third slot is open on purpose. The decided Great Goblin owned-GC build takes the only free Mana Vault, Grim Monolith and Chrome Mox, so Beorn runs The One Ring and Thran Dynamo instead. That costs about 2 points (A/B below).

## Numbers (lab 2026-12-07, corrected model, 20k trials)

| | Free build | Upgraded (+8 buys) |
|---|---|---|
| **Clock** | **Clock: T7 decap / T9 table (lab 2026-12-07)** | **Clock: T7 decap / T9 table (lab 2026-12-07)** |
| decap by T6 / T7 | 18% / 57% | **34% / 71%** |
| table by T8 / T9 | 28% / 62% | **43% / 75%** |
| Pure race vs the pod combo player | 44% | **56%** |
| v2 lists (+Unnatural Growth, +Delighted Halfling) | 22% / 60%, race 47% | 38% / 74%, race 58% |
| Cost | €0 | ≈ €18.50 (8 cards, English printings) |

How to read these:
- **Pure race** uses `pod_gauntlet.py`'s K_DIST (their combo turn: T5 10% / T6 35% / T7 35% / T8 15% / T9 5%) against the lab's decap curve, with disruption ignored. For comparison, the June gauntlet had Genome 63%, Radiation 56% and Replication 43%. The upgraded Beorn sits in the race-leader band. This is **not** harvested into `pod_gauntlet` yet.
- **The labs are unblocked goldfish.** Damage spills between opponents at full efficiency, and blockers, removal and fogs are ignored. A combat deck loses more to this than a combo deck does. Against Ur-Dragon's fair deck, which walls racers (see the Ur-Dragon matchup memory), expect worse. Trample everywhere (Beorn's counters, Garruk's Uprising, Craterhoof, Triumph) is the partial answer.
- A/B: swapping Mana Vault + Grim Monolith back in for The One Ring + Thran Dynamo gives +2–3 points decap-by-T7 and +2 points pure race. The One Ring's protection and long-game card draw aren't credited either way.

## The buys: what moved the clock (leave-one-out, 15k trials)

Each buy was measured against a free filler, per the lab-before-proposing rule. The effect is the change in decap-by-T6 when that card is removed from the upgraded list:

| Buy | Price | Effect |
|---|---|---|
| **Triumph of the Hordes** (second copy; yours is in Radiation Sickness) | €11.15 | Biggest single lever: −5 points decap-by-T6 when removed. Infect turns a 40-life race into a 10-poison race. |
| **Elvish Mystic** (second copy) | €0.48 | −2 points. A T1 dork puts Beorn on T3–4. |
| **Llanowar Elves** (second copy) | €0.15 | −2 points, same reason. |
| **Ayula, Queen Among Bears** | €1.99 | −2 points. Every Bear ETB gives two +1/+1 counters, or fights (Abolisher-proof removal). |
| **Werebear** | €0.06 | −0.6 points, about noise. A 2-drop dork that is also a Bear. |
| **Fyndhorn Elves** (second copy) | €2.81 | −2 points, as good as the other elves. |
| **Arbor Elf** (second copy) | €0.59 | −2 points. Untaps a Forest, and the Utopia Sprawl Forest makes it 2 mana. |
| **Overwhelming Stampede** | €1.27 | −2 points. +X/+X where X is the greatest power, a better Overrun. |

The first five alone give decap 29/67% by T6/T7. All eight give 34/71%, or 36/73% with Mana Vault + Grim Monolith in place of The One Ring + Thran Dynamo (20k trials, lab 2026-12-13). So the last three buys (€4.67) are worth about 4–5 points together.

**Tested and flat**, so not recommended for speed: Surrak and Goreclaw, Finale of Devastation, Green Sun's Zenith, Owlbear, Beorn's Hospitality, Wilson, Overrun, Circle of Dreams Druid. Finale and GSZ are better than the goldfish credits (tutor flexibility after a wipe). That is a resilience case, not a speed case. **Concordant Crossroads is no longer flat** after the haste-equipment fix (+1.7 points decap-by-T7). It is still left out, because it also gives the pod's creature combos haste.

**Swaps from free to upgraded (8 for 8, original lists):** −Augur of Autumn, −Barkform Harvester, −Ghalta, −Harrow, −Horrific Assault, −Hunter's Insight, −Predatory Rampage, −Tranquil Thicket; **+** the 8 buys above. The upgraded list runs 34 lands (25 Forests), down from 35, because it gains four 1-mana dorks.

## Pilot notes (judgment, from lab traces and card text)

- **Keep:** a dork or ramp spell plus 2–3 lands. Beorn on T3–4 is the normal start. Mana-light hands that slide Beorn to T6+ are the main source of late kills.
- **Beorn's trigger target:** before Maskwood is out, make your biggest non-Bear a Bear (it gets +2/+2 and the trample counter). That reaches three Bears fast for the draw-two.
- **Hold Triumph / Stampede / Craterhoof** for the turn they kill at least one opponent. Triumph usually wins the table outright: 10 poison each is about 30 power spread across three players.
- **Earthcraft does not need {T}**, so summoning-sick creatures can pay for it. Count them as mana the turn they land.

## Before building

- [ ] User decision: free build, upgraded, or neither. Beorn would need a roster seat.
- [ ] Buy or source the 8 cards. Five are second copies of cards already sleeved elsewhere (Triumph in Radiation Sickness; Mystic/Llanowar/Fyndhorn/Arbor in Zero-Sum and Mass Production). Pulling them instead would weaken those decks.
- [ ] Physical pull before trusting "free". The CSV has overcounted before (Mass Production, 2026-07-17).
- [ ] If promoted: a Summary from `TPL_Deck_Summary.md` (Pitch, KILL_TREE_POD, HOW_TO_BEAT for the bake gate), registry promotion, a `pod_gauntlet` clock harvest, and `delay_lab` / `vs_dragon_roster_lab` for the opponent-facing numbers.

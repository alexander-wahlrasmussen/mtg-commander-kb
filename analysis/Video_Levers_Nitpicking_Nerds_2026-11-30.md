# Video levers: Nitpicking Nerds, "7 Commanders That Win Immediately" (2026-11-30)

**Source:** YouTube `xvpp5r3xe6k`, Nitpicking Nerds. I read the full transcript in the browser on 2026-11-30. The video covers seven commanders. Three of them are relevant here: Hashaton (9:30), Magda, Brazen Outlaw (13:30) and K'rrik (16:20).

**The question:** can their points improve our existing proposals? For Magda, the user wants only the proposal updated, not a new brew.

**Method:** every card the video names was read with `card_lookup.py` first. Each concrete claim was then tested in the deck's own lab against its published baseline. Every baseline reproduced exactly before any lever was added.

## Verdict

| Deck | Video point | Lab result | Action |
|---|---|---|---|
| **Magda** (hybrid) | Magda's fetch works at instant speed | **+9pp by T5** (52→61%) from a second fetch pass after combat | **Pilot note.** No card change. |
| Magda | Ancient Copper Dragon is the first fetch | +0–1pp (the swing is unblocked, so this is a ceiling) | Not added |
| Magda | Terror of the Peaks, Summon: Bahamut | Not run in the lab; no loop role | Not added (see below) |
| Magda | Dwarven Grunt, Axgard Cavalry, High-Speed Hoverbike, Roaming Throne, Maskwood Nexus | Already in the hybrid list | None |
| **K'rrik** | Peer into the Abyss | **+5pp by T7, +8–10pp by T8–T12** under a realistic kill threshold; flat under the published one | Recommended +1 (needs a buy) |
| K'rrik | Blood Celebrant | Flat under both thresholds | Not added |
| K'rrik | Asmodeus the Archfiend ("pay 6 life, draw 7") | **Misread.** Not run in the lab. | Not added |
| **Hashaton** | Leveler + Lab Maniac instead of Thoracle | **Falsified as fast:** median T9, 28% by T7 (vs T6, 71%) | Recorded; Hashaton stays dropped |
| Hashaton | Drop only Thassa's Oracle; keep Consult/Pact, add Leveler as backup | Median **T6**, 63% by T7. Frees a Game Changer slot. | Reopen option, if the objection was the card |

## Magda: `hob_clock_lab.py --mode video_levers` (20k, seed 20261123)

| Variant | decap / table | ≤T5 | ≤T6 | ≤T7 |
|---|---|---|---|---|
| A. Hybrid as listed (published model) | T5 / T5 | 52% | 79% | 93% |
| **B. A + post-combat fetch pass** | T5 / T5 | **61%** | **85%** | **95%** |
| C. B + Ancient Copper Dragon (−Wild Magic Surge, a lab blank) | T5 / T5 | 61% | 85% | 95% |
| D. C + fetch Copper Dragon when the loop is two pieces short | T5 / T5 | 62% | 86% | 96% |

On the external list (`--deck …external…`), A reproduces its published 36% / 64% / 83%. B gives 47% / 73% / 88%, and D gives 49% / 77% / 91%. The hybrid stays ahead by a similar margin.

- **Why B is real.** Magda's "sacrifice five Treasures" has no timing restriction. Dwarves that attack become tapped, so each one pays a Treasure. Those Treasures can buy the missing loop piece in main phase 2. Until now the model fetched only before combat. Row B corrects the model; it does not change the deck.
- **Copper Dragon is flat on the recommended list.** The Clock loop's pieces are all artifacts, and Magda can fetch any of them. A 6/5 that pays out a turn later (if it connects) rarely beats fetching the piece directly. On the external list it adds 2–3pp. Even that is a ceiling: one flying blocker or one removal spell blanks it.
- **Terror of the Peaks** adds nothing to the loop. Grinding Station already finishes with one card.
- **Summon: Bahamut** (text read) is a 9/9 Saga Dragon. Chapter I destroys up to one nonland permanent when it enters, so Magda can fetch it as a Vindicate at instant speed. It's unmeasured resilience and competes with the loop for Treasures. It is a reasonable flex if Grand Abolisher or a stax piece becomes the problem, but it isn't proposed.

## K'rrik: `krk_clock_lab.py --mode video_levers` (40k, seed 20260712)

The lab blanks were Fight On! and Pull from the Grave, which the model doesn't use, so each row measures only the added card.

| Variant | kill above 12 life (published) ≤T7 / ≤T9 / ≤T12 | **kill above 3 life** ≤T7 / ≤T9 / ≤T12 · median |
|---|---|---|
| A. As listed | 9 / 20 / 38% | 9 / 21 / 39% · >T14 |
| **B. + Peer into the Abyss** | 9 / 21 / 37% | **14 / 29 / 48% · T13** |
| C. + Blood Celebrant | 9 / 20 / 37% | 9 / 21 / 38% · >T14 |
| D. + Peer + Celebrant | 9 / 20 / 36% | 14 / 28 / 47% · T13 |

- **Why Peer reads flat under the published threshold.** A diagnostic run showed what happens after Peer: in 552 of 574 games without a quick kill, a complete combo was on the battlefield, but life sat at about 12–14. The published model only executes the combo above its 12-life reserve. The loops are life-neutral once a drain is out (pay 1 life, the drain refunds 1), so a low threshold is the realistic one. Both thresholds are shown for every row.
- **Blood Celebrant** really does change what K'rrik can do. Under K'rrik its {B} costs 2 life, so 3 life becomes one mana of any colour, which makes generic costs payable with life. But the deck's bottleneck is finding the pieces, not mana, so it's flat.
- **Asmodeus is misread in the video.** The video calls it "pay 6 life, draw 7, better than Griselbrand". Its replacement effect exiles the drawn cards face down, and getting them back costs {B} plus 1 life *per card*. Under K'rrik that is about 15 life for 7 cards. It would also exile Peer's draws.
- **Deficit Spending is still not a racer.** Even with Peer it reaches only T13 median on this assembly-only floor. The video's "most likely to win first" fits a storm build (rituals, Peer, Aetherflux, Citadel) that we haven't modelled. It doesn't fit our aristocrats list.

## Hashaton: `hsh_clock_lab.py --mode video_closer` (20k, seed 20260612)

| Variant | ≤T5 | ≤T6 | ≤T7 | ≤T9 | median · never |
|---|---|---|---|---|---|
| A. Published (Thoracle + Consult/Pact) | 45% | 62% | 71% | 82% | T6 · 9% |
| B. −Thassa's Oracle, +Leveler (Consult/Pact kept) | 33% | 51% | 63% | 77% | T6 · 12% |
| C. Video build: Leveler + Lab Maniac/Jace only, +Psychic Frog, +Living Death | 5% | 15% | 28% | 51% | **T9** · 25% |

Card text read: Leveler, Laboratory Maniac, Psychic Frog, Frantic Search, Jin-Gitaxias Core Augur, both Archfiends. Without Thoracle, the win needs a **draw after the exile**. The model wins on the spot with a cantrip in hand; otherwise it scores the kill on the next draw step, which is optimistic. Jace's +1 draws by itself.

- **C is the video's closer, and it's slow.** Leveler costs 5 to hard-cast, or 3 through Hashaton with an outlet. It is the only exiler, and Beseech the Mirror can't free-cast it (mana value 5). The video's "well before turn seven" is not supported.
- **B is the real non-Thoracle option.** Consult/Pact plus Lab Maniac/Jace still empties the library at T6 speed, and Thoracle's Game Changer slot opens. It is the same family of empty-library kill, though. Whether that reopens Hashaton depends on why Thoracle was dropped on 2026-06-27: the card or the archetype. That's the user's call.
- The video's other Hashaton picks:
  - Frantic Search and Razaketh are already in the modelling list.
  - Living Death was in the original "fair" proposal.
  - Jin-Gitaxias, Core Augur (a T3 cheat that draws 7 at end step) and Psychic Frog (a free, repeatable outlet) are value and outlet pieces, not closers. The 2026-06-14 outlet test showed outlet flavour doesn't move the clock.

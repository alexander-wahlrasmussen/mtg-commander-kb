# Budget Pub Stomper alternatives vs Magda (2026-11-28)

The user found three more ~$100 lists while the Magda proposal (`../archive/proposals/PROP_Magda_Gold_Standard.md`) was open. The question was whether to buy one of them instead. All three come from **Budget Pub Stomper**, the same creator as the external Magda list. Each has 0 Game Changers and is built for the creator's $100-budget cEDH Discord meta (Simic value piles), not for our pod.

| Deck | Commander | Colours | Video | List |
|---|---|---|---|---|
| "Sanar Underfunded Genius" | Sanar, Unfinished Genius | UR | `I2ttCeqwV-0` (~32 min) | `decks/considering/sanar-izzet-storm-ext-20261128.txt` |
| "The Great Goblin Budget deck" | The Great Goblin | BR | `f3B-1IG10sI` (~36 min) | `decks/considering/great-goblin-ext-20261128.txt` |
| "Gray and Adira forever Broke" | Gray and Adira, Forever Joined | UR | `LsKSTkjO49Y` (~39 min) | `decks/considering/gray-adira-ext-20261128.txt` |

All three transcripts were read in full. The commander text and every combo piece were read via `card_lookup.py` or the oracle dump.

## How each deck wins (card text verified)

- **Sanar** is a control deck (13 counters) that turns into storm.
  - The commander is a 0/4 with a prepared "Wild Idea" (5 mana: tutor an instant or sorcery). Its {T} makes a Treasure if you cast an instant or sorcery this turn.
  - Infinites:
    - Sanar + Marvin, Murderous Mimic + Ioreth of the Healing House: Ioreth's "untap two other target legendary creatures" gets copied by Marvin, giving infinite Treasures.
    - Sanar + Kitsa, Otterball Elite + Dramatic Reversal: Kitsa needs power 3, so 2 noncreature spells, plus at least one rock or Xorn/Storm-Kiln to come out mana-positive.
    - Dualcaster Mage + Twinflame or Electroduplicate.
  - Infinite mana goes into Wild Idea → Dragonstorm → both Niv-Mizzets.
  - Niv + Curiosity draws the library: one ping per card, so it doesn't kill on its own. The creator says as much.
- **The Great Goblin** is goblin aristocrats-combo.
  - Verified: Murderous Redcap targets itself, persist returns it, and a +1/+1 source (Metallic Mimic, Thran Vigil, Gev) cancels the counter. Every return puts counters on a Goblin, so Great Goblin pings for 2. That makes **3 cards with no sac outlet**, and the creator's claim is correct.
  - Other lines:
    - Goblin Recruiter stacks Snoop / Torch Courier / Kiki-Jiki, and Great Goblin's death trigger cracks the stack for infinite hasty Snoops. Doomsday builds the same pile.
    - Putrid Goblin persist loop.
    - Dualcaster + Twinflame.
  - Card flow comes from Skullclamp, Gorbag and the commander's exile trigger.
- **Gray & Adira** is ritual tempo-combo.
  - G&A's beginning-of-combat trigger copies a creature, provided you've cast a noncreature spell this turn. On Combat Celebrant (or FOMO with delirium, or Port Razer), that gives **infinite combats**, a 2-card win with the commander.
  - Backups: Rionya plus the same three cards, and Dualcaster + Twinflame.

**List problems found:**
- The Gray & Adira paste has **101 cards**, so one must be cut. The video doesn't say which.
- The Great Goblin list uses three Marvel flavor names, now added to `REF_Reskin_Aliases.md`: S.H.I.E.L.D. Spy Satellite = Fellwar Stone, Thrum of the Vestige = Lightning Bolt, Widow-Making Infiltrator = Dauthi Voidwalker.

## Clock (goldfish, `scripts/bps_clock_lab.py`, 20k trials)

| | P(table) ≤T4 | ≤T5 | ≤T6 | ≤T7 | ≤T8 | Median decap / table | Never by T14 |
|---|---|---|---|---|---|---|---|
| **Magda hybrid** (reference) | — | **52%** | — | **93%** | — | **T5 / T5** | — |
| Gray & Adira | 11% | 28% | 42% | 53% | 61% | T7 / T7 | 16% |
| Sanar | 3% | 13% | 27% | 38% | 49% | T8 / T9 | 12% |
| Great Goblin | 3% | 10% | 20% | 32% | 43% | T9 / T9 | 18% |

- Clock: Gray & Adira **T7 decap / T7 table** (lab 2026-11-28).
- Clock: Sanar **T8 decap / T9 table** (lab 2026-11-28).
- Clock: Great Goblin **T9 decap / T9 table** (lab 2026-11-28).

**Kill mix:**
- **G&A:** Celebrant or Port Razer 59%, FOMO 30%, Dualcaster 10%.
- **Sanar:** Dualcaster 34%, Kitsa+DR 23%, Dragonstorm 19%, Niv draw-out 17%, Marvin+Ioreth 8%.
- **Goblin:** Redcap 41%, Recruiter pile 27%, Dualcaster 14%, Putrid 11%, Doomsday 8%.

**Creator claims vs the lab:**
- G&A "win attempt usually T4, protected T5": the lab gives 11% at T4 and 28% at T5.
- Sanar "shootouts on T4–5": the lab gives 3% and 13%.
- Both claims are optimistic, the same pattern as Magda's "T4 almost every game" (11%).

**Model caveats:**
- Generic mana, goldfish, combat lines count as kills.
- No pre-combo chip damage.
- Tutor chains go one hop only.
- G&A delirium counts only what the combo turn can bin, because the goldfish never casts its 26 counters on opponents' turns. This is pessimistic.
- The 12–18% "never by T14" tail is partly that pessimism.
- Read the between-deck gaps, not the decimals.

## Against the roster (`magda_meta_lab.py`, now multi-lab; 17 decks + candidate, TAX 0.6)

| Candidate | RACE | INTER | Rank | Favoured | Glass stress (TAX 0.9, slip 3) | Interaction P(disrupt T7) |
|---|---|---|---|---|---|---|
| **Magda hybrid** | **89%** | **88%** | **#1** | 17/17 | **70% #1** | 75% |
| Magda external | 82% | 81% | #1 | 17/17 | 64% #1 | 75% |
| Gray & Adira | 58% | 57% | #1 (RACE #2) | 17/17 (Genome closest at 56%) | 44% #3 | 77% |
| Sanar | 48% | 48% | #2 | 16/17 (loses to Genome) | 39% #5 | 76% |
| Great Goblin | 42% | 40% | #4 | 15/17 (loses to Lightning War, Genome) | 27% #8 | 56% |

Par in a 4-seat pod is 25%; the best roster deck (Genome) sits at about 51–58%. Every candidate beats par. **Only Magda is in a different league.**

## Buy cost (English printings, `deck_price_en.py`; ownership as of the 2026-07-11 CSV)

| | Retail | To buy (unowned) | Second copies of cards locked in other decks | Total if nothing is pulled |
|---|---|---|---|---|
| Magda hybrid | €218 | €93 (54) | €0 (0) | **€93** |
| Gray & Adira | €86 | €28 (36) | €22 (10: Imperial Recruiter, Combat Celebrant…) | **€50** |
| Sanar | €89 | €40 (31) | €20 (13: Sanar itself from Lightning War, Niv-Parun from Kefka…) | **€60** |
| Great Goblin | €88 | €52 (52) | €16 (10: Skullclamp, Lively Dirge…) | **€68** |

## Fit with the roster (judgment)

- **Magda:** mono-R artifact/Treasure combo. Nothing like it in the roster. It kills with abilities, so it's counter-immune. It has to be pitched to the pod as cEDH speed.
- **Gray & Adira:** UR copy-a-creature, extra combats. It **overlaps The Replication Crisis**, which is Jeskai copy/clone and already runs Combat Celebrant and Imperial Recruiter, and it shares Izzet spell-slinging with Lightning War.
- **Sanar:** UR counter-control into storm. It **overlaps Lightning War and Ms. Bumbleflower** (spellslinger). Its plan relies on counter density. *(Correction, same day: I first said Grand Abolisher blanks these counters. That was the legacy pod profile. In the measured rotation, Acererak / Ur-Dragon / H&K / Henzie, no deck can cast Abolisher.)*
- **Great Goblin:** BR goblin tribal aristocrats with flashy pile combos. It is the **most novel archetype** for the roster (Rakdos is held only by Genome, a reanimator). It is also the **weakest** by lab, and has the least interaction (56%).

## Verdict

Magda (hybrid) stays the buy on power: 2 turns faster than the best alternative and +30pp in the roster overlay.

If the goal is a **second** new deck for variety rather than a replacement:
- **Gray & Adira** is the strongest and cheapest (€50), but the most redundant with what's already built.
- **Great Goblin** is the most complementary and plays the most differently, at a real power cost (#4, T9).

## Surviving interaction (follow-up question, same day)

The user likes the Great Goblin concept and asked which deck best survives the pod's interaction. Two new measurements answer it.

### 1. Scripted interaction on each deck's own kill model (`scripts/resilience_lab.py`, 10k trials)

The same lists, seeds and kill logic as the clock labs, with one scripted piece of interaction per scenario:
- **cmdr1 / cmdr2:** the commander is removed once or twice on the opponents' turn, with +{2} tax each time.
- **combo1:** the first kill attempt is answered on the stack. The commander dies if the line uses it, otherwise the line's priciest permanent, and the turn's mana and spells are lost.
- **wipe6:** a creature wipe on turn 6.

Our own protection can stop the answer:
- Counters stop any spell. Hexproof and redirect stop only targeted answers.
- The hit-rates are judgment priors.
- The three new decks are piloted patiently: they go off with the cheapest counter's mana held back.

P(table kill ≤ T8), with retention vs base in brackets:

| Deck | Base | Commander killed once | Commander killed twice | Combo answered | Wipe T6 | Combo answered + commander killed |
|---|---|---|---|---|---|---|
| **Magda hybrid** | **98** | **88** (.90) | **61** (.62) | **89** (.91) | **82** (.84) | **56** (.57) |
| Magda external | 92 | 76 (.83) | 45 (.49) | 78 (.85) | 65 (.71) | 40 (.43) |
| Gray & Adira | 60 | 50 (.83) | 35 (.58) | 45 (.75) | 50 (.83) | 31 (.52) |
| Sanar | 49 | 46 (**.94**) | 38 (**.78**) | 24 (.49) | 37 (.76) | 21 (.43) |
| Great Goblin | 43 | 36 (.84) | 24 (.56) | 18 (.42) | 27 (.63) | 9 (.21) |

- **Magda absorbs one answer best in absolute terms.** Answered once, it is still faster than any alternative's goldfish. Its loop is cheap to rebuild because Treasures and tutoring stay on the table. The "glass commander" fear doesn't show up at one answer. Two answers do hurt it (median T8).
- **Sanar shrugs off commander removal.** The deck plays without Sanar, and a recast Sanar re-enters *prepared*, which refunds Wild Idea. But **one answer on the combo halves it**: the layered combos share key creatures (Dualcaster Mage in two lines, Niv-Mizzet, Parun in three).
- **Gray & Adira holds up best of the three on the combo answer** (.75). It has 12 counters, plus four interchangeable extra-combat creatures (Celebrant / FOMO / Port Razer, Rionya as a second G&A), so losing one piece leaves another.
- **Great Goblin is the least resilient on every axis except commander removal.**
  - It is the worst against a combo answer (.42) and a wipe (.63): the board, the engines and the pieces are all creatures.
  - It has 2 protection cards (REB, Ricochet Trap).
  - Two answers leave it at 9% by T8.
  - Hand-judged and not modelled: Lively Dirge can rebuy a dead Redcap, and the commander's death-exile refills the hand after a wipe. Both soften the Goblin numbers somewhat, and Electroduplicate flashback helps all three decks.

### 2. Against the measured pod (`magda_meta_lab.py --pod` = `pod_gauntlet.simulate_vs`, measured profile)

P(win) vs each real pod deck, weighted by the observed rotation (Acererak .40 / Ur-Dragon .30 / H&K .20 / Henzie .10):

| Deck | Acererak | Ur-Dragon | Hidetsugu & Kairi (UB counter wall) | Henzie | **Weighted** |
|---|---|---|---|---|---|
| Magda hybrid | 99 | 98 | 92 | 100 | **98** |
| Magda external | 99 | 96 | 88 | 99 | **96** |
| Sanar | 83 | 72 | 65 | 83 | **76** |
| Gray & Adira | 80 | 72 | 68 | 80 | **75** |
| Great Goblin | 72 | 55 | 47 | 72 | **62** |
| *Roster top 4: Radiation / Genome / Replication / Mass Production* | 94–96 | 81–89 | 67–74 | 95–98 | *85–89* |

- **The pod is not interaction-heavy.** Its measured per-attempt answer rates are 0.10–0.30. H&K is the one counter deck, and that column is where Great Goblin falls to 47%.
- **The gap between the three new decks and the roster top is partly a lab artifact.** Their labs model no fair combat damage, so 12–18% of games "never kill by T14". The roster labs credit combat. Compare the candidates with each other and with Magda, not to the roster rows.
- **PROTECT priors** for the new decks were re-set onto the pod_gauntlet roster scale: Sanar / Gray & Adira 0.65 (12 counters each, like Lightning War's 0.65 for 8), Great Goblin 0.25. The first pass had them at 0.30 / 0.25 / 0.15. The re-set moved the roster overlay to Gray & Adira 59% #1, Sanar 50% #2, Great Goblin 41% #4.

**Answer to the question:** Magda survives interaction best, then Gray & Adira, then Sanar. Sanar is best of all against commander removal but fragile to an answer on the combo. Great Goblin survives it worst. If the user wants Great Goblin anyway, the lever is a tuned build: more protection, plus less overlap between the combo lines' pieces. That should be measured in the lab first.

## Tuned Great Goblin (second follow-up, same day)

The user asked for a tuned Great Goblin build. The list is `decks/considering/great-goblin-tuned-20261128.txt`. It has 100 cards and 0 Game Changers, and deck_doctor reports it legal. Every added card's text was read 2026-11-28.

### First: the lab was under-rating the original list

`bps_clock_lab` ignored three tutors that are already in the original list:
- Boggart Harbinger puts a Goblin on top.
- Shred Memory transmutes for a 2-drop.
- Dimir Machinations transmutes for a 3-drop.

`resilience_lab` also ignored Conqueror's Flail (opponents can't cast spells during your turn while it's equipped). It's now modelled as an our-turn shield: equip {2}, stops the on-stack combo answer 80% of the time, does nothing against removal or a wipe on the opponents' turn.

With those fixes the **original** list moves from T9 / 18% never-kill to **T8 / 10%**, and from 62% to **70%** vs the pod. The original Great Goblin rows in the tables above are superseded by the fixed-model rows below.

### The swaps (12 out, 12 in)

| Out | In | Why |
|---|---|---|
| Blood Pet, Simian Spirit Guide | **Grim Tutor**, **Diabolic Intent** | Any-card tutors. The deck is limited by finding pieces, not by mana. |
| Taurean Mauler, Grenzo, Havoc Raiser | **Imperial Recruiter**, **Moggcatcher** | Imperial Recruiter finds a power-≤2 creature: Redcap, Mimic, Putrid, Dualcaster, Snoop, Kiki. Moggcatcher ({3},{T}) puts a Goblin permanent onto the battlefield every turn. |
| Bothersome Noisemaker, Boggart Mischief | **Goblin Bombardment**, **Viscera Seer** | Free sac outlets. Redcap + outlet + counter source is a kill line that doesn't need the commander. |
| Empty the Warrens, Impulsive Pilferer | **Heat Shimmer**, **Zealous Conscripts** | A third Dualcaster partner. Kiki-Jiki + Conscripts adds a 2-card infinite that doesn't use Redcap. |
| Gleeful Demolition, Mogg Salvage, Lethal Scheme, Widow-Making Infiltrator | **Tibalt's Trickery**, **Untimely Malfunction**, **Imp's Mischief**, **Undying Evil** | Protection count goes from 2 to 6, plus Conqueror's Flail. The cuts were narrow artifact removal and a fair beater. |

### Results (lab 2026-11-28, same seeds)

**Clock** (`bps_clock_lab.py --mode goblin|goblin_tuned`, 10k trials):

| | P(table kill) ≤T5 | ≤T6 | ≤T7 | ≤T8 | Median | Never by T14 |
|---|---|---|---|---|---|---|
| Original (fixed model) | 11% | 24% | 38% | 52% | T8 | 10% |
| **Tuned** | 15% | 33% | 51% | 65% | **T7** | 4% |

Clock: T7 decap / T7 table (lab 2026-11-28). All kills are infinite loops, so decap = table.

Ablation, one add at a time (swapped for a dead card), change in P(kill ≤T7):

| Card cut | Change |
|---|---|
| Diabolic Intent | −3 |
| Grim Tutor | −2 |
| Imperial Recruiter | −2 |
| Moggcatcher | −2 |
| Bombardment, Seer, Heat Shimmer, Conscripts (each) | −1 |
| Protection cards | 0 (expected: a goldfish has no opponents to protect against) |

**Scripted interaction**, P(table kill ≤T8) (`resilience_lab.py`, 10k trials):

| | Base | Commander killed once | Commander killed twice | Combo answered | Wipe T6 | Combo answered + commander killed |
|---|---|---|---|---|---|---|
| Original (fixed model) | 52 | 44 | 33 | 24 (.46) | 32 | 13 |
| **Tuned** | 65 | 61 | 54 | 38 (.58) | 44 | 27 |

**Vs the measured pod** (`magda_meta_lab.py --pod`, 20k trials):

| | Acererak | Ur-Dragon | H&K | Henzie | **Weighted** |
|---|---|---|---|---|---|
| Original (fixed model) | 81 | 63 | 54 | 80 | **70** |
| **Tuned** | 89 | 75 | 66 | 90 | **80** |
| Tuned, PROTECT prior held at 0.30 | 89 | 75 | 65 | 89 | 80 |

The tuned list's PROTECT prior is 0.45 on the roster scale (six protection pieces plus Flail, between Creative Destruction's 0.25 and Replication Crisis's 0.55). Holding it at 0.30 changes nothing, so the +10 comes from the list, not from the prior.

On this lab's numbers the tuned build is now ahead of Gray & Adira (75) and Sanar (77). Magda hybrid (98) stays far ahead.

### Cost (`deck_price_en.py`, English printings)

| | Retail | Cards to buy | Owned but in another deck |
|---|---|---|---|
| Original | €88 | €52 | €16 |
| Tuned | €154 | €56 | €69 |

The tuned list's big contended cards:

| Card | Price | Currently in |
|---|---|---|
| Grim Tutor | €16 | Forced Liquidation |
| Diabolic Intent | €12 | Dark Lord's Army, Exile's Return, Zero-Sum Game (3 owned, all deployed) |
| Imperial Recruiter | €10 | Exile's Return and Replication Crisis (1 owned, already short one) |
| Untimely Malfunction | €6 | another deck |
| Imp's Mischief | €5 | another deck |

Buying second copies of those five is about €50. Tibalt's Trickery (€10) is owned and free.

**Correction (same day):** the earlier "about €106 all-in" figure counted only those five. Every contended card costs about **€124** on its own, against the original's €68 and Magda hybrid's €93. The S.H.I.E.L.D. Spy Satellite slot is free (it's a Fellwar Stone and one copy is spare).

### Decision (2026-11-28)

The user picked **Magda hybrid + tuned Great Goblin**. `scripts/buy_list.py` pools the two lists, so a spare copy is claimed once and reskins fold onto the original. It gives **€222** for both decks:
- €147 for 100 unowned cards.
- €75 for 20 second copies.

Shared cards:
- Red Elemental Blast and Springleaf Drum: one spare copy each, so one more of each is bought.
- Metallic Mimic, Lightning Bolt and Ricochet Trap: bought twice.

The list is `Buy_List_Magda_and_Great_Goblin_2026-11-28.txt`; the proposal is `../archive/proposals/PROP_Great_Goblin_Collateral_Damage.md`.

### Not added, and why

- **Deflecting Swat:** the best redirect here (free with the commander out, and no longer a Game Changer since Oct 2025), but €67.
- **Ashnod's Altar:** €14, and the outlet slot is already covered.
- **Game Changers** (Demonic / Vampiric Tutor): the 3-GC cap allows them. Grim Tutor already does the job at no GC cost.

### Verdict

Tuning turns Great Goblin from the weakest of the three alternatives into the strongest on this lab's numbers: T7, 80% vs the pod, and ahead of the other two in every interaction scenario except a combo answer (38 vs Gray & Adira 45) and a T6 wipe (44 vs 50). It still doesn't reach Magda (T5, 98%). It is a reasonable second buy if the user wants the Goblin archetype, which the roster doesn't otherwise have.

## Follow-ups noted

- `deck_sim.load_oracle_index` resolved **"Brainstorm" to Harmonized Trio's record**, a creature, because it indexed the face names of the SOS prepare cards. It affects Lightning War and Ms. Bumbleflower. The fix is on branch `claude/keen-sanderson-3cae4c` (uncommitted, not merged): fast tests pass, 43/44 golden pass (the creative_destruction red was already failing), and no Summary clock moves.
- The opponent-facing pod run (`magda_meta_lab.py --pod`) has now been run for all candidates; see the tables above.

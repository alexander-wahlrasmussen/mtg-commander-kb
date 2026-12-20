# Second deck beside Magda: Dack Fayden, Brago, or Tom, Bert & William? (2026-12-06)

**Question.** Magda (hybrid, Zhulodok subs) is the buy. Which deck comes second: the tuned Great Goblin (picked 2026-11-28), or one of three more Budget Pub Stomper $100 lists?

**Answer.** **Dack Fayden.** It matches Magda on every outcome oracle, and it is the cheapest of the strong options. Tom, Bert & William is about as good as the tuned Goblin for about half the money. Brago is clearly last, and its creator's backup plan is banned in this pod.

## The lists

| Deck | File | Source |
|---|---|---|
| Dack Fayden, Helping Hand (mono-W stax) | `decks/foreign-aid-20261220.txt` (was the considering list dack-fayden-ext-20261206) | YouTube 8Dt0vm1hSkA |
| Brago, King Eternal (UW blink-control) | `decks/considering/brago-ext-20261206.txt` | YouTube ILg79DR_q20 |
| Tom, Bert, and William (BG Hulk) | `decks/considering/tom-bert-william-ext-20261206.txt` | YouTube xeTaX_8F_f8, Moxfield NDyw3DTC_kSfRz_UXRim0Q |

- All three transcripts were read in full.
- Every card was read from the oracle dump or `card_lookup.py`.
- All three lists are 100 cards and legal.
- Game Changers: Dack 0, Brago 1 (Narset, Parter of Veils), TBW 0.
- Two reskins were resolved and added to `REF_Reskin_Aliases`: Vibranium Dynamo = Thran Dynamo, and Shadowbringers = Dovin's Veto.

## What each deck does (card text, not the pitch)

**Dack Fayden.** When Dack enters, you reveal cards until you hit 3 creatures (one per opponent). They enter the battlefield, are goaded, and each opponent gets one.
- The creatures' ETB triggers are **ours**, because we controlled them as they entered.
- Every exile-and-return effect brings the card back under its **owner's** control, which is us.
- The deck's 9 creatures are all blinkers or exile-until-leaves creatures, plus Radiant Solar ("this or another nontoken creature you control enters: venture").
- So every reveal either re-blinks Dack (Felidar Guardian, Restoration Angel, Flickerwisp) or routes pieces back to us. The finish is a Resto + Felidar loop (or Fiend Hunter + Werefox + All-Fates) with Solar on our side, which ventures forever.
- If Solar is drawn instead, Abdel + a blinker makes infinite mana, because blinked rocks return untapped. Then Solar is hard-cast.
- **Casting Dack once is the kill.**
- Rules trace: plausible along several reveal orders, but **not exhaustively verified**. The creator says it has won cEDH events (unverified).
- Piloting is demanding: you are routing a long trigger chain in paper.

**Brago.** Brago connects, then Strionic Resonator or Peter Parker's Camera copies the blink trigger.
- The blink untaps the copier and the rocks. So 2 or more mana from nonland permanents loops forever.
- With Codex Shredder in the loop, that is infinite mill.
- **House-rule problem:** the creator's second plan is an extra-turn loop (Invasion of Arcavios or Archaeomancer + Temporal Manipulation / Walk the Aeons). That is a repeatable extra-turn chain, which is out in this pod. It is not modelled. Cut Walk the Aeons and Temporal Manipulation if this deck is ever built.

**Tom, Bert & William.** TBW is a sac-and-draw commander that comes back as an artifact when it dies. It has two kills:
- **Protean Hulk pile:** Hulk dies and fetches Melira + Viscera Seer + Lesser Masticore + Disciple of the Vault, which drains forever.
- **Witherbloom Apprentice + Chain of Smog.**
- Card-draw engine: sacrifice fatties (Slumbering Trudge for {G}, Bygone Colossus warped in, Wall of Blood paying life). The discard step puts Hulk in the graveyard.

## Results

| Deck | Clock (lab 2026-12-06) | P(table) by T5 / T7 | Roster INTER (of 18) | vs measured pod | Buy cost on top of Magda |
|---|---|---|---|---|---|
| Magda hybrid (reference) | T5–6 decap / T5–6 table | 52% / 93% | 87%, #1 | **97%** | (€94 alone) |
| **Dack Fayden** | **T5 decap / T5 table** | 66% / 86% | **87%, #1** | **97%** | **€67** |
| Great Goblin (tuned) | T7 decap / T7 table | 15% / 51% | 60%, #1 | 80% | €132 |
| Tom, Bert & William | T7 decap / T7 table | 23% / 56% | 62%, #1 | 77% | €72 |
| Brago | T9 decap / T9 table (17% never by T14) | 5% / 28% | 41%, #4 | 64% | €54 |

What each column comes from:
- **Clock:** `bps_clock_lab.py --mode dack|brago|tbw|goblin_tuned`, 20k trials. Every kill is infinite, so decap equals table.
- **Roster INTER and vs pod:** `magda_meta_lab.py` (roster overlay, and `--pod`).
- **Cost:** `buy_list.py` with the candidate pooled with the considering list dwarven-hoard-magda-hybrid-zhu-20261205. Cheapest English printing; second copies included.

Second copies inside those costs:
- **Dack:** 13 second copies, all cheap (≈€11). Felidar Guardian, Restoration Angel, Flickerwisp and Cursed Totem are already in active decks.
- **TBW:** 20 second copies (≈€32). Chain of Smog, Witherbloom Apprentice, Lively Dirge, Veil of Summer and Fauna Shaman are in active decks. The roster already has a BG Witherbloom deck (Zero-Sum Game).

### Resilience: one piece of interaction (`resilience_lab.py`, 8k trials)

The scripted answers are applied to each deck's own kill model.

| Deck | base | commander killed once | kill answered once | wipe on T6 |
|---|---|---|---|---|
| Dack | T5 | T5 (never on board) | **T8** (recast at 8) | T5 |
| Magda | T5 | T6 | T7 | T5 |
| Goblin (tuned) | T7 | T8 | T9 | T9 |
| TBW | T7 | T9 | T9 | T10 |
| Brago | T9 | T11 | T10 | T11 |

Dack's weak spot is a single counter or Stifle on the cast. Commander tax then pushes the recast to 8 mana. Its protection is Mana Tithe, Reprieve, Bilbo's Gambit, and Calamity's Wake cast first (Dack is a creature spell, so it gets through). It is immune to commander removal and wipes, because it wins the moment it resolves.

## Caveats

- **Goldfish clocks are optimistic.** Creator claims landed below the lab again: Dack "T3 common" is 6% by T3; TBW "T4–5" is 9% / 23%.
- **Dack's mana model:**
  - Credited: Untaidake +1, Remote Farm +1 ×2, Lotus Bloom +3 three turns after suspend, Basalt Monolith +3 the turn after it is cast, Worn Powerstone from the turn after, Pearl Medallion −1.
  - Great Hall of the Citadel gets no bonus. It nets the same as tapping it for {C}.
  - Not credited: Coalition Relic charge counters and Serum Powder's mulligan help.
- **Brago's model:**
  - Brago always connects; there are no blockers and no removal before damage.
  - Without Shredder, the draw-out is credited as a kill: draw the deck, find Borne Upon a Wind, flash in Shredder.
- **TBW's model:**
  - Not credited: Devoted Druid + Hazel's Brewmaster (infinite G, but the list has no outlet), Culling Ritual, Selvala's draw, and Peat Bog / Twilight Mire extras.
- **Answer suites:** static and tax hate (Rule of Law, Deafening Silence, Damping Sphere, Thorn, Charitable Levy) is not credited as a combo answer. This is the same footing as Magda's Thorn.
- **PROTECT priors** (judgment calls): Dack 0.45, Brago 0.65, TBW 0.30. The sweeps barely move the ranks.

## Recommendation

- **Dack Fayden as the second deck, replacing the tuned Goblin.**
  - It ties Magda: #1 of the roster and 97% vs the pod.
  - It costs about €65 less than the Goblin.
  - It plays nothing like anything on the roster: mono-W stax, ramp, then a one-card win.
- **Trade-offs:**
  - Two T5 combo decks in the same pod.
  - The chain is demanding to pilot in paper.
  - The rules trace is not fully verified. **Goldfish the chain by hand before buying.**
- **TBW** is the pick if the second deck should be a slower grinder. Its numbers equal the Goblin's for about half the price, but it overlaps Zero-Sum's colours and cards.
- **Brago:** drop it.

## Follow-up: can cards I already own make TBW or the Goblin stronger?

**Question.** Buying the lists is fine. Can owned cards that sit in no active deck add power?

**Answer.** **Yes, a little. Not enough to change the pick.**
- The best owned upgrade adds about +6pp against the pod for TBW and +2pp for the Goblin.
- Both stay at a T7 median.
- Dack and Magda are at 97%.

### What was tested

- **Candidates.** The owned BG and BR pool (`free_pool.py`), card text read for each.
- **Free Game Changers.** Mana Vault, Chrome Mox, Grim Monolith, Worldly Tutor, Jeska's Will and Opposition Agent. The last two were not modelled.
- **Method.**
  - Each add was labbed alone (one-for-one) against the full list, then stacked.
  - Lists: `decks/considering/tom-bert-william-owned-gc-20261206.txt`, `decks/considering/tom-bert-william-owned-max-20261206.txt`, `decks/collateral-damage-20261220.txt` (was the considering list great-goblin-owned-gc-20261206), `decks/considering/great-goblin-owned-max-20261206.txt`.
  - The `-gc` lists add only the 3 owned Game Changers. The `-max` lists add more, by cutting interaction.

**One owned card added to the full list** (20k trials, P(table) by T7; base TBW 56%, Goblin 50%):

| Deck | about +1pp | +2–3pp |
|---|---|---|
| TBW | every add: Mana Vault, Chrome Mox, Grim Monolith, Worldly Tutor, Increasing Ambition, Zombify, Cauldron of Essence, Birds, Necromancy, Fierce Empath, Greater Good | none |
| Goblin | Grim Monolith, Grim Servant, Pyretic Ritual, Altar of Dementia, Mind Stone, Infernal Captor | Chrome Mox +3, Mana Vault +2, Increasing Ambition +2, Carrion Feeder +2 |

### Results

| Build | Clock (lab 2026-12-06) | P(table) T5 / T6 / T7 | Roster INTER | vs measured pod |
|---|---|---|---|---|
| TBW (as published) | T7 / T7 | 23 / 41 / 56% | 62% #1 | 77% |
| TBW + owned GCs (Mana Vault, Chrome Mox, Worldly; −Duress, −Hazel's Brewmaster, −Shakedown Heavy) | T7 / T7 | 26 / 44 / 59% | 64% #1 | 79% |
| **TBW + owned max** (also Increasing Ambition, Zombify, Birds, Cauldron of Essence; −Ruthless Technomancer, −Culling Ritual, −Autumn's Veil, −Immoral Bargain) | **T7 / T7** | **29 / 49 / 65%** | **67% #1** | **83%** |
| Goblin tuned (as is) | T7 / T7 | 15 / 33 / 50% | 60% #1 | 80% |
| Goblin + owned GCs (Mana Vault, Chrome Mox, Grim Monolith; −Conqueror's Flail, −Goldhound, −Thrum) | T7 / T7 | 19 / 38 / 55% | 62% #1 | 81% |
| Goblin + owned max (also Increasing Ambition, Carrion Feeder, Pyretic Ritual; −Ricochet Trap, −Undying Evil, −Long Goodbye) | T7 / T7 | 20 / 40 / 58% | 63% #1 | 82% |
| *Reference: Dack Fayden / Magda* | *T5* | — | *87% #1* | *97%* |

### Why the upgrades are small

**TBW is gated by finding and binning the Hulk, not by mana.**
- Fast mana is about +1pp per card.
- The owned pool has no free entomb (no Entomb, Buried Alive or Vile Entomber spare).
- It has no spare Survival or Fauna Shaman.

**The Goblin is gated by its tutors.** Its tutor slots are already full of the good tutors. The owned pool adds only:
- Increasing Ambition (5 mana);
- Grim Servant (devotion-limited).

### Side result: replacing the second copies with owned cards (cost-down; not the ask)

- **TBW:** swapping all 20 contended cards for owned equivalents saves €36 but costs a turn (T7 → T8). Rebuying 6 of them (Chain of Smog, Witherbloom Apprentice, Lively Dirge, Buried Alive, Persist, Final Parting; €12.58) restores T7.
- **Goblin:** swapping all 18 saves €70 but costs a turn. The tutors are the expensive second copies:
  - Grim Tutor €17
  - Diabolic Intent €12
  - Imperial Recruiter €10
- Those lists were not kept.

### Caveats

- **Owned Game Changers are single copies.** Mana Vault and Chrome Mox cannot go in both TBW and the Goblin.
- **The `-max` builds cut real interaction.** The pod lab prices it through the answer lists and hand-judged protection priors: TBW-max 0.25, Goblin-gc 0.40, Goblin-max 0.35.
- **Hazel's Brewmaster.** Cutting it gives up the unmodelled Devoted Druid + Brewmaster infinite-green line.
- **Chrome Mox.**
  - In the Goblin lab it is a free rock; the imprinted card is NOT charged, which is optimistic.
  - In the TBW lab the imprinted card is charged.
- **Infernal Captor + Kiki-Jiki + Mayhem Devil** is a real infinite combo:
  - A creature with exploit may sacrifice itself and still gets its "when exploits" trigger.
  - Each Kiki copy takes Kiki and untaps it.
  - Each sacrifice makes Mayhem Devil ping.
  - In the lab it adds only about 1pp; Zealous Conscripts already covers Kiki.

## Decision (2026-12-06): build Magda + Dack + Goblin

The user picked **both** Dack Fayden and the Great Goblin, alongside Magda.

### Builds

| Deck | List | Game Changers |
|---|---|---|
| Magda | `decks/gold-standard-20261220-223731.txt` (was the considering list dwarven-hoard-magda-hybrid-zhu-20261205) | 0 |
| Dack | `decks/foreign-aid-20261220.txt` (was the considering list dack-fayden-ext-20261206) (unchanged) | 0 |
| Goblin | `decks/collateral-damage-20261220.txt` (was the considering list great-goblin-owned-gc-20261206) | 3/3 |

Changes to the Goblin list:
- Adds the owned Mana Vault, Chrome Mox and Grim Monolith.
- Cuts Conqueror's Flail, Goldhound and Thrum of the Vestige.
- Red Elemental Blast is swapped for the owned Pyroblast, so Magda keeps the only REB.
- Result: 81% vs pod.

### Buy

- **Total:** €285.68 for all three. 140 unowned cards at €203.91, plus 33 second copies at €81.77.
- **Files:** `analysis/Buy_List_Magda_Dack_Goblin_2026-12-06.txt`, and `_paste.txt` for Cardmarket / Moxfield import.
- This supersedes `Buy_List_Magda_and_Great_Goblin_2026-11-28.txt`.
- **Imperial Recruiter is a pre-existing shortfall.** You own 1, but 2 active decks list it. The buy covers the Goblin's copy only.

### Before sleeving Dack

Goldfish the chain by hand for several reveal orders. The rules trace is not exhaustive.

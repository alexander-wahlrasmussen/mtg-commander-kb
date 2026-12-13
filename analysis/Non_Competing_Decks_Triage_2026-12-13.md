# What to do with the decks that can't beat the archenemy (2026-12-13)

**Context.** After the 2026-12-12 games, the user's read of the archenemy pod: Genome, Lightning War, Zero-Sum, Radiation Sickness and Replication Crisis compete; Magda and Dack Fayden (pipeline) should; Croak and Dagger, Mass Production and Great Goblin might. Question: for the rest, rebuild the commander, release the cards, or both?

## 1. Rebuilding the same commanders: no cheap wins found

`auto_brewer.py brew` (fresh Commander Spellbook fetch, owned pool, 2026-12-13) for each struggling commander. These counts are only combos where the **commander itself** is a piece. A commander can still drive a fast deck without one (Kuja has none either), so this is a screen, not a verdict.

| Commander (deck) | Owned combos with the commander | Note |
|---|---|---|
| Atraxa (Grand Design) | 0 | 1-away: Mind Over Matter + Deadeye Navigator |
| Sauron (Dark Lord's Army) | 0 | |
| Golbez (Crystal Sickness) | 0 | 1-aways are Lattice / Walk the Aeons lines (house-rule problems) |
| Zhulodok (Eldrazi Stampede) | 0 | |
| Quintorius (Lorehold) | 0 | 1-aways are Phyrexian Altar aristocrat loops |
| The Scarab God (Curse of the Scarab) | 0 | |
| Glarb (Croak and Dagger) | 0 | the deck's Top + Aetherflux combo doesn't use Glarb |
| Fire Lord Zuko (Exile's Return) | 1 (Hellkite Charger) | already in the deck; ~3% by T6 (`er_speed_lab.py`); ten speed levers tested, none moved it |
| Kefka (Forced Liquidation) | 3 | already the combo build (T9/T10 lab) |
| Ms. Bumbleflower | 5 | pieces seen by T10 only 2.4% of games |
| Baylen (Mass Production) | 2 (Aggravated Assault, Ojer Taq + Propagator Drone) | AA tested below |
| Hearthhull (Creative Destruction) | not checked | the auto-brewer doesn't find it as an owned commander |

**Aggravated Assault in Mass Production** (`mp_clock_lab.py --mode aa`, 10k, new mode): AA is owned and free. Ten tokens pay Baylen's mana for AA each main phase, so one attacker gets infinite combats. Swapped for Zuko's Exile (a lab-inert slot):

| | T7 | T8 | T9 | T10 | Median | Never by T14 |
|---|---|---|---|---|---|---|
| current | 7 | 21 | 44 | 66 | T10 | 4% |
| +AA | 10 | 26 | 49 | 69 | T10 | 3% |
| current, wipe T6 | 0 | 1 | 6 | 23 | T12 | 16% |
| +AA, wipe T6 | 1 | 2 | 9 | 26 | T12 | 15% |

+3 to +5 points, median unchanged: the 13 creatures it needs arrive about when Craterhoof does. A cheap free upgrade, not a promotion.

## 2. Releasing cards: about 20% off the new builds

`buy_list.py` for Magda (hybrid-zhu) + Dack + Great Goblin (owned-gc), 2026-12-13, 2026-12-07 collection: **€286 total**, €203 for cards you don't own at all, **€83 for second copies** of cards already in active decks. About **€58** of those second copies sit in the non-competing decks:

- Grim Tutor (€17), Cursed Totem: Forced Liquidation
- Diabolic Intent (€12): Exile's Return / Dark Lord's Army
- Imp's Mischief (€6), Felidar Guardian, Flickerwisp, Restoration Angel: Exile's Return
- Crystal Vein (€6), Warping Wail, Buried Ruin, Scavenger Grounds, Blast Zone, Everflowing Chalice: Eldrazi Stampede
- Skullclamp (€5): Curse of the Scarab / Crystal Sickness / Dark Lord's Army
- Springleaf Drum, Soul-Guide Lantern: Crystal Sickness

## 3. Recommendation

- **Dismantle:** Crystal Sickness (last on every measure, no commander combos) and Curse of the Scarab (tier C, lost T7 on 2026-12-12, no commander combos). Two seats for Magda and Dack; the roster stays at 17.
- **Optional third:** Eldrazi Stampede (tier D; holds six Magda/Dack cards) or Forced Liquidation (holds the €17 Grim Tutor; tier B).
- **Keep as an off-night / loaner shelf:** Grand Design, Dark Lord's Army, Lorehold, Exile's Return, Bumbleflower, Creative Destruction. The house rules want decks that compete *without being* the archenemy, and new players need decks to borrow.
- **Mass Production:** add Aggravated Assault when convenient (free, small gain).

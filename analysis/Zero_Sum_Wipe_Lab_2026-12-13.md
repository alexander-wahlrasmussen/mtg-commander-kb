# Zero-Sum Game under an early creature wipe: tutors vs draw, eager vs patient (2026-12-13)

**Question.** In two real games (2026-12-12) Zero-Sum got flagged as the threat and swept on opponents' T4 (Ur-Dragon: a dragon whose ETB divides 5 damage, doubled). Does the deck need more tutors (the 2026-12-06 tutor proposal) or more card draw? And does the pilot fix help: holding the creature loop halves until the loop can go off?

**Lab.** `python scripts/wb_wipe_lab.py --trials 20000` (seed 20260611, paired). Built on `wb_clock_lab.Trial`, same lists and kill logic. Adds:
- **Wipe:** every creature we control dies before our T5 (commander home, +{2} tax). Non-creatures stay. This is harsher than the real sweep (10 split damage only kills small creatures).
- **Draw:** Night's Whisper, Black Market Connections and Skullclamp (in the deck, unmodelled by the base lab) plus the candidate draw cards, applied to every list.
- **HOLD pilot:** a creature loop half only goes down if the loop can close that turn.

Cards added in the variants all replace Corpse Dance, Hornet Queen, Mirkwood Bats (the proposal's cuts). Owned-draw cards are owned and not deployed (`free_pool.py` 2026-12-13). None is a Game Changer. Oracle text read 2026-12-13.

## Results (% of games the whole table is dead by turn)

| List | Pilot | No wipe T7 | No wipe T8 | Median | Wipe T7 | Wipe T8 | Wipe T10 | Median | Never by T12 (wipe) |
|---|---|---|---|---|---|---|---|---|---|
| Current list | eager | 55 | 66 | T7 | 27 | 40 | 62 | T9 | 23% |
| Current list | hold | 45 | 58 | T8 | 25 | 38 | 62 | T9 | 22% |
| Tutor package (Diabolic, Final Parting, Behold) | eager | 62 | 75 | T7 | 31 | 46 | 70 | T9 | 17% |
| Owned draw (Phyrexian Arena, Harmonize, Read the Bones), €0 | eager | 59 | 71 | T7 | 30 | 44 | 68 | T9 | 19% |
| Draw + Stinging Study (Arena, Harmonize, Study) | eager | 60 | 73 | T7 | 32 | 47 | 70 | T9 | 17% |

Hold rows for the variants track the current list's pattern (about −10 points with no wipe, within ±2 with a wipe); full table in the lab output.

## What it says

1. **A T4 creature wipe costs about two turns.** Median T7 → T9; the whole table dead by T7 drops from 55% to 27%. Clock under this pod: `T9 table after a T4 wipe (lab 2026-12-13)`.
2. **Draw and tutors are worth about the same, and neither fixes the wipe.** After a wipe, the tutor package and the draw + Stinging Study list tie (T8 46–47%, never 17%). The free owned-draw package gets most of it (44%, never 19%) for €0. The base lab (no interaction) favoured tutors slightly; once a wipe is in, the gap closes.
3. **Holding the creature halves doesn't pay as a blanket rule.** Eager play loses a creature half in about 30% of wiped games, and HOLD saves them, but it costs about 10 points by T7 when no wipe comes, and after a wipe the deck is slowed mostly by lost mana creatures and the reset commander, not by missing halves. Not modelled: the smaller board drawing less attention, which is the real-game reason to hold.

## Recommendation

- Apply the **owned draw package** (free, no other deck loses a card) when you next touch the list; it is close to the paid options. Stinging Study (~€14) is the best single upgrade on top.
- Pilot: hold creature halves only when you are already the visible threat or a sweeper deck (Ur-Dragon) is at the table; otherwise deploy on curve. Play Exquisite Blood / Sanguine Bond early in both cases, since they survive a creature wipe.
- Nothing applied to the decklist; this is a proposal.

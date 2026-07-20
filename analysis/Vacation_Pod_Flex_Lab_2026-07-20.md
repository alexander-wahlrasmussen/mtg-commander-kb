# Vacation Pod — Flex-Seat Lab (2026-07-20)

**Question.** 3-player vacation pod, 4 decks rotating (each game benches one). Staples:
**Croak and Dagger** (owner learning it, will rotate) + **Mass Production** (the child's
seat). Two flex seats from: Lorehold Spirits, Creative Destruction, The Exile's Return,
Curse of the Scarab. Which pair gives the most balanced games — and can the pod carry a
non-combat win axis (the owner's teaching goal) without wrecking balance?

**Tool.** `scripts/flex_pod_lab.py` — self_meta_lab's model (lab table-clock race,
T_grind=10, durability fallback) on fixed 3-seat rotations instead of random 4-seat
roster draws. 20k trials per seating, seed 20260720. Clocks from
`analysis/pod_gauntlet_clocks.json` (all six decks current, incl. Mass Production's
2026-07-17 post-Akroma harvest).

## Results — P(win | seated) under uniform rotation

| Pod (flex pair) | Croak | MassP | Flex 1 | Flex 2 | Spread | Croak-benched game |
|---|---|---|---|---|---|---|
| **Lorehold + Exile's** | 46% | 31% | Lor 25% | Ex 31% | **21pp** | 35 / 30 / 35 (**6pp**) |
| **CD + Exile's** | 49% | 32% | CD 22% | Ex 30% | 26pp | 40 / 25 / 35 (15pp) |
| Lorehold + CD | 49% | 34% | Lor 28% | CD 22% | 27pp | 40 / 35 / 25 (15pp) |
| Exile's + Scarab | 48% | 33% | Ex 34% | Sc 18% | 30pp | 38 / 40 / 22 (19pp) |
| CD + Scarab | 51% | 37% | CD 26% | Sc 20% | 30pp | 44 / 30 / 25 (19pp) |
| Lorehold + Scarab | 51% | 38% | Lor 27% | Sc 18% | 33pp | 46 / 33 / 21 (25pp) |

Grind-decided games 5.5–10% per pod (low — the ranking rests on the measured race, not
the soft durability overlay).

## Reading

1. **Croak is the top seat in every pod (46–51%)** — fastest table clock (T9) in a
   3-seat race. The rotation spread is dominated by Croak's edge regardless of flex
   choice, so the flex decision is better judged by the **Croak-benched game** — which
   is also the family game the owner planned to run most once Croak rotates out.
2. **Scarab is measured out**: weakest seat in all three of its pods (18–20%), and its
   pods fill the bottom three rows. Confirms the roster-wide tier read at pod scale.
3. **Max balance: Lorehold + Exile's.** The Croak-benched game is 35/30/35 — a 6pp
   spread, the flattest 3-deck game available from this collection.
4. **The teaching pick costs 9pp, not the game: CD + Exile's** is the best
   Creative Destruction pod (2nd overall). Its Croak-benched game is 40/25/35 — CD is
   a genuine 1-in-4 underdog, not a bye. Caveat flagged honestly: CD holds the pod's
   max durability index (0.84), so ~a third of its win share arrives via the soft
   grind fallback — "wins by outlasting" is its identity, but that slice is the
   model's judgment overlay, not measured race.

## Caveats

Goldfish table clocks — no interaction, no blockers, no politics. Croak's counter suite
and combat decks' blockability are both invisible here; the child pilot is outside the
model. Read ordering, not decimals.

## Decision

Owner picks between **Lorehold + Exile's** (max balance) and **CD + Exile's** (teaching
axis: land-sac drain wins without combat, −9pp family-game balance). Exile's Return is
in both — it's the measured lock for the first flex seat. Scarab stays home.

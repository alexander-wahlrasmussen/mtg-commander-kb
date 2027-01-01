# Workflow: Build a Deck Backwards

How to get from an idea to a 100-card list. Start with how the deck wins and let that choose every other card.

Use it for a new deck, or to rebuild one. To choose between candidates, use `WF_Candidate_Bakeoff.md`. To add a finished deck to the tools, use `WF_New_Deck.md`.

**Source:** Based Deck Department's deckbuilding videos and his five Aragorn lists, one per bracket, checked against our own labs. Evidence: `analysis/BDD_Aragorn_Build_Study_2027-01-01.md`.

---

## The worksheet

Fill this in **before** searching for cards. If a line is hard to fill in, the idea isn't ready.

```
Commander (text read):            Bracket:            Kill by turn:
The deck wins by:                 (one sentence)
Commander's part in the win:      kill / engine / finder / none

WIN LINES   slot A (cards, type)  +  slot B (cards, type)  = total mana
  1.
  2.
FINDERS     tutors for slot A's type:        for slot B's type:
JOBS        five or six, each with "see one by turn __" and a count
  win / find the win / ramp / draw / answers / protect the win
```

---

## Step 1 — Write the ending

- Name the bracket, the turn you want to win, and the win itself in one sentence.
- Read the commander and every win card first (`scripts/card_lookup.py`), **both faces and every activated ability**.
- **Ask whether the commander is already half the win.** Look it up on Commander Spellbook before choosing pieces. Kefka's back side was half of a two-card kill, and we missed it for six months (`proposals/Forced_Liquidation_Rebuild_2027-01-01.md`).
- **Add up the mana of the whole win**, commander included. His budget for everything you cast in a game is about 45 mana in Bracket 2, 35 in Bracket 3 and 15 in Bracket 4. A win that eats the whole budget belongs in a slower bracket.
- This only catches bad fits. Win-line mana is a weak predictor of speed in our roster.

## Step 2 — Choose the win pieces as slots

A slot is a role that several cards can fill. Prefer, in this order:

1. **Slots with more than one card.** One irreplaceable card is the deck's weak point.
2. **Lines that share pieces.** Aragorn B4 gets ten combos from eleven cards.
3. **Pieces that do a job alone.** Bloom Tender is ramp until it is half a combo. A piece that does nothing alone is a dead card in most opening hands.
4. **Pieces whose card types your colours can search for.** This decides Step 3, so settle it now.

Bracket 3 allows no two-card combos. Check with `scripts/find_combos.py`.

## Step 3 — Match the finders to the pieces

Every slot needs finders that can fetch **its** card type. This is the step we had never written down.

- **Reach** = copies in the slot + tutors that find them. Aim for about 9 in every slot of your main line, or 12 if you need it by turn 2.
- **One type or two both work, as long as the tutors match.** Aragorn B4, nine tutors each time, chance of holding a complete line by turn 7 (`win_reach.py --tutor-mix`):

| Tutors | Enchantment + creature lines only | All lines (one is creature + creature) |
|---|---|---|
| His mix: 5 creature, 4 enchantment | **37%** | 48% |
| 9 creature | 19% | **52%** |
| 9 enchantment | 26% | 26% |
| None | 5% | 6% |

- Check yours with `python scripts/win_reach.py <deck> -v`. Add the deck's slots to `LINES` in that script first.
- **Skip tutors if no single card matters that much.** His Bracket 2 list has none and draws more cards instead.

## Step 4 — Give every job a count

Five or six jobs is the limit. Ask which turn you need the first copy:

| See one by | Run about |
|---|---|
| Turn 2 | 12 |
| Turn 5 | 9 |
| Turn 8 | 6 |

Each count gives roughly two games in three, not certainty. Four copies of something you need early is the same as none: either commit or cut the job.

Lands come first: about 38, fewer only with a very low curve or a lot of cheap mana. Ramp is about 12 or none, and it must name the card it is for (`scripts/ramp_audit.py`).

## Step 5 — Fill the jobs, slow deck or fast deck

- **Slow deck (Bracket 2 to 3): choose cards that do two jobs.** In Aragorn B2, 17 of 23 interaction cards are red, so each also deals the commander's 3 damage.
- **Fast deck (Bracket 4): choose the cheapest card for the job.** In Aragorn B4 none of the interaction is red, and most of it costs 1 or less.
- **Protection is part of the win's price.** If the win is cast from hand, prefer one-mana protection. Combat decks gain almost nothing from this (`scripts/protected_clock.py`).

## Step 6 — Cut

Cut a card if you can't name its job, if it only works when you're already winning, or if it is a second plan that needs its own support. Cut the most expensive card in a job before the cheapest. Then read what is left for cards that switch off your own plan: Forced Liquidation ran Cursed Totem beside Kefka, Jace's Archivist and Magus of the Wheel, which all need theirs.

## Step 7 — Check and test

1. `scripts/free_pool.py --check <list>`: are the cards really free?
2. `scripts/deck_doctor.py <list> --bracket N --combos`: 100 cards, legal, inside the bracket.
3. `scripts/win_reach.py`: no thin slot in the main line.
4. A clock lab (`WF_Kill_Window_Lab.md`), goldfish and protected. **Only this step gives you a kill turn.**

---

## Rebuilding a deck you already have

**Change the win first and keep the frame.** From Bracket 3 to 4, Aragorn replaced all 7 win conditions, kept all 9 tutors, and kept just over half the nonland cards.

1. Run `win_reach.py` and find the thinnest slot.
2. Add a second card to that slot, or a tutor that finds it, or move to a line whose pieces your tutors already find.
3. Only then look at speed, answers and staples.

If the win stays the same, stronger cards around it change little.

---

## Do not

- Do not start from a list of good cards, or from another deck's 99.
- Do not quote `win_reach.py` as a clock. It ignores mana.
- Do not run a tutor that can't find your win.
- Do not judge a card's job from its name. Read it.

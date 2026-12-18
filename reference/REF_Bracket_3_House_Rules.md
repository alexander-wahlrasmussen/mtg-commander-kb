# Bracket 3 and 4 House Rules

We build decks for Bracket 3 ("Clash") or Bracket 4 ("High-Power"). The pod mostly plays Bracket 4 and sometimes Bracket 3. These are WotC's limits as of 2026-12-14, plus a few house rules that are stricter. (The filename still says Bracket 3 because other files link to it.)

---

## The two brackets

| | Bracket 3 | Bracket 4 |
|---|---|---|
| Game Changers | up to 3 | up to 6 |
| Fast-mana Game Changers | none | up to 3 of the 6 |
| Two-card combos | none on purpose | allowed |
| Combos of three or more cards | allowed | allowed |
| Extra-turn cards *(house rule)* | 0–1, no loops | 0–1, no loops |
| Mass land denial | none | none |
| WotC's expected game length | about 7 turns before someone loses | about 5 turns before someone loses |

- **Every deck has a target bracket**, set in `scripts/deck_registry.py` (`BRACKET_TARGETS`) and checked by `validate.py` and `deck_doctor.py`. Candidates count as Bracket 4 unless checked with `--bracket 3`.
- **Pick the bracket before building**, then build for it.
- **A Bracket 3 deck can sit down in a Bracket 4 game.** A Bracket 4 deck needs the swaps that make it legal before a Bracket 3 game.
- **The limits are room, not a target.** Only add a fourth, fifth or sixth Game Changer if the lab shows it helps.
- **Two-card combos in Bracket 3:** what counts is combos built into your own deck, commander included. Run `deck_doctor.py <deck> --bracket 3 --combos` before taking a deck to a Bracket 3 table. Stumbling into one with an opponent's card is fine.

---

## Hard exclusions (both brackets)

- **No mass land denial.** Armageddon, Ravages of War, Jokulhaups, Obliterate, Devastating Dreams, Catastrophe, Boom // Bust, Wildfire. Symmetrical or not. Ruinous Ultimatum is acceptable (doesn't hit lands).
- **No extra turn chains.** Individual extra turn effects are permitted in limited quantity (typically 0–1 per deck). WotC allows more in Bracket 4; we don't. Loops or repeatable chains are not. Time Warp in a spellslinger is fine; Nexus of Fate + any copy/recursion chain is not.
- **Infinite combos are pod-accepted** (revised 2026-06-19 — see Exceptions and revisions), **except two-card combos in a Bracket 3 deck** (2026-12-14). In Bracket 4 that includes early two-card infinites. Build and evaluate combo lines on their merits — speed, reliability, resilience to disruption — not on whether they "win on the spot." This does **not** reopen the mass-land-denial or extra-turn-chain exclusions above: an infinite that produces a win (mana → X-spell, damage, mill, ETB / token / blink loops) is fine; a repeatable *extra-turn* loop is still out.

---

## Game Changer cap

- **Bracket 3: at most 3 Game Changers, none of them fast mana.**
- **Bracket 4: at most 6 Game Changers, at most 3 of them fast mana.**
- Non-negotiable within the deck's target bracket. "Fast mana" means WotC's Permanent Fast Mana category, listed in `REF_Game_Changers_List.md`. Sol Ring isn't on it.
- GC status is defined by the current WotC Game Changers list, mirrored locally in `REF_Game_Changers_List.md`.
- Verify every build against the list. Do not assume.
- Reskins of GCs count as GCs (Aang's Shelter = Teferi's Protection, still a GC).

---

## Power ceiling

- **Build to the top of the target bracket.** A deck that plays hard but legally is the goal.
- **Speed counts too.** A deck can meet Bracket 3's card limits and still be too fast for that table. Check its lab clock against the expected game length above, and bring a fast deck as Bracket 4.
- Decks should feel competitive in a pod that includes one combo-focused "archenemy" player without being that archenemy themselves.

---

## Collection constraints

- **Owned cards are a tiebreaker, not a constraint** (added 2026-06-19 — see Exceptions and revisions). Default to cards already in the collection when options are otherwise comparable, but **buy when there is a measurable improvement** — a faster or more reliable kill, added recursion, a real combo line, a stronger engine. Do **not** limit a deck's recursion, combo lines, or engine because the collection lacks a card. If a buy is a solid, demonstrable upgrade, propose it (with an approximate cost); preferring owned cards never means omitting a clearly-better line.
- Still **verify cross-deck availability** before proposing a swap — a card may be physically deployed in another deck (`deck_safe_collection.xlsx`, or grep `decks/*.txt`).
- **Proxies allowed** for testing, cross-deck staples, and cards pending physical acquisition.
- **Physical acquisition preferred** for decks in regular rotation.
- Surplus cards tracked in `deck_safe_collection.xlsx` (Full Card Matrix + Shopping List).
- Budget cap per deck: not fixed. Shopping lists are evaluated against perceived value per card.

---

## Scoring floor

From the Conversion Check framework:

- **17+/20 is elite.**
- **13–16/20 is solid.** At least one exploitable weakness; identify the lowest axis and address it.
- **9–12/20 is developing.** Likely needs a structural rebuild, not a tweak.
- **Below 9/20:** revisit the Core Loop from scratch.

**No single axis compensates for a catastrophic gap in another.** Minimum per-axis score: 2. A deck with any axis at 1 needs that axis fixed before anything else.

---

## Mechanical distinctiveness

- Mechanical variety across the roster is a *preference*, not a gate. Overlap with an existing deck is never by itself grounds for rejection. (Revised 2026-07-12 — was a hard filter.)
- When evaluating a candidate new deck, still cross-reference the existing roster (`Deck_Index.md`) for overlaps — not to reject, but to name which existing deck(s) the candidate competes with for table time, so the build decision is made with eyes open.

---

## Exceptions and revisions

Rules can be revised. When a rule is revised, update this file with the revision and a one-line rationale. Do not rely on memory or ad-hoc decisions to carry the change.

**Revisions:**

- **2026-12-14 — Two target brackets, 3 and 4.** Was one rule for every deck: at most 3 Game Changers, Bracket 3 "by the letter" with Bracket 4 power. WotC's December update took fast-mana Game Changers and all two-card combos out of Bracket 3, and gave Bracket 4 its own limits (6 Game Changers, 3 of them fast mana). The pod mostly plays Bracket 4 and sometimes 3, so we build for both. MLD and extra-turn exclusions unchanged.
- **2026-07-12 — Mechanical distinctiveness downgraded from hard filter to preference.** Was "archetype overlap is grounds for rejection." At a 17-deck roster, meaningful overlap is unavoidable and the filter no longer earns its keep; overlap is now surfaced as information (which decks compete for table time), never as a veto.
- **2026-06-19 — Infinite combos now pod-accepted.** Was "no early two-card infinite combos without pod approval; assume disallowed." The pod has signed off on infinites, so combo lines are evaluated on merit within the 3-GC cap. MLD and extra-turn-chain exclusions unchanged.
- **2026-06-19 — Owned-card preference downgraded to a tiebreaker.** Collection cards were the working default; now prefer owned only when options are comparable, and buy for measurable improvement. Never constrain a deck's recursion / combo lines / engine for lack of cards.

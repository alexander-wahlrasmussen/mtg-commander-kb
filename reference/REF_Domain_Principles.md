# Domain Principles

Hard-won lessons from prior analysis. Each entry exists because a mistake was made. Read before making recommendations.

---

## Card text discipline

- **Read the card before recommending it.** Pattern-matching from card name or art has been wrong repeatedly. When a card is new, unfamiliar, or from a UB set, look it up on Scryfall before endorsing a swap.
- **Sephiroth, Fabled SOLDIER is a sac outlet and payoff, not a token producer.** Do not count him toward token-doubling synergies (e.g., Anointed Procession).
- **Master of Etherium's characteristic-defining ability applies in all zones, including the graveyard.** Relevant for reanimator, recursion, and graveyard interactions.
- **Venser, Shaper Savant is legendary.** Tokens of Venser die to the legend rule. Relevant when a clone strategy considers him as a copy target.
- **Aggravated Assault cannot be activated with firebending mana.** It is a sorcery-speed activation restricted to the main phase; firebending mana expires at end of combat. For a Zuko / firebending deck, use **Hellkite Charger** for infinite combat.
- **Zuko Exiled Prince and Fire Lord Zuko cannot coexist.** Same legendary name root; legend rule applies.

---

## Evaluation discipline

- **Mechanical distinctiveness is a preference, not a filter.** (Revised 2026-07-12; was a hard filter — unreasonable at a 17-deck roster.) Overlap never vetoes a build; instead, name which existing deck(s) the candidate competes with for table time and let the user weigh it. See `REF_Bracket_3_House_Rules.md` revisions.
- **Honest scoring over optimistic scoring.** Inflated scores will be caught. Score the deck as it actually plays, not as it flatters the builder.
- **Power-first, collection-constrained second.** Build the strongest legal list first, then resolve against collection/budget.
- **Count token producers before recommending token doublers.** A doubler with only 2–3 token generators is a dead card most games. For Teysa aristocrats: Desecrated Tomb, Woe Strider, Endrek Sahr are the real producers. Sephiroth is *not*.
- **No single axis compensates for a catastrophic gap in another.** A deck at 5/5/5/1 will lose games it should win.
- **Audit ramp against the win line, not the curve.** A ramp count is only "too much" relative to what it ramps *toward*. Low-curve combo / X-spell / storm decks ramp toward an engine that a "count the cmc≥6 payoffs" proxy can't see, so a curve-only ramp audit misfires on exactly those decks. Match ramp TYPE to kill shape (burst↔one-turn combo, repeatable↔deploy-each-turn) and size to ~12 ramp / ~48–50 mana sources for fair decks. Tool: `scripts/ramp_audit.py`; framework: BDD "You're Probably Ramping Wrong" (memory `reference_bdd_ramp_framework`, `analysis/Ramp_Audit_2026-06-21.md`). (Added 2026-06-21.)
- **Burst mana is only as good as what it casts.** Fast mana that costs a card or works once is strong in front of a cheap win you already hold, and close to a basic land when the win is expensive or hard to find. In Collateral Damage, Chrome Mox, Mana Vault and Grim Monolith each perform like a Swamp by T7, while Sol Ring is worth about 1 point and a Demonic Tutor in the Mox slot about 3. Test each slot against a land and a tutor before spending a fast-mana allowance on it, and charge Chrome Mox its imprint. Lab: `scripts/cd_fast_mana_lab.py`. (Added 2026-12-30.)

---

## Clock discipline

- **Kill windows are measured, not estimated.** Five speed labs (2026-06-08/09: Lightning War, Replication Crisis, Calamity Tax, Grand Design, Exile's Return) re-measured five hand-written goldfish windows; all five were optimistic by ~1 turn. Any kill-window claim must cite a lab run (script + date) or carry an explicit *(unverified)* flag — same standard as prices.
- **Conversion Check score and clock are independent.** A 19/20 deck (Grand Design) carried an all-kill-lines-through-one-unfindable-sorcery funnel; the score never flagged it. Score = *whether* the deck converts; clock = *when*. Report as `NN/20 · Clock: Tx–y decap / Tz table (lab date)`. Never fold the clock into the axes.
- **Decap and table are different clocks.** In combat decks they diverge by 2–3 turns (ER: T7–8 decap vs T10 table). A single "kill turn" number hides this; state both.
- **A win costs its mana plus the mana that protects it.** A 5-mana kill behind a 2-mana counterspell is a 7-mana kill, so a goldfish clock flatters any deck that casts its win from hand: holding 2 mana moves Foreign Aid from T5 to T7, while combat decks barely slow because the board is already out. Read the protected clock beside the goldfish one (`deck_doctor.py` prints both), and check the deck has cheap protection to spend that mana on. Lab: `scripts/protected_clock.py`; write-up `analysis/Protected_Clock_2026-12-30.md`. (Added 2026-12-30.)
- **Bracket fit is an output, not an ingredient list.** GC count and combo rules are inputs; brackets are defined by expected win turn. A deck can be ingredient-legal for Bracket 3 and behaviourally Bracket 2 (too slow to matter) — the pod's combo decks are the mirror case (low GC count, T6–7 behaviour). Check both directions.

---

## Workflow discipline

- **Game Changer list is authoritative. Memory is not.** Always cross-reference `REF_Game_Changers_List.md` when evaluating GC count. The list changes.
- **Surplus check before replacement search.** When a card appears missing, check the Full Card Matrix for surplus *first*. Cards are often physically lost from a surplus copy rather than genuinely unowned.
- **Reskin alias check before declaring unowned.** See `REF_Reskin_Aliases.md`.
- **File ground truth.** When a stored summary and the `.txt` decklist conflict, the `.txt` wins.
- **Surgical edits over rewrites.** When fixing a document, change only what needs changing. Don't restructure silently.
- **Verify card text before recommending.** See "Card text discipline" above. Non-negotiable for UB sets.

---

## Known GC list specifics

Ground truth is `REF_Game_Changers_List.md`. These are common points of confusion:

- **Deflecting Swat: OFF the list** (removed October 2025).
- **Added December 2026:** Mana Drain, Entomb, Displacer Kitten, Mox Opal, Mox Amber, Gemstone Caverns, Demonic Consultation, Tainted Pact, Griselbrand, Sylvan Primordial.
- **Fast mana is counted separately.** None of WotC's Permanent Fast Mana cards are allowed in Bracket 3, and at most three in Bracket 4. Jeska's Will is not one of them.
- **Doubling Season: NOT a Game Changer.** Frequently assumed to be; it isn't.
- **On the list and commonly relevant:** Smothering Tithe, Gamble, Jeska's Will, Teferi's Protection (→ Aang's Shelter), Enlightened Tutor, Mana Drain, Cyclonic Rift, Drannith Magistrate, Fierce Guardianship, Rhystic Study.

Always re-verify against the current list before finalizing a deck.

---

## Collection realities

- **Kelz0r.dk, Faraos Cigarer, MtgWebshop.dk** are the primary Danish retailers. Cardmarket.eu is the main cross-border singles source.
- **Avoid UK/US stores** — PostNord handling fees make small orders uneconomic.
- **Proxies are allowed** for testing and cross-deck staples. Physical acquisition is preferred for decks that see regular play.

---

## Appending to this doc

When a new lesson is learned — a card misread, a rules interaction discovered, a cut line that turned out wrong — append it here with a short explanation of the error it prevents. Keep the entries terse.

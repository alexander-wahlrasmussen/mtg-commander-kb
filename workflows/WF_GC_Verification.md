# Workflow: Game Changer Verification

Confirming a deck's Game Changers (GCs) fit its target bracket.

| Target | Game Changers | Fast-mana Game Changers |
|---|---|---|
| Bracket 3 | max 3 | none |
| Bracket 4 | max 6 | max 3 |

`python scripts/deck_doctor.py <deck>` does all of this, reskins included. Add `--bracket 3` or `--bracket 4` to check against a different bracket than the deck's target. The manual steps below are the fallback.

---

## Steps

### 1. Load the authoritative list

Read `REF_Game_Changers_List.md`. **Do not verify from memory.** The list changes — Deflecting Swat was removed in October 2025, and other cards may have shifted since. If the local list looks stale, re-verify against WotC's current published list before trusting it.

### 2. Resolve reskin aliases

Before grepping, translate every UB card in the decklist through `REF_Reskin_Aliases.md`. GC checks apply to the *original* MTG name:

- Aang's Shelter → Teferi's Protection (GC ✓)
- Wild Rose Rebellion → Counterspell (not a GC)
- Dawn Warriors' Legacy → Mizzix's Mastery (verify)

A reskin of a GC is still a GC.

### 3. Grep the decklist

Use `grep -iE` with a pipe-delimited pattern across canonical GC names. Example:

```bash
grep -iE "teferi's protection|jeska's will|smothering tithe|enlightened tutor|gamble|mana drain|entomb|mox opal|mox amber|gemstone caverns|cyclonic rift|fierce guardianship|rhystic study|drannith magistrate|aang's shelter|wild rose rebellion" decklist.txt
```

Include every GC candidate you suspect. Grep is cheap; misses are expensive. Iterate once if unsure.

For reskins that map to GCs, include *both* the reskin name and the original in the pattern so the grep catches whichever form the decklist uses.

### 4. Count and classify

- Each matched card is one GC slot, even if the decklist uses the reskin name.
- If a card matched twice (once under reskin name, once under original), deduplicate — it's one card.
- Count the Permanent Fast Mana ones separately (their own category in `REF_Game_Changers_List.md`).
- Report count: X of 3 (Bracket 3) or X of 6 (Bracket 4).

### 5. Handle overage

If either count is above the target bracket's limit:

- **Stop.** Do not unilaterally decide which to cut.
- Report the overage and identify which GCs are load-bearing for the deck's core loop and which are swappable.
- Propose candidate cuts with replacements in the same role (see `WF_Card_Swap_Evaluation.md`).
- If the deck is aimed at Bracket 3, mention that retargeting it to Bracket 4 is the other option.
- Ask the player to confirm the cut or the new target.

### 6. Report

Standard format:

```
Target: Bracket 3 | 4
GC slots: X/[3|6]  (fast mana: X/[0|3])
  1. [Card A]  [(reskin: Reskin Name)]
  2. [Card B]
  3. [Card C]

Flagged (commonly assumed to be GCs but aren't): [list, if any]
```

---

## Common false positives

Cards that are frequently assumed to be GCs but are not currently on the list:

- **Doubling Season** — not a GC.
- **Deflecting Swat** — removed October 2025.

Cards that are often missed because they've been on the list only recently:

- **Added December 2026:** Mana Drain, Entomb, Displacer Kitten, Mox Opal, Mox Amber, Gemstone Caverns, Demonic Consultation, Tainted Pact, Griselbrand, Sylvan Primordial.

---

## Do not

- Do not verify against memory. The list changes.
- Do not skip alias resolution — a decklist using reskin names will produce a false zero count.
- Do not count a card twice when both the reskin name and the original appear in your grep pattern (deduplicate).
- Do not finalize a deck that is over its target bracket's limits. They are hard rules, not guidelines.

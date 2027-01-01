# Lightning War — Traumatic Critique swap (2026-12-23)

**Status: LIVE proposal, not applied.** The user logged it on 2026-12-23 without applying it. Nothing here is in the sleeved list.

**Deck:** Lightning War (`decks/lightning-war-20260706.txt`), Fire Lord Azula, Grixis (UBR), Bracket 4, 4/6 Game Changers.
**Candidate list:** `decks/considering/lightning-war-critique-20261223.txt` (Deck Doctor PASS: 100 cards, owned 100/100, 4 GC, 1 fast-mana GC).
**Lab:** `scripts/lw_clock_lab.py --mode zoney` (20k, 2026-12-23). The mode also teaches `lw_combo_lab.py` the cards.
**Source:** cards from the Command Zone "Zoney Awards 2026" video (best Commander cards of 2026).

---

## The swap

| Out | In | Mana | Owned? |
|---|---|---|---|
| Untimely Malfunction | **Traumatic Critique** | {X}{U}{R} | Yes, 2 copies, neither deployed |

Card text (read via `card_lookup.py`, 2026-12-23):
- **Traumatic Critique** — instant. Deals X damage to any target. Draw two cards, then discard a card. Not a Game Changer.
- **Untimely Malfunction** — instant, choose one: destroy target artifact; change the target of a single-target spell or ability; one or two target creatures can't block this turn.

**Why it helps:** Critique is a second instant X-damage finisher. The deck is short on those (Electrodominance and Banefire are the others), and with Azula attacking every copy also deals X. It doubles as instant removal.

## What it buys (lab, 20k)

| | Best line, median decap / table | Best-line decap by T8 | Burn race: table by T10 (pod chips 3/turn) | Burn median table | Never kills the table |
|---|---|---|---|---|---|
| Current list | T8 / T9 | 56% | 47% | T11 | 15% |
| **−Untimely Malfunction +Traumatic Critique** | **T8 / T9** | **59%** | **54%** | **T10** | **13%** |

- **The headline clock doesn't move.** The gain is on the burn race, mostly against a pod that has been chipping itself. The combo line (Reiterate + Seething Song) is unchanged.
- **The lab doesn't count Critique's draw-two, discard-one**, so it slightly undersells the card.

Also tested in the same run and **rejected** (flat, ±1pp): Wizard's Staff (for Thunderdrum Soloist) and Resonating Lute (for March of Swirling Mist). They're single copies the deck can't tutor for, so they're online by T8 in only about 13% of games. Don't re-propose them for this deck.

## What you give up

Untimely Malfunction's three modes, none of which the goldfish lab models:
- **Redirect** a removal spell aimed at Azula. This is real protection for the commander the whole deck depends on.
- **"Can't block"** on up to two creatures, to get Azula's attack through.
- **Artifact kill.**

Critique can kill a creature-blocker or a small threat, but it can't do the redirect or the artifact kill.

## Before applying

1. `python scripts/pod_gauntlet.py` on the candidate list. Not run yet, so the effect on P(beat the pod) is unknown.
2. If applied: write a new dated decklist, archive `lightning-war-20260706.txt` to `archive/old_decklists/`, repoint the LW labs, regenerate the golden clock snapshot, and update the Summary's card sections and Changelog.

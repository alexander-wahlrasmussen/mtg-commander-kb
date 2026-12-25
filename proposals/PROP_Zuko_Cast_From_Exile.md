# Proposal: The Exile's Return as a cast-from-exile deck (Fire Lord Zuko)

*Status: **LIVE, proposal 2026-12-25.** Not applied. The active list is still `decks/the-exiles-return-20260710.txt`. Alex picked the all-owned version and the land base below, and wants it kept as a proposal for now.*

| | |
|---|---|
| List | `decks/considering/the-exiles-return-exile-owned-20261225.txt` |
| Cost | €0. All 100 cards owned, and none is in another active deck (`free_pool.py`, 2026-12-25) |
| Bracket | 4. 3/6 Game Changers (Enlightened Tutor, Jeska's Will, Teferi's Protection), no fast-mana Game Changers |
| Clock | **T7 first kill / T9 table** (lab `scripts/er_exile_lab.py` 2026-12-25). The current list is T8/T10 in the same lab |
| Change | 25 cards: 19 spells, 6 lands |

## Why

Zuko puts a +1/+1 counter on every creature you control whenever you cast a spell from exile, or a permanent you control enters from exile. The current list mostly uses the second half, by blinking creatures. This list uses the first half, so ordinary spells grow the whole team.

A Felidar Guardian / Buried Alive combo version was drafted first and rejected: it was a generic combo bolted onto Zuko.

## How it plays

- **T1–T3:** a rock or a one-drop, then Zuko.
- **Every turn after:** cast something from exile. Three sources do it:
  - **Impulse draw:** Light Up the Stage, Burning Curiosity, Glimpse the Impossible, Opera Love Song, Outpost Siege, Chandra, Party Thrasher, Unstable Amulet, Laelia, Prosper, The Legend of Roku.
  - **Prepared creatures:** when one becomes prepared, a copy of its spell is created *in exile* and cast from there (official rulings), so each is a cheap Zuko trigger. Stingerquill Voxmancer and Scathing Shadelock prepare again every turn; Spiritcall Enthusiast does so whenever a token enters.
  - **Improvisation Capstone:** after it resolves once, you may cast a free copy from exile each turn, and each copy exiles more cards to cast free.
- **Finish:** a wide board of growing creatures, or Hellkite Charger. Zuko's firebending pays for Charger's extra combats once his power reaches 7, which is an infinite. Sozin's Comet + Charger is the other. Both are already in the current list.

## Lab results

`scripts/er_exile_lab.py --trials 20000`, same engine for every list:

| | Current | Proposal |
|---|---:|---:|
| First player dead by T7 / T8 | 37% / 71% | **57% / 86%** |
| Table dead by T8 / T9 / T10 | 11 / 31 / 56% | **24 / 54 / 77%** |
| T8 turns with a cast from exile | 31% | **72%** |
| Board wiped on T5: table dead by T10 / T12 | 12 / 47% | **24 / 69%** |

`scripts/er_mana_lab.py --trials 40000`:

| | Current | Proposal, old lands | Proposal |
|---|---:|---:|---:|
| Zuko cast by T3 / T4 | 80 / 90% | 79 / 90% | **89 / 95%** |
| Affordable cards stuck on wrong colours, T2–T6 | 5.9% | 9.0% | **5.3%** |
| Life paid to shocks and fetches by T7 | 0.9 | 1.0 | 1.8 |

**What these labs cannot see:** blockers, opponents' interaction, and colours in the kill lab. The mana lab ignores card draw. The Legend of Yangchen and Monk Gyatso are blanks in the kill lab, so it must not be used to cut them. Trust the gaps between lists, not the exact figures.

## Changes against the current list

**Spells out (19):** Airbender Ascension, Charming Prince, Diabolic Intent, Eerie Interlude, Eldrazi Displacer, Feed the Swarm, Felidar Guardian, Flickerwisp, Imp's Mischief, Imperial Recruiter, Karmic Guide, Panharmonicon, Plaguecrafter, Reconnaissance, Recruiter of the Guard, Restoration Angel, Semester's End, Sun Titan, Teleportation Circle.

**Spells in (19):** Adventurous Eater, Amped Raptor, Blazing Firesinger, Burning Curiosity, Chandra Torch of Defiance, Elite Interceptor, Glimpse the Impossible, Goblin Glasswright, Improvisation Capstone, Kulrath Zealot, Monastery Mentor, Opera Love Song, Outpost Siege, Party Thrasher, Quill-Blade Laureate, Scathing Shadelock, Spiritcall Enthusiast, Stingerquill Voxmancer, Unstable Amulet.

**Lands (6):**

| Out | In |
|---|---|
| Rogue's Passage | Flooded Strand |
| Phyrexian Tower | Scalding Tarn |
| Fabled Passage | Plaza of Heroes |
| Smoldering Marsh | Polluted Delta |
| Fire Nation Palace | Sunbaked Canyon |
| 1 Swamp | Verdant Catacombs |

- The off-colour fetches find shock lands and Savai Triome.
- **Windbrisk Heights stays.** It casts its hidden card free from exile after attacking with three creatures: about +1 point of table kills by T10.
- **Land count stays** at 36 plus Malakir Rebirth. A 38th land did not help.

## What it gives up

- **Protection and tutors:** Eerie Interlude and Semester's End could save the board from a wipe, and four tutors leave. The list still beats the current one after a T5 wipe in the lab, but the lab only casts those two proactively and never in response, so the current list is somewhat undersold there.
- **A combo:** Restoration Angel + Felidar Guardian (infinite creature enters/leaves) goes. The kill lab does not model it, so it undersells the current list by however often that loop comes together.
- **Interaction:** Feed the Swarm, Plaguecrafter and Imp's Mischief.
- **Evasion:** Rogue's Passage. If Zuko keeps getting chump-blocked, put it back over a basic.

## Optional upgrade (about €2)

| Out | In | Price (Scryfall 2026-12-25) |
|---|---|---:|
| Night's Whisper | Commander Liara Portyr | €0.26 |
| Amped Raptor | Showdown of the Skalds | €0.52 |
| Kulrath Zealot | Kami of Celebration | €0.59 |
| Opera Love Song | Pia Nalaar, Consul of Revival | €0.81 |

Same lab: table dead by T8 / T10 goes from 24 / 77% to **30 / 82%**.

## If it is accepted

1. Move the list to `decks/` with a fresh date and archive the July list.
2. Rewrite `The_Exiles_Return_Summary.md`, and rescore (more than 3 cards change).
3. Update `Deck_Index.md` and `Collection_Master_Status.md`, rebuild DeckSafe, and make a pull sheet.
4. Point the roster clock at the new list. `er_speed_lab.py` counts impulse draw as a flat bonus and does not fit this build.

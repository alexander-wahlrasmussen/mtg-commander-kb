# Curse of the Scarab: Zombie typal, low to mid Bracket 3 (2026-12-23)

**Final list (2026-12-23, evening): `decks/curse-of-the-scarab-20261223-214022.txt`.** Two cards differ from the version measured below
(`archive/old_decklists/curse-of-the-scarab-20261223.txt`): see "The last two slots".

**First version, 2026-12-23** at the user's direction. Lab: `scripts/scarab_build_lab.py`, 10,000 games per row.

## The swaps

| Out | In | Why |
|---|---|---|
| Warren Soultrader | Loyal Subordinate (owned, free) | Ends the three-card Soultrader loop; Subordinate drains each opponent for 3 a turn while The Scarab God is out |
| Entomb (Game Changer) | Prophet of the Scarab (owned, free) | Draws a card per Zombie |
| Demonic Tutor (Game Changer) | Bladestitched Skaab (owned, free) | Another lord |
| Bone Miser | Diregraf Captain (€0.51) | Lord and drain, back from the sideboard list; not in the 2026-12-18 export |

`deck_doctor --bracket 3 --combos` passes: 100 legal cards, 29 Zombie creatures, 2 of 3 Game Changers (Cyclonic Rift,
Fierce Guardianship), no two-card combos.

## Numbers

**Clock: T9 decap / T10 table (lab 2026-12-23)**, against blockers. The current list is also T9 / T10 in this lab.

| Opponents | Current: decap / table, T8, T10 | Typal: decap / table, T8, T10 |
|---|---|---|
| Blockers only | T9 / T10, 17%, 68% | T9 / T10, 15%, 69% |
| 35% removal a round, 35% of loops answered | T10 / T11, 6%, 33% | T10 / T11, 5%, 36% |
| 60% / 60% | T12 / T13, 2%, 13% | T11 / T13, 2%, 15% |
| Board wipe on T6 | T11 / T12, 4%, 23% | T11 / T12, 3%, 22% |

T8 and T10 are the share of games in which the whole table is dead by that turn. The deck wins by T6 in 1% of games, and
84% of wins against blockers are Zombie drain and combat (76% in the current list).

## The last two slots (evening)

The user doesn't own Diregraf Captain and also took out Buried Alive, preferring no tutor. In: **Liliana, the Last Hope** and
**Gleaming Overseer**, both owned and free. The deck stays at 29 Zombie creatures and 2 of 3 Game Changers.

| Opponents | Final list, planeswalkers attacked half the rounds | Never attacked |
|---|---|---|
| Blockers only | T9 / T10, 13%, 68% | T8 / T10, 14%, 71% |
| 35% removal a round, 35% of loops answered | T10 / T11, 4%, 34% | T10 / T11, 5%, 36% |
| 60% / 60% | T11 / T13, 1%, 13% | T11 / T13, 1%, 15% |
| Board wipe on T6 | T11 / T12, 2%, 19% | T10 / T11, 2%, 24% |

- **Last Hope** ties the Captain if left alone and is about 3 points behind by T10 if attacked half the time. Liliana, Heretical
  Healer scored the same as an empty slot.
- **Overseer** against an empty slot: about +2 points by T10. Postmortem Professor ties it, but the lab ignores combat deaths, which
  flatters a 2/2 that must attack. Behind them: Dreadhorde Invasion, Eternal Skylord, Bontu's Monument, Hancock, Mindless Conscription.
- Without the Captain, the Mikaeus + Plague Belcher loop has no drain. The other two loops win about 8% of games.

## What is left of the loops (first version)

Three loops of three cards or more survive, and all need a drain or Gray Merchant on top to win: Rooftop Storm +
Gravecrawler + Carrion Feeder; Necroduality + Rot Hulk + Carrion Feeder; Mikaeus + Plague Belcher + Carrion Feeder.
They are legal in Bracket 3 and finish about 15% of simulated games. **To have none, cut Carrion Feeder**: every one runs through it.

## What it frees

- **Warren Soultrader** for the Meren list, which saves about €15 there.
- **Buried Alive**, also for Meren (final list).
- One Demonic Tutor and one Entomb.

## Options

- **Softer still:** Cyclonic Rift to Endless Ranks of the Dead (owned, free). One Game Changer left, same clock.
- **Tested and dropped, too strong for this brief:** nine swaps adding Vengeful Bloodwitch, Zulaport Cutthroat, Bastion of
  Remembrance, Viscera Seer and five tutors or bodies took wins by T8 from 17% to 40%, mostly through the Soultrader loop.

## Limits

Colours and tapped lands are not modelled. Removal and wipes get no credit, and graveyard hate is not simulated.

## The roster lab disagrees a little

`cos_clock_lab.py` (the lab behind the dashboard) has no blockers and says the swaps are slightly **faster**: T8 / T11 becomes T8 / T10.
It rewards lords and Subordinate, and it never credited Demonic Tutor at all, so part of that gain is the old list being undersold. The table above, with
blockers and tutors, says the speed is unchanged. The roster figures follow the first lab, as for every deck: P(win) against the combo pod 36% to 44%.
Its old finding that the combo is a 2–3% fringe line came from having no tutoring and no Scarab God copies.

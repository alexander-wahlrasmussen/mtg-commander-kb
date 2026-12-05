# Proposal: "Margin Call": K'rrik, Son of Yawgmoth (mono-B life-as-mana storm)

*Status: **PIPELINE, for fun (drafted 2026-11-30)**. Candidate list `decks/considering/margin-call-20261130.txt`. deck_doctor PASS: 100 cards, mono-B, all legal, **3/3 Game Changers** (Ad Nauseam, Bolas's Citadel, Vampiric Tutor). The stem is registered in `deck_registry.EXTRA_COMMANDERS`. The name is provisional; the user names decks.*

*The name:* a margin call comes when you've borrowed against your position and the lender wants it back now. Here that's K'rrik paying every {B} with life, then cashing the debt in one turn. It's a sibling of **Deficit Spending** (`PROP_Krrik_Deficit_Spending.md`, the aristocrats build).

**Origin:** the K'rrik segment of Nitpicking Nerds' "7 Commanders That Win Immediately" (YouTube `xvpp5r3xe6k`): rituals, Blood Celebrant, Peer, Aetherflux, Citadel. The earlier lever test is in `../analysis/Video_Levers_Nitpicking_Nerds_2026-11-30.md`.

## Verdict up front

- **Clock: T8 decap / T8 table (lab 2026-11-30)**: 25% by T6, 41% by T7, 55% by T8, 11% never by T14. That's roughly level with Kefka (T8/T9) and faster than Zero-Sum (T9). Deficit Spending's assembly floor is past T14, but that comes from a different, more conservative model.
- **The honest catch: the "storm" deck wins through drain pairs, not storm.** In the lab, **94% of kills are a two-card drain combo** (Bond/Vito/Priest + Blood/Conqueror) and 6% are the Citadel loop. Aetherflux shots and Tendrils essentially never land first. Cut the drain pairs and the median falls from T8 to T13. Cut Vilis, the Citadel loop or Blood Celebrant and the clock barely moves (−0 to −2pp).
- **The engine overlaps Zero-Sum Game.** Sanguine Bond, Exquisite Blood, Vito and Bloodthirsty Conqueror are all deployed there, and the drain pair is the same lifeloop that wins Zero-Sum. On a real table this is a second Bond/Blood deck with storm flavour. The fun parts (Vilis, Peer, Ad Nauseam turns) are real, but they're the backup plan.

## The deck

| Package | Cards | Role |
|---|---|---|
| **Drain pairs** (5 CSB combos) | Sanguine Bond, Vito, Marauding Blight-Priest × Exquisite Blood, Bloodthirsty Conqueror | Any gain or loss loops forever. This is the primary kill. |
| **Citadel loop** (CSB 2173-4740-5078) | Bolas's Citadel + Sensei's Divining Top + Aetherflux Reservoir | Cast Top off the library for 1 life, tap it to draw, and it goes back on top. Each cast is a storm spell that feeds Aetherflux. |
| **Aetherflux + Blood** (CSB 3966-4740, 4740-6191) | Aetherflux + Exquisite Blood / Conqueror | At 51+ life, shoot 50 and Blood gives the 50 back. Repeat. |
| **Storm** | Tendrils of Agony, Professor Onyx (magecraft sees copies), Gray Merchant, Yawgmoth's Will | Finishers for a big turn. They never fire first in the lab. |
| **K'rrik engines** | Vilis, Broker of Blood (every pip paid with life draws 2), Blood Celebrant (3 life → 1 mana of any colour, so generic too), Jet Medallion | Turn life into cards and mana. |
| **Draw** | Ad Nauseam, Peer into the Abyss, Sign in Blood, Night's Whisper, Read the Bones, Damnable Pact, Necrologia, Dark Confidant, Phyrexian Arena, Black Market Connections, Village Rites, Deadly Dispute, Eviscerator's Insight, Skullclamp | |
| **Tutors (8)** | Vampiric, Grim, Cruel, Diabolic Intent, Beseech the Mirror, Wishclaw, Emeritus of Woe (Demonic Tutor copy, not a GC), Scheming Symmetry | Mostly fetch drain-pair halves. |
| **Mana** | Dark/Cabal Ritual, Culling the Weak, Bubbling Muck, Rain of Filth, Petal, Mox Amber, Sol Ring, Signet, Charcoal Diamond, Mind Stone, Coldsteel Heart, Crypt Ghast, Coffers + Urborg | |
| **Recursion / fodder** | Reanimate, Unearth, Vault Skirge, Plunge into Darkness | Bring back Vilis or a combo half; bodies for sacrifice costs. |
| **Interaction (15)** | Imp's Mischief, Withering Boon, Defense Grid, Duress, Thoughtseize, Snuff Out, Deadly Rollick, Dismember, Fatal Push, Tragic Slip, Bloodchief's Thirst, Bitter Triumph, Feed the Swarm, Sheoldred's Edict, Toxic Deluge | Most of it protects our own kill. |

**Card text:** every card above was read with `card_lookup.py` on 2026-11-30. Two video claims turned out wrong:
- **Asmodeus** (left out). Its draws come back for {B} plus 1 life each, so it's about 15 life for 7 cards.
- **Vilis + K'rrik** is the real version of the video's "storm engine": each {B} paid with 2 life draws 2.

**Combos:** `find_combos.py` 2026-11-30 found **9 complete combos**: 6 drain pairs, the Citadel loop, and Aetherflux + Exquisite Blood / Conqueror.

## Lab: `scripts/krk_storm_lab.py` (20k, seed 20261130)

`--mode clock`: 2 / 10 / 25 / 41 / 55 / 65 / 72 / 82 / 89% by T4 / 5 / 6 / 7 / 8 / 9 / 10 / 12 / 14. Median T8 (decap = table).

`--mode ablate`, where each cut card becomes a blank:

| Cut | ≤T6 | ≤T7 | ≤T8 | median |
|---|---|---|---|---|
| as listed | 25% | 41% | 55% | T8 |
| −Vilis | 25% | 40% | 53% | T8 |
| −Citadel + Top | 26% | 42% | 55% | T8 |
| **−drain pairs (Bond, Vito, Priest)** | **6%** | **13%** | **21%** | **T13** |
| −Blood Celebrant | 24% | 40% | 54% | T8 |
| −Peer, −Ad Nauseam | 25% | 39% | 51% | T8 |

`--mode tune`: swapping −Tendrils −Professor Onyx for +Enduring Tenacity +Defiant Bloodlord (two more Bond copies) gives **28 / 45 / 58%** by T6 / 7 / 8, about +4pp. Bloodlord alone is worth +1pp. Both are owned, but both are deployed in Zero-Sum. That's a less stormy deck, so it's left as an option and not applied.

**Model limits.** It's a greedy goldfish with a 10-life floor and best-case tutor targeting, colour ignored, and combat omitted.
- **Storm is probably under-modelled.** Interaction is never cast just to build storm count, and no turn goes all-in below the floor. Real Aetherflux or Tendrils turns will win some games the model scores later, so read "94% drain pair" as partly a modelling artifact.
- **The drain-pair kill fires the turn both halves are down.** A Bond/Blood enchantment sitting out a turn cycle gets answered at real tables; the goldfish can't see that.

## Buildability

- **Owned:** 76/100. **Unowned:** 24 cards, about €112. The biggest are Cruel Tutor, Beseech, Crypt Ghast, Thoughtseize, Ad Nauseam and Culling. Prices are indicative, Scryfall 2026-11-23.
- **Owned but deployed:** 33 cards, about **€412** in second copies. Donors are Zero-Sum Game (14, including the **entire drain-pair core**), Genome (10), Dark Lord's Army (8), Exile's Return (7), Croak and Dagger (5: Citadel, Top, Aetherflux, Coffers, Rollick), and others. A zero-raid physical build is about €525.
- **The realistic "for fun" path is proxies.** Proxies count as owned (user rule). Raiding Zero-Sum would gut the deck it duplicates.

## Next steps (if the user wants it)

1. Rename it, and pick proxies or a partial buy.
2. Decide on the tune (−Tendrils −Onyx +Tenacity, +4pp) versus keeping the storm flavour.
3. First physical goldfish: does a real pilot storm off before the drain pair? That's the model's weakest point.
4. If it gets promoted: a Summary from `TPL_Deck_Summary.md`, then the opponent-facing labs (pod_gauntlet / delay_lab). Also do a distinctiveness check against Zero-Sum Game (`REF_Bracket_3_House_Rules.md`).

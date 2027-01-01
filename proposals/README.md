# proposals/ — index & status legend

**Forward-looking build proposals only**: new-deck candidates, per-deck upgrade/
direction docs, and external-build comparisons. The permanent lab evidence (clock
labs, speed-curve analyses) now lives in `../analysis/`; multi-session campaigns
(the kill-window sweep, the candidate bake-off, the framework doc) in `../campaigns/`.
**Not synced to the Claude Project** — local working material.

Status tags:

- **LIVE** — an active build decision or open bake-off candidate.
- **REFERENCE** — cited by path from an active deck Summary. **Moving it breaks that
  citation** (CLAUDE.md lab-citation rule) — rewrite the `proposals/<name>` reference
  in the Summary in the same change.
- **PIPELINE** — un-built candidate, linked from `Deck_Index.md` "Candidate new builds."

Spent docs (bake-off losers, superseded passes, built-deck readiness) live in
`../archive/proposals/`; superseded decklists in `../archive/old_decklists/`;
build scratch in `../archive/build_scratch/`.

## Pipeline candidates (un-built)

| File | Status | Note |
|---|---|---|
| `PROP_Meren_Afterlife_Insurance.md` | REFERENCE | **BUILT 2026-12-25** → `decks/afterlife-insurance-20261225.txt` (Afterlife Insurance, Bracket 3, 14/20; T7/T7). Cited by the deck's Summary: holds the swap history and what was tested and left out. |
| `PROP_Gitrog_Compound_Interest.md` | PIPELINE | **Turned down as boring (2026-12-23).** BG Gitrog + Dakmor Salvage loop, about EUR 6. T7/T7 (lab `grave_clock_lab.py`, loop played out card by card), 77% vs the measured pod. Dies to graveyard exile. Aristocrats (Eirdu, T8) and mono-black (Iname, T10) runners-up in `../analysis/Black_Graveyard_Aristocrats_Search_2026-12-22.md`. |
| `Forced_Liquidation_Rebuild_2027-01-01.md` | LIVE | **Rebuild draft (2027-01-01), undecided.** Kefka's own flip plus Psychosis Crawler or Magmakin Artillerist kills the table: T7/T7 (lab `kfk_rebuild_lab.py`), about €3. The sleeved deck already has the Crawler loop. |
| `PROP_Ashling_Climate_Change.md` | LIVE | **Candidate (2026-12-30, v6 2027-01-01), undecided.** Climate Change: Ashling, Rekindled on the 2-4-7 curve: Ashling, a four-drop, a seven-drop. Bracket 4. Owned list T7/T8 (€0, once The Grand Design comes apart). Upgraded v6 T7/T7 for about €20, with a Dualcaster Mage combo and only one Game Changer (lab `../scripts/ash_matchup_lab.py`). First kill against the measured pod 86% / 88%. Chandra, Torch of Defiance is provisional: the Zuko proposal wants the same copy. |
| `PROP_Beorn_Bear_Market.md` | PIPELINE | **Candidate (2026-12-07), undecided.** Mono-G Beorn the Fierce Bear stompy, from the free pool. Current lists are the **v2** pair: free T7/T9 (60% decap by T7), 47% pure race; +8 buys (≈ €18.50) T7/T9 (74% by T7), 58% pure race. Goldfish only: against blockers the race falls to 24% / 36%, and one answer to Beorn costs the upgraded deck about 30 points of decap-by-T7. 2/3 GC (The One Ring + Worldly Tutor) so it doesn't contend with the Goblin build. Lab `../scripts/bm_clock_lab.py`; evidence: `../analysis/Bear_Market_Stress_Test_2026-12-07.md`. |
| `PROP_Krrik_Margin_Call.md` | PIPELINE | **For fun (2026-11-30).** Mono-B K'rrik life-as-mana storm, from the Nitpicking Nerds video. T8/T8 (lab `krk_storm_lab.py`), 3/3 GC, 9 CSB combos. But 94% of kills are Bond/Blood drain pairs, which is Zero-Sum Game's engine. The realistic path is proxies (€112 unowned + €412 contended). |
| `PROP_World_Shapers_Hearthhull.md` | PIPELINE | **Active candidate** — Creative Destruction (Hearthhull) lands/graveyard; queued awaiting the precon. Tuned list = Tier C #12 + 69% vs Ur-Dragon; see `../Build_And_Swap_Tracker.md`. |
| `PROP_The_Wandering_Minstrel.md` | PIPELINE | 5C Town tribal; **deferred** — Earthcraft contention with Najeela; not on the `Deck_Index` shortlist. |

### Dropped / shelved candidates (kept for record — see `../Deck_Index.md` "Candidate new builds")

| File | Status | Note |
|---|---|---|
| `PROP_Berta_Wise_Extrapolator.md` | SHELVED 2026-06-14 | Combo falsified for the 3-GC cap; a decisively worse Najeela (ceiling 15–16/20). |
| `PROP_Najeela_Blade_Blossom.md` | DROPPED 2026-06-14 | 5C Warrior tribal, B4; not falsified (median T10) but the round closed. |
| `PROP_Hashaton_Scarabs_Fist.md` | DROPPED 2026-06-27 | Sole Thoracle deck; user is not building Thoracle. Build slot went to Kefka / Forced Liquidation. |
| `PROP_Winota_Joiner_of_Forces.md` | CLOSED 2026-07-01 | Go-wide racer; a peer not an upgrade of the existing T6–7 racers. Lab `../scripts/winota_clock_lab.py`. |

## Bake-off candidates (the pick-one decision is in `../campaigns/`)

| File | Status | Note |
|---|---|---|
| `PROP_Yuriko_Insider_Trading.md` | LIVE | **Winner, un-built** → `decks/considering/insider-trading-20260612.txt`. Still gated on pod approval of Thoracle+Consult. |
| `../archive/proposals/PROP_Kefka_Court_Mage.md` | BUILT → archived | The no-approval **fallback**; built & physically assembled 2026-07-08 as **Forced Liquidation** (`decks/Forced_Liquidation_Summary.md`). Archived 2026-07-10. |
| `../archive/proposals/PROP_Witherbloom_the_Balancer.md` | BUILT → archived | Proposal-of-record for the built **Zero-Sum Game** (`decks/Zero_Sum_Game_Summary.md`). Archived 2026-07-10. |
| `Witherbloom_External_Build_Comparison.md` | LIVE | Comparison-doc format the bake-off verdict mirrors. |

Verdict + evidence: `../campaigns/Candidate_Bakeoff_Verdict_2026-06-12.md` (+ tracker,
delay lab). Methodology: `../workflows/WF_Candidate_Bakeoff.md`.

## Cross-roster planning

| File | Status | Note |
|---|---|---|
| `Loam_Parts_Bin_Allocation_2026-06-13.md` | LIVE | Where the Loam + Peace Offering teardown cards go (ALLOCATED/PROPOSED/CANDIDATE/POOL/PARK); feeds the GD, RS, and Calamity upgrades. |
| `Assembly_RS_GCfix_and_Calamity_Grind_2026-06-14.md` | LIVE | Per-card sourcing + cross-build contention for the two ungated gauntlet wins (RS GC-fix, Calamity grind-fortress); builds in `decks/considering/`, companion to `../campaigns/Pod_Gauntlet_2026-06-14.md`. |

## Per-deck upgrade / direction (REFERENCE — cited by the deck's Summary, do not move)

| File | Cited by |
|---|---|
| `PROP_Magda_Gold_Standard.md` | `decks/Gold_Standard_Summary.md` — **BUILT, promoted 2026-12-20** as Gold Standard (`gold-standard-20261220-223731.txt` = the hybrid-zhu list). Proposal-of-record for the bake-off pick. |
| `PROP_Great_Goblin_Collateral_Damage.md` | `decks/Collateral_Damage_Summary.md` — **BUILT, promoted 2026-12-20** as Collateral Damage (`collateral-damage-20261220.txt` = the owned-GC list). |
| `Zero_Sum_Game_Tutor_Package_2026-12-06.md` | `decks/Zero_Sum_Game_Summary.md` — **LIVE, not bought (user 2026-12-06).** Three cheap tutor buys from the creator's cEDH/budget Witherbloom lists (+Diabolic Tutor +Final Parting +Behold the Beyond); the free fourth card, Tooth and Nail, was already applied (T8→T7). Candidate list `decks/considering/zero-sum-game-tutor-pkg-20261206.txt`; lab `wb_clock_lab.py --mode ext`. |
| `Lightning_War_Traumatic_Critique_2026-12-23.md` | `decks/Lightning_War_Summary.md` — **LIVE, logged not applied (user 2026-12-23).** −Untimely Malfunction +Traumatic Critique (owned, free). Burn table-by-T10 at chip 3 goes 47→54%; headline clock T8/T9 unchanged. Wizard's Staff and Resonating Lute tested flat and rejected. Candidate list `decks/considering/lightning-war-critique-20261223.txt`; lab `lw_clock_lab.py --mode zoney`. |
| `PROP_Zuko_Cast_From_Exile.md` | *(not cited yet)* — **LIVE, not applied (2026-12-25).** The Exile's Return rebuilt around Zuko's cast-from-exile trigger: 19 spells + 6 lands, €0, all owned. T7/T9 against the current list's T8/T10 (lab `er_exile_lab.py`); Zuko by T3 80% → 89% (lab `er_mana_lab.py`). List `decks/considering/the-exiles-return-exile-owned-20261225.txt`. |
| `Radiation_Sickness_Upgrade_2026-06-13.md` | `decks/Radiation_Sickness_Summary.md` — GC-fix (resolves the 4-GC violation) + Loam synergy adds (Sylvan/Hedron Crab/Sidisi); lab: reliability not speed (decap T7 / table T9; front edge +5pp). |
| `Calamity_Tax_Direction_Glarb_Lists_2026-06-13.md` | `decks/Croak_And_Dagger_Summary.md` — Calamity Tax was rebuilt into Croak and Dagger as a grind/lands deck. The Thoracle-hybrid direction this doc evaluated was **abandoned** (Thoracle dropped from the roster 2026-06-27); kept for record only. |

(`PROP_Dark_Lords_Army_The_Nine.md` archived to `../archive/proposals/` 2026-12-21 — **BUILT**, the tuned list is now The Dark Lord's Army, `the-dark-lords-army-20261221.txt`.)

(`Diminishing_Returns_B4_Pivot_2026-06-10.md` archived to `../archive/proposals/` 2026-07-10 — Diminishing Returns dismantled 2026-07-08.)

---

Kefka (the fallback) and Witherbloom were built and their `PROP_` docs archived to
`../archive/proposals/` (2026-07-10); the campaigns bake-off docs are marked RESOLVED.
If **Yuriko / Insider Trading** (the pod-gated winner, still un-built) is ever built,
archive its `PROP_` here too and update both indexes.

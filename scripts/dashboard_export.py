#!/usr/bin/env python3
"""dashboard_export.py — bake the dashboard's sim results to static JSON.

Precompute a grid of scenarios so the React app can run with NO Python backend
(deploy ui/dist to GitHub Pages / Netlify and view it on a phone).
Reuses dashboard_server's compute_* functions — the SAME engine the live API
serves — so static and live are identical, just precomputed vs on-demand.

Writes:
    ui/public/data/clocks.json         (the harvested CDFs — already static)
    ui/public/data/gauntlet.json       keyed "pod|strict|a"
    ui/public/data/locks.json          keyed "pod|strict|a|r"
    ui/public/data/championship.json   keyed "tgrind|swapped"
    ui/public/data/manifest.json       the baked axis values (front-end snaps to these)

The front-end auto-detects data/manifest.json and switches to static mode; sliders
snap to the baked axes and precision/unbaked controls lock. Re-bake after any deck
or engine change. Every grid cell and deck is seeded on its own, so they run in
parallel processes and the output is the same for any --jobs value.

Usage:
    python scripts/dashboard_export.py            # everything
    python scripts/dashboard_export.py --content  # deck pages only (after a Summary edit)
    python scripts/dashboard_export.py --jobs 1   # in one process (debugging, profiling)
"""
import argparse
import importlib.util
import json
import os
import sys
import time
from concurrent.futures import Future, ProcessPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "ui" / "public" / "data"   # the React build ships whatever is here
ORACLE_CARDS = ROOT / "collection" / "oracle-cards.json"   # heavy Scryfall dump (locks step only)
# Ownership data (what the owner has / wants to buy). Live-server only: the baked
# bundle is published as a PUBLIC GitHub Pages site, so these are never written to
# OUT and are deleted from it if found.
PRIVATE_BUNDLES = ("collection.json", "wishlist.json")

for _s in (sys.stdout, sys.stderr):
    if hasattr(_s, "reconfigure"):
        try:
            _s.reconfigure(encoding="utf-8", errors="replace")
        except (ValueError, OSError):
            pass


def _load(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


ds = _load("dashboard_server")            # compute_gauntlet/clocks/lock_sweep/championship
mt = _load("mulligan_trainer")            # baked mulligan-drill hands (static, no backend)
MULLIGAN_HANDS = 40                       # opening hands baked per deck for the drill

# ---- baked grids (regular so the sliders land exactly on baked values) ------
GAUNTLET_A = [round(i * 0.05, 2) for i in range(0, 21)]   # 0.00 .. 1.00 step .05 (matches slider)
GAUNTLET_POD = ["fast", "base", "slow"]
GAUNTLET_STRICT = [False, True]
GAUNTLET_TRIALS = 20000

LOCKS_A = [0.0, 0.15, 0.30, 0.45, 0.60, 0.75]   # step .15, includes baseline .30
LOCKS_R = [0.0, 0.25, 0.50, 0.75]               # step .25, includes baseline .25
LOCKS_POD = ["base"]
LOCKS_STRICT = [False]                          # decap only (the headline; table doubles the bake)
LOCKS_TRIALS = 2000

CHAMP_TGRIND = list(range(6, 15))               # 6..14 (matches slider)
CHAMP_SWAPPED = [False, True]
CHAMP_TRIALS = 20000
CHAMP_SEASON = 40000
CHAMP_DRAWS = 8                                  # sample random draws baked per key (Re-draw cycles them)

MATCHUP_STRICT = [False, True]                  # decap / table
MATCHUP_TRIALS = 20000

GSEED, LSEED, CSEED = 20260614, 20260614, ds.sm.SEED


# ---- worker jobs (top level so a spawned process can import them) -----------
def _job(fn, kwargs):
    """One dashboard_server compute call."""
    return getattr(ds, fn)(**kwargs)


def _locks_job(slug, cells):
    """One deck's row for every lock cell. By deck, not by cell: the slow part, measuring
    how soon each lock lands, is shared by all of a deck's cells (pg._lock_availability)."""
    return [ds.compute_lock_sweep(slugs=[slug], **kw) for kw in cells]


def _doctor_job(slugs):
    """Doctor-board rows for a few decks; each worker has to parse the full card list."""
    return [ds.doctor_row(s, vitals=True) for s in slugs]


class InProcess:
    """Executor stand-in for --jobs 1: runs each job right away, in this process."""
    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False

    def submit(self, fn, *args):
        f = Future()
        f.set_result(fn(*args))
        return f


DOCTOR_CHUNKS = 5            # each one costs a ~2s card-list parse and ~1 GB of memory


def bake_grid(pool, label, fn, cells):
    """{key: ds.<fn>(**kwargs)} for cells = {key: kwargs}, with a progress line."""
    futures = {key: pool.submit(_job, fn, kw) for key, kw in cells.items()}
    out = {}
    for n, (key, f) in enumerate(futures.items(), 1):
        out[key] = f.result()
        print(f"\r{label} {n}/{len(futures)} ...", end="", flush=True)
    print(" done")
    return out


def bake_locks(pool, cells):
    """{key: compute_lock_sweep payload}, computed deck by deck and stitched back together."""
    futures = [pool.submit(_locks_job, slug, list(cells.values()))
               for slug in ds.pg.lock_sweep_slugs()]
    per_deck = []
    for n, f in enumerate(futures, 1):
        per_deck.append(f.result())
        print(f"\rlocks {n}/{len(futures)} decks ...", end="", flush=True)
    out = {}
    for i, key in enumerate(cells):
        rows = [row for deck in per_deck for row in deck[i]["rows"]]
        out[key] = {**per_deck[0][i], "rows": sorted(rows, key=lambda r: -r["cur"])}
    print(" done")
    return out


def k_strict(b):
    return 1 if b else 0


def grid_drift(roster, gauntlet_path):
    """Decks whose kill clocks or score in the baked gauntlet grid differ from the roster
    the deck pages use, as readable strings; [] = in step. The grids are baked far less
    often than the content, so a deck rebuilt since the last --grids run shows the pod one
    clock on its page and another on the Gauntlet (critique 2026-12-06 F1, F2)."""
    if not gauntlet_path.exists():
        return []
    grid = json.loads(gauntlet_path.read_text(encoding="utf-8"))
    if not grid:
        return []
    rows = {r["slug"]: r for r in next(iter(grid.values()))["rows"]}
    decks = roster["decks"] if isinstance(roster, dict) else roster
    out = []
    for d in decks:
        g = rows.get(d["slug"])
        if g is None:
            out.append(f"{d['slug']}: not in the baked gauntlet")
            continue
        if (g.get("decap_med"), g.get("table_med")) != (d["decap"], d["table"]):
            out.append(f"{d['slug']}: gauntlet {g.get('decap_med')}/{g.get('table_med')} "
                       f"vs deck page {d['decap']}/{d['table']}")
        if d.get("score") is not None and str(g.get("score")) != str(d["score"]):
            out.append(f"{d['slug']}: gauntlet score {g.get('score')} vs deck page {d['score']}")
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--content", action="store_true",
                    help="bake ONLY the content + deck pages (skip the sim grids); merges into the "
                         "existing manifest. Use after a KB-content change (e.g. a Summary edit) "
                         "to refresh deck pages without re-running gauntlet/championship/locks.")
    ap.add_argument("--grids", action="store_true",
                    help="bake ONLY the sim grids (clocks/gauntlet/championship/locks); skip content.")
    ap.add_argument("--jobs", type=int, default=min(8, os.cpu_count() or 1),
                    help="parallel processes (default: %(default)s; 1 = run in this process)")
    args = ap.parse_args()
    with (InProcess() if args.jobs <= 1 else ProcessPoolExecutor(args.jobs)) as pool:
        bake(args, pool)


def bake(args, pool):
    # default (neither flag) = both, matching the original behaviour.
    do_grids = not (args.content and not args.grids)
    do_content = not (args.grids and not args.content)

    OUT.mkdir(parents=True, exist_ok=True)
    decks_dir = OUT / "decks"
    t0 = time.time()
    slugs = []

    if do_grids:
        # clocks — already static
        print("clocks ...", end="", flush=True)
        (OUT / "clocks.json").write_text(json.dumps(ds.compute_clocks()), encoding="utf-8")
        print(" done")

        def write(name, payload):
            (OUT / name).write_text(json.dumps(payload), encoding="utf-8")

        write("gauntlet.json", bake_grid(pool, "gauntlet", "compute_gauntlet", {
            f"{pod}|{k_strict(strict)}|{a:.2f}": dict(
                a=a, pod=pod, strict=strict, trials=GAUNTLET_TRIALS, seed=GSEED)
            for pod in GAUNTLET_POD for strict in GAUNTLET_STRICT for a in GAUNTLET_A}))
        write("championship.json", bake_grid(pool, "championship", "compute_championship", {
            f"{tg}|{k_strict(sw)}": dict(
                trials=CHAMP_TRIALS, season_trials=CHAMP_SEASON, t_grind=tg, swapped=sw,
                seed=CSEED, draw_seed=CSEED, n_draws=CHAMP_DRAWS)
            for tg in CHAMP_TGRIND for sw in CHAMP_SWAPPED}))
        # matchup matrix — deck × measured opponent
        write("matchup.json", bake_grid(pool, "matchup", "compute_matchup", {
            f"{k_strict(s)}": dict(strict=s, trials=MATCHUP_TRIALS, seed=GSEED)
            for s in MATCHUP_STRICT}))

        # locks (measures availability per deck×lock). Needs the heavy
        # Scryfall oracle dump; if it's absent, skip and keep the existing locks.json rather
        # than aborting the whole bake (everything else above doesn't need the oracle data).
        if not ORACLE_CARDS.is_file():
            print(f"locks ... SKIPPED — {ORACLE_CARDS.relative_to(ROOT)} missing "
                  f"(run scripts/update_scryfall_data.py to refresh locks); keeping existing locks.json")
        else:
            write("locks.json", bake_locks(pool, {
                f"{pod}|{k_strict(strict)}|{a:.2f}|{r:.2f}": dict(
                    a=a, r=r, strict=strict, trials=LOCKS_TRIALS, pod=pod, seed=LSEED)
                for pod in LOCKS_POD for strict in LOCKS_STRICT
                for a in LOCKS_A for r in LOCKS_R}))

    if do_content:
        # Refuse to publish deck pages that have drifted from the ground truth: stale kill
        # lines, cut-off rulings, missing pitches, an unparsed decklist (critique 2026-12-05).
        problems = _load("kb_content").content_problems()
        if problems:
            print("content check FAILED — fix these before baking the deck pages:")
            for p in problems:
                print(f"  - {p}")
            sys.exit(1)
        # content pages (KB markdown / CSV / Scryfall — single payloads, no scenario grid)
        print("content ...", end="", flush=True)
        roster = ds.compute_roster()
        drift = grid_drift(roster, OUT / "gauntlet.json")
        if drift:
            print("grid check FAILED — the baked gauntlet disagrees with the deck pages; "
                  "re-run with --grids (or no flag) first:")
            for p in drift:
                print(f"  - {p}")
            sys.exit(1)
        (OUT / "roster.json").write_text(json.dumps(roster), encoding="utf-8")
        # The slow boards go to the pool; the deck pages below bake here meanwhile.
        deck_slugs = list(ds.kb.DECKS)
        doctor = [pool.submit(_doctor_job, deck_slugs[i:i + DOCTOR_CHUNKS])
                  for i in range(0, len(deck_slugs), DOCTOR_CHUNKS)]
        tierlist = pool.submit(_job, "compute_tierlist", dict(
            trials=40000, t_grind=ds.sm.T_GRIND, tax=ds.tl.im.TAX, seed=ds.sm.SEED, legacy=False))
        # Collection + wishlist are ownership data: NEVER baked. The baked bundle is
        # published by the public Pages build, so these two pages are live-server only
        # (/api/collection, /api/wishlist). PRIVATE_BUNDLES are also swept from the
        # data dir below so an old copy can't ride along.
        (OUT / "home.json").write_text(json.dumps(ds.compute_home(GSEED)), encoding="utf-8")
        # Auto-Brewer leaderboard — a pure reshape of the already-baked
        # analysis/autobrew/ sweep (no bulk, no network). Skip (don't abort the
        # whole content bake) if the sweep was never run.
        try:
            (OUT / "autobrew.json").write_text(json.dumps(ds.compute_autobrew()),
                                               encoding="utf-8")
        except FileNotFoundError as e:
            print(f"\n  autobrew ... SKIPPED — {e}")
        decks_dir.mkdir(exist_ok=True)
        slugs = [d["slug"] for d in roster["decks"]]
        for slug in slugs:
            page = ds.compute_deck(slug)
            # Bake the mulligan drill here (not in the live compute_deck path): it loads the
            # Scryfall bulk + sims hands, too heavy for a per-request server hit. Verdicts are
            # the authoritative keep_hand, computed once and baked (no client-side re-impl).
            page["mulligan"] = mt.bake_hands(slug, n=MULLIGAN_HANDS, seed=0)
            # Hover previews for the drill too: hand names come from the sim's own parse
            # and can differ in spelling from the .txt keys already in page["images"].
            if page.get("mulligan") and page.get("images"):
                hand_names = {c["n"] for h in page["mulligan"]["hands"] for c in h["cards"]}
                page["images"].update(
                    ds.kb.card_images(sorted(hand_names - set(page["images"]))))
            (decks_dir / f"{slug}.json").write_text(json.dumps(page), encoding="utf-8")
        (OUT / "tierlist.json").write_text(json.dumps(tierlist.result()), encoding="utf-8")
        # Doctor board — vitals ON at bake time (the MC smoothness facts are too slow
        # for the live default). check_build stays off inside doctor_row: the baked
        # payload is public, no ownership data.
        rows = [row for f in doctor for row in f.result()]
        (OUT / "doctor.json").write_text(json.dumps(ds.compute_doctor(vitals=True, rows=rows)),
                                         encoding="utf-8")
        print(f" done ({len(slugs)} deck pages)")

    # manifest — MERGE so a partial bake (--content / --grids) doesn't clobber the other
    # half's axes. A full run rewrites every field as before.
    manifest_path = OUT / "manifest.json"
    manifest = {}
    if manifest_path.is_file():
        try:
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        except (ValueError, OSError):
            manifest = {}
    manifest["generated"] = time.strftime("%Y-%m-%d %H:%M")
    if do_grids:
        manifest.update(dict(
            clocks=True,
            gauntlet=dict(pod=GAUNTLET_POD, strict=[0, 1], a=GAUNTLET_A, trials=GAUNTLET_TRIALS),
            locks=dict(pod=LOCKS_POD, strict=[k_strict(s) for s in LOCKS_STRICT],
                       a=LOCKS_A, r=LOCKS_R, trials=LOCKS_TRIALS),
            championship=dict(t_grind=CHAMP_TGRIND, swapped=[0, 1],
                              trials=CHAMP_TRIALS, season_trials=CHAMP_SEASON, draws=CHAMP_DRAWS),
            matchup=dict(strict=[k_strict(s) for s in MATCHUP_STRICT], trials=MATCHUP_TRIALS),
        ))
    if do_content:
        manifest["content"] = dict(roster=True, home=True, wishlist=False,
                                   collection=False, tierlist=True, doctor=True,
                                   autobrew=(OUT / "autobrew.json").is_file(),
                                   decks=slugs)
    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")

    # privacy sweep: ownership bundles must never sit in the published data dir
    for name in PRIVATE_BUNDLES:
        (OUT / name).unlink(missing_ok=True)

    sizes = {p.name: p.stat().st_size for p in sorted(OUT.glob("*.json"))}
    print(f"\nwrote {len(sizes)} files (+{len(slugs)} deck pages) to "
          f"{OUT.relative_to(ROOT)} in {time.time()-t0:.0f}s")
    for name, sz in sizes.items():
        print(f"  {name:22} {sz/1024:6.1f} KB")


if __name__ == "__main__":
    main()

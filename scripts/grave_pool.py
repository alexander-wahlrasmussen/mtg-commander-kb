#!/usr/bin/env python3
"""grave_pool.py — roster-correct free pool for black / aristocrats / graveyard brewing.

free_pool.py is the base, but four known errors push cards the wrong way. This folds in all of
them, so a "free" verdict here is stricter:
  * reskins (REF_Reskin_Aliases) fold onto the original name on BOTH sides;
  * the tdc/tdm precon was imported twice (user confirmed one purchase, 2026-12-21): one copy of
    each card in the second import is subtracted;
  * --roster points at the newest decks/ folder (an unmerged branch may hold a newer list);
  * --apart names decks being dismantled, whose cards count as free.

It is still only the CSV: a physical pull is the final arbiter.

  python scripts/grave_pool.py --ci WUBRG --roles            # role counts, free vs owned
  python scripts/grave_pool.py --ci B --role drain           # list one role with deployment
  python scripts/grave_pool.py --check decks/considering/x.txt
"""
import argparse
import csv
import importlib.util
import re
import sys
from collections import defaultdict
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
for _s in (sys.stdout, sys.stderr):
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")


def _load(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


fp = _load("free_pool")
BASICS = {"plains", "island", "swamp", "mountain", "forest", "wastes"}
DUP_STAMPS = ("2025-04-08 16:09:19", "2025-12-25 18:47:35")     # the double-imported precon


def text_of(c):
    faces = c.get("card_faces") or []
    return (c.get("oracle_text") or " // ".join(f.get("oracle_text", "") for f in faces)).lower()


# Role -> regex over oracle text. Coarse on purpose: a shortlist to read, not a verdict.
ROLES = {
    "free sac outlet": r"(^|\n|\"|, )sacrifice (a|another) (creature|permanent|artifact or creature|creature or \w+|nontoken creature|\w+ creature)[^.\n]{0,20}:",
    "drain on death": r"whenever [^.]{0,70}\bdies?\b[^.]{0,80}(loses? \d|loses? x|deals? \d damage)",
    "draw on death": r"whenever [^.]{0,80}\bdies?\b[^.]{0,60}draw",
    "mana/treasure on death": r"whenever [^.]{0,80}\bdies?\b[^.]{0,60}(treasure|add \{)",
    "edict on death": r"whenever [^.]{0,60}\bdies?\b[^.]{0,60}(opponent|player) sacrifices",
    "recursive body": r"(return|cast) (this card|this creature|~|it) from your graveyard|return this card from your graveyard|cast this card from your graveyard",
    "reanimate": r"(put|return) (target|a|up to \w+ target|all|each|two target|x target|one or more)[^.]{0,60}creature cards?[^.]{0,60}graveyards?[^.]{0,60}(onto|to) the battlefield",
    "self-bin/tutor to yard": r"search your library for [^.]{0,80}(into|in) (your|that player's) graveyard",
    "tutor": r"search your library for (a|up to \w+|one or more)[^.]{0,20} cards?[,. ]",
    "gravestorm mass": r"each (player|creature card)[^.]{0,120}graveyards?[^.]{0,80}battlefield",
}


@lru_cache(None)
def oracle():
    return fp.load_oracle(ROOT / "collection" / "oracle-cards.json")


@lru_cache(None)
def fold():
    al = _load("deck_sim").load_reskin_aliases()
    return {fp.norm(k): fp.norm(v) for k, v in al.items()}


def owned():
    path = max((ROOT / "collection").glob("moxfield_haves_*.csv"))
    own, dup = defaultdict(int), defaultdict(set)
    for r in csv.DictReader(open(path, newline="", encoding="utf-8")):
        k = fp.norm(r["Name"])
        k = fold().get(k, k)
        own[k] += int(r["Count"] or 1)
        for s in DUP_STAMPS:
            if r["Last Modified"].startswith(s):
                dup[k].add(s)
    for k, s in dup.items():
        if len(s) == 2:
            own[k] -= 1
    return own


def deployed(roster, apart=(), exclude=None):
    dep, where = defaultdict(int), defaultdict(list)
    for f in sorted(Path(roster).glob("*.txt")):
        if any(a in f.stem for a in apart) or (exclude and f.resolve() == Path(exclude).resolve()):
            continue
        for line in f.read_text(encoding="utf-8").splitlines():
            m = fp.LINE_RE.match(line)
            if m:
                k = fp.norm(m.group(2))
                k = fold().get(k, k)
                dep[k] += int(m.group(1))
                where[k].append(re.sub(r"-20\d{6}.*", "", f.stem))
    return dep, where


def pool(roster=ROOT / "decks", apart=()):
    """name key -> dict(card, own, free, where) for every owned, Commander-legal card."""
    own, (dep, where) = owned(), deployed(roster, apart)
    out = {}
    for k, n in own.items():
        c = oracle().get(k)
        if n > 0 and c and c["legalities"]["commander"] == "legal":
            out[k] = dict(card=c, own=n, free=n - dep[k], where=where[k])
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--ci", default="B")
    ap.add_argument("--roster", default=str(ROOT / "decks"))
    ap.add_argument("--apart", default="", help="comma-separated deck stems to treat as taken apart")
    ap.add_argument("--roles", action="store_true")
    ap.add_argument("--role")
    ap.add_argument("--check")
    a = ap.parse_args()
    apart = tuple(x for x in a.apart.split(",") if x)
    if a.check:
        own, (dep, where) = owned(), deployed(a.roster, apart, exclude=a.check)
        bad = 0
        for line in Path(a.check).read_text(encoding="utf-8").splitlines():
            m = fp.LINE_RE.match(line)
            if not m:
                continue
            k = fp.norm(m.group(2))
            k = fold().get(k, k)
            if k in BASICS:
                continue
            free = own[k] - dep[k]
            if free < int(m.group(1)):
                bad += 1
                print(f"  {'UNOWNED' if own[k] <= 0 else 'IN USE ':8} {m.group(2)}  own {own[k]}  {', '.join(where[k])}")
        print("ALL FREE" if not bad else f"{bad} not free")
        return
    p = {k: v for k, v in pool(a.roster, apart).items()
         if set(v["card"]["color_identity"]) <= set(a.ci) and k not in BASICS}
    print(f"identity {a.ci}: {len(p)} owned cards, {sum(v['free'] > 0 for v in p.values())} with a free copy")
    if a.roles:
        for r, rx in ROLES.items():
            hit = [v for v in p.values() if re.search(rx, text_of(v["card"]))]
            print(f"  {r:26} owned {len(hit):3}  free {sum(v['free'] > 0 for v in hit):3}")
    if a.role:
        rx = next(x for r, x in ROLES.items() if a.role in r)
        for k, v in sorted(p.items(), key=lambda t: t[1]["card"]["cmc"]):
            c = v["card"]
            if re.search(rx, text_of(c)):
                print(f"{'free' if v['free'] > 0 else 'USED':4} {c['cmc']:3.0f} {''.join(c['color_identity']) or 'C':4} {c['name']}  [{', '.join(v['where'])}]")


if __name__ == "__main__":
    main()

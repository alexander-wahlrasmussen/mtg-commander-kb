"""rebuild_sheet.py — physical pull sheet for turning one decklist into another.

Diffs an OLD and a NEW Moxfield-format decklist into three tick-off lists:
STAY (in both), PULL OUT (old only -> binder), ADD IN (new only -> from binder).
Each list is grouped by card type, the way the paper collection is sorted.

Type buckets (first match wins, so an Artifact Creature files under Creature):
Creature, Planeswalker, Battle, Instant, Sorcery, Artifact, Enchantment, Land
(basic lands get their own bucket at the end).

Usage:
    python scripts/rebuild_sheet.py OLD.txt NEW.txt [-o OUT.md] [--title "..."]
    python scripts/rebuild_sheet.py - NEW.txt        # fresh build: everything is ADD IN
"""
import argparse
import collections
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ORACLE = ROOT / "collection" / "oracle-cards.json"
ORDER = ["Creature", "Planeswalker", "Battle", "Instant", "Sorcery",
         "Artifact", "Enchantment", "Land", "Basic Land", "Unknown"]
LINE = re.compile(r"\s*(\d+)x?\s+(.+?)\s*(?:\(|\*|$)")


def load_list(path):
    c = collections.Counter()
    if path == "-":
        return c
    for ln in Path(path).read_text(encoding="utf-8").splitlines():
        m = LINE.match(ln)
        if m:
            c[m.group(2)] += int(m.group(1))
    return c


def type_index():
    cards = json.loads(ORACLE.read_text(encoding="utf-8"))
    idx, faces = {}, {}
    for card in cards:
        if card.get("layout") in ("art_series", "token", "double_faced_token", "emblem"):
            continue
        tl = card.get("type_line") or card.get("card_faces", [{}])[0].get("type_line", "")
        front = tl.split("//")[0]
        idx.setdefault(card["name"].lower(), front)
        for f in card.get("card_faces", []):
            faces.setdefault(f["name"].lower(), front)
    # a card's own name beats another card's face ("Grave Researcher // Reanimate")
    return {**faces, **idx}


def add_aliases(idx):
    """Resolve REF_Reskin_Aliases names (first col = name in lists, second = printed card)."""
    ref = ROOT / "reference" / "REF_Reskin_Aliases.md"
    if not ref.exists():
        return
    for ln in ref.read_text(encoding="utf-8").splitlines():
        cols = [c.strip().strip("`*") for c in ln.strip().strip("|").split("|")]
        if len(cols) >= 2 and cols[0].lower() not in idx and cols[1].lower() in idx:
            idx[cols[0].lower()] = idx[cols[1].lower()]


def bucket(type_line):
    if not type_line:
        return "Unknown"
    if "Basic" in type_line and "Land" in type_line:
        return "Basic Land"
    for t in ORDER[:-3]:
        if t in type_line:
            return t
    return "Land" if "Land" in type_line else "Unknown"


def section(title, counter, idx, note=""):
    groups = collections.defaultdict(list)
    for name, qty in counter.items():
        groups[bucket(idx.get(name.lower()))].append((name, qty))
    out = [f"## {title} ({sum(counter.values())})"]
    if note:
        out.append(note)
    for b in ORDER:
        if b not in groups:
            continue
        rows = sorted(groups[b])
        out.append(f"\n### {b} ({sum(q for _, q in rows)})")
        out += [f"- [ ] {q} {n}" for n, q in rows]
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("old", help="old decklist, or - for a fresh build")
    ap.add_argument("new")
    ap.add_argument("-o", "--out")
    ap.add_argument("--title", default="Rebuild sheet")
    ap.add_argument("--extra", default="", help="markdown appended at the end")
    a = ap.parse_args()

    old, new = load_list(a.old), load_list(a.new)
    idx = type_index()
    add_aliases(idx)
    missing = [n for n in (old | new) if n.lower() not in idx]
    if missing:
        print(f"WARNING: no oracle type for: {', '.join(missing)}", file=sys.stderr)

    parts = [f"# {a.title}", "",
             f"Old list: `{a.old}`  ", f"New list: `{a.new}`", "",
             "Grouped by card type (Artifact Creatures file under Creature).", ""]
    if old:
        parts += [section("1. Stay in the box", old & new, idx), ""]
        parts += [section("2. Pull out → back to the binder", old - new, idx), ""]
    parts += [section("3. Pull from the binder → into the deck" if old else "Pull from the binder",
                      new - old, idx)]
    if a.extra:
        parts += ["", a.extra]
    text = "\n".join(parts) + "\n"
    if a.out:
        Path(a.out).write_text(text, encoding="utf-8")
        print(f"wrote {a.out}")
    else:
        sys.stdout.write(text)


if __name__ == "__main__":
    main()

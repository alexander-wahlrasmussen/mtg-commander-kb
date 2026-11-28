#!/usr/bin/env python3
"""buy_list.py — ONE combined shopping list for building several new decks at once.

Running free_pool / deck_price_en on each candidate separately double-counts: both lists see
the same "owned and free" copy of a shared card (e.g. one spare Red Elemental Blast claimed by
Magda AND Great Goblin), and neither applies REF_Reskin_Aliases (S.H.I.E.L.D. Spy Satellite is
a Fellwar Stone you may already own). This tool pools the decks:

  need(card)  = copies across ALL the listed decks (reskins folded onto the original name)
  free(card)  = owned (Moxfield CSV, real + proxy, either name) - deployed (decks/*.txt, the
                active roster; decks/considering/ is NOT counted)
  buy(card)   = need - max(free, 0)
    "unowned"      you own none
    "second copy"  you own it but every copy is in an active deck (or the new decks between
                   them want more than the spare copies)
  Basic lands are assumed owned. A card already OVER-deployed (free < 0: more copies listed in
  active decks than owned) is a pre-existing shortfall, reported but NOT added to the buy.

Prices: deck_price_en.py's cheapest-English-printing lookup (Scryfall API, 24 h cache).

Usage:
  python scripts/buy_list.py decks/considering/a.txt decks/considering/b.txt [--paste out.txt]
  --paste writes "N Card Name" lines (Cardmarket Wants / Moxfield import).
"""
import argparse
import importlib.util
import json
import re
import sys
import time
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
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


fp = _load("free_pool")
pe = _load("deck_price_en")
BASICS = {"plains", "island", "swamp", "mountain", "forest", "wastes"}


def load_aliases():
    """reskin name (lower) -> original name, from REF_Reskin_Aliases.md (deck_sim's parser)."""
    return _load("deck_sim").load_reskin_aliases()


def canon(name, aliases):
    return aliases.get(name.strip().lower(), name.strip())


def pooled_need(paths, aliases):
    need, per_deck = defaultdict(int), defaultdict(dict)
    for p in paths:
        for nm, q in pe.parse(p).items():
            c = canon(nm, aliases)
            if fp.norm(c) in BASICS:
                continue
            need[c] += q
            per_deck[c][Path(p).stem] = q
    return need, per_deck


def counts(aliases, csv_path=None):
    """owned / deployed keyed by fp.norm(original name), folding reskin names in."""
    csv_path = csv_path or sorted((ROOT / "collection").glob("moxfield_haves_*.csv"))[-1]
    fold = {fp.norm(k): fp.norm(v) for k, v in aliases.items()}
    own, dep = defaultdict(int), defaultdict(int)
    for k, v in fp.owned_from_csv(csv_path).items():
        own[fold.get(k, k)] += v
    for k, v in fp.deployed_from_decks(ROOT / "decks").items():
        dep[fold.get(k, k)] += v
    return own, dep, csv_path


def build(paths, aliases, own, dep):
    need, per_deck = pooled_need(paths, aliases)
    rows, short = [], []
    for c, q in sorted(need.items()):
        k = fp.norm(c)
        free = own[k] - dep[k]
        if free < 0:
            short.append((c, own[k], dep[k]))
        buy = q - max(free, 0)
        if buy > 0:
            rows.append(dict(card=c, buy=buy, need=q, own=own[k], dep=dep[k],
                             why="unowned" if own[k] == 0 else "second copy",
                             decks=per_deck[c]))
    return rows, short


def price(rows):
    cache = pe.load_cache()
    for r in rows:
        if r["card"] not in cache:
            cache[r["card"]] = dict(pe.fetch_prices(r["card"]), _t=time.time())
    pe.CACHE.write_text(json.dumps(cache), encoding="utf-8")
    for r in rows:
        v, _foil = pe.price_of(cache[r["card"]], "eur")
        r["eur"] = v
    return rows


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("decks", nargs="+")
    ap.add_argument("--paste", help="write 'N Card' lines here")
    a = ap.parse_args()
    aliases = load_aliases()
    own, dep, csv_path = counts(aliases)
    rows, short = build(a.decks, aliases, own, dep)
    rows = price(rows)
    print(f"Combined buy list for {len(a.decks)} deck(s)   ownership: {csv_path.name}")
    tot = defaultdict(float)
    for why in ("unowned", "second copy"):
        sel = sorted((r for r in rows if r["why"] == why), key=lambda r: -(r["eur"] or 0))
        print(f"\n== {why}: {sum(r['buy'] for r in sel)} card(s)")
        for r in sel:
            e = r["eur"] or 0
            tot[why] += e * r["buy"]
            shared = "  [shared: " + ", ".join(r["decks"]) + "]" if len(r["decks"]) > 1 else ""
            held = f"  (own {r['own']}, {r['dep']} in active decks)" if why != "unowned" else ""
            print(f"  {r['buy']}x EUR {e:6.2f}  {r['card']}{held}{shared}")
        print(f"  subtotal EUR {tot[why]:.2f}")
    print(f"\nTOTAL EUR {sum(tot.values()):.2f}   (cheapest English printing each; unpriced count as 0)")
    if short:
        print("\nPre-existing shortfalls (more copies in active decks than owned; NOT in the buy):")
        for c, o, d in short:
            print(f"  {c}: own {o}, {d} listed in active decks")
    if a.paste:
        Path(a.paste).write_text("".join(f"{r['buy']} {r['card']}\n" for r in rows), encoding="utf-8")
        print(f"\nwrote {a.paste}")


if __name__ == "__main__":
    main()

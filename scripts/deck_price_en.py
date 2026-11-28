#!/usr/bin/env python3
"""deck_price_en.py — price a decklist from ENGLISH paper printings only (Scryfall API).

For each card: query Scryfall `!"<name>" lang:en game:paper` with unique=prints and take the
CHEAPEST English printing — non-foil EUR (Cardmarket trend) if any printing has one, else foil EUR;
same for USD (TCGplayer). The local oracle-cards.json carries one printing per card (often not the
cheapest, and its price can be for any printing), which is why this queries every English print.

Ownership comes from `free_pool.py --check` (UNOWNED / NOT-FREE = owned but deployed elsewhere /
otherwise free to use). NOTE free_pool does not apply reskin aliases — check REF_Reskin_Aliases.md
before trusting an UNOWNED line for a Universes Beyond card.

Usage:
  python scripts/deck_price_en.py decks/considering/<list>.txt [more lists...] [--top 12]
Cache: <tempdir>/scryfall_en_prices.json (24 h) so re-runs don't re-hit the API.
"""
import argparse
import json
import re
import subprocess
import sys
import tempfile
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).parent.parent
CACHE = Path(tempfile.gettempdir()) / "scryfall_en_prices.json"
UA = {"User-Agent": "commander-kb-price-tool/1.0", "Accept": "application/json"}
TTL = 24 * 3600


def parse(path):
    out = {}
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        m = re.match(r"^\s*(\d+)x?\s+(.+?)\s*(\(.*)?$", line)
        if m:
            nm = m.group(2).strip()
            out[nm] = out.get(nm, 0) + int(m.group(1))
    return out


def fetch_prices(name):
    q = f'!"{name}" lang:en game:paper'
    url = "https://api.scryfall.com/cards/search?" + urllib.parse.urlencode(
        {"q": q, "unique": "prints", "order": "eur"})
    best = {"eur": None, "eur_foil": None, "usd": None, "usd_foil": None, "set_eur": None,
            "n_prints": 0}
    while url:
        req = urllib.request.Request(url, headers=UA)
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                data = json.load(r)
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return best
            raise
        for c in data.get("data", []):
            if c.get("lang") != "en" or c.get("digital"):
                continue
            best["n_prints"] += 1
            p = c.get("prices", {})
            for k in ("eur", "eur_foil", "usd", "usd_foil"):
                v = p.get(k)
                if v is not None and (best[k] is None or float(v) < best[k]):
                    best[k] = float(v)
                    if k == "eur":
                        best["set_eur"] = c.get("set")
        url = data.get("next_page") if data.get("has_more") else None
        time.sleep(0.12)
    time.sleep(0.12)
    return best


def load_cache():
    try:
        d = json.loads(CACHE.read_text(encoding="utf-8"))
        return {k: v for k, v in d.items() if time.time() - v.get("_t", 0) < TTL}
    except Exception:
        return {}


def ownership(path):
    r = subprocess.run([sys.executable, str(ROOT / "scripts" / "free_pool.py"), "--check", str(path)],
                       capture_output=True, text=True, encoding="utf-8", cwd=ROOT)
    st = {}
    for line in r.stdout.splitlines():
        m = re.match(r"\s*\[(UNOWNED|NOT-FREE)\s*\]\s+(.+?):", line)
        if m:
            st[m.group(2)] = "buy" if m.group(1) == "UNOWNED" else "locked"
    return st


def price_of(p, cur):
    v = p.get(cur)
    return (v, False) if v is not None else (p.get(cur + "_foil"), True)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("decks", nargs="+")
    ap.add_argument("--top", type=int, default=12)
    a = ap.parse_args()
    cache = load_cache()
    for path in a.decks:
        cards = parse(path)
        own = ownership(path)
        for nm in cards:
            if nm not in cache:
                cache[nm] = dict(fetch_prices(nm), _t=time.time())
        CACHE.write_text(json.dumps(cache), encoding="utf-8")
        tot = {"eur": 0.0, "usd": 0.0}
        part = {s: {"eur": 0.0, "usd": 0.0, "n": 0} for s in ("buy", "locked", "free")}
        rows, missing, foil_only = [], [], []
        for nm, q in cards.items():
            p = cache[nm]
            s = own.get(nm, "free")
            part[s]["n"] += q
            for cur in ("eur", "usd"):
                v, foil = price_of(p, cur)
                if v is None:
                    if cur == "eur":
                        missing.append(nm)
                    continue
                if foil and cur == "eur":
                    foil_only.append(nm)
                tot[cur] += v * q
                part[s][cur] += v * q
            rows.append((price_of(p, "eur")[0] or 0, nm, q, s, p.get("set_eur"), price_of(p, "usd")[0]))
        n = sum(cards.values())
        print(f"\n=== {Path(path).name}  ({n} cards; cheapest ENGLISH paper printing each)")
        print(f"  full deck at retail : EUR {tot['eur']:7.2f}   USD {tot['usd']:7.2f}")
        lab = {"buy": "unowned (to buy)", "locked": "owned, in another deck", "free": "owned and free"}
        for s in ("buy", "locked", "free"):
            print(f"  {lab[s]:24s}: {part[s]['n']:3d} cards  EUR {part[s]['eur']:7.2f}   USD {part[s]['usd']:7.2f}")
        print(f"  most expensive (EUR, cheapest EN print):")
        for e, nm, q, s, setc, usd in sorted(rows, reverse=True)[:a.top]:
            u = f"${usd:.2f}" if usd is not None else "  n/a"
            print(f"    EUR {e:6.2f}  {u:>8}  {nm}{' x%d' % q if q > 1 else ''}  [{setc}]  ({lab[s]})")
        if missing:
            print("  NO English EUR price found: " + ", ".join(missing))
        if foil_only:
            print("  priced from FOIL only (no non-foil EUR): " + ", ".join(foil_only))


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""
update_scryfall_data.py — download the latest Scryfall oracle-cards and rulings bulk data.

Usage:
    python scripts/update_scryfall_data.py

Downloads to:
    collection/oracle-cards.json
    collection/rulings.json
Overwrites existing files in place.
"""

import gzip
import json
import sys
import urllib.request
from pathlib import Path

BULK_DATA_API = "https://api.scryfall.com/bulk-data"
COLLECTION = Path(__file__).parent.parent / "collection"
HEADERS = {"User-Agent": "mtg-commander-kb/1.0", "Accept": "application/json"}

TARGETS = {
    "oracle_cards": COLLECTION / "oracle-cards.json",
    "rulings":      COLLECTION / "rulings.json",
}


def fetch_json(url):
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req) as resp:
        return json.loads(resp.read())


def find_uris(bulk_data):
    """Map bulk type -> (uri, size_bytes). Scryfall dropped the plain-JSON
    `download_uri` (seen 2026-11-23) in favour of gzipped JSONL
    (`jsonl_download_uri`); prefer the legacy field if it ever comes back."""
    uris = {}
    for entry in bulk_data.get("data", []):
        t = entry.get("type")
        if t not in TARGETS:
            continue
        uri = entry.get("download_uri") or entry.get("jsonl_download_uri")
        if uri:
            uris[t] = (uri, entry.get("size") or entry.get("compressed_size") or 0)
    missing = set(TARGETS) - set(uris)
    if missing:
        sys.exit(f"ERROR: Could not find bulk data entries for: {missing}")
    return uris


def download_with_progress(url, dest):
    """Stream the download to a sibling .part file and return its path. The caller
    verifies it and atomically replaces `dest` only on success, so an interrupted or
    truncated download can never clobber the existing good copy — these bulk files are
    gitignored, so a corrupt overwrite has no checkout to recover from."""
    tmp = dest.with_name(dest.name + ".part")
    req = urllib.request.Request(url, headers=HEADERS)
    try:
        with urllib.request.urlopen(req) as resp:
            total = int(resp.headers.get("Content-Length", 0))
            downloaded = 0
            chunk = 1024 * 1024
            with tmp.open("wb") as f:
                while True:
                    data = resp.read(chunk)
                    if not data:
                        break
                    f.write(data)
                    downloaded += len(data)
                    if total:
                        pct = downloaded / total * 100
                        mb = downloaded / 1024 / 1024
                        print(f"\r  {mb:.1f} MB / {total/1024/1024:.1f} MB ({pct:.0f}%)", end="", flush=True)
    except BaseException:
        tmp.unlink(missing_ok=True)           # don't leave a partial behind
        raise
    print()
    if total and downloaded != total:         # silent truncation (EOF before Content-Length)
        tmp.unlink(missing_ok=True)
        sys.exit(f"ERROR: truncated download ({downloaded:,} of {total:,} bytes) for {dest.name}; "
                 f"kept the existing file.")
    return tmp


def load_bulk(path):
    """Parse a downloaded bulk file into a list of objects, whatever the wire format:
    plain JSON array, or JSONL (one object per line), optionally gzipped. Gzip is
    detected by magic bytes, not the URL, since urllib does not auto-decompress."""
    with path.open("rb") as f:
        gz = f.read(2) == b"\x1f\x8b"
    opener = gzip.open if gz else open
    with opener(path, "rt", encoding="utf-8") as f:
        head = f.read(1)
        while head and head.isspace():
            head = f.read(1)
        if head == "[":
            return json.loads(head + f.read())
        rest = head + f.read()
    return [json.loads(line) for line in rest.splitlines() if line.strip()]


def main():
    print("Fetching Scryfall bulk data index...")
    bulk_data = fetch_json(BULK_DATA_API)
    uris = find_uris(bulk_data)

    COLLECTION.mkdir(parents=True, exist_ok=True)

    for bulk_type, dest in TARGETS.items():
        uri, size_bytes = uris[bulk_type]
        size_mb = size_bytes / 1024 / 1024
        print(f"Downloading {bulk_type} ({size_mb:.0f} MB) → {dest.name}")
        tmp = download_with_progress(uri, dest)

        print("Verifying...")
        try:
            data = load_bulk(tmp)
            if not isinstance(data, list) or not data:
                raise ValueError("expected a non-empty list of objects")
        except (OSError, ValueError, EOFError) as e:  # ValueError covers JSONDecodeError
            tmp.unlink(missing_ok=True)
            sys.exit(f"ERROR: downloaded {dest.name} is not valid bulk data ({e}); kept the existing file.")
        # Consumers read a JSON array; normalise to that, then atomic-swap.
        out = dest.with_name(dest.name + ".new")
        with out.open("w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False)
        tmp.unlink(missing_ok=True)
        out.replace(dest)                          # atomic swap only after verification
        print(f"OK — {len(data):,} entries in {dest.name}\n")


if __name__ == "__main__":
    main()

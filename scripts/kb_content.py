#!/usr/bin/env python3
"""kb_content.py — parse the repo's KB sources into the JSON the dashboard's
content pages (Home / Decks / Collection / Wishlist / DeckPage) render.

This is the *content* sibling of dashboard_server's *sim* computes: where the sim
side runs pod_gauntlet / pod_championship, this side reads the static knowledge
base — Deck_Index.md, each deck's _Summary.md + dated .txt, the Moxfield CSV
(+ Scryfall oracle data), and Build_And_Swap_Tracker.md — and returns plain
JSON-serialisable dicts. dashboard_server exposes these as /api/*, and
dashboard_export bakes them for the static (no-backend) build.

Reuses the house tooling instead of re-deriving it:
  - deck_registry.DECKS            per-deck identity / cc / cc_axes / win_line / stem
  - deck_sim.load_reskin_aliases   UB reskin -> canonical name (CLAUDE.md hard rule)
  - validate.load_game_changers    the authoritative GC list (Full List section)
  - card_lookup.load_cards         Scryfall oracle data (colour / rarity / type / text)
  - analysis/pod_gauntlet_clocks.json   harvested decap/table CDFs + medians

Pure-ish: roster()/deck()/collection()/wishlist() read files only. home() is a
pure assembler over a gauntlet + championship result the caller already computed
(keeps this module free of the sim-stack import, no cycle with dashboard_server).

CLI smoke test (no sim stack needed):
    python scripts/kb_content.py            # roster + wishlist + collection sizes
    python scripts/kb_content.py deck genome_project
"""
import importlib.util as _il
import json
import re
import sys
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "scripts"
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

for _s in (sys.stdout, sys.stderr):
    if hasattr(_s, "reconfigure"):
        try:
            _s.reconfigure(encoding="utf-8", errors="replace")
        except (ValueError, OSError):
            pass


def _load(name):
    spec = _il.spec_from_file_location(name, SCRIPTS / f"{name}.py")
    mod = _il.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


# ---------------------------------------------------------------- house modules
deck_registry = _load("deck_registry")
brackets = deck_registry.brackets
DECKS = deck_registry.DECKS
# kill-tree specs keyed by registry slug (KILL_TREES is keyed by display-slug, carries reg_slug)
_KILL_TREES_BY_REG = {sp["reg_slug"]: sp for sp in deck_registry.KILL_TREES.values()}


@lru_cache(maxsize=1)
def _aliases():
    return _load("deck_sim").load_reskin_aliases()


@lru_cache(maxsize=1)
def _gc_names():
    return _load("validate").load_game_changers()


@lru_cache(maxsize=1)
def _clocks():
    p = ROOT / "analysis" / "pod_gauntlet_clocks.json"
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}


@lru_cache(maxsize=1)
def _cards_index():
    """name(lower) -> Scryfall card record (front + face names indexed).

    Degrades to {} when collection/oracle-cards.json is absent (it's the ~140MB
    gitignored Scryfall bulk; run scripts/update_scryfall_data.py to fetch it).
    Without it, per-card colour/role/rarity enrichment is skipped — deck pips fall
    back to the Deck_Index colour label (see _label_pips)."""
    import card_lookup as cl          # imported, not _load-ed: shares the one parsed bulk
    if not cl.DATA_FILE.exists():
        return {}
    cards = cl.load_cards()
    real = [c for c in cards if c.get("layout") not in {"art_series", "double_faced_token", "token"}]
    # full names first, then face names only where no card has that full name: "Reanimate"
    # must be the sorcery, not the spell half of Grave Researcher // Reanimate (prepare card)
    idx = {}
    for c in real:
        idx.setdefault(c.get("name", "").lower(), c)
    for c in real:
        for f in c.get("card_faces", []):
            if f.get("name"):
                idx.setdefault(f["name"].lower(), c)
    return idx


# ----------------------------------------------------------------- small helpers
def _norm(s):
    """Fold curly apostrophes/dashes so KB names match across files."""
    return (s.replace("’", "'").replace("‘", "'")
            .replace("–", "-").replace("—", "-").strip())


def _strip_annot(s):
    """Card name with any trailing `*(annotation)*` / `(note)` removed, then normed.

    Summary decklists annotate cards inline (e.g. `The Banyan Tree *(reskin: The
    Great Henge)*`); the annotation must come off or the name won't match the .txt."""
    return _norm(re.sub(r"\s*\*?\([^)]*\)\*?\s*$", "", s))


@lru_cache(maxsize=1)
def _name_to_slug():
    return {_norm(d["name"]).lower(): s for s, d in DECKS.items()}


def _resolve(name):
    """Reskin alias -> canonical, then the Scryfall record (or None).

    Tolerates Moxfield's split/adventure 'A/B' spelling: Scryfall indexes those as
    'A // B' (and under each face), so the raw .txt 'Expansion/Explosion' would miss
    and fall into the by-type 'Other' group (and count as CMC 0 in the curve). Fold
    any '/'/'//' separator to ' // ', then fall back to the front face."""
    idx = _cards_index()
    canon = _aliases().get(name.lower(), name)
    rec = idx.get(canon.lower())
    if rec is None and "/" in canon:
        rec = (idx.get(re.sub(r"\s*/+\s*", " // ", canon).lower())
               or idx.get(canon.split("/")[0].strip().lower()))
    return rec


def _parse_decklist(path):
    """(count, name) per line of a `N Card Name` decklist; sideboard excluded.

    Moxfield exports the maindeck, then a blank-line-separated `SIDEBOARD:` block
    (our maybeboard), then the commander as a trailing block. The sideboard is NOT
    part of the deck. A marker opens a skip region; the next blank line closes it,
    so the trailing commander is still read. (Matching only a bare lowercase
    `sideboard` missed Moxfield's `SIDEBOARD:` colon — it counted the maybeboard,
    inflating both this list and the GC tallies built on it.)"""
    out, skip = [], False
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line:
            skip = False                      # blank line ends a section
            continue
        low = line.lower().rstrip(":")
        if low in ("sideboard", "maybeboard"):
            skip = True
            continue
        if skip or low in ("deck", "commander"):
            continue
        m = re.match(r"^(\d+)\s+(.+?)\s*$", line)
        if m:
            out.append((int(m.group(1)), _norm(m.group(2))))
    return out


def _newest_txt(stem):
    hits = sorted((ROOT / "decks").glob(f"{stem}-*.txt"))
    return hits[-1] if hits else None


def _gc_count(stem):
    """Game Changers in a deck's newest .txt (reskin-resolved ∩ GC list)."""
    path = _newest_txt(stem)
    if not path:
        return None
    gc = _gc_names()
    aliases = _aliases()
    hits = set()
    for _, name in _parse_decklist(path):
        canon = aliases.get(name.lower(), name).lower()
        if canon in gc:
            hits.add(canon)
    return len(hits)


_ORDER = {"W": 0, "U": 1, "B": 2, "R": 3, "G": 4}

# Guild / shard / wedge → WUBRG letters, so pips work without Scryfall (the
# Deck_Index "Colors" column is the fallback source when oracle data is absent).
_COLOR_LABELS = {
    "white": "W", "blue": "U", "black": "B", "red": "R", "green": "G",
    "azorius": "WU", "dimir": "UB", "rakdos": "BR", "gruul": "RG", "selesnya": "GW",
    "orzhov": "WB", "izzet": "UR", "golgari": "BG", "boros": "RW", "simic": "GU",
    "bant": "GWU", "esper": "WUB", "grixis": "UBR", "jund": "BRG", "naya": "RGW",
    "abzan": "WBG", "jeskai": "URW", "sultai": "BGU", "mardu": "RWB", "temur": "GUR",
    "5c": "WUBRG", "wubrg": "WUBRG",
}


def _sort_pips(letters):
    return sorted(set(letters), key=lambda c: _ORDER.get(c, 9))


def _label_pips(label):
    """WUBRG letters from a guild/shard name or a raw 'WUBG'-style colour string."""
    key = (label or "").strip().lower()
    if key in ("colorless", "colourless", "c"):
        return ["C"]  # NOT the letters of the word: "coloRless" would read as red
    if key in _COLOR_LABELS:
        return _sort_pips(_COLOR_LABELS[key])
    raw = [c for c in (label or "").upper() if c in _ORDER]
    return _sort_pips(raw)


_COLOR_WORD = {"W": "white", "U": "blue", "B": "black", "R": "red", "G": "green"}


def colour_name(label):
    """A colour label the pod can read. Guild/shard names and Colorless pass through; a raw
    letter string ('WUBG', from Deck_Index) becomes a name: four colours are named by the
    one they leave out ("Four-colour, no red"), five are "Five-colour" (critique F25), and
    one is "Mono-white"."""
    key = (label or "").strip()
    if not key or key.lower() in ("colorless", "colourless"):
        return key
    pips = _label_pips(key)
    if len(key) == 1 and len(pips) == 1:
        return f"Mono-{_COLOR_WORD[pips[0]]}"
    if len(pips) == 5:
        return "Five-colour"
    if len(pips) == 4:
        missing = next(c for c in _COLOR_WORD if c not in pips)
        return f"Four-colour, no {_COLOR_WORD[missing]}"
    return key


def _commander_pips(commander, label=""):
    """Colour-identity letters (WUBRG order): Scryfall if present, else label."""
    rec = _resolve(commander)
    if rec:
        return _sort_pips(rec.get("color_identity", [])) or ["C"]  # [] = colorless
    return _label_pips(label)


def _tier(score):
    if score is None:
        return "unscored"
    if score >= 17:
        return "elite"
    if score >= 13:
        return "solid"
    return "developing"


# ------------------------------------------------------------ Deck_Index parsing
_INDEX_HEADER = re.compile(r"^\|\s*Deck\s*\|", re.I)


@lru_cache(maxsize=1)
def _deck_index_rows():
    """Active-roster table rows from Deck_Index.md → {name: {...}} (pre-Retired)."""
    text = (ROOT / "Deck_Index.md").read_text(encoding="utf-8")
    rows = {}
    in_table = False
    for raw in text.splitlines():
        if raw.strip().lower().startswith("### retired"):
            break
        if _INDEX_HEADER.match(raw):
            in_table = True
            continue
        if in_table:
            if not raw.lstrip().startswith("|"):
                continue
            cells = [c.strip() for c in raw.strip().strip("|").split("|")]
            if len(cells) < 6 or set(cells[0]) <= set("-: "):
                continue  # separator / malformed
            name, commander, colors, score, archetype, status = cells[:6]
            m = re.search(r"(\d+)\s*/\s*20", score)
            rows[_norm(name).lower()] = dict(
                name=_norm(name), commander=_norm(commander), colors=colors,
                score=int(m.group(1)) if m else None,
                archetype=archetype, status=status.split("(")[0].strip(),
            )
    return rows


# ===================================================================== ROSTER ==
def roster():
    """Active roster for Decks/Home: identity + score + clock + GC, score-sorted."""
    idx = _deck_index_rows()
    clocks = _clocks()
    out = []
    for slug, d in DECKS.items():
        ix = idx.get(_norm(d["name"]).lower(), {})
        ck = clocks.get(slug, {})
        med = ck.get("med", [None, None])
        bracket = deck_registry.BRACKET_TARGETS[slug]
        out.append(dict(
            slug=slug, name=d["name"], commander=commander_name(d["commander"]),
            colors=colour_name(ix.get("colors", "")),
            pips=_commander_pips(d["commander"], ix.get("colors", "")),
            score=d["cc"], archetype=ix.get("archetype", ""),
            tier=_tier(d["cc"]), status=ix.get("status", ""),
            decap=med[0], table=med[1], gc=_gc_count(d["stem"]),
            bracket=bracket, gcMax=brackets.LIMITS[bracket].max_gc,
            idea=deck_idea(slug), art=commander_art(d["commander"]),
        ))
    out.sort(key=lambda r: (r["score"] is None, -(r["score"] or 0)))
    return out


# ==================================================================== COLLECTION
# Heuristic role tags (the template's 8 buckets) from type_line + oracle_text.
# Order = priority: first match wins. Approximate + editable, not authoritative.
_ROLE_RULES = [
    ("wipe", re.compile(r"destroy all|each player sacrifices|to all creatures|"
                        r"all creatures get -|exile all", re.I)),
    ("tutor", re.compile(r"search your library for (a|up to|two|that)", re.I)),
    ("ramp", re.compile(r"add \{[wubrgc0-9]|search your library for .*(land|basic)|"
                        r"adds? an additional|mana of any (one )?color", re.I)),
    ("removal", re.compile(r"destroy target|exile target|deals? \d+ damage to (target|any)|"
                           r"target creature gets -|fight target", re.I)),
    ("draw", re.compile(r"draw (a card|\w+ cards|cards equal)", re.I)),
    ("recur", re.compile(r"return target .*from (your |a )?graveyard|"
                         r"from your graveyard to (the battlefield|your hand)", re.I)),
    ("prot", re.compile(r"hexproof|indestructible|counter target|protection from|"
                        r"can't be countered|gains? shroud", re.I)),
    ("fin", re.compile(r"wins the game|loses the game|infect|double strike|"
                       r"creatures you control get \+|extra (turn|combat)", re.I)),
]


def classify_role(card):
    """One of ramp/draw/removal/wipe/prot/recur/tutor/fin, or '' — heuristic."""
    tl = card.get("type_line", "")
    txt = card.get("oracle_text", "") or " ".join(
        f.get("oracle_text", "") for f in card.get("card_faces", []))
    if "Land" in tl and "add" in txt.lower():
        return "ramp"
    for role, rx in _ROLE_RULES:
        if rx.search(txt):
            return role
    return ""


_PRIMARY = {"W": "W", "U": "U", "B": "B", "R": "R", "G": "G"}


def _card_color(card):
    ci = card.get("color_identity", [])
    if not ci:
        return "C"
    return ci[0] if len(ci) == 1 else "M"  # mono letter, else multicolor


def collection():
    """Owned cards (Moxfield CSV ⋈ Scryfall) + colour/role/rarity facet counts."""
    csvs = sorted((ROOT / "collection").glob("moxfield_haves_*.csv"))
    if not csvs:
        return dict(count=0, cards=[], facets=dict(color={}, role={}, rarity={}))
    import csv as _csv
    idx = _cards_index()
    aliases = _aliases()
    cards, seen = [], set()
    facet_color, facet_role, facet_rarity = {}, {}, {}
    with csvs[-1].open(encoding="utf-8", newline="") as f:
        for row in _csv.DictReader(f):
            name = _norm(row.get("Name", ""))
            if not name or name.lower() in seen:
                continue
            seen.add(name.lower())
            rec = idx.get(aliases.get(name.lower(), name).lower())
            color = _card_color(rec) if rec else "C"
            role = classify_role(rec) if rec else ""
            rarity = (rec.get("rarity", "") if rec else "").title()
            try:
                qty = int(row.get("Count") or 1)
            except ValueError:
                qty = 1
            cards.append(dict(
                name=name, set=(rec.get("set", "") if rec else "").upper(),
                color=color, cost=(rec.get("mana_cost", "") if rec else ""),
                cmc=(rec.get("cmc", 0) if rec else 0),
                rarity=rarity, role=role, qty=qty,
            ))
            for facet, key in ((facet_color, color), (facet_role, role or "—"),
                               (facet_rarity, rarity or "—")):
                facet[key] = facet.get(key, 0) + 1
    cards.sort(key=lambda c: c["name"])
    return dict(count=len(cards), cards=cards,
                facets=dict(color=facet_color, role=facet_role, rarity=facet_rarity))


# ====================================================================== DECKPAGE
def _summary_path(name):
    """Best-guess _Summary.md for a deck display name."""
    stem = re.sub(r"[^A-Za-z0-9]+", "_", _norm(name)).strip("_")
    for cand in (ROOT / "decks").glob("*_Summary.md"):
        key = cand.name[:-len("_Summary.md")]
        if key.lower().replace("_", "") in stem.lower().replace("_", "") or \
           stem.lower().replace("_", "") in key.lower().replace("_", ""):
            return cand
    return None


def _summary_sections(path):
    """{heading_lower: (heading, body)} for '## '/'### ' sections of a Summary.

    Keyed lowercase for matching; the original-case heading is kept for display
    (kill-line titles are proper nouns)."""
    if not path or not path.exists():
        return {}
    secs, cur, buf = {}, None, []
    for raw in path.read_text(encoding="utf-8").splitlines():
        m = re.match(r"^#{2,3}\s+(.+?)\s*$", raw)
        if m:
            if cur is not None:
                secs[cur[0]] = (cur[1], "\n".join(buf).strip())
            head = m.group(1).strip()
            cur, buf = (head.lower(), head), []
        elif cur is not None:
            buf.append(raw)
    if cur is not None:
        secs[cur[0]] = (cur[1], "\n".join(buf).strip())
    return secs


def _first_para(text):
    for block in re.split(r"\n\s*\n", text):
        b = block.strip()
        if b and not b.startswith(("|", "-", "*", ">")):
            return re.sub(r"\s+", " ", b)
    return ""


def _composition(path):
    """Functional buckets from a Summary's '## Decklist' → '### Name (N)' headings."""
    if not path or not path.exists():
        return []
    out, in_list = [], False
    for raw in path.read_text(encoding="utf-8").splitlines():
        h2 = re.match(r"^##\s+(.+)", raw)
        if h2:
            in_list = "decklist" in h2.group(1).lower()
            continue
        if in_list:
            # tolerate trailing text in the count paren, e.g. "Lands (36, plus … total)"
            m = re.match(r"^###\s+(.+?)\s*\((\d+)[^)]*\)", raw.strip())
            # exact match: the command-zone card sits under '### Commander (1)'; don't
            # swallow real functional buckets like '### Commander Protection (5)'. Also
            # drop a '### Sideboard/Maybeboard (N)' — it's not part of the 99.
            if m and m.group(1).strip().lower() not in ("commander", "sideboard", "maybeboard"):
                out.append(dict(name=m.group(1).strip(), count=int(m.group(2))))
    return out


# Card-type grouping (the alternate decklist view) — priority order; a card with
# several types files under the first it matches, so 'Artifact Creature' → Creatures.
_TYPE_ORDER = ["Creature", "Planeswalker", "Instant", "Sorcery",
               "Artifact", "Enchantment", "Battle", "Land"]
_TYPE_PLURAL = {"Creature": "Creatures", "Planeswalker": "Planeswalkers",
                "Instant": "Instants", "Sorcery": "Sorceries", "Artifact": "Artifacts",
                "Enchantment": "Enchantments", "Battle": "Battles", "Land": "Lands",
                "Other": "Other"}


def _primary_type(rec):
    """Front-face card type for grouping (split/MDFC → the face before '//')."""
    tl = ((rec or {}).get("type_line") or "").split("//")[0]
    for t in _TYPE_ORDER:
        if t in tl:
            return t
    return "Other"


def _summary_buckets(path):
    """Ordered [(bucket, [card names])] from a Summary's '## Decklist' section.

    The labels (Mana Engines / Burn Finishers / …) are curation, not ground truth —
    the .txt owns the card set. Used only to GROUP the .txt cards (see _decklist).
    The Commander bucket is dropped; the commander is surfaced separately."""
    if not path or not path.exists():
        return []
    out, cur, in_list = [], None, False
    for raw in path.read_text(encoding="utf-8").splitlines():
        h2 = re.match(r"^##\s+(.+)", raw)
        if h2:
            in_list = "decklist" in h2.group(1).lower()
            cur = None
            continue
        if not in_list:
            continue
        h3 = re.match(r"^###\s+(.+)$", raw.strip())
        if h3:
            name = re.sub(r"\s*\(.*\)\s*$", "", h3.group(1)).strip()   # drop "(N)" / "(note)"
            # exact match only: keep '### Commander Protection' as a real bucket; the
            # command-zone card ('### Commander (1)') is surfaced separately by _decklist.
            # Sideboard/Maybeboard headings aren't deck cards (and aren't in the .txt main).
            cur = None if name.lower() in ("commander", "sideboard", "maybeboard") else [name, []]
            if cur:
                out.append(cur)
            continue
        if cur is not None:
            # card lines come in three Summary styles — numbered ("1 Card Name"), bulleted
            # ("- Card Name"), and a bullet of "·"-separated names that wraps onto indented
            # lines (Eldrazi; critique 2026-12-05 F3 filed 98 of its cards under "Other").
            # Accept every lead-in (Lightning War et al. bullet their decklist, so a
            # numbered-only match filed every card under "Other").
            m = re.match(r"^(?:\d+|[-*])\s+(.+?)\s*$", raw.strip())
            if m and not raw[:1].isspace():
                cur[1].append(m.group(1))
            elif cur[1] and raw.strip() and raw[:1].isspace():
                cur[1][-1] = f"{cur[1][-1]} {raw.strip()}"   # wrapped continuation
    # A bullet may carry a quantity ("- 10 Wastes", "- 3x Island"): the .txt owns the
    # count, the bucket only needs the name (critique 2026-12-06 F3 filed Eldrazi's
    # Wastes under "Other" because the name read "10 Wastes").
    # It may also lead with a bold label ("- **Duals/fetches:** Badlands · …") or trail
    # a count ("- Forest x6"); neither is part of a card name.
    return [[name, [_bare_name(_strip_annot(c))
                    for item in items for c in re.split(r"\s+·\s+|\s+·$", item) if c.strip()]]
            for name, items in out]


def _bare_name(text):
    """A Summary decklist entry reduced to the card name: no "10 " / "3x " lead count,
    no " x6" trailing count, no "**Label:**" lead-in."""
    text = re.sub(r"^\*\*[^*]+\*\*\s*", "", text.strip())
    text = re.sub(r"^\d+x?\s+", "", text)
    return re.sub(r"\s+x\d+$", "", text)


def _decklist(txt_path, summary_path, commander, gc_names, aliases):
    """The deck's 100 cards as a grouped, copy-pasteable, pilot-facing reference.

    Ground truth is the dated .txt (CLAUDE.md hierarchy). The Summary only LABELS:
    each .txt card is filed under the functional bucket the Summary assigns it (the
    same buckets as the composition bar); .txt cards the Summary doesn't mention fall
    to an 'Other' group rather than vanishing, so Summary drift is visible not silent.
    No Summary section → a flat alphabetical fallback. No Scryfall needed."""
    if not txt_path or not txt_path.exists():
        return None

    def _is_gc(name):
        return aliases.get(name.lower(), name).lower() in gc_names

    def _card(name):
        q = counts.get(name, 1)
        return dict(n=name, gc=_is_gc(name), **({"q": q} if q > 1 else {}))

    def _key(name):  # alias-resolved, 'The'-insensitive identity for commander match
        a = aliases.get(name.lower(), name).lower()
        return re.sub(r"^the\s+", "", a).strip()

    # Pull the commander out of the maindeck pool. The registry may store a short
    # spelling ('Wise Mothman') while the .txt has the real card ('The Wise Mothman');
    # match alias-resolved + 'The'-insensitive, and display the deck's actual name.
    cmd_key, cmd_name, seen_cmd = _key(commander), commander, False
    entries = []
    for c, n in _parse_decklist(txt_path):
        if not seen_cmd and _key(n) == cmd_key:
            cmd_name, seen_cmd = n, True
            continue
        entries.append((c, n))
    counts = {}
    for c, n in entries:
        counts[n] = counts.get(n, 0) + c
    total = sum(counts.values()) + 1  # + commander

    # bucket name → file order, so we can place each .txt card under its Summary label
    buckets = _summary_buckets(summary_path)
    where = {}
    for bi, (_label, cards) in enumerate(buckets):
        for nm in cards:
            where.setdefault(nm.lower(), bi)

    grouped = bool(buckets)
    if grouped:
        bins = [[] for _ in buckets]
        other = []
        for n in sorted(counts):
            bi = where.get(n.lower())
            (bins[bi] if bi is not None else other).append(n)
        groups = []
        for (label, _cards), names in zip(buckets, bins):
            if names:
                groups.append(dict(name=label, count=sum(counts[n] for n in names),
                                   cards=[_card(n) for n in names]))
        if other:
            groups.append(dict(name="Other", count=sum(counts[n] for n in other),
                               cards=[_card(n) for n in other]))
    else:
        names = sorted(counts)
        groups = [dict(name="The 99", count=sum(counts.values()),
                       cards=[_card(n) for n in names])]

    # Alternate view + mana curve — Scryfall-derived (type_line / cmc), so both are
    # None when the oracle bulk is absent and the front-end hides the toggle/curve.
    groups_by_type, curve = None, None
    if _cards_index():
        by, curve_counts = {}, {}
        for n in sorted(counts):
            rec = _resolve(n)
            by.setdefault(_primary_type(rec), []).append(n)
            if "Land" not in ((rec or {}).get("type_line") or ""):  # curve = nonland spells
                cmc = int((rec or {}).get("cmc", 0) or 0)
                b = "7+" if cmc >= 7 else str(cmc)
                curve_counts[b] = curve_counts.get(b, 0) + counts[n]
        groups_by_type = [
            dict(name=_TYPE_PLURAL[t], count=sum(counts[x] for x in by[t]),
                 cards=[_card(x) for x in by[t]])
            for t in _TYPE_ORDER + ["Other"] if t in by
        ]
        curve = [dict(cmc=b, n=curve_counts.get(b, 0))
                 for b in ("0", "1", "2", "3", "4", "5", "6", "7+")]

    return dict(
        total=total, grouped=grouped,
        commander=dict(n=cmd_name, gc=_is_gc(cmd_name)),
        groups=groups, groupsByType=groups_by_type, curve=curve,
        text=txt_path.read_text(encoding="utf-8").strip(),
    )


def _image_url(rec):
    """Scryfall 'normal' JPEG for a card record; multi-face layouts (transform /
    modal_dfc) carry image_uris per face, so fall back to the front face."""
    if not rec:
        return None
    uris = rec.get("image_uris") or (rec.get("card_faces") or [{}])[0].get("image_uris") or {}
    return uris.get("normal")


def card_images(names):
    """name -> Scryfall CDN image URL for hover previews, keyed on the CALLER's
    spelling (.txt decklist / baked-hand names), alias- and split-card-resolved
    like everything else. {} when the oracle bulk is absent — the front-end then
    simply shows no previews (hotlinking scryfall.io images is permitted)."""
    if not _cards_index():
        return {}
    out = {}
    for n in names:
        url = _image_url(_resolve(n))
        if url:
            out[n] = url
    return out


def commander_name(commander):
    """The commander as its card prints it: the registry drops the article from some names
    ("Wise Mothman"), while the page's own decklist shows "The Wise Mothman"."""
    full = f"The {commander}"
    return full if not _resolve(commander) and _resolve(full) else commander


def commander_art(commander):
    """The commander's painting for the deck's box on the shelf: {src, artist}, or None
    when the oracle bulk is absent (the page then shows the deck's colour alone). Scryfall
    asks that whoever shows an art crop names the artist, so the two travel together. The
    registry shortens some names ("Wise Mothman"), hence the retry with "The"."""
    rec = _resolve(commander) or _resolve(f"The {commander}")
    if not rec:
        return None
    face = rec if rec.get("image_uris") else (rec.get("card_faces") or [{}])[0]
    src = (face.get("image_uris") or {}).get("art_crop")
    artist = face.get("artist") or rec.get("artist")
    return dict(src=src, artist=artist) if src and artist else None


def _deck_images(decklist):
    """The hover-preview map for one deck page: every decklist card + the
    commander. None (payload-omitted semantics) when there's nothing to map."""
    if not decklist:
        return None
    names = {c["n"] for g in decklist["groups"] for c in g["cards"]}
    names.add(decklist["commander"]["n"])
    return card_images(sorted(names)) or None


def _first_sentence(text):
    p = _first_para(text)
    return re.split(r"(?<=[.!])\s", p)[0] if p else ""


def _split_finisher(title_raw, note):
    """Title → {name, tag}: a trailing '(tag)' or ' — tag' becomes the tag."""
    title = title_raw.strip().rstrip(":.").strip()
    tag = ""
    pm = re.search(r"\(([^)]+)\)\s*$", title)            # trailing "(primary)"
    if pm:
        tag, title = pm.group(1).strip(), title[:pm.start()].strip()
    else:
        dm = re.split(r"\s+[—-]\s+", title, maxsplit=1)  # "Title — tag"
        if len(dm) > 1:
            title, tag = dm[0].strip(), dm[1].strip()
    note = re.split(r"(?<=[.!])\s", note.strip())[0] if note else ""
    return dict(name=title.rstrip(":.").strip(), tag=tag, note=note)


# Index may be a number (Line 1) or a letter (Line A — Zero-Sum's style).
_LINE_SUB = re.compile(r"(?i)^(?:kill\s+)?line\s*(?:\d+|[a-z])\s*[:—-]\s*(.+)")
_LINE_BOLD = re.compile(r"(?i)^\*\*\s*(?:kill\s+)?line\s*(?:\d+|[a-z])\s*[—:.-]\s*(.+?)\*\*[:.]?\s*(.*)$")
# Fallback list shape (Forced Liquidation): 'N. **Card Name** *(tag)* — note', where the
# bold lead IS the line's name rather than a 'Line N' label.
_LINE_NUM = re.compile(r"^(?:\d+[.)]|[-*])\s+\*\*(.+?)\*\*\s*(.*)$")


def _finisher_from_numbered(name, rest):
    """A '**Name** *(tag)* — note' list item → {name, tag, note} (the bold is the name; a
    leading italic *(tag)* and an em-dash note follow)."""
    rest = rest.strip()
    tag = ""
    tm = re.match(r"^\*\(?\s*([^*)]+?)\s*\)?\*\s*[—:.\-]*\s*(.*)$", rest)   # leading *italic* tag
    if tm:
        tag, rest = tm.group(1).strip(), tm.group(2)
    else:
        dm = re.match(r"^[—:.\-]+\s*(.*)$", rest)
        if dm:
            rest = dm.group(1)
    return dict(name=_demph(name).rstrip(":.").strip(), tag=_demph(tag),
                note=_first_sentence(rest))


def _kill_lines(sections):
    """Finishers from a Summary — tolerant of the heading/format variants across Summaries.

    A) '### Kill Line N: Title — tag' / '### Line N — Title (tag)' subheadings.
    B) under a '## Kill Lines' / '## Closing Lines' / 'How We End Games' section, in priority:
       B1) '**Line N — Title:** desc' (or 'Line A —' letter index) bold-lead items;
       B2) fallback 'N. **Name** *(tag)* — note' numbered/bulleted bold-lead items.
    Subheadings win; else B1; else B2."""
    out = []
    for low, (head, body) in sections.items():
        if _LINE_SUB.match(low):
            out.append(_split_finisher(_LINE_SUB.match(head).group(1), _first_sentence(body)))
    if out:
        return out[:8]
    body = ""
    for low, (_head, sec) in sections.items():
        if any(k in low for k in ("kill line", "closing line", "how we end games",
                                  "how you win", "how we win")):
            body = sec
            break
    lines = body.splitlines()
    for i, ln in enumerate(lines):
        m = _LINE_BOLD.match(ln.strip())
        if m:
            note = m.group(2).strip()
            if not note:                      # '**Line N — Title**' with the description on
                for nxt in lines[i + 1:]:     # the FOLLOWING line (5 Summaries' real shape —
                    s = nxt.strip()           # radiation/replication/earthbend/exiles/diminishing)
                    if not s:                 # blank line ends the one-paragraph note
                        break
                    if _LINE_BOLD.match(s) or _LINE_SUB.match(s) or s.startswith("#"):
                        break                 # next label/heading -> this line truly had no note
                    note = s                  # first continuation line (first sentence taken below)
                    break
            out.append(_split_finisher(m.group(1), note))
    if out:
        return out[:8]
    for ln in body.splitlines():                       # B2 — numbered bold-lead (FL style)
        m = _LINE_NUM.match(ln.strip())
        if m:
            out.append(_finisher_from_numbered(m.group(1), m.group(2)))
    return out[:8]


def _demph(s):
    """Strip markdown bold/italic markers for plain-text display."""
    return re.sub(r"\*+", "", s).strip()


def _rulings(sections):
    """Pilot 'don't-miss rulings' from a Summary — the card-text gotchas that lose
    games when missed (hidden types, trigger ordering, threshold counting, reskin
    behaviour). Parses bullets under a '## Don't-Miss Rulings' (or '… Key Rulings')
    section: a leading '**headline**' becomes the name, the rest the note; a plain
    bullet keeps its whole text as the note. This is the one piece of the retired
    pilot primers the Summary/deck-page didn't already carry."""
    # Prefer the deck-wide '## Don't-Miss Rulings'; only fall back to an incidental
    # single-card '### … Key Rulings' subsection if the deck-wide one is absent.
    body, best = "", 9
    for low, (_head, sec) in sections.items():
        tier = 0 if "miss ruling" in low else 1 if (low.endswith("key rulings") or low == "rulings") else 9
        if tier < best:
            body, best = sec, tier
            if tier == 0:
                break
    # A bullet wraps onto indented continuation lines in the Summaries; join them so a
    # ruling never stops mid-sentence (critique 2026-12-05 F2: "A 7-drop cascades into").
    items, cur = [], None
    for raw in body.splitlines():
        m = re.match(r"^[-*]\s+(.*\S)\s*$", raw.strip())
        if m and not raw[:1].isspace():
            cur = m.group(1).strip()
            items.append(cur)
        elif cur is not None and raw.strip() and raw[:1].isspace():
            items[-1] = cur = f"{cur} {raw.strip()}"
        else:
            cur = None
    out = []
    for item in items:
        b = re.match(r"^\*\*(.+?)\*\*\s*[—:.,;\-]*\s*(.*)$", item)
        if b:
            # the page runs name and note together as one sentence (critique 2026-12-06 F7):
            # drop separator debris the Summaries leave on either side ("…;" / "= a 3/2…")
            out.append(dict(name=_demph(b.group(1)).rstrip(":;, "),
                            note=_demph(b.group(2)).lstrip("=—–-:;, ")))
        else:
            out.append(dict(name="", note=_demph(item)))
    return out[:12]


def _game_plan(secs, fallback):
    """The deck-page one-paragraph overview. Prefer a prose section with a SUBSTANTIVE first
    paragraph; skip empties so we never stop on a table ('Quick Reference' is a table, not
    prose). Match any '## What the Deck …' heading by prefix ('does' / 'is trying to do' both
    occur in the Summaries), then the other overview headings in priority; else the terse
    win-line. (Audit 2026-06-28: Eldrazi stalled on Quick Reference, LW on a heading variant.)"""
    keys = [low for low in secs if low.startswith("what the deck")]
    keys += [k for k in ("core loop", "overview", "how it wins", "the plan", "strategy")
             if k in secs]
    for low in keys:
        para = _first_para(secs[low][1])
        if len(para) >= 40:                         # a real sentence, not a list lead-in stub
            return para
    return fallback


# How-it-kills framing (the redesigned page flips the kill module by `mode`): a
# cheapest-first LADDER for combo decks, parallel VECTORS for grind/drain decks, a
# board-power BEATDOWN curve for ramp-aggro. Default ladder; this map names the
# non-ladder decks. `kind` (the registry's 5th line field) → a short chip tag.
_KILL_MODE = {
    "eldrazi_stampede": "beatdown",
    "dark_lords_army": "vectors",
    "diminishing_returns": "vectors",
    "radiation_sickness": "vectors",
    "curse_of_the_scarab": "vectors",
}
_KILL_TAG = {"combo": "combo", "table": "table", "combat": "decap", "enabler": "enabler"}
_KILL_MODE_CAPTION = {
    "ladder": "cheapest line first · fall to the next",
    "vectors": "parallel vectors — they stack, not rank",
    "beatdown": "a curve, not a tree — ramp the board, then alpha",
}


def _kill_tree(slug):
    """Structured kill module for the deck page (one per roster deck). The same cheapest-first
    specs kill_tree.py renders to Mermaid (deck_registry.KILL_TREES), served here to a hand-rolled
    React module that flips between ladder / vectors / beatdown by `mode`. Pure registry data — no
    Scryfall, no sim. Text fields keep their `<br/>` line breaks; the front-end splits on them.
    Each line carries a short `tag` (from its kind) and a `primary` flag (the headline line)."""
    sp = _KILL_TREES_BY_REG.get(slug)
    if not sp:
        return None
    bg = sp.get("background")
    mode = _KILL_MODE.get(slug, "ladder")
    return dict(
        title=sp["title"], root=sp["root"], stall=sp["stall"], src=sp["src"],
        mode=mode, caption=_KILL_MODE_CAPTION.get(mode, _KILL_MODE_CAPTION["ladder"]),
        stallLabel="When nothing’s up",
        # the pod-facing plain-language note + top two lines (deck_registry.KILL_TREE_POD)
        pod=deck_registry.KILL_TREE_POD.get(slug),
        background=(dict(need=bg[0], kill=bg[1], clock=bg[2], kind=bg[3],
                         tag=_KILL_TAG.get(bg[3], bg[3])) if bg else None),
        lines=[dict(id=l[0], need=l[1], kill=l[2], clock=l[3], kind=l[4],
                    tag=_KILL_TAG.get(l[4], l[4]), primary=(i == 0))
               for i, l in enumerate(sp["lines"])],
    )


# ---------------------------------------------------------- Brief/Full extras
# The redesigned scouting report (DeckPage.dc.html) adds a BRIEF returning-player
# mode on top of the existing FULL report. Most of its slots derive from data that
# is ALREADY card-checked and baked (kill lines, clock medians, keep model, Summary
# prose); only a few are editorial. We DERIVE every slot for all 17 decks from that
# ground truth, then let OVERRIDES (below) refine the worked-example decks with the
# design's authored copy. Nothing here invents a card interaction or a clock number.
_BOTTLENECK_KEEP = {
    "FINDING": "a route to a combo piece (you tutor or dig for the rest)",
    "MANA": "your mana coming online roughly on curve",
    "BOARD": "an early play that builds toward the commander",
}
_WIN_RX = re.compile(r"combo|finisher|payoff|drain|win\s?con|wincon|burn|"
                     r"infinite|closer|alpha|kill", re.I)


def _tnum(s):
    m = re.search(r"\d+", s or "")
    return int(m.group()) if m else None


def _strip_links(s):
    """Drop [[memory-link]] wiki markers, keeping the readable phrase."""
    return re.sub(r"\[\[([^\]]+)\]\]", lambda m: m.group(1).replace("_", " "), s or "")


def _flatbr(s):
    return re.sub(r"\s*<br\s*/?>\s*", " ", s or "").strip()


def _idea(game_plan):
    """One-line hero 'idea' — the game plan's first sentence, markdown/link-stripped."""
    return _demph(_strip_links(_first_sentence(game_plan) or game_plan or ""))


_PITCH_RX = re.compile(r"^\|\s*\*\*Pitch\*\*\s*\|\s*(.+?)\s*\|\s*$|^\*\*Pitch:\*\*\s*(.+?)\s*$")


def summary_pitch(path):
    """The Summary's one-sentence **Pitch** (Quick Reference row, or a '**Pitch:**' line in
    the older bold-field headers). Written and card-checked by hand per deck (critique
    2026-12-05 F5: first-sentence extracts read as broken). '' when absent."""
    if not path or not path.exists():
        return ""
    for raw in path.read_text(encoding="utf-8").splitlines():
        m = _PITCH_RX.match(raw.strip())
        if m:
            return _demph(m.group(1) or m.group(2))
    return ""


def deck_idea(slug):
    """The deck's one-line Idea, exactly as its deck page shows it: the Summary's Pitch,
    else an OVERRIDES idea, else the Summary game plan's first sentence. Shared by roster()
    so the Home deck chooser and the deck page can never disagree."""
    d = DECKS[slug]
    pitch = summary_pitch(_summary_path(d["name"]))
    if pitch:
        return pitch
    ov = OVERRIDES.get(slug) or {}
    if ov.get("idea"):
        return ov["idea"]
    secs = _summary_sections(_summary_path(d["name"]))
    return _idea(_game_plan(secs, (d.get("win_line") or {}).get("line", "")))


# ---------------------------------------------------------- bake-time content checks
# The deck pages are the pod's view of each deck, so the bake refuses to publish content
# that has drifted from the ground truth (critique 2026-12-05: Eldrazi's kill lines still
# described the retired Maelstrom Wanderer build; rulings stopped mid-sentence; 98 cards
# grouped as "Other"; blurbs were broken first-sentence extracts).

# Card names a kill tree may mention WITHOUT the card being in the deck: an opponent's card
# the line is built to beat, or an ability name that is also a card name.
KILL_TREE_MENTIONS = {
    "Grand Abolisher": "the pod combo opponent's lock piece; kills are built to fire through it",
    "Mega Flare": "Summon: Bahamut's chapter IV ability name, not the card",
    # How to beat it names a few opponent-side answers as examples
    "Rest in Peace": "graveyard-hate example in How to beat it",
    "Farewell": "mass-exile example in How to beat it",
}
_SENTENCE_END = tuple(".!?)\"'”’…")


@lru_cache(maxsize=1)
def _kill_tree_name_pool():
    """Multi-word Scryfall card names (case kept) to spot in kill-tree prose. Single words
    are skipped: too many ordinary words are also card names."""
    pool = set()
    for rec in _cards_index().values():
        for n in [rec.get("name", "")] + [f.get("name", "") for f in rec.get("card_faces", [])]:
            if n and (" " in n or "," in n) and len(n) >= 8:
                pool.add(_norm(n))
    return frozenset(pool)


def _deck_names(txt):
    """Every name a deck's .txt answers to: as listed, reskin aliases both ways, and faces."""
    names = {n.lower() for _, n in _parse_decklist(txt)}
    alias = _aliases()
    names |= {alias.get(n, n).lower() for n in list(names)}
    names |= {a for a, canon in alias.items() if canon.lower() in names}
    for n in list(names):
        rec = _resolve(n)
        if rec:
            names.add(rec["name"].lower())
            names |= {f["name"].lower() for f in rec.get("card_faces", []) if f.get("name")}
    return names


def kill_tree_card_gaps(slug):
    """Card names in a deck's kill tree that are not in its newest .txt (minus
    KILL_TREE_MENTIONS). [] when the Scryfall bulk is absent (the check can't run)."""
    kt, pool = _kill_tree(slug), _kill_tree_name_pool()
    if not kt or not pool:
        return []
    parts = [kt["root"], kt["stall"]] + [x for l in kt["lines"] for x in (l["need"], l["kill"])]
    if kt["background"]:
        parts += [kt["background"]["need"], kt["background"]["kill"]]
    if kt.get("pod"):
        parts += [kt["pod"].get("note", ""), *kt["pod"]["lines"]]
    parts += deck_registry.HOW_TO_BEAT.get(slug, [])
    text = _norm(re.sub(r"<br\s*/?>", " ", " ".join(parts)))
    hits = sorted(n for n in pool if n in text)
    hits = [h for h in hits if not any(h != o and h in o for o in hits)]  # longest name wins
    have = _deck_names(_newest_txt(DECKS[slug]["stem"]))
    return [h for h in hits if h.lower() not in have and h not in KILL_TREE_MENTIONS]


# Lab and note-taking shorthand that reads as noise to the pod (critique 2026-12-06 F8):
# rules-source citations, "Emrakul WA"-style card initials, "I/S", "MANA-gated", "our board", lab script names, "pp" deltas, "A/B".
_SHORTHAND = re.compile(
    r"\bCR \d|Salvation|rulings thread|\b[A-Z][a-z]+ [A-Z]{2}(?:'s)?\b|\bI/S\b|-gated\b|\bour\b"
    r"|_lab\b|\d+pp\b|\bA/B\b|\bdecap\b")


def content_problems(slugs=None):
    """Every reason a deck page would mislead the pod, as readable strings; [] = publishable.

    - the Summary has no Pitch, or it doesn't end as a sentence;
    - a Don't-Miss ruling stops mid-sentence (a wrapped bullet the parser didn't join);
    - a kill tree (or its plain pod version, or How to beat it) names a card that isn't in the
      deck's dated .txt (needs the Scryfall bulk), or the plain pod version is missing;
    - there is no How to beat it (deck_registry.HOW_TO_BEAT);
    - more than half the deck lands in the decklist's catch-all "Other" group."""
    out = []
    for slug in slugs or DECKS:
        d = DECKS[slug]
        path = _summary_path(d["name"])
        pitch = summary_pitch(path)
        if not pitch:
            out.append(f"{slug}: Summary has no **Pitch** (one card-checked sentence in Quick Reference)")
        elif not pitch.endswith(_SENTENCE_END):
            out.append(f"{slug}: Pitch doesn't end as a sentence: …{pitch[-40:]!r}")
        for r in _rulings(_summary_sections(path)):
            text = (r["note"] or r["name"]).strip()
            if text and not text.endswith(_SENTENCE_END):
                out.append(f"{slug}: ruling stops mid-sentence: …{text[-50:]!r}")
            hit = _SHORTHAND.search(f"{r['name']} {r['note']}")
            if hit:
                out.append(f"{slug}: ruling uses shorthand {hit.group(0)!r}: …{text[:50]!r}")
        mull = _mull_from_summary(_summary_sections(path)) or ""
        hit = _SHORTHAND.search(mull)
        if hit:
            out.append(f"{slug}: mulligan note uses shorthand {hit.group(0)!r}")
        kt = _kill_tree(slug)
        pod = (kt or {}).get("pod") or {}
        if kt and len(pod.get("lines") or []) < min(2, len(kt["lines"])):
            out.append(f"{slug}: no plain-language How it wins (deck_registry.KILL_TREE_POD: "
                       f"one sentence per top kill line)")
        if kt and pod.get("clocks") is not None and len(pod["clocks"]) != len(pod.get("lines") or []):
            out.append(f"{slug}: KILL_TREE_POD clocks must have one entry (or None) per line")
        for bk in (_brief_kills(kt, []) if kt else []):
            # one pod format, read after "When it wins this way:" (critique 2026-12-06 F3)
            if not bk["title"]:
                out.append(f"{slug}: kill line {bk['idx']} has no title (KILL_TREE_POD titles)")
            if not _POD_CLOCK.match(bk["clock"]) or _POD_CLOCK_SHORTHAND.search(bk["clock"]):
                out.append(f"{slug}: kill line {bk['idx']} clock isn't in the pod format: {bk['clock']!r} "
                           f"(author a KILL_TREE_POD clock starting 'kills one player' / 'kills the table')")
        for text in [pod.get("note", ""), *(pod.get("lines") or [])]:
            if text and not text.endswith(_SENTENCE_END):
                out.append(f"{slug}: plain How it wins text doesn't end as a sentence: …{text[-40:]!r}")
        beat = deck_registry.HOW_TO_BEAT.get(slug) or []
        if len(beat) < 2:
            out.append(f"{slug}: no How to beat it (deck_registry.HOW_TO_BEAT: two or three sentences)")
        for text in beat:
            if not text.endswith(_SENTENCE_END):
                out.append(f"{slug}: How to beat it text doesn't end as a sentence: …{text[-40:]!r}")
        for name in kill_tree_card_gaps(slug):
            out.append(f"{slug}: kill tree names {name!r}, which isn't in "
                       f"{_newest_txt(d['stem']).name} (stale line, or add it to KILL_TREE_MENTIONS)")
        txt = _newest_txt(d["stem"])
        listed = {_norm(c).lower() for _b, cards in _summary_buckets(path) for c in cards}
        deck = [n for _, n in _parse_decklist(txt)]
        other = [n for n in deck if n.lower() not in listed]
        if deck and len(other) > len(deck) / 2:
            out.append(f"{slug}: {len(other)} of {len(deck)} cards fall in the decklist's 'Other' "
                       f"group (the Summary's Decklist buckets didn't parse)")
    return out


# Kill-turn wording for the page. The labs say "decap" (first opponent dead) and
# "table" (every opponent dead); the pod reads "kills one player" / "kills the table".
_CLOCK_WORD = re.compile(r"(?<!the )\b(decap|table)\b( (?=~?T\d))?", re.I)  # idempotent: skips "the table"
_CLOCK_PHRASE = {"decap": "kills one player", "table": "kills the table"}


def plain_clock(text):
    """Lab clock shorthand -> plain words, e.g. 'table T9' -> 'Kills the table: T9',
    'table T11 / decap T10' -> 'Kills the table: T11 / kills one player: T10',
    'table (burst)' -> 'Kills the table (burst)'. Other text passes through."""
    if not text:
        return text
    out = _CLOCK_WORD.sub(
        lambda m: _CLOCK_PHRASE[m.group(1).lower()] + (": " if m.group(2) else ""), text)
    return out[:1].upper() + out[1:] if out != text else text


def _plain_page_clocks(payload):
    """One kill-turn wording on the page, applied after OVERRIDES (whose authored
    copy still uses the lab shorthand): kill-line clocks and the vital signs."""
    for line in payload.get("briefKills", []):
        line["clock"] = plain_clock(line.get("clock", ""))
    # the kill turns live once, in the Tale of the Tape card: a vital sign that repeats them
    # (the derived pair, or an override's "Clock") is dropped (critique F13)
    payload["vitals"] = [v for v in payload.get("vitals", [])
                         if v.get("label") not in ("Clock", "Kills the table", "Kills one player")]
    for v in payload["vitals"]:
        v["sub"] = plain_clock(v.get("sub", ""))


def _clock_extras(clock):
    """Headline VS card + band-chart geometry, derived from the harvested medians/grid."""
    decap, table = clock.get("decap"), clock.get("table")
    grid = clock.get("grid") or []
    af = grid[0] if grid else 5
    at = grid[-1] if grid else 14
    bands = []
    for lab, val, kind in (("decap", _tnum(decap), "decap"), ("table", _tnum(table), "table")):
        if val is not None:
            bands.append({"label": lab, "from": val, "to": val, "kind": kind})
    ticks = [t for t in grid if (t - af) % 2 == 0] or list(range(af, at + 1, 2))
    return dict(
        sub="measured kill-clock",
        headline=[dict(label="Kills one player", value=(decap or "—"), sub="median turn", kind="decap"),
                  dict(label="Kills the table", value=(table or "—"), sub="median turn", kind="table")],
        bands=bands, ticks=ticks, axisFrom=af, axisTo=at,
        note="", noteLabel="",
        caption=(f"Kills one player around {decap}; the whole table around {table}."
                 if decap and table else "Measured kill-clock from the deck's clock lab."),
    )


_LAB_KILL = re.compile(r"\b(decap|table)\b(?:\s+(T\d+(?:[–-]\d+)?\+?))?")
_LAB_SHARE = re.compile(r"(\d+)% of closes")
_POD_CLOCK = re.compile(r"^kills (one player|the table)\b")
_POD_CLOCK_SHORTHAND = re.compile(r"\b(decap|closes|lab)\b|%|~")
_SCOPE = {"decap": "one player", "table": "the table"}


def line_clock(lab_clock):
    """A kill-tree line's lab clock in the one pod format, read as conditional on the
    page ("When it wins this way: …"): 'table T7' -> 'kills the table around T7';
    'table T11 / decap T10' -> 'kills one player around T10, the table around T11';
    'table T8+' -> 'kills the table on T8 or later'; '… (32% of closes)' adds
    ' · about 1 win in 3'; no turn -> 'kills the table (turn not simulated)'.
    '' when the clock names no kill (author a KILL_TREE_POD clock instead)."""
    kills = sorted(_LAB_KILL.findall(lab_clock or ""), key=lambda k: k[0] != "decap")
    if not kills:
        return ""
    parts = []
    for j, (scope, turn) in enumerate(kills):
        who = _SCOPE[scope]
        if not turn:
            when = " (turn not simulated)"
        elif turn.endswith("+"):
            when = f" on {turn[:-1]} or later"
        else:
            when = f" around {turn.replace('-', '–')}"
        parts.append(("kills " if j == 0 else "") + who + when)
    out = ", ".join(parts)
    share = _LAB_SHARE.search(lab_clock)
    if share and int(share.group(1)):
        out += f" · about 1 win in {round(100 / int(share.group(1)))}"
    return out


def _brief_kills(kill_tree, finishers):
    """The kill lines that win, for BRIEF mode — the two or three with pod text (or finishers).
    Each carries a pod title (its key cards) and a clock in the one pod format."""
    out = []
    if kill_tree and kill_tree.get("lines"):
        pod = kill_tree.get("pod") or {}
        plain = pod.get("lines") or []
        titles = pod.get("titles") or []
        clocks = pod.get("clocks") or []  # authored where the lab clock has no turn
        for i, l in enumerate(kill_tree["lines"][:max(2, min(3, len(plain)))]):
            line = plain[i] if i < len(plain) else f"{_flatbr(l['need'])} → {_flatbr(l['kill'])}"
            authored = clocks[i] if i < len(clocks) else None
            clock = authored or line_clock(l.get("clock", ""))
            share = _LAB_SHARE.search(l.get("clock", ""))
            if authored and share and int(share.group(1)) and "1 win in" not in authored:
                clock += f" · about 1 win in {round(100 / int(share.group(1)))}"
            out.append(dict(idx=f"{i + 1:02d}", tag=l.get("tag", ""),
                            title=titles[i] if i < len(titles) else "",
                            primary=l.get("primary", i == 0), clock=clock,
                            line=line))
    else:
        for i, f in enumerate(finishers[:2]):
            line = f"{f['name']} — {f['note']}" if f.get("note") else f["name"]
            out.append(dict(idx=f"{i + 1:02d}", tag=f.get("tag", ""), title=f.get("name", ""),
                            primary=(i == 0), clock="", line=line))
    return out


def _mark_win(composition):
    """Flag the single wincon bucket (first name matching the win lexicon) for the comp bar."""
    out, flagged = [], False
    for b in composition:
        win = (not flagged) and bool(_WIN_RX.search(b["name"]))
        flagged = flagged or win
        out.append(dict(name=b["name"], count=b["count"], win=win))
    return out


def _mull_strategy(keep):
    """The BRIEF keep heuristic, from the deck's keep model (bottleneck axis + land band)."""
    bn = (keep or {}).get("bottleneck")
    lo, hi = (keep or {}).get("minLands"), (keep or {}).get("maxLands")
    band = f"{lo}–{hi}" if lo is not None and hi is not None else "2–4"
    s = f"Keep {band} lands with {_BOTTLENECK_KEEP.get(bn, 'a workable opener toward the game plan')}."
    mixed = (keep or {}).get("mixed")
    if mixed:
        s += f" {mixed[0].upper()}{mixed[1:].rstrip('.')}."
    return s


_MULL_LABEL_RE = re.compile(r"\*\*Mulligan[.:]?\*\*[.:]?\s*", re.I)


def _mull_from_summary(sections):
    """The Summary's own mulligan paragraph — Piloting Notes' '**Mulligan.**' lead — so
    the deck page shows the audited per-deck keep guidance (mulligan audit 2026-07-03)
    instead of the derived band heuristic. The Summary is the single source of truth;
    None (no section / no paragraph) falls back to _mull_strategy."""
    for low, (_head, body) in sections.items():
        if not low.startswith("piloting notes"):
            continue
        for para in re.split(r"\n\s*\n", body):
            p = para.strip()
            if _MULL_LABEL_RE.match(p):
                return _strip_md(_MULL_LABEL_RE.sub("", p, count=1))
    return None


def _apply_override(payload, ov):
    """Field-by-field override merge; clock/killTree/mull merge into the derived dicts."""
    for k, v in ov.items():
        if k in ("clock", "killTree", "mull") and isinstance(payload.get(k), dict) and isinstance(v, dict):
            payload[k].update(v)
        else:
            payload[k] = v


# Authored copy for the design's three worked examples (verbatim from the Pod Gauntlet
# design system's DeckPage template). Every other deck renders the derived copy above.
# These refine editorial slots only — kill-tree lines, clock medians, decklist and
# rulings stay sourced from the registry / Summary / clock labs (the ground truth).
OVERRIDES = {
    "lightning_war": {
        "kicker": "In the Grixis corner",
        "tagline": "You set the clock — close on your turn, where Abolisher can’t act",
        "colorLine": "Grixis · UBR",
        "vitals": [
            {"label": "Clock", "value": "~T9", "accent": True, "sub": "combo is the clock · decap T8"},
            {"label": "Win on", "value": "Your turn", "sub": "Abolisher can’t act"},
            {"label": "Plan B", "value": "Burn race", "sub": "copy-X · 45 each"},
        ],
        "briefKillsCaption": "the two that win",
        # mull: sourced from the Summary's Piloting Notes (mulligan audit 2026-07-03)
        "clock": {"sub": "measured kill-clock", "note": "", "noteLabel": "",
                  "caption": "The combo (~T9) is the fastest table kill — infinite mana into Torment "
                             "ends the table in one cast; the race alone tables much later."},
        "killTree": {"stallLabel": "When nothing’s up"},
    },
    "dark_lords_army": {
        "kicker": "In the Grixis corner",
        "tagline": "Every spell your opponents cast grows the Army, and every time it connects Sauron draws a new hand",
        "colorLine": "Grixis · UBR",
        "vitals": [
            {"label": "Clock", "value": "T8–10", "accent": True, "sub": "against blockers · T7–9 without"},
            {"label": "Win by", "value": "Combat", "sub": "an Army nobody can block"},
            {"label": "Watch", "value": "Counters", "sub": "a countered Sauron costs a turn"},
        ],
        "briefKillsCaption": "the Army, the Wraiths and the counters",
        # mull: sourced from the Summary's Piloting Notes (rebuild 2026-12-21)
        "clock": {"sub": "opponent-driven clock", "noteLabel": "opp-driven",
                  "note": "The Army grows on opponents’ spells, so a busy table makes this deck faster.",
                  "caption": "Measured without blockers, like every deck here. Against normal blockers the first "
                             "player falls around turn 8 and the table around turn 9 or 10."},
        "killTree": {"stallLabel": "The long game"},
    },
    # 2026-08-08 REBUILD: Wanderer (Temur) -> Zhulodok colorless double-cascade.
    "eldrazi_stampede": {
        "kicker": "In the colorless corner",
        "tagline": "Every titan is three spells — Zhulodok double-cascades the whole top end",
        "colorLine": "Colorless · Wastes",
        "vitals": [
            {"label": "Clock", "value": "T9–11", "accent": True, "sub": "decap T9 · table T11"},
            {"label": "Win by", "value": "Titan swings", "sub": "double-cascade · Mega Flare"},
            {"label": "Watch", "value": "Exile wipes & combo", "sub": "sorcery-speed answers only"},
        ],
        "briefKillsCaption": "ramp, then chain bombs",
        # mull: sourced from the Summary's Piloting Notes (rebuild 2026-08-08)
        "clock": {"sub": "measured kill-clock", "noteLabel": "big-mana build",
                  "note": "Mana-gated, not payload-gated — 26 interchangeable bombs mean you always "
                          "have threats; the clock is reaching 7+ mana with Zhulodok down.",
                  "caption": "Titan focus-fire is the decap; Summon: Bahamut's Mega Flare (total MV "
                             "of your other permanents to EACH opponent) is the table close."},
        "killTree": {"stallLabel": "When you stall"},
    },
}


def deck(slug):
    """Full Tale-of-the-Tape payload for one deck — structured spine + Summary prose."""
    d = DECKS.get(slug)
    if not d:
        raise ValueError(f"unknown deck slug: {slug!r}")
    ix = _deck_index_rows().get(_norm(d["name"]).lower(), {})
    ck = _clocks().get(slug, {})
    sp = _summary_path(d["name"])
    secs = _summary_sections(sp)

    # GC list (canonical names) from the newest .txt
    gc_used, gc_names, aliases = [], _gc_names(), _aliases()
    txt = _newest_txt(d["stem"])
    if txt:
        for _, name in _parse_decklist(txt):
            canon = aliases.get(name.lower(), name).lower()
            if canon in gc_names and gc_names[canon] not in gc_used:
                gc_used.append(gc_names[canon])

    axes_labels = ["Core loop", "Kill reliability", "Durability", "Interaction"]
    axes = ([dict(label=lab, score=sc) for lab, sc in zip(axes_labels, d["cc_axes"])]
            if d.get("cc_axes") else [])

    game_plan = _game_plan(secs, (d.get("win_line") or {}).get("line", ""))

    pips = _commander_pips(d["commander"], ix.get("colors", ""))
    colors = colour_name(ix.get("colors", ""))
    score = d["cc"]
    clock = dict(
        decap=(ck.get("med") or [None, None])[0],
        table=(ck.get("med") or [None, None])[1],
        grid=ck.get("grid", []), decapCurve=ck.get("decap", []),
        tableCurve=ck.get("table", []), never=ck.get("never", []),
        src=ck.get("src", ""),
    )
    clock.update(_clock_extras(clock))
    kill_tree = _kill_tree(slug)
    finishers = _kill_lines(secs)
    composition = _mark_win(_composition(sp))
    dl = _decklist(txt, sp, d["commander"], gc_names, aliases)
    keep = dict(
        bottleneck=d.get("bottleneck"), minLands=d.get("min_lands"),
        maxLands=d.get("max_lands"), mixed=d.get("mixed"),
    )

    bracket = deck_registry.BRACKET_TARGETS[slug]

    payload = dict(
        slug=slug, name=d["name"], commander=commander_name(d["commander"]),
        colors=colors, pips=pips,
        archetype=ix.get("archetype", ""), status=ix.get("status", ""),
        bracket=bracket, gcMax=brackets.LIMITS[bracket].max_gc,
        score=score, axes=axes, axesTotal=(f"{score}/20" if score is not None else "—/20"),
        gc=gc_used,
        # ---- redesigned scouting report: hero / brief identity (derived, OVERRIDES refine) ----
        kicker=(f"In the {colors} corner" if colors else (ix.get("archetype", "") or "")),
        corner=(f"Bracket {bracket} · {colors}" if colors else f"Bracket {bracket}"),
        tagline=(d.get("win_line") or {}).get("line", ""),
        colorLine=(f"{colors} · {''.join(pips)}" if colors else "".join(pips)),
        idea=deck_idea(slug),
        vitals=[],  # derived vitals repeated the clock and the hero's GC line (F13); overrides may add
        briefKillsCaption="the lines that win",
        briefKills=_brief_kills(kill_tree, finishers),
        beat=deck_registry.HOW_TO_BEAT.get(slug, []),
        clock=clock,
        gamePlan=game_plan,
        winLine=(d.get("win_line") or {}).get("line", ""),
        finishers=finishers,
        rulings=_rulings(secs),
        composition=composition,
        decklist=dl,
        images=_deck_images(dl),
        art=commander_art(d["commander"]),
        keep=keep,
        mull=dict(strategy=_mull_from_summary(secs) or _mull_strategy(keep)),
        killTree=kill_tree,
    )
    ov = OVERRIDES.get(slug)
    if ov:
        _apply_override(payload, ov)
    _plain_page_clocks(payload)
    return payload


# ====================================================================== WISHLIST
_COST = {"\U0001F7E2": "free", "\U0001F7E1": "small", "\U0001F534": "major"}
_GATE = "\U0001F512"


def _cost_of(cell):
    for emoji, tag in _COST.items():
        if emoji in cell:
            return tag
    return "free"


def _strip_md(s):
    s = re.sub(r"\*\*?|`|~~", "", s)
    return re.sub(r"\s+", " ", s).strip()


def wishlist():
    """Build & Swap Tracker → builds (§1), recommended swaps (§2 table), buys (§3)."""
    text = (ROOT / "Build_And_Swap_Tracker.md").read_text(encoding="utf-8")
    lines = text.splitlines()

    # --- §1 builds ---
    builds = []
    i = 0
    while i < len(lines):
        m = re.match(r"^###\s+1[a-z]\.\s+(.+)", lines[i])
        if m:
            head = m.group(1)
            gate = _GATE in head
            tm = re.search(r"\*(.+?)\*", head)
            theme = _strip_md(tm.group(1)) if tm else ""
            name = _strip_md(re.split(r"\s+[—-]\s+", head)[0])
            clock = gc = ""
            acquire = None
            for j in range(i + 1, min(i + 10, len(lines))):
                ln = lines[j]
                if ln.startswith("### ") or ln.startswith("## "):
                    break
                cm = re.search(r"Clock:\*\*\s*([^·|]+?)\s*(?:·|\||$)", ln)
                if cm:
                    clock = _strip_md(cm.group(1))
                gm = re.search(r"GCs?:\*\*\s*([0-9]/[0-9])", ln)
                if gm:
                    gc = gm.group(1)
                am = re.search(r"(\d+)\s+unowned", ln)
                if am:
                    acquire = int(am.group(1))
            builds.append(dict(name=name, theme=theme, clock=clock, gc=gc,
                               acquire=acquire, cost="major", gate=gate))
        i += 1

    # --- §2 recommended swaps (markdown table) ---
    swaps = []
    in_tbl = False
    for raw in lines:
        if re.match(r"^\|\s*Deck\s*\|\s*Out\b", raw, re.I):
            in_tbl = True
            continue
        if in_tbl:
            if not raw.lstrip().startswith("|"):
                if swaps:
                    in_tbl = False
                continue
            cells = [c.strip() for c in raw.strip().strip("|").split("|")]
            if len(cells) < 6 or set(cells[0]) <= set("-: "):
                continue
            deck_name, change, _src, cost, gate, status = cells[:6]
            applied = "applied" in status.lower() or "✅" in deck_name
            chg = _strip_md(change)
            out_in = re.split(r"\s*[→]\s*", chg, maxsplit=1)  # → if present
            swaps.append(dict(
                deck=_strip_md(deck_name), change=chg,
                out=out_in[0] if len(out_in) > 1 else "",
                into=out_in[1] if len(out_in) > 1 else chg,
                cost=_cost_of(cost), gate=(_GATE in gate or "approval" in gate.lower()),
                applied=applied,
            ))

    # --- §3 cheap unlocks (bullets: "- Card ×N → Deck (~€…)") ---
    buys, in_buys = [], False
    for raw in lines:
        h = re.match(r"^##\s+3\.", raw)
        if h:
            in_buys = True
            continue
        if in_buys:
            if raw.startswith("## "):
                break
            m = re.match(r"^-\s+(.+?)\s+[×x](\d+)\s*→\s*(.+?)\s*(?:\(([^)]*)\))?\s*$",
                         raw.strip())
            if m:
                buys.append(dict(card=_strip_md(m.group(1)), qty="×" + m.group(2),
                                 unlocks=_strip_md(m.group(3)), note=_strip_md(m.group(4) or "")))

    k_free = sum(1 for s in swaps if s["cost"] == "free" and not s["applied"])
    k_small = sum(1 for s in swaps if s["cost"] == "small") + len(buys)
    k_gates = sum(1 for s in swaps if s["gate"]) + sum(1 for b in builds if b["gate"])
    return dict(builds=builds, swaps=swaps, buys=buys,
                counts=dict(free=k_free, small=k_small, builds=len(builds), gates=k_gates))


# ========================================================================== HOME
def home(gauntlet=None, champ=None):
    """Dashboard hub — pure assembler over roster + a gauntlet + championship result.

    `gauntlet` is a compute_gauntlet() dict ({params, rows:[{slug,name,win,...}]});
    `champ` is a compute_championship() dict. Both optional — the page degrades to
    roster-only KPIs when the sim outputs aren't supplied.
    """
    rs = roster()
    clocks = _clocks()
    by_slug = {r["slug"]: r for r in rs}
    tiers = {}
    for r in rs:
        tiers[r["tier"]] = tiers.get(r["tier"], 0) + 1

    g_rows = sorted((gauntlet or {}).get("rows", []), key=lambda x: -x.get("win", 0))
    champion = (champ or {}).get("champion", {})
    runner = ((champ or {}).get("notes", {}) or {}).get("runner_up", {})

    top_score = max((r["score"] for r in rs if r["score"] is not None), default=None)
    best = g_rows[0] if g_rows else None

    champ_name = champion.get("name", "") if champion else ""
    kpis = [
        dict(label="Decks", value=str(len(rs)),
             sub=f"{tiers.get('elite', 0)} Elite · {tiers.get('solid', 0)} Solid"),
        dict(label="Champion", value=(re.sub(r"^The\s+", "", champ_name) or "—"),
             sub="Pod Championship"),
        dict(label="Best vs pod", value=(f"{best['win']*100:.0f}%" if best else "—"),
             sub=(best["name"] if best else "")),
        dict(label="Top score", value=(f"{top_score}/20" if top_score else "—"),
             sub=(lambda n: f"{n} deck{'' if n == 1 else 's'}")(sum(1 for r in rs if r['score'] == top_score))
             if top_score else ""),
    ]

    # clock overlay: top racers by gauntlet win that have a curve (else top-score)
    overlay_slugs = [r["slug"] for r in g_rows[:4]] or [r["slug"] for r in rs[:4]]
    clock_series = []
    for slug in overlay_slugs:
        ck = clocks.get(slug)
        if ck:
            clock_series.append(dict(
                name=ck["name"], grid=ck["grid"], decap=ck["decap"]))

    pod_rows = [dict(name=r.get("name"), pct=round(r.get("win", 0) * 100))
                for r in g_rows[:3]]

    awards = []
    if champion:
        awards.append(dict(label="MVP · Champion", winner=champion.get("name", ""),
                           note="Won the Pod Championship bracket"))
    if best:
        awards.append(dict(label="Bring vs the pod", winner=best["name"],
                           note=f"{best['win']*100:.0f}% to beat the pod"))
    if top_score:
        top_deck = next((r for r in rs if r["score"] == top_score), None)
        if top_deck:
            awards.append(dict(label="Top judges' score", winner=top_deck["name"],
                               note=f"{top_score}/20 Conversion Check"))
    open_deck = next((r for r in rs if r["gc"] == 0), None)
    if open_deck:
        awards.append(dict(label="Open upgrade path", winner=open_deck["name"],
                           note="0 Game Changers — room for "
                                f"{brackets.LIMITS[deck_registry.BRACKET_TARGETS[open_deck['slug']]].max_gc}"))

    return dict(
        kpis=kpis,
        champion=dict(name=champion.get("name", ""), seed=champion.get("seed", 1),
                      note=(f"Pod Championship winner."
                            + (f" Runner-up: {runner.get('name')} (#{runner.get('seed')})."
                               if runner else ""))),
        clockSeries=clock_series,
        roster=[dict(name=r["name"], commander=r["commander"], score=r["score"],
                     slug=r["slug"], decap=r["decap"], table=r["table"], tier=r["tier"])
                for r in rs[:6]],
        pod=pod_rows, awards=awards,
    )


# ============================================================================ CLI
if __name__ == "__main__":
    args = sys.argv[1:]
    if args and args[0] == "deck":
        print(json.dumps(deck(args[1]), indent=2, ensure_ascii=False))
    elif args and args[0] in ("roster", "wishlist", "collection", "home"):
        print(json.dumps(globals()[args[0]](), indent=2, ensure_ascii=False)[:4000])
    else:
        r = roster()
        print(f"roster: {len(r)} decks; top = {r[0]['name']} ({r[0]['score']}/20, "
              f"GC {r[0]['gc']}, clock {r[0]['decap']}/{r[0]['table']})")
        w = wishlist()
        print(f"wishlist: {len(w['builds'])} builds, {len(w['swaps'])} swaps, "
              f"{len(w['buys'])} buys; counts={w['counts']}")
        c = collection()
        print(f"collection: {c['count']} cards; colors={c['facets']['color']}")

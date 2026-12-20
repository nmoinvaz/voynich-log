"""Shared loaders for the T04x+ tasks. Call setup(repo, dl) first.

lines(): list of dicts {page, line, lang (A/B/None), words (strings of EVA)} for ZL paragraph lines.
timm(): Timm generator words.  bible(name): words of a Bible text as strings (first 60k words).
pages(units, size): split a flat list into fixed-size pseudo-pages for shuffles.
"""
import random
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import datatypes_screen as ds  # noqa: E402
import repeat_screen as rs  # noqa: E402
import slot_types as st  # noqa: E402
import song_check as sc  # noqa: E402

REPO = None
LANGS5 = ["Latin", "Italian", "German", "Finnish", "Vietnamese"]


def setup(repo, dl):
    global REPO
    REPO = Path(repo); ds.DL = Path(dl); rs.BIBLES = Path(dl) / "bible"; rs.REPO = REPO


def lines():
    lang, out = {}, []
    for raw in open(REPO / "voynich_20261028/data/ZL3b-n.txt", encoding="utf-8"):
        h = re.match(r"<(f\d+[rv]\d?)>\s.*\$L=([AB])", raw)
        if h:
            lang[h[1]] = h[2]; continue
        m = re.match(r"<(f\d+[rv]\d?)\.(\d+),[@+*=~&]?P\w?>\s*(.*)", raw)
        if not m:
            continue
        t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", m[3]).replace("<->", ".")
        t = re.sub(r"\{([^}]*)\}", r"\1", re.sub(r"<[^>]*>", "", t)).replace(",", ".")  # keep ligature glyphs
        words = [w for w in t.split(".") if re.fullmatch(r"[a-z]+", w)]
        if words:
            out.append({"page": m[1], "line": int(m[2]), "lang": lang.get(m[1]), "words": words})
    return out


def voynich(L):
    return [w for r in lines() if r["lang"] == L for w in r["words"]]


def voynich_pages(L):
    pg = {}
    for r in lines():
        if r["lang"] == L:
            pg.setdefault(r["page"], []).extend(r["words"])
    return list(pg.values())


def timm():
    return ["".join(sc.TOK.findall(w)) for l in open(REPO / "voynich_phase6/data/timm_generated_text.txt")
            if not l.startswith("#") for w in l.split()]


def bible(name, norm="NFC"):
    return ["".join(w) for w in st.bible(name, norm)]


def pages(units, size=300):
    return [units[i:i + size] for i in range(0, len(units), size)]


def shuffle_within(pgs, seed):
    rnd = random.Random(seed)
    return [rnd.sample(p, len(p)) for p in pgs]


def glyphs(w):
    return sc.TOK.findall(w)

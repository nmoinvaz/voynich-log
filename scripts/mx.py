"""Shared chant loaders and structure measures for the music tasks (T095+). Call setup(repo, dl) first.

Volpiano (Cantus): pitches 9 a-s without i, low to high; upper case = liquescent (folded to lower).
'-' between neumes, '--' between syllables, '---' between words; 3/4/5 barlines, 7 staff-line
break in the manuscript, 77 page break, 6 missing music, 1 clef. i/I/w/x/y/z are accidentals (dropped).

A text here is a list of pages; a page is a list of (brk, unit), unit a tuple of symbols and brk
the strongest mark before it: '' none, 'bar', 'sys' (staff line), 'line' (Voynich or cut line),
'page', 'gap'.
"""
import csv
import json
import math
import random
import re
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import vx  # noqa: E402

PITCHES = "9abcdefghjklmnopqrs"
PIDX = {p: i for i, p in enumerate(PITCHES)}
RANK = {"": 0, "bar": 1, "line": 2, "sys": 2, "page": 3, "gap": 4}
DL = None
CACHE = Path(__file__).resolve().parent.parent / "results" / "mx_chants.json"


def setup(repo, dl):
    global DL
    DL = Path(dl); vx.setup(repo, dl)


def folio_key(f):
    m = re.match(r"(\d+)([rv]?)", f or "")
    return (int(m[1]), m[2]) if m else (10**9, "")


def load():
    """Chants with Volpiano, in source order, with century and provenance ids."""
    if CACHE.exists():
        return json.loads(CACHE.read_text())
    csv.field_size_limit(10**8)
    src = {r["id"]: (r["century_id"], r["provenance_id"])
           for r in csv.DictReader(open(DL / "cantus/csv/source.csv", encoding="utf-8"))}
    rows = []
    for r in csv.DictReader(open(DL / "cantus/csv/chant.csv", encoding="utf-8")):
        if not r["volpiano"]:
            continue
        c, p = src.get(r["source_id"], ("", ""))
        try:
            seq = float(r["sequence"])
        except ValueError:
            seq = 1e9
        rows.append({"id": r["id"], "source": r["source_id"], "folio": r["folio"], "seq": seq,
                     "genre": r["genre_id"], "century": c, "prov": p, "text": r["full_text"],
                     "v": r["volpiano"]})
    rows.sort(key=lambda r: (r["source"], folio_key(r["folio"]), r["seq"]))
    CACHE.parent.mkdir(exist_ok=True); CACHE.write_text(json.dumps(rows))
    return rows


def parse(v):
    """List of (brk, word); word = list of syllables, syllable = list of neumes (pitch strings)."""
    v = re.sub(r"^1", "", v)
    v = v.replace("77", " P ").replace("7", " S ")
    v = re.sub(r"[345]", " B ", v).replace("6", " G ")
    v = re.sub(r"[iIwxyzWXYZ0128]", "", v)
    out, brk, word, syl, neu = [], "", [], [], ""

    def close(level):
        nonlocal word, syl, neu
        if neu:
            syl.append(neu.lower()); neu = ""
        if level >= 2 and syl:
            word.append(syl); syl = []
        if level >= 3 and word:
            out.append((pending[0], word)); word = []; pending[0] = ""

    pending = [""]
    for tok in re.findall(r" [PSBG] |[9a-sA-S]+|-+", v):
        if tok.startswith(" "):
            close(3)
            b = {"P": "page", "S": "sys", "B": "bar", "G": "gap"}[tok.strip()]
            if RANK[b] > RANK[pending[0]]:
                pending[0] = b
        elif tok[0] == "-":
            close(min(len(tok), 3))
        else:
            neu += tok
    close(3)
    return out


def notes(word):
    return [n for syl in word for neu in syl for n in neu]


def chant_text(rows, level="word", coding="pitch", clip=4):
    """Pages (one per chant) of (brk, unit). level: word, syllable, neume. coding: pitch or interval
    (signed step from the previous note in the chant, clipped to +-clip; the chant's first note and
    the first note after a gap have no interval and are dropped)."""
    pages = []
    for r in rows:
        toks = parse(r["v"]); page = []; prev = None
        for brk, word in toks:
            if brk == "gap":
                prev = None
            units = ([[n for neu in syl for n in neu] for syl in word] if level == "syllable" else
                     [list(neu) for syl in word for neu in syl] if level == "neume" else [notes(word)])
            for k, u in enumerate(units):
                if coding == "interval":
                    iv = []
                    for n in u:
                        if prev is not None:
                            d = max(-clip, min(clip, PIDX[n] - PIDX[prev]))
                            iv.append(f"{d:+d}" if d else "0")
                        prev = n
                    u = iv
                if u:
                    page.append((brk if k == 0 else "", tuple(u)))
        if page:
            pages.append(page)
    return pages


def sample(rows, words=30000, seed=1, genres=None):
    """Random chants (fixed seed) until about `words` sung words."""
    pool = [r for r in rows if genres is None or r["genre"] in genres]
    random.Random(seed).shuffle(pool); out, n = [], 0
    for r in pool:
        k = sum(1 for _ in re.finditer(r"-{3,}", r["v"]))
        if k < 8:
            continue
        out.append(r); n += k
        if n >= words:
            break
    return out


def voynich_text(L):
    pages, last = [], None
    for r in vx.lines():
        if r["lang"] != L:
            continue
        if r["page"] != last:
            pages.append([]); last = r["page"]; first = "page"
        else:
            first = "line"
        for k, w in enumerate(r["words"]):
            pages[-1].append((first if k == 0 else "", tuple(vx.glyphs(w))))
        pages[-1][-len(r["words"])] = ("" if len(pages[-1]) == len(r["words"]) else "line",
                                       pages[-1][-len(r["words"])][1])
    return pages


def cut_text(words, line=8, page=30, unit=tuple):
    """Flat words into pages of `page` lines of `line` words."""
    pages = []
    for i in range(0, len(words), line * page):
        chunk = words[i:i + line * page]
        pages.append([("line" if k % line == 0 and k else "", unit(w)) for k, w in enumerate(chunk)])
    return pages


def timm_text():
    return cut_text(vx.timm(), unit=lambda w: tuple(vx.glyphs(w)))


def lang_text(name, n=30000):
    return cut_text(vx.bible(name)[:n])


def flat(pages):
    return [[u for _, u in p] for p in pages]


def lines(pages, breaks=("bar", "sys", "line", "page", "gap")):
    out = []
    for p in pages:
        cur = []
        for b, u in p:
            if b in breaks and cur:
                out.append(cur); cur = []
            cur.append(u)
        if cur:
            out.append(cur)
    return out


def mi(pairs):
    n = len(pairs); a = Counter(x for x, _ in pairs); b = Counter(y for _, y in pairs); ab = Counter(pairs)
    return sum(c / n * math.log2(c * n / (a[x] * b[y])) for (x, y), c in ab.items())


def shuffle_within(pgs, seed):
    rnd = random.Random(seed)
    return [rnd.sample(p, len(p)) for p in pgs]


def coupling(fl, reps=5):
    """Edge MI (last symbol of a unit, first of the next) minus the mean over within-page shuffles."""
    def pairs(ps): return [(p[i][-1], p[i + 1][0]) for p in ps for i in range(len(p) - 1)]
    real = mi(pairs(fl)); sh = sum(mi(pairs(shuffle_within(fl, s))) for s in range(reps)) / reps
    return real, real - sh


def within_mi(fl):
    return mi([(x, y) for p in fl for w in p for x, y in zip(w, w[1:])])


def pair_excess(pairs, reps=5):
    """MI of the pairs minus MI with the second members shuffled among themselves."""
    ends = [a for a, _ in pairs]; base = 0
    for s in range(reps):
        st = [b for _, b in pairs]; random.Random(s).shuffle(st); base += mi(list(zip(ends, st)))
    return mi(pairs) - base / reps


def retention(pages, kind, seed=1):
    """Edge excess across breaks of `kind` (a set) over excess at no break, equal-size samples."""
    wi, ac = [], []
    for p in pages:
        for (b0, u0), (b1, u1) in zip(p, p[1:]):
            (ac if b1 in kind else wi if b1 == "" else []).append((u0[-1], u1[0]))
    if len(ac) < 200:
        return None, len(ac)
    sub = random.Random(seed).sample(wi, min(len(ac), len(wi)))
    return pair_excess(ac) / pair_excess(sub), len(ac)

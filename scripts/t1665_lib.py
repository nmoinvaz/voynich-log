"""T1665: loader, turn units and the T404 page null for repeats of a line's last word across the turn."""
import collections
import json
import math
import os
import random
import re
import sys
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent
DL = Path(os.environ.get("T1665_DL", "~/Source/voynich-log/dl")).expanduser()
OUT = SCRIPTS.parent / "results" / "t1665"
TRANSCRIPTIONS = {"ZL3b": "ZL3b-n.txt", "IT2a": "IT2a-n.txt"}
SEED, DRAWS = 1665, 10000
GLYPH = re.compile(r"cth|ckh|cph|cfh|ch|sh|[a-z]")


def lines(path):
    """Paragraph lines as (language, page, words, locus, para_start, para_end); unreadable words are None."""
    lang, out = {}, []
    for raw in open(path, encoding="utf-8"):
        h = re.match(r"<(f\d+[rv]\d?)>\s.*\$L=([AB])", raw)
        if h:
            lang[h[1]] = h[2]
            continue
        m = re.match(r"<(f\d+[rv]\d?)\.(\d+),([@+*=~&]?)P\w?>\s*(.*)", raw)
        if not m or not lang.get(m[1]):
            continue
        t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", m[4]).replace("<->", ".").replace("<~>", ".")
        start, end = "<%>" in t or m[3] == "@", "<$>" in t
        t = re.sub(r"\{([^}]*)\}", r"\1", re.sub(r"<[^>]*>", "", t)).replace(",", ".")
        ws = [x if re.fullmatch(r"[a-z]+", x) else None for x in (y.strip() for y in t.split(".")) if x]
        out.append((lang[m[1]], m[1], ws, f"{m[1]}.{m[2]}", start, end))
    return out


def turns(L):
    return [i for i in range(len(L) - 1)
            if L[i][1] == L[i + 1][1] and not L[i][5] and not L[i + 1][4]
            and L[i][2] and L[i + 1][2] and L[i][2][-1] and L[i + 1][2][0]]


def firsts(L):
    """Page -> indices of the lines whose first word is in the null pool."""
    out = collections.defaultdict(list)
    for i, (_, pg, ws, _, st, _) in enumerate(L):
        if not st and ws and ws[0]:
            out[pg].append(i)
    return out


def near(a, b):
    x, y = GLYPH.findall(a), GLYPH.findall(b)
    return len(x) == len(y) and sum(p != q for p, q in zip(x, y)) == 1


def null_probs(L, T, match):
    pool = firsts(L)
    words = {pg: collections.Counter(L[i][2][0] for i in idx) for pg, idx in pool.items()}
    out = []
    for i in T:
        pg, a, b = L[i][1], L[i][2][-1], L[i + 1][2][0]
        n = len(pool[pg])
        if n == 1:
            out.append(float(match(a, b)))
        else:
            k = sum(c for w, c in words[pg].items() if match(a, w))
            out.append((k - match(a, b)) / (n - 1))
    return out


def test(L, T, match=str.__eq__):
    """Observed count, null mean, ratio, one-sided p from the draws and the exact tail."""
    ps = null_probs(L, T, match)
    o = sum(bool(match(L[i][2][-1], L[i + 1][2][0])) for i in T)
    e = math.fsum(ps)
    cap = max(int(e + 10 * math.sqrt(e)) + 20, o + 1)
    dist = [1.0] + [0.0] * cap
    top = 0
    for p in ps:
        if not p:
            continue
        top = min(top + 1, cap)
        if top == cap:
            dist[cap] += dist[cap - 1] * p
        for k in range(min(top, cap - 1), 0, -1):
            dist[k] = dist[k] * (1 - p) + dist[k - 1] * p
        dist[0] *= 1 - p
    draws = random.Random(SEED).choices(range(cap + 1), weights=dist, k=DRAWS)
    hits = sum(d >= o for d in draws)
    return {"turns": len(T), "O": o, "E": e, "OE": o / e if e else None,
            "p": (hits + 1) / (DRAWS + 1), "p_exact": math.fsum(dist[o:])}


def copy_lines(L):
    return [(lg, pg, list(ws), loc, st, en) for lg, pg, ws, loc, st, en in L]


def plant(L, T, r, rate=0.01):
    """Replace the next line's first word with the last word in a share of turns."""
    out = copy_lines(L)
    for i in sorted(r.sample(T, round(rate * len(T)))):
        out[i + 1][2][0] = out[i][2][-1]
    return out


def shuffled_firsts(L, r):
    out = copy_lines(L)
    for idx in firsts(L).values():
        words = [L[i][2][0] for i in idx]
        r.shuffle(words)
        for i, w in zip(idx, words):
            out[i][2][0] = w
    return out


def latin_words():
    """T404's Latin and pour, imported from the earlier scripts, which read their paths from argv."""
    sys.path.insert(0, str(SCRIPTS))
    saved, sys.argv = sys.argv, ["t1665", str(SCRIPTS.parent), str(DL / "bible"), os.devnull, str(DL)]
    from t227_228 import bible_u
    from t231_naibbe_hybrid import clean
    from t356_vertical_word import pour
    sys.argv = saved
    return [w for w in (clean(x) for x in bible_u(DL / "bible", "Latin")) if w], pour


def poured(L, words, pour):
    return [(lg, pg, ["".join(n) if o else None for o, n in zip(L[i][2], ws)], loc, st, en)
            for i, (lg, pg, ws, loc, st, en) in enumerate(pour(L, words))]


def dump(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=1, sort_keys=True) + "\n", encoding="utf-8")

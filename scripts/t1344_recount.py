"""T1344: recount of T689 (items 1 and 3 by hand). Plan: results/t1344/plan.md.

Usage: t1344_recount.py OUTDIR [PHASE ...]   phases: counts cells draws loqo se
"""
import json
import math
import random
import re
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path

DL = Path("~/Source/voynich-log/dl/ivtff").expanduser()
READINGS = ("ZL3b", "IT2a")
CELLS = (("1", "A"), ("2", "B"), ("3", "B"), ("5", "B"), ("3", "A"))
SCORED = CELLS[:3]
GLYPH = re.compile(r"cth|ckh|cph|cfh|ch|sh|[a-z]")
FLOOR, DRAWS, RESEEDS = 4000, 20, range(101, 121)
GRID = [(a, b) for a in range(3) for b in range(3)]


def load(reading):
    head, pages = {}, []
    for raw in open(DL / f"{reading}-n.txt", encoding="utf-8"):
        h = re.match(r"<(f\d+[rv]\d?)>\s*<!(.*)>", raw)
        if h:
            head[h[1]] = dict(re.findall(r"\$(\w)=(\w+)", h[2]))
            continue
        m = re.match(r"<(f\d+[rv]\d?)\.(\d+),([@+*=~&]?)P\w?>\s*(.*)", raw)
        if not m:
            continue
        t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", m[4]).replace("<->", ".")
        start = "<%>" in t or m[3] == "@"
        t = re.sub(r"\{([^}]*)\}", r"\1", re.sub(r"<[^>]*>", "", t)).replace(",", ".")
        words = [tuple(GLYPH.findall(x)) for x in t.split(".") if re.fullmatch(r"[a-z]+", x)]
        if not words:
            continue
        if not pages or pages[-1]["page"] != m[1]:
            v = head.get(m[1], {})
            pages.append(dict(page=m[1], hand=v.get("H"), lang=v.get("L"), quire=v.get("Q"), paras=[]))
            start = True
        if start:
            pages[-1]["paras"].append([])
        pages[-1]["paras"][-1].append(words)
    return pages


def lines(pages):
    return [ln for pg in pages for para in pg["paras"] for ln in para]


def nwords(pages):
    return sum(map(len, lines(pages)))


def adjacent(pages):
    return [(a, b) for ln in lines(pages) for a, b in zip(ln, ln[1:])]


def cell(pages, hand, lang):
    return [p for p in pages if p["hand"] == hand and p["lang"] == lang]


def mi(pairs):
    n = len(pairs)
    a, b, ab = Counter(x for x, _ in pairs), Counter(y for _, y in pairs), Counter(pairs)
    return sum(c / n * math.log2(c * n / (a[x] * b[y])) for (x, y), c in ab.items())


def excess(pairs, reps, offset=0):
    first = [a for a, _ in pairs]
    base = 0
    for s in range(reps):
        second = [b for _, b in pairs]
        random.Random(offset + s).shuffle(second)
        base += mi(list(zip(first, second)))
    return mi(pairs) - base / reps


def t219(pairs, seed=2, offset=0):
    rnd = random.Random(seed)
    n = min(4000, len(pairs))
    base = first = both = 0
    for _ in range(10):
        s = rnd.sample(pairs, n)
        base += excess(s, 5, offset)
        first += excess([(a[1:] or ("-",), b[1:] or ("-",)) for a, b in s], 5, offset)
        both += excess([(a[1:-1] or ("-",), b[1:-1] or ("-",)) for a, b in s], 5, offset)
    return both / base - first / base


def near(a, b):
    if a == b:
        return True
    if abs(len(a) - len(b)) > 1:
        return False
    if len(a) == len(b):
        return sum(x != y for x, y in zip(a, b)) == 1
    s, l = (a, b) if len(a) < len(b) else (b, a)
    return any(l[:i] + l[i + 1:] == s for i in range(len(l)))


def grid(pairs, offset=0):
    keep = [(x, y) for x, y in pairs if not near(x, y)]

    def cut(w, a, b):
        return (w[a:len(w) - b] if b else w[a:]) or ("-",)

    g = {(a, b): excess([(cut(x, a, b), cut(y, a, b)) for x, y in keep], 3, offset) for a, b in GRID}
    best = max(g, key=g.get)
    return best, g[best]


def item1(pages):
    pairs = adjacent(pages)
    gain = t219(pairs)
    (a, b), bits = grid(pairs)
    return dict(gain=gain, a=a, b=b, bits=bits, pos=gain >= .30 and a >= 1 and b >= 1)


def cmi(rows):
    by = defaultdict(list)
    for x, y, z in rows:
        by[z].append((x, y))
    n, s = len(rows), 0.0
    for v in by.values():
        s += len(v) / n * mi(v)
    return s


def item3(pages, seed=3, which=2):
    pairs = []  # (first word, second word, paragraph, place of second)
    pi = 0
    for pg in pages:
        for para in pg["paras"]:
            for ln in para:
                n = len(ln)
                for k in range(n - 1):
                    place = "last" if k + 1 == n - 1 else "second" if k == 0 else "mid"
                    pairs.append((ln[k], ln[k + 1], pi, place))
            pi += 1
    pairs = [p for p in pairs if len(p[1]) >= 2]
    rnd = random.Random(seed)
    out = []
    for given_rest in (True, False)[:which]:
        end = [p[0][-1] for p in pairs]
        part = [p[1][0] if given_rest else p[1][1:] for p in pairs]
        held = [p[1][1:] if given_rest else p[1][0] for p in pairs]
        groups = defaultdict(list)
        for i, p in enumerate(pairs):
            groups[(p[2], p[3], held[i])].append(i)
        obs = cmi(list(zip(end, part, held)))
        null = []
        for _ in range(100):
            new = part[:]
            for idx in groups.values():
                v = [part[i] for i in idx]
                rnd.shuffle(v)
                for i, x in zip(idx, v):
                    new[i] = x
            null.append(cmi(list(zip(end, new, held))))
        out.append((obs - statistics.mean(null)) / (statistics.pstdev(null) or 1e-9))
    res = dict(z=out[0])
    if which == 2:
        res.update(rz=out[1], pos=out[0] >= 3 and out[0] > out[1])
    return res


def phase_counts(data):
    out = {}
    for r, pages in data.items():
        for h, l in CELLS:
            c = cell(pages, h, l)
            out[f"{r} {h}/{l}"] = dict(pages=len(c), words=nwords(c), lines=len(lines(c)), pairs=len(adjacent(c)),
                                       quires=sorted({p["quire"] for p in c}))
        none = [p for p in pages if p["hand"] is None]
        out[f"{r} nohand"] = dict(pages=[p["page"] for p in none], words=nwords(none), lines=len(lines(none)),
                                  lang=[p["lang"] for p in none])
    return out


def phase_cells(data):
    out = {}
    for r, pages in data.items():
        for h, l in CELLS:
            c = cell(pages, h, l)
            out[f"{r} {h}/{l}"] = dict(item1=item1(c), item3=item3(c))
            print(r, h, l, out[f"{r} {h}/{l}"], flush=True)
        for l in "AB":
            c = [p for p in pages if p["lang"] == l]
            out[f"{r} pooled/{l}"] = dict(item1=item1(c), item3=item3(c))
    return out


def phase_draws(data):
    out = {}
    for r, pages in data.items():
        for h, l in SCORED:
            target = nwords(cell(pages, h, l))
            pool = [i for i, p in enumerate(pages) if p["lang"] == l and p["hand"] is not None]
            rnd, res = random.Random(689), []
            for _ in range(DRAWS):
                order = pool[:]
                rnd.shuffle(order)
                chosen, words = [], 0
                for i in order:
                    if words >= target:
                        break
                    chosen.append(i)
                    words += nwords([pages[i]])
                d = [pages[i] for i in sorted(chosen)]
                res.append(dict(words=words, item1=item1(d), item3=item3(d)))
                print(r, h, l, len(res), res[-1]["item1"]["gain"], res[-1]["item3"]["z"], flush=True)
            out[f"{r} {h}/{l}"] = res
    return out


def phase_loqo(data):
    out = {}
    for r, pages in data.items():
        for h, l in SCORED:
            c = cell(pages, h, l)
            for q in sorted({p["quire"] for p in c}):
                rest = [p for p in c if p["quire"] != q]
                out[f"{r} {h}/{l} {q}"] = dict(pages=len(c) - len(rest), item1=item1(rest), item3=item3(rest))
                print(r, h, l, q, out[f"{r} {h}/{l} {q}"], flush=True)
    return out


def phase_se(data):
    out = {}
    for r, pages in data.items():
        for h, l in SCORED:
            c = cell(pages, h, l)
            pairs = adjacent(c)
            v = dict(gain=[t219(pairs, s, 1000 * s) for s in RESEEDS], bits=[grid(pairs, 1000 * s)[1] for s in RESEEDS],
                     z=[item3(c, s, 1)["z"] for s in RESEEDS], rz=[item3(c, s)["rz"] for s in RESEEDS])
            out[f"{r} {h}/{l}"] = {k: statistics.stdev(x) for k, x in v.items()}
            print(r, h, l, out[f"{r} {h}/{l}"], flush=True)
    return out


PHASES = dict(counts=phase_counts, cells=phase_cells, draws=phase_draws, loqo=phase_loqo, se=phase_se)

if __name__ == "__main__":
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    data = {r: load(r) for r in READINGS}
    for name in sys.argv[2:] or PHASES:
        (out / f"{name}.json").write_text(json.dumps(PHASES[name](data), indent=1, sort_keys=True) + "\n")
        print("done", name, flush=True)

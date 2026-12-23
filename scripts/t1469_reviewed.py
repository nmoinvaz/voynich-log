#!/usr/bin/env python3
"""Recount of T419b under the reviewed code's conventions, with own code and own draws.
Each draw-based figure is the target's procedure repeated over independent seeds.
Usage: t1469_reviewed.py DL RESEARCH"""
import html
import math
import random
import re
import sys
import unicodedata
from collections import Counter

DL, RESEARCH = sys.argv[1], sys.argv[2]
SEEDS = 10
UNIT = re.compile(r"cth|ckh|cph|cfh|ch|sh|[a-z]")
CLOSE = re.compile(r"([ao]?i*[nrlmsg]|y)$")
VOWELS = set("aeiouy")
LOG2 = [0.0] + [x * math.log2(x) for x in range(1, 120000)]


def zl_lines(path):
    """(language, page, words) per paragraph line."""
    lang, out = {}, []
    for raw in open(path, encoding="utf-8"):
        head = re.match(r"<(f\d+[rv]\d?)>\s.*\$L=([AB])", raw)
        if head:
            lang[head[1]] = head[2]
            continue
        m = re.match(r"<(f\d+[rv]\d?)\.(\d+),([@+*=~&]?)P\w?>\s*(.*)", raw)
        if not m or m[1] not in lang:
            continue
        text = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", m[4]).replace("<->", ".")
        text = re.sub(r"\{([^}]*)\}", r"\1", re.sub(r"<[^>]*>", "", text)).replace(",", ".")
        words = [w for w in text.split(".") if re.fullmatch("[a-z]+", w)]
        if words:
            out.append((lang[m[1]], m[1], [UNIT.findall(w) for w in words]))
    return out


def bible(name):
    xml = open(f"{DL}/bible/{name}.xml", encoding="utf-8").read()
    for seg in re.findall(r"""<seg id=['"]b\.\w+\.\d+\.\d+['"][^>]*>(.*?)</seg>""", xml, re.S):
        for w in re.findall(r"[^\W\d_]+", html.unescape(seg).lower()):
            letters = [c for c in unicodedata.normalize("NFD", w) if unicodedata.category(c).startswith("L")]
            if letters:
                yield letters


def pour(layout, words):
    return [(lg, page, [next(words) for _ in slots]) for lg, page, slots in layout]


def pseudo(words):
    return [("B", f"p{i // 300}", words[i:i + 10]) for i in range(0, len(words), 10)]


def split_voynich(word):
    s = "".join(word)
    m = CLOSE.search(s)
    return (s[:m.start()], m[1]) if m else (s, "-")


def split_natural(word):
    i = len(word)
    while i and word[i - 1] not in VOWELS:
        i -= 1
    if not i:
        return "".join(word), "-"
    while i and word[i - 1] in VOWELS:
        i -= 1
    return "".join(word[:i]), "".join(word[i:])


def tokens(lines, split):
    """(page, body, closer, next word's first unit, previous word's last unit)."""
    out = []
    for _, page, words in lines:
        for k, word in enumerate(words):
            body, closer = split(word)
            out.append((page, body, closer,
                        words[k + 1][0] if k + 1 < len(words) else "|",
                        words[k - 1][-1] if k else "|"))
    count = Counter(t[1] for t in out)
    return [t for t in out if count[t[1]] >= 20]


def entropy(counts, n):
    return math.log2(n) - sum(LOG2[c] for c in counts) / n


def mi(xs, ys):
    n = len(xs)
    return (entropy(Counter(xs).values(), n) + entropy(Counter(ys).values(), n)
            - entropy(Counter(zip(xs, ys)).values(), n))


def shuffled(values, strata, rng):
    by = {}
    for i, s in enumerate(strata):
        by.setdefault(s, []).append(i)
    out = list(values)
    for idx in by.values():
        part = [values[i] for i in idx]
        rng.shuffle(part)
        for i, v in zip(idx, part):
            out[i] = v
    return out


def kmeans(bodies, closers, k, rng, restarts):
    """Best I(class; closer) over KL k-means restarts, with the class of each token."""
    cl = {c: i for i, c in enumerate(sorted(set(closers)))}
    size = len(cl)
    rows = {}
    for b, c in zip(bodies, closers):
        row = rows.setdefault(b, {})
        row[cl[c]] = row.get(cl[c], 0) + 1
    names = list(rows)
    items = [list(rows[b].items()) for b in names]
    total = len(closers)
    h_closer = entropy(Counter(closers).values(), total)
    best = (-1.0, None)
    for _ in range(restarts):
        assign = [rng.randrange(k) for _ in names]
        for _ in range(50):
            q = [[0] * size for _ in range(k)]
            for row, j in zip(items, assign):
                qj = q[j]
                for c, v in row:
                    qj[c] += v
            lq = []
            for qj in q:
                n = sum(qj) + .01 * size
                lq.append([math.log((x + .01) / n) for x in qj])
            new = []
            for row in items:
                top, pick = None, 0
                for j in range(k):
                    lj = lq[j]
                    s = 0.0
                    for c, v in row:
                        s += v * lj[c]
                    if top is None or s > top:
                        top, pick = s, j
                new.append(pick)
            if new == assign:
                break
            assign = new
        q = [[0] * size for _ in range(k)]
        for row, j in zip(items, assign):
            for c, v in row:
                q[j][c] += v
        info = (entropy([x for x in map(sum, q) if x], total) + h_closer
                - entropy([x for qj in q for x in qj if x], total))
        if info > best[0]:
            best = (info, assign)
    of = dict(zip(names, best[1]))
    return best[0], [of[b] for b in bodies]


def breadth(bodies, closers, m=20):
    rows = {}
    for b, c in zip(bodies, closers):
        rows.setdefault(b, Counter())[c] += 1
    vals = []
    for row in rows.values():
        n = sum(row.values())
        whole = math.lgamma(n + 1) - math.lgamma(n - m + 1)
        vals.append(sum(1 - (math.exp(math.lgamma(n - v + 1) - math.lgamma(n - v - m + 1) - whole)
                             if n - v >= m else 0) for v in row.values()))
    return sum(vals) / len(vals)


def cmi(closers, xs, bodies):
    n = len(closers)
    return (entropy(Counter(zip(bodies, closers)).values(), n)
            + entropy(Counter(zip(bodies, xs)).values(), n)
            - entropy(Counter(zip(bodies, xs, closers)).values(), n)
            - entropy(Counter(bodies).values(), n))


def measure(toks, rng, ks=(3,), cond=False):
    pages = [t[0] for t in toks]
    bodies = [t[1] for t in toks]
    closers = [t[2] for t in toks]
    h = entropy(Counter(closers).values(), len(toks))
    null = [mi(shuffled(closers, pages, rng), bodies) for _ in range(50)]
    excess = mi(closers, bodies) - sum(null) / len(null)
    out = {"tokens": len(toks), "bodies": len(set(bodies)), "closers": len(set(closers)),
           "H": h, "R": excess / h}
    for k in ks:
        info = kmeans(bodies, closers, k, rng, 20)[0]
        base = [kmeans(bodies, shuffled(closers, pages, rng), k, rng, 5)[0] for _ in range(10)]
        out[f"Q{k}"] = (info - sum(base) / len(base)) / excess
    out["breadth"] = breadth(bodies, closers) / breadth(bodies, shuffled(closers, pages, rng))
    if cond:
        both = list(zip(bodies, pages))
        for name, col, strata in (("next", 3, both), ("prev", 4, both), ("page", 0, bodies)):
            xs = [t[col] for t in toks]
            seen = cmi(closers, xs, bodies)
            nl = [cmi(shuffled(closers, strata, rng), xs, bodies) for _ in range(40)]
            mean = sum(nl) / len(nl)
            sd = math.sqrt(sum((v - mean) ** 2 for v in nl) / len(nl))
            out[f"{name}_bits"] = seen - mean
            out[f"{name}_z"] = (seen - mean) / (sd or 1e-9)
    return out


def miller_madow(xs, ys):
    return mi(xs, ys) - (len(set(zip(xs, ys))) - len(set(xs)) - len(set(ys)) + 1) / (
        2 * len(xs) * math.log(2))


def explore(toks, rng, edge):
    """T419b2: Miller-Madow R and class share, and the share carried by the body's last glyph."""
    pages = [t[0] for t in toks]
    bodies = [t[1] for t in toks]
    closers = [t[2] for t in toks]
    h = entropy(Counter(closers).values(), len(toks))
    null = [shuffled(closers, pages, rng) for _ in range(30)]
    excess = mi(closers, bodies) - sum(mi(x, bodies) for x in null) / 30
    classes = kmeans(bodies, closers, 3, rng, 20)[1]
    last = [edge(b) for b in bodies]
    return {"R_mm": miller_madow(closers, bodies) / h,
            "Q3_mm": miller_madow(classes, closers) / miller_madow(bodies, closers),
            "last_share": (mi(closers, last) - sum(mi(x, last) for x in null) / 30) / excess}


def plant_free(toks, rng, share):
    moved = shuffled([t[2] for t in toks], [t[0] for t in toks], rng)
    return [t[:2] + (moved[i] if rng.random() < share else t[2],) + t[3:] for i, t in enumerate(toks)]


def plant_class(toks, rng):
    bodies = sorted({t[1] for t in toks})
    rng.shuffle(bodies)
    group = {b: i % 3 for i, b in enumerate(bodies)}
    count = Counter(t[2] for t in toks)
    pools, mass = [[], [], []], [0, 0, 0]
    for c, v in count.most_common():
        j = mass.index(min(mass))
        pools[j] += [c] * v
        mass[j] += v
    return [t[:2] + (rng.choice(pools[group[t[1]]]),) + t[3:] for t in toks]


def plant_none(toks, rng):
    count = Counter(t[2] for t in toks)
    types = sorted(count)
    pool = [c for c in types for _ in range(count[c])]
    maps = {}
    for b in sorted({t[1] for t in toks}):
        to = types[:]
        rng.shuffle(to)
        maps[b] = dict(zip(types, to))
    return [t[:2] + (maps[t[1]][rng.choice(pool)],) + t[3:] for t in toks]


def emit(row, runs):
    for name in runs[0]:
        xs = [r[name] for r in runs]
        mean = sum(xs) / len(xs)
        sd = math.sqrt(sum((x - mean) ** 2 for x in xs) / (len(xs) - 1))
        print(f"{row}\t{name}\t{mean:.6f}\t{sd:.6f}\t{min(xs):.6f}\t{max(xs):.6f}", flush=True)


def main():
    zl = zl_lines(f"{DL}/ivtff/ZL3b-n.txt")
    it = zl_lines(f"{DL}/ivtff/IT2a-n.txt")
    words = {name: list(bible(name)) for name in ("Latin", "Italian", "German")}
    timm = [UNIT.findall(w)
            for line in open(f"{RESEARCH}/voynich_phase6/data/timm_generated_text.txt", encoding="utf-8")
            if not line.startswith("#") for w in line.split() if w.isalpha()]
    naibbe = [UNIT.findall(w) for w in open(
        f"{RESEARCH}/voynich_20261028/controls/generated/naibbe_ciphertext.txt",
        encoding="utf-8").read().split() if w.isalpha()]
    sets = {}
    for lay in "AB":
        zl_lay = [x for x in zl if x[0] == lay]
        for name in words:
            sets[f"{name} {lay}"] = (pour(zl_lay, iter(words[name])), split_natural,
                                     lambda b: b[-1:])
        for tag, src in (("ZL", zl), ("IT", it)):
            sets[f"Voynich {tag} {lay}"] = ([x for x in src if x[0] == lay], split_voynich,
                                            lambda b: (UNIT.findall(b) or [""])[-1])
    for name, text in (("Timm", timm), ("Naibbe", naibbe)):
        sets[name] = (pseudo(text), split_voynich, lambda b: (UNIT.findall(b) or [""])[-1])

    for i, (row, (lines, split, edge)) in enumerate(sets.items()):
        toks = tokens(lines, split)
        emit(row, [measure(toks, random.Random(1469000 + 100 * i + s), cond=True)
                   for s in range(SEEDS)])
        emit(row, [explore(toks, random.Random(1479000 + 100 * i + s), edge) for s in range(SEEDS)])
        rng = random.Random(1489000 + i)
        more = [measure(toks, rng, ks=(2, 4, 5)) for _ in range(3)]
        emit(row, [{k: r[k] for k in ("Q2", "Q4", "Q5")} for r in more])
    for lay in "AB":
        toks = tokens(sets[f"Latin {lay}"][0], split_natural)
        plants = {"free": lambda r: plant_free(toks, r, 1.0), "half": lambda r: plant_free(toks, r, .5),
                  "class": lambda r: plant_class(toks, r), "noclass": lambda r: plant_none(toks, r)}
        for n, (kind, make) in enumerate(plants.items()):
            runs = []
            for s in range(SEEDS):
                rng = random.Random(1499000 + 1000 * n + s + (500 if lay == "B" else 0))
                if kind == "noclass":
                    got = [measure(make(rng), rng) for _ in range(3)]
                    runs.append({"R": got[0]["R"], "Q3": max(g["Q3"] for g in got)})
                else:
                    got = measure(make(rng), rng)
                    runs.append({"R": got["R"], "Q3": got["Q3"]})
            emit(f"plant {kind} {lay}", runs)


main()

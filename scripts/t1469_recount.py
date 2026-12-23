#!/usr/bin/env python3
"""Blind recount of T419b under results/t1469/plan.md. Usage: t1469_recount.py DL RESEARCH [ROWS]"""
import heapq
import math
import random
import re
import sys
import unicodedata
from collections import Counter

DL, RESEARCH = sys.argv[1], sys.argv[2]
ONLY = sys.argv[3].split(",") if len(sys.argv) > 3 else None
DRAWS = 200
LOG2 = [0.0] + [x * math.log2(x) for x in range(1, 120000)]
UNIT = re.compile(r"cth|ckh|cph|cfh|ch|sh|[a-z]")


def ivtff(path):
    """(page, language, words) per paragraph line."""
    out, lang = [], {}
    for raw in open(path, encoding="utf-8", errors="replace"):
        if raw.startswith("#"):
            continue
        head = re.match(r"<(f[^.>,]+)>\s*(.*)", raw)
        if head:
            found = re.search(r"\$L=(\w)", head.group(2))
            lang[head.group(1)] = found.group(1) if found else None
            continue
        locus = re.match(r"<(f[^.>]+)\.[^,>]+,.(\w)[^>]*>\s*(.*)", raw.rstrip("\n"))
        if not locus or locus.group(2) != "P":
            continue
        page, text = locus.group(1), locus.group(3)
        text = text.replace("<->", ".")
        text = re.sub(r"<[^>]*>", "", text)
        text = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", text)
        text = re.sub(r"[{}'\s]", "", text)
        words = [w for w in re.split(r"[.,]", text) if re.fullmatch("[a-z]+", w)]
        if words:
            out.append((page, lang.get(page), words))
    return out


def bible(name):
    xml = open(f"{DL}/bible/{name}.xml", encoding="utf-8").read()
    for verse in re.finditer(r"<seg(?:\s[^>]*)?>(.*?)</seg>", xml, re.S):
        yield from re.findall(r"[^\W\d_]+", unicodedata.normalize("NFC", verse.group(1)).lower())


def pour(words, layout):
    out = []
    for page, lang, slots in layout:
        out.append((page, lang, [next(words) for _ in slots]))
    return out


def plain_lines(path, per_page=29):
    rows = [ln.split() for ln in open(path, encoding="utf-8") if not ln.startswith("#")]
    rows = [[w for w in r if re.fullmatch("[a-z]+", w)] for r in rows]
    rows = [r for r in rows if r]
    return [(i // per_page, None, r) for i, r in enumerate(rows)]


def is_vowel(unit, vowels):
    return unicodedata.normalize("NFD", unit)[0] in vowels


def tokens(lines, natural, variant):
    """(page, body, closer, next word's first unit, previous word's last unit) for kept bodies."""
    vowels = {"V1": "aoei", "V2": "aei", "V3": "aoei", "V4": ""}[variant]
    if natural and vowels:
        vowels = "aeiouy"
    out = []
    for page, _, words in lines:
        units = [list(w) if natural else UNIT.findall(w) for w in words]
        for i, u in enumerate(units):
            j = len(u) - 1
            while j > 0 and is_vowel(u[j - 1], vowels):
                j -= 1
            body = "".join(u[:j])
            if not body and variant != "V3":
                continue
            nxt = units[i + 1][0] if i + 1 < len(units) else None
            prv = units[i - 1][-1] if i else None
            out.append((page, body, "".join(u[j:]), nxt, prv, u[j - 1] if j else ""))
    count = Counter(t[1] for t in out)
    return [t for t in out if count[t[1]] >= 20]


def entropy(counts, total, mm=False):
    h = math.log2(total) - sum(LOG2[c] for c in counts.values()) / total
    return h + (len(counts) - 1) / (2 * total * math.log(2)) if mm else h


def mutual(xs, ys, mm=False):
    n = len(xs)
    return (entropy(Counter(xs), n, mm) + entropy(Counter(ys), n, mm)
            - entropy(Counter(zip(xs, ys)), n, mm))


def table(bodies, closers):
    rows = {}
    for b, c in zip(bodies, closers):
        rows.setdefault(b, {})
        rows[b][c] = rows[b].get(c, 0) + 1
    return [rows[b] for b in sorted(rows)]


def gain(a, na, b, nb):
    """Change in N*I(class; closer) when classes a and b merge (never positive)."""
    if len(a) > len(b):
        a, b = b, a
    d = LOG2[na] + LOG2[nb] - LOG2[na + nb]
    for c, x in a.items():
        y = b.get(c)
        if y:
            d += LOG2[x + y] - LOG2[x] - LOG2[y]
    return d


def cluster(rows, ks):
    """Greedy merge; returns {k: class index per row}."""
    cls = {i: dict(r) for i, r in enumerate(rows)}
    size = {i: sum(r.values()) for i, r in cls.items()}
    member = {i: [i] for i in cls}
    heap = [(-gain(cls[i], size[i], cls[j], size[j]), i, j)
            for i in cls for j in cls if i < j]
    heapq.heapify(heap)
    out, new = {}, len(rows)
    while len(cls) > 1 and len(cls) > min(ks):
        _, i, j = heapq.heappop(heap)
        if i not in cls or j not in cls:
            continue
        a, b = cls.pop(i), cls.pop(j)
        for c, x in b.items():
            a[c] = a.get(c, 0) + x
        size[new] = size.pop(i) + size.pop(j)
        member[new] = member.pop(i) + member.pop(j)
        for o in cls:
            heapq.heappush(heap, (-gain(cls[o], size[o], a, size[new]), o, new))
        cls[new] = a
        new += 1
        if len(cls) in ks:
            out[len(cls)] = {row: n for n, key in enumerate(sorted(cls)) for row in member[key]}
    return out


def shuffled(values, groups, rng):
    out = list(values)
    for idx in groups:
        part = [out[i] for i in idx]
        rng.shuffle(part)
        for i, v in zip(idx, part):
            out[i] = v
    return out


def groups_of(keys):
    g = {}
    for i, k in enumerate(keys):
        g.setdefault(k, []).append(i)
    return list(g.values())


def mean_sd(xs):
    m = sum(xs) / len(xs)
    return m, math.sqrt(sum((x - m) ** 2 for x in xs) / max(len(xs) - 1, 1))


def ratio(num_obs, num_null, den_obs, den_null):
    """(num_obs - mean num_null) / (den_obs - mean den_null) and its delta-method SE."""
    mn, md = mean_sd(num_null)[0], mean_sd(den_null)[0]
    value = (num_obs - mn) / (den_obs - md)
    resid = [(a - mn) - value * (b - md) for a, b in zip(num_null, den_null)]
    return value, mean_sd(resid)[1] / math.sqrt(len(num_null)) / abs(den_obs - md)


def paradigm(toks, ks=(2, 3, 4, 5), seed=419, full=True):
    """name -> (value, SE) for one token set."""
    pages = [t[0] for t in toks]
    bodies = [t[1] for t in toks]
    closers = [t[2] for t in toks]
    n = len(toks)
    ids = {b: i for i, b in enumerate(sorted(set(bodies)))}
    row = [ids[b] for b in bodies]
    out = {"tokens": (n, 0), "bodies": (len(ids), 0), "closers": (len(set(closers)), 0),
           "H": (entropy(Counter(closers), n), 0)}
    rows = table(bodies, closers)
    obs_i = mutual(row, closers)
    fixed = cluster(rows, ks)
    obs_k = {k: mutual([fixed[k][r] for r in row], closers) for k in ks}
    distinct = sum(map(len, rows))
    last = [t[5] for t in toks]
    obs_last = mutual(last, closers)
    null_i, null_d, null_last, mm_i = [], [], [], []
    null_k = {k: [] for k in ks}
    null_fix = {k: [] for k in ks}
    mm_k = []
    rng = random.Random(seed)
    groups = groups_of(pages)
    for _ in range(DRAWS):
        s = shuffled(closers, groups, rng)
        null_i.append(mutual(row, s))
        srows = table(bodies, s)
        null_d.append(sum(map(len, srows)))
        got = cluster(srows, ks)
        for k in ks:
            null_k[k].append(mutual([got[k][r] for r in row], s))
            null_fix[k].append(mutual([fixed[k][r] for r in row], s))
        if full:
            null_last.append(mutual(last, s))
            mm_i.append(mutual(row, s, mm=True))
            mm_k.append(mutual([got[3][r] for r in row], s, mm=True))
    mi, sd = mean_sd(null_i)
    out["R"] = ((obs_i - mi) / out["H"][0], sd / math.sqrt(DRAWS) / out["H"][0])
    out["excess_z"] = ((obs_i - mi) / sd if sd else 0.0, 0)
    md, sdd = mean_sd(null_d)
    out["breadth"] = (distinct / md, distinct * sdd / math.sqrt(DRAWS) / md ** 2)
    for k in ks:
        out[f"Q{k}"] = ratio(obs_k[k], null_k[k], obs_i, null_i)
        out[f"Q{k}_fixed"] = ratio(obs_k[k], null_fix[k], obs_i, null_i)
    if not full:
        return out
    h_mm = entropy(Counter(closers), n, mm=True)
    obs_mm = mutual(row, closers, mm=True)
    obs_mm3 = mutual([fixed[3][r] for r in row], closers, mm=True)
    out["R_mm_raw"] = (obs_mm / h_mm, 0)
    out["R_mm_excess"] = ((obs_mm - mean_sd(mm_i)[0]) / h_mm, 0)
    out["Q3_mm_raw"] = (obs_mm3 / obs_mm, 0)
    out["Q3_mm_excess"] = ratio(obs_mm3, mm_k, obs_mm, mm_i)
    out["last_share"] = ratio(obs_last, null_last, obs_i, null_i)
    return out


def conditional(toks, column, seed=4190):
    """Excess I(closer; column | body) in bits and its z."""
    if column == "page":
        kept, x = toks, [t[0] for t in toks]
        groups = groups_of([t[1] for t in kept])
    else:
        col = 3 if column == "next" else 4
        kept = [t for t in toks if t[col] is not None]
        x = [t[col] for t in kept]
        groups = groups_of([(t[0], t[1]) for t in kept])
    n = len(kept)
    bodies = [t[1] for t in kept]
    closers = [t[2] for t in kept]
    bx = list(zip(bodies, x))
    base = entropy(Counter(bx), n) - entropy(Counter(bodies), n)

    def cmi(c):
        return (base + entropy(Counter(zip(bodies, c)), n)
                - entropy(Counter(zip(bodies, x, c)), n))

    rng = random.Random(seed)
    null = [cmi(shuffled(closers, groups, rng)) for _ in range(DRAWS)]
    mean, sd = mean_sd(null)
    z = (cmi(closers) - mean) / sd
    return {f"{column}_bits": (cmi(closers) - mean, sd / math.sqrt(DRAWS)),
            f"{column}_z": (z, math.sqrt((1 + z * z / 2) / DRAWS))}


def plant(toks, kind, seed):
    rng = random.Random(seed)
    closers = [t[2] for t in toks]
    if kind == "free":
        new = [rng.choice(closers) for _ in toks]
    elif kind == "half":
        new = [c if rng.random() < .5 else rng.choice(closers) for c in closers]
    elif kind == "class":
        bodies = [t[1] for t in toks]
        ids = {b: i for i, b in enumerate(sorted(set(bodies)))}
        got = cluster(table(bodies, closers), (3,))[3]
        pool = {}
        for b, c in zip(bodies, closers):
            pool.setdefault(got[ids[b]], []).append(c)
        new = [rng.choice(pool[got[ids[b]]]) for b in bodies]
    else:
        kinds = sorted(set(closers))
        maps = {}
        for b in sorted({t[1] for t in toks}):
            to = kinds[:]
            rng.shuffle(to)
            maps[b] = dict(zip(kinds, to))
        new = [maps[t[1]][t[2]] for t in toks]
    return [(t[0], t[1], c) + t[3:] for t, c in zip(toks, new)]


def emit(row, stats):
    for name, (value, se) in stats.items():
        print(f"{row}\t{name}\t{value:.6f}\t{se:.6f}", flush=True)


def main():
    zl = ivtff(f"{DL}/ivtff/ZL3b-n.txt")
    it = ivtff(f"{DL}/ivtff/IT2a-n.txt")
    sets = {}
    for lay in "AB":
        zl_lay = [x for x in zl if x[1] == lay]
        sets[f"Voynich ZL {lay}"] = (zl_lay, False)
        sets[f"Voynich IT {lay}"] = ([x for x in it if x[1] == lay], False)
        for name in ("Latin", "Italian", "German"):
            sets[f"{name} {lay}"] = (pour(bible(name), zl_lay), True)
    sets["Timm"] = (plain_lines(f"{RESEARCH}/voynich_phase6/data/timm_generated_text.txt"), False)
    sets["Naibbe"] = (plain_lines(
        f"{RESEARCH}/voynich_20261028/controls/generated/naibbe_ciphertext.txt"), False)

    for row, (lines, natural) in sets.items():
        if ONLY and row not in ONLY:
            continue
        toks = tokens(lines, natural, "V1")
        emit(row, paradigm(toks))
        for column in ("next", "prev", "page"):
            emit(row, conditional(toks, column))
    if ONLY:
        return
    for lay in "AB":
        toks = tokens(*sets[f"Latin {lay}"], "V1")
        for kind in ("free", "half", "class", "noclass"):
            runs = [paradigm(plant(toks, kind, s), ks=(3,), full=False) for s in range(5)]
            for s, r in enumerate(runs):
                emit(f"plant {kind} {lay} seed{s}", {k: r[k] for k in ("R", "Q3", "Q3_fixed")})
    for variant in ("V2", "V3", "V4"):
        for row, (lines, natural) in sets.items():
            if variant == "V2" and natural:
                continue
            toks = tokens(lines, natural, variant)
            got = paradigm(toks, ks=(3,), full=False)
            emit(f"{variant} {row}", {k: got[k] for k in
                                      ("tokens", "bodies", "closers", "H", "R", "breadth", "Q3")})


main()

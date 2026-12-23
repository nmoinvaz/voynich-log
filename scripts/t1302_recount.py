"""Recount of T586. Usage: t1302_recount.py {grid|run|dropped} DL OUT [switch ...]
Switches fros notilde at azwords topshare take the reviewed code's convention."""
import json
import math
import random
import re
import sys
from collections import Counter
from operator import add, itemgetter
from pathlib import Path

LANGS = "AB"
DRAWS, BATCH, POOL, PLANTS, SUBS = 20000, 2000, 4000, 400, 200
GALLOWS = set("k t p f ckh cth cph cfh".split())
GLYPH = re.compile(r"@\d+;|cth|ckh|cph|cfh|ch|sh|.")
PAGE = re.compile(r"<([^.>]+)>\s+<!(.*)>")
LOCUS = re.compile(r"<([^.>]+)\.[^,>]+,(.)(\w\w)[^>]*>\s*(.*)")
PLANT = {"d": "q", "q": "sh", "s": "ch", "o": "p", "t": "y"}
SUBSETS = {  # test on (above is later, below is later, above gallows, below gallows)
    "all": lambda pa, pb, ga, gb: True,
    "within": lambda pa, pb, ga, gb: pb,
    "across": lambda pa, pb, ga, gb: not pb,
    "l1": lambda pa, pb, ga, gb: not pa and pb,
    "later": lambda pa, pb, ga, gb: pa and pb,
    "nogal": lambda pa, pb, ga, gb: not ga and not gb,
}
NAMES = [n + s for n in SUBSETS for s in ("", "_diff")]


def clean(text, on):
    start = "<%>" in text
    text = re.sub(r"<![^>]*>", "", text)
    text = text.replace("<->", ".").replace("<~>", "" if "notilde" in on else ".")
    text = re.sub(r"<[^>]*>", "", text)
    pick = -1 if "altlast" in on else 0
    text = re.sub(r"\[([^\]]*)\]", lambda m: m.group(1).split(":")[pick], text)
    text = re.sub(r"[{}]" if {"azwords", "apostrophes"} & on else r"[{}']", "", text)
    words = [w for w in re.split(r"[.,\s]+", text) if w]
    if "azwords" in on:
        words = [w for w in words if re.fullmatch("[a-z]+", w)]
    if "dropqword" in on:
        words = [w for w in words if "?" not in w]
    if "dropqchar" in on:
        words = [w.replace("?", "") for w in words]
        words = [w for w in words if w]
    return start, words


def parse(dl, on):
    """pages: list of (lang, [(first, last, later) or None for a break])"""
    pages, cur, lang = [], None, None
    for raw in (Path(dl) / "ivtff" / "ZL3b-n.txt").read_text(encoding="latin-1").splitlines():
        head = PAGE.match(raw)
        if head:
            if "fros" in on and not re.fullmatch(r"f\d+[rv]\d?", head.group(1)):
                lang = None
                continue
            found = re.search(r"\$L=(.)", head.group(2))
            lang = found.group(1) if found else None
            cur = None
            continue
        loc = LOCUS.match(raw)
        if not loc or lang not in ("A", "B") or loc.group(3)[0] != "P":
            continue
        if "p0only" in on and loc.group(3) != "P0":
            continue
        start, words = clean(loc.group(4), on)
        if "atstart" in on and loc.group(2) in "@*":
            start = True
        if "at" in on and loc.group(2) == "@":
            start = True
        if cur is None:
            cur = []
            pages.append((lang, cur))
        if not words:
            if "break" in on:
                cur.append(None)
            continue
        first = GLYPH.findall(words[0])[0]
        last = GLYPH.findall(words[-1])[-1]
        later = not (start or not any(x for x in cur))
        cur.append((first, last, later, tuple(tuple(GLYPH.findall(w)) for w in words)))
    return pages


def exact_counts(pages):
    out = {}
    for lang in LANGS:
        pairs = [(a, b) for g, lines in pages if g == lang
                 for a, b in zip(lines, lines[1:]) if a and b]
        cells = Counter((a[0], b[0]) for a, b in pairs)
        gal = Counter()
        for a, b in pairs:
            ga, gb = a[0] in GALLOWS, b[0] in GALLOWS
            gal[("gal" if ga else "not") + ">" + ("gal" if gb else "not")] += 1
            if ga and gb:
                gal["same_gallows" if a[0] == b[0] else "other_gallows"] += 1
        sizes = {}
        for name, test in SUBSETS.items():
            keep = [(a, b) for a, b in pairs
                    if test(a[2], b[2], a[0] in GALLOWS, b[0] in GALLOWS)]
            sizes[name] = len(keep)
            sizes[name + "_diff"] = sum(a[0] != b[0] for a, b in keep)
            sizes["end_" + name + "_diff"] = sum(a[1] != b[0] for a, b in keep)
        rows = {}
        for (x, y), c in sorted(cells.items()):
            rows[x] = max(rows.get(x, 0), c)
        diff = {}
        for (x, y), c in sorted(cells.items()):
            if x != y:
                diff[x] = max(diff.get(x, 0), c)
        out[lang] = {
            "pairs": len(pairs),
            "sizes": sizes,
            "cells": {f"{x}>{y}": c for (x, y), c in sorted(cells.items())},
            "gallows": dict(sorted(gal.items())),
            "successor": sum(rows.values()) / len(pairs),
            "successor_diff": sum(diff.values()) / sizes["all_diff"],
        }
    return out


class Lang:
    def __init__(self, pages):
        lines = [x for p in pages for x in p if x]
        self.glyphs = sorted({g for x in lines for g in x[:2]})
        index = {g: i for i, g in enumerate(self.glyphs)}
        self.gal = [g in GALLOWS for g in self.glyphs]
        self.same = [i * len(self.glyphs) + i for i in range(len(self.glyphs))]
        self.first, self.last, self.later, self.pages, above, pos = [], [], [], [], [], 0
        for p in pages:
            ids, run = [], []
            for x in p + [None]:
                if x:
                    ids.append(len(self.first))
                    run.append(len(self.first))
                    self.first.append(index[x[0]])
                    self.last.append(index[x[1]])
                    self.later.append(x[2])
                else:
                    above.extend(range(pos, pos + len(run) - 1))
                    pos += len(run)
                    run = []
            if ids:
                self.pages.append(ids)
        self.above = itemgetter(*above)
        self.below = itemgetter(*[i + 1 for i in above])
        # line codes: glyph * 4 + later * 2 + gallows-initial
        gal = [self.gal[f] for f in self.first]
        self.a_open = [(f * 4 + p * 2 + g) * 1024 for f, p, g in zip(self.first, self.later, gal)]
        self.a_end = [(l * 4 + p * 2 + g) * 1024 for l, p, g in zip(self.last, self.later, gal)]
        self.b = [f * 4 + p * 2 + g for f, p, g in zip(self.first, self.later, gal)]
        self.flat = [i for p in self.pages for i in p]
        self.cache = {}

    def shuffle(self, rng):
        order = []
        for p in self.pages:
            q = p[:]
            rng.shuffle(q)
            order += q
        return order

    def decode(self, key):
        """subsets and cell of one (above, below) code"""
        a, b = divmod(key, 1024)
        x, y = a // 4, b // 4
        pa, ga, pb, gb = bool(a & 2), bool(a & 1), bool(b & 2), bool(b & 1)
        names = []
        for name, test in SUBSETS.items():
            if test(pa, pb, ga, gb):
                names.append(NAMES.index(name))
                if x != y:
                    names.append(NAMES.index(name + "_diff"))
        out = self.cache[key] = (x * len(self.glyphs) + y, names)
        return out

    def tables(self, order, table):
        above, below = self.above(order), self.below(order)
        counts = Counter(map(add, itemgetter(*above)(table), itemgetter(*below)(self.b)))
        subs = [{} for _ in NAMES]
        cache = self.cache
        for key, c in counts.items():
            cell, names = cache.get(key) or self.decode(key)
            for n in names:
                t = subs[n]
                t[cell] = t.get(cell, 0) + c
        return subs


def terms(table, width):
    """MI term of every cell, bits"""
    rows, cols, n = {}, {}, 0
    for k, c in table.items():
        x, y = divmod(k, width)
        rows[x] = rows.get(x, 0) + c
        cols[y] = cols.get(y, 0) + c
        n += c
    log2 = math.log2
    return {k: c / n * log2(c * n / (rows[k // width] * cols[k % width])) for k, c in table.items()}


def mi(table, width):
    return math.fsum(terms(table, width).values())


def successor(table, width):
    best = {}
    for k, c in table.items():
        x = k // width
        if c > best.get(x, 0):
            best[x] = c
    return sum(best.values()) / sum(table.values())


class Moments:
    def __init__(self):
        self.v = []

    def stats(self):
        n = len(self.v)
        m = math.fsum(self.v) / n
        d = [x - m for x in self.v]
        v2 = math.fsum(x * x for x in d) / n
        m3 = math.fsum(x ** 3 for x in d) / n
        m4 = math.fsum(x ** 4 for x in d) / n
        return {"mean": m, "sd": math.sqrt(v2 * n / (n - 1)),
                "skew": m3 / v2 ** 1.5, "kurt": m4 / v2 ** 2 - 3}


def score(value, moments):
    s = moments.stats()
    z = (value - s["mean"]) / s["sd"]
    se = math.sqrt(max(0.0, 1 + z * s["skew"] + z * z * (s["kurt"] + 2) / 4) / BATCH)
    return {"value": value, "mean": s["mean"], "sd": s["sd"], "z": z, "se_z": se}


def shares(data_terms, mean_terms, total):
    """excess of every cell and its shares"""
    cells = sorted(set(data_terms) | set(mean_terms))
    ex = {k: data_terms.get(k, 0.0) - mean_terms.get(k, 0.0) for k in cells}
    ranked = sorted(cells, key=lambda k: (-ex[k], k))
    pos = [ex[k] for k in ranked if ex[k] > 0]
    absolute = sorted((abs(v) for v in ex.values()), reverse=True)
    half, run = 0, 0.0
    while run < math.fsum(pos) / 2:
        run += pos[half]
        half += 1
    return {"excess": ex, "top": ranked[:10],
            "pos_share": math.fsum(pos[:10]) / math.fsum(pos),
            "total_share": math.fsum(ex[k] for k in ranked[:10]) / total,
            "concentration": math.fsum(absolute[:10]) / math.fsum(absolute),
            "half": half}


def quantile(values, q):
    v = sorted(values)
    h = (len(v) - 1) * q
    i = int(h)
    return v[i] + (h - i) * (v[min(i + 1, len(v) - 1)] - v[i])


def sd(values):
    m = math.fsum(values) / len(values)
    return math.sqrt(math.fsum((x - m) ** 2 for x in values) / (len(values) - 1))


def run_lang(lang, pages, counts, seed_offset, on):
    L = Lang([lines for g, lines in pages if g == lang])
    W, g = len(L.glyphs), L.glyphs
    identity = L.flat
    data = {"open": L.tables(identity, L.a_open), "end": L.tables(identity, L.a_end)}
    null = {kind: [Moments() for _ in NAMES] for kind in data}
    succ = {"all": Moments(), "all_diff": Moments()}
    same = {kind: {name: Moments() for name in SUBSETS} for kind in data}
    gals = {}

    def diagonal(subs, name):
        i = NAMES.index(name)
        return sum(subs[i].values()) - sum(subs[i + 1].values())

    def gallows(table):
        out = dict.fromkeys(("gal>gal", "gal>not", "not>gal", "not>not", "same_gallows", "other_gallows"), 0)
        for k, c in table.items():
            x, y = divmod(k, W)
            out[("gal" if L.gal[x] else "not") + ">" + ("gal" if L.gal[y] else "not")] += c
            if L.gal[x] and L.gal[y]:
                out["same_gallows" if x == y else "other_gallows"] += c
        return out
    batch_terms = [{} for _ in range(DRAWS // BATCH)]
    cell_sum, cell_sq = Counter(), Counter()
    end_sum, end_sq = Counter(), Counter()
    across_n = sum(data["open"][NAMES.index("across")].values())
    rng = random.Random(1302 + seed_offset)
    iw = NAMES.index("within")

    def sample(table, rnd):
        flat = [k for k, c in table.items() for _ in range(c)]
        return mi(Counter(rnd.sample(flat, across_n)), W)

    for d in range(DRAWS):
        order = L.shuffle(rng)
        opened, ended = L.tables(order, L.a_open), L.tables(order, L.a_end)
        for i in range(len(NAMES)):
            if i:
                null["open"][i].v.append(mi(opened[i], W))
            null["end"][i].v.append(mi(ended[i], W))
        for name in SUBSETS:
            same["open"][name].v.append(diagonal(opened, name))
            same["end"][name].v.append(diagonal(ended, name))
        for name, value in gallows(opened[0]).items():
            gals.setdefault(name, Moments()).v.append(value)
        t = terms(opened[0], W)
        null["open"][0].v.append(math.fsum(t.values()))
        acc = batch_terms[d // BATCH]
        for k, v in t.items():
            acc[k] = acc.get(k, 0.0) + v
        for k, c in opened[0].items():
            cell_sum[k] += c
            cell_sq[k] += c * c
        for k, c in ended[0].items():
            end_sum[k] += c
            end_sq[k] += c * c
        for name in succ:
            succ[name].v.append(successor(opened[NAMES.index(name)], W))
    cells = sorted(set().union(*batch_terms))
    mean_terms = {k: math.fsum(b.get(k, 0.0) for b in batch_terms) / DRAWS for k in cells}

    res = {"glyphs": g, "subsets": {}, "successor": {}}
    for kind in data:
        for i, name in enumerate(NAMES):
            table = data[kind][i]
            out = score(mi(table, W), null[kind][i])
            out["n"] = sum(table.values())
            res["subsets"][f"{kind}:{name}"] = out
    res["same"] = {f"{kind}:{name}": score(diagonal(data[kind], name), same[kind][name])
                   for kind in data for name in SUBSETS}
    res["gallows"] = {name: score(value, gals[name]) for name, value in gallows(data["open"][0]).items()}
    for name in succ:
        res["successor"][name] = score(successor(data["open"][NAMES.index(name)], W), succ[name])

    # exact expected cell counts under the within-page shuffle
    def cell_table(above, seen, sums, squares):
        expect = Counter()
        for p in L.pages:
            xs, ys = Counter(above[i] for i in p), Counter(L.first[i] for i in p)
            own = Counter((above[i], L.first[i]) for i in p)
            for x in xs:
                for y in ys:
                    expect[x * W + y] += (xs[x] * ys[y] - own[x, y]) / len(p)
        out = {}
        for k in sorted(expect):
            x, y = divmod(k, W)
            m = sums[k] / DRAWS
            out[f"{g[x]}>{g[y]}"] = {"o": seen.get(k, 0), "e": expect[k], "e_drawn": m,
                                     "sd": math.sqrt(max(0.0, squares[k] / DRAWS - m * m))}
        return out

    obs = data["open"][0]
    res["cells"] = cell_table(L.first, obs, cell_sum, cell_sq)
    res["end_cells"] = cell_table(L.last, data["end"][0], end_sum, end_sq)

    total = res["subsets"]["open:all"]["value"] - res["subsets"]["open:all"]["mean"]
    data_terms = terms(obs, W)
    main = shares(data_terms, mean_terms, total)
    totals = [res["subsets"]["open:all"]["value"] - math.fsum(b.values()) / BATCH for b in batch_terms]
    batch = [shares(data_terms, {k: v / BATCH for k, v in b.items()}, t)
             for b, t in zip(batch_terms, totals)]
    res["shares"] = {"cells": {f"{g[k // W]}>{g[k % W]}": {
        "share": main["excess"][k] / total,
        "se": sd([b["excess"].get(k, 0.0) / t for b, t in zip(batch, totals)])} for k in sorted(main["excess"])}}
    res["shares"].update({key: main[key] for key in ("pos_share", "total_share", "concentration", "half")})
    res["shares"]["se"] = {key: sd([b[key] for b in batch])
                           for key in ("pos_share", "total_share", "concentration")}
    res["shares"]["top"] = []
    for k in main["top"]:
        x, y = divmod(k, W)
        res["shares"]["top"].append(
            {"cell": f"{g[x]}>{g[y]}", "share": main["excess"][k] / total})
    diag = math.fsum(v for k, v in main["excess"].items() if k // W == k % W)
    res["shares"]["diagonal"] = diag / total
    res["shares"]["total_excess"] = total

    mean_mi, sd_mi = res["subsets"]["open:all"]["mean"], res["subsets"]["open:all"]["sd"]
    rng = random.Random(13021 + seed_offset)
    pool = {"pos_share": [], "concentration": [], "half": []}
    for _ in range(POOL):
        table = L.tables(L.shuffle(rng), L.a_open)[0]
        t = terms(table, W)
        s = shares(t, mean_terms, math.fsum(t.values()) - mean_mi)
        for key in pool:
            pool[key].append(s[key])
    boot = random.Random(13024 + seed_offset)
    res["pool"] = {}
    for key in ("pos_share", "concentration"):
        res["pool"][key] = {
            "p95": quantile(pool[key], 0.95),
            "se": sd([quantile(boot.choices(pool[key], k=SUBS), 0.95) for _ in range(2000)])}
    res["pool"]["half_median"] = quantile(pool["half"], 0.5)

    # planted habit
    limit = res["pool"]["concentration"]["p95"]
    want = {L.glyphs.index(a): L.glyphs.index(b) for a, b in PLANT.items()}
    rng = random.Random(13022 + seed_offset)
    top5 = joint = 0
    meds = {"total_share": [], "z": [], "concentration": []}
    for _ in range(PLANTS):
        order = []
        for p in L.pages:
            q = p[:]
            rng.shuffle(q)
            for i in range(len(q) - 1):
                target = want.get(L.first[q[i]])
                if target is None or rng.random() >= 0.4 or L.first[q[i + 1]] == target:
                    continue
                later = [j for j in range(i + 2, len(q)) if L.first[q[j]] == target]
                if later:
                    j = rng.choice(later)
                    q[i + 1], q[j] = q[j], q[i + 1]
            order += q
        table = L.tables(order, L.a_open)[0]
        t = terms(table, W)
        value = math.fsum(t.values())
        s = shares(t, mean_terms, value - mean_mi)
        cellset = {x * W + y for x, y in want.items()}
        inside = cellset <= set(s["top"])
        share = math.fsum(s["excess"][k] for k in sorted(cellset)) / (value - mean_mi)
        z = (value - mean_mi) / sd_mi
        top5 += inside
        if "topshare" in on:
            share = s["total_share"]
        joint += inside and share >= 0.5 and z >= 4 and s["concentration"] > limit
        meds["total_share"].append(s["total_share"])
        meds["z"].append(z)
        meds["concentration"].append(s["concentration"])
    res["plant"] = {"datasets": PLANTS, "top5": top5, "joint": joint,
                    **{"median_" + k: quantile(v, 0.5) for k, v in meds.items()},
                    **{"se_median_" + k: 1.2533 * sd(v) / math.sqrt(20) for k, v in meds.items()}}

    # power of the across-start comparison, opening and closing
    res["power"] = {}
    for kind, table in (("open", L.a_open), ("end", L.a_end)):
        rnd = random.Random(13025 + seed_offset)
        nulls = []
        for _ in range(BATCH):
            nulls.append(sample(L.tables(L.shuffle(rnd), table)[iw], rnd))
        mean, dev = math.fsum(nulls) / len(nulls), sd(nulls)
        zs = [(sample(data[kind][iw], rnd) - mean) / dev for _ in range(SUBS)]
        res["power"][kind] = {"n": across_n, "median_z": quantile(zs, 0.5),
                              "se": 1.2533 * sd(zs) / math.sqrt(SUBS)}
    res["counts"] = counts
    return res


def f325(pages, seed):
    """T325's line and word pairs inside paragraphs, the second item permuted as T327 does it"""
    paras = []
    for lines in pages:
        for x in filter(None, lines):
            if not x[2]:
                paras.append([])
            paras[-1].append(x[3])
    words, pairs = [], {"FF": [], "LF": [], "LL": [], "two": [], "word": []}
    for pi, lines in enumerate(paras):
        ids = []
        for li, line in enumerate(lines):
            ids.append(list(range(len(words), len(words) + len(line))))
            words += line
            n = len(line)
            for k in range(n - 1):
                j = k + 1
                place = "last" if j == n - 1 else "second" if j == 1 else "mid"
                pair = (ids[li][k], ids[li][j], (pi, li, place))
                pairs["LL"].append(pair)
                pairs["word"].append(pair)
        for li in range(len(lines) - 1):
            a, b, s = ids[li], ids[li + 1], (pi, li + 1 == len(lines) - 1)
            pairs["FF"].append((a[0], b[0], s))
            pairs["LF"].append((a[-1], b[0], s))
            if li + 2 < len(lines):
                pairs["two"].append((a[0], ids[li + 2][0], (pi, li + 2 == len(lines) - 1)))
    feature = {"FF": (0, 0), "LF": (-1, 0), "LL": (-1, -1), "two": (0, 0)}
    rng = random.Random(seed)
    out = {}
    for name, pr in pairs.items():
        first = [p[0] for p in pr]
        second = [p[1] for p in pr]
        groups = {}
        for i, p in enumerate(pr):
            groups.setdefault(p[2], []).append(i)
        groups = [g for g in groups.values() if len(g) > 1]

        def measure(bs):
            if name == "word":
                return sum(words[a] == words[b] for a, b in zip(first, bs)), 0.0
            fx, fy = feature[name]
            cells = Counter((words[a][fx], words[b][fy]) for a, b in zip(first, bs))
            code = {g: i for i, g in enumerate(sorted({g for k in cells for g in k}))}
            table = {code[x] * len(code) + code[y]: c for (x, y), c in cells.items()}
            return sum(c for (x, y), c in cells.items() if x == y), mi(table, len(code))

        same, info = measure(second)
        nulls = []
        for _ in range(BATCH):
            nb = second[:]
            for g in groups:
                values = [second[i] for i in g]
                rng.shuffle(values)
                for i, v in zip(g, values):
                    nb[i] = v
                for i in g:
                    if nb[i] == first[i]:
                        for _ in range(20):
                            j = rng.choice(g)
                            if nb[j] != first[i] and nb[i] != first[j]:
                                nb[i], nb[j] = nb[j], nb[i]
                                break
            nulls.append(measure(nb))
        e = math.fsum(n[0] for n in nulls) / len(nulls)
        dev = sd([n[0] for n in nulls])
        out[name] = {"n": len(pr), "same_o": same, "same_e": e, "oe": same / e,
                     "se_oe": same / e * dev / e / math.sqrt(200)}
        if name != "word":
            moments = Moments()
            moments.v = [n[1] for n in nulls]
            stat = score(info, moments)
            out[name]["z"] = stat["z"]
            out[name]["se_z"] = stat["se_z"] * math.sqrt(BATCH / 200)
    return out


def dropped(dl):
    """lines whose first or last word the a-z rule skips, under the other reviewed conventions"""
    base = {"fros", "notilde", "at", "apostrophes"}
    rows = Counter()
    for lang, lines in parse(dl, base):
        for x in filter(None, lines):
            words = ["".join(w) for w in x[3]]
            ok = [w for w in words if re.fullmatch("[a-z]+", w)]
            plain = [w.replace("'", "") or w for w in words]
            rows[lang, "lines"] += 1
            if not ok:
                rows[lang, "line lost"] += 1
                continue
            for name, end, at in (("opening", 0, 0), ("closing", -1, -1)):
                if words[end] != ok[end]:
                    rows[lang, f"{name} word skipped"] += 1
                    mark = next((m for m in "?@'" if m in words[end]), "other")
                    rows[lang, f"{name} word skipped, {mark}"] += 1
                    before = GLYPH.findall(plain[end])[at]
                    after = GLYPH.findall(ok[end])[at]
                    rows[lang, f"{name} glyph changed"] += before != after
    return rows


def main():
    mode, dl, out, *on = sys.argv[1:]
    out = Path(out)
    if mode == "dropped":
        rows = dropped(dl)
        out.write_text("lang,field,lines\n" + "".join(f"{a},{b},{v}\n" for (a, b), v in sorted(rows.items())))
        return
    if mode == "grid":
        base = None
        lines = ["variant,lang,field,value"]
        for name in ["base", "dropqword", "dropqchar", "atstart", "p0only", "break", "altlast"]:
            c = exact_counts(parse(dl, set(on) | ({name} - {"base"})))
            flat = {}
            for lang in LANGS:
                flat[lang, "pairs"] = c[lang]["pairs"]
                for k in ("within", "across", "l1", "later"):
                    flat[lang, k] = c[lang]["sizes"][k]
                for k in ("o>q", "q>ch", "d>q", "q>sh"):
                    flat[lang, k] = c[lang]["cells"].get(k, 0)
                for k in ("gal>gal", "same_gallows", "other_gallows"):
                    flat[lang, k] = c[lang]["gallows"].get(k, 0)
                flat[lang, "successor"] = round(c[lang]["successor"], 4)
            base = base or flat
            lines += [f"{name},{a},{b},{v}" for (a, b), v in flat.items()
                      if name == "base" or v != base[a, b]]
        out.write_text("\n".join(lines) + "\n")
        return
    pages = parse(dl, set(on))
    counts = exact_counts(pages)
    res = {}
    for offset, lang in enumerate(LANGS):
        res[lang] = run_lang(lang, pages, counts[lang], 100 * offset, on)
        res[lang]["f325"] = f325([lines for g, lines in pages if g == lang], 13026 + offset)
        print(lang, "done", file=sys.stderr, flush=True)
    out.write_text(json.dumps(res, indent=1, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()

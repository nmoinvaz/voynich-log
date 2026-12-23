#!/usr/bin/env python3
"""Recount T719. Usage: t1264_recount.py OUTDIR exact | cell READING CELL | pooled READING LANG | boot"""
import json
import math
import os
import random
import re
import sys
from collections import Counter
from operator import add, itemgetter

DATA = os.path.expanduser("~/Source/voynich-log/dl/ivtff")
FILES = {"ZL3b": "ZL3b-n.txt", "IT2a": "IT2a-n.txt"}
CELLS = ["1", "2", "3", "5", "A-1"]
STRENGTH = {  # (mix, q) as printed in T719's plan
    ("ZL3b", "A"): (0.5259, 0.2655), ("ZL3b", "B"): (0.5820, 0.1747),
    ("IT2a", "A"): (0.5332, 0.2064), ("IT2a", "B"): (0.6096, 0.1162)}
LOGGED = {  # pooled (MI z, same z, same O/E) as logged in T719's plan and table
    ("ZL3b", "A"): (33.30, -6.79), ("ZL3b", "B"): (102.24, -6.76),
    ("IT2a", "A"): (29.78, -5.31), ("IT2a", "B"): (102.05, -4.38)}
PERMS, BLOCKS, BASES, CAL_BASES, RESAMPLES = 200, 40, 100, 20, 4000


def clean(text):
    text = re.sub(r"<![^>]*>", "", text)
    text = text.replace("<%>", "").replace("<$>", "").replace("<->", ".")
    text = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", text)
    text = text.replace("{", "").replace("}", "").replace("'", "")
    text = re.sub(r"@\d+;", "?", text)
    return [w for w in re.split(r"[.,]", re.sub(r"\s", "", text).lower()) if w]


def parse(reading):
    lines, page, hand, lang, para, start = [], None, None, None, 0, True
    with open(os.path.join(DATA, FILES[reading]), encoding="utf-8", errors="replace") as fh:
        for raw in fh:
            raw = raw.rstrip("\n")
            head = re.match(r"^<(f[0-9a-zA-Z]+)>\s", raw)
            if head:
                page = head.group(1)
                h = re.search(r"\$H=(\d)", raw)
                l = re.search(r"\$L=(\w)", raw)
                hand, lang = (h.group(1) if h else None), (l.group(1) if l else None)
                start = True
                continue
            loc = re.match(r"^<f[0-9a-zA-Z]+\.\w+,[^P>;]P\w*[^>]*>\s*(.*)$", raw)
            if not loc:
                continue
            body = loc.group(1)
            first = start or "<%>" in body
            if first:
                para += 1
            start = "<$>" in body
            words = clean(body)
            if words:
                lines.append({"page": page, "hand": hand, "lang": lang, "para": para,
                              "first": first, "last": start, "words": words})
    for k, ln in enumerate(lines):  # a line before a new paragraph closes the old one
        if k + 1 == len(lines) or lines[k + 1]["para"] != ln["para"]:
            ln["last"] = True
    return lines


def in_cell(ln, cell):
    hand, lang = ln["hand"], ln["lang"]
    if hand is None:
        return False
    if cell == "A-1":
        return lang == "A" and hand != "1"
    return hand == cell and lang == ("A" if cell == "1" else "B")


def pooled_lines(lines, lang):
    return [ln for ln in lines if ln["lang"] == lang]


class Cell:
    """Word slots of a set of lines; words are (first, last) letter codes."""

    def __init__(self, lines):
        letters = sorted({c for ln in lines for w in ln["words"] for c in (w[0], w[-1])} | {"?"})
        self.letters = letters
        self.code = {c: i for i, c in enumerate(letters)}
        self.K, self.q = len(letters), self.code["?"]
        self.F, self.L, self.one, self.spans, self.groups = [], [], [], [], {}
        A = []
        for ln in lines:
            s, m = len(self.F), len(ln["words"])
            for j, w in enumerate(ln["words"]):
                self.F.append(self.code[w[0]])
                self.L.append(self.code[w[-1]])
                self.one.append(len(w) == 1)
                place = "first" if j == 0 else "last" if j == m - 1 else "inner"
                cls = "first" if ln["first"] else "last" if ln["last"] else "inner"
                self.groups.setdefault((ln["para"], place, cls), []).append(s + j)
            self.spans.append((s, m))
            A.extend(range(s, s + m - 1))
        self.n = len(self.F)
        self.A = A
        self.getA = itemgetter(*A)
        self.getB = itemgetter(*[a + 1 for a in A])
        self.inner = [(s + 1, s + m - 1) for s, m in self.spans if m >= 4]
        self.nlogn = [0.0] + [i * math.log(i) for i in range(1, len(A) + 1)]

    def orders(self, rng, count):
        base = list(range(self.n))
        rand = rng.random
        for _ in range(count):
            order = base[:]
            for lo, hi in self.inner:
                for i in range(hi - 1, lo, -1):
                    j = lo + int(rand() * (i - lo + 1))
                    order[i], order[j] = order[j], order[i]
            yield itemgetter(*order)

    def stats(self, LK, F, pick):
        """(MI, same count) of the junctions after reordering words by pick."""
        codes = map(add, self.getA(pick(LK)), self.getB(pick(F)))
        return self.tally(Counter(codes))

    def tally(self, counts):
        K, q, t = self.K, self.q, self.nlogn
        ma, mb = [0] * K, [0] * K
        joint, total, same = 0.0, 0, 0
        for code, n in counts.items():
            a, b = divmod(code, K)
            if a == q or b == q:
                continue
            ma[a] += n
            mb[b] += n
            joint += t[n]
            total += n
            if a == b:
                same += n
        mi = (joint - sum(t[n] for n in ma) - sum(t[n] for n in mb) + t[total]) / total
        return mi, same

    def observed(self, F, L):
        codes = (L[a] * self.K + F[a + 1] for a in self.A)
        counts = Counter(codes)
        mi, same = self.tally(counts)
        junctions = sum(n for c, n in counts.items() if self.q not in divmod(c, self.K))
        return mi, same, junctions

    def exact_expectation(self, F, L, spans=None):
        q, total = self.q, 0.0
        for s, m in spans or self.spans:
            inner = range(s + 1, s + m - 1)
            k = len(inner)
            if k < 2:
                total += sum(L[a] == F[a + 1] != q for a in range(s, s + m - 1))
                continue
            cf = Counter(F[i] for i in inner)
            cl = Counter(L[i] for i in inner)
            del cf[q], cl[q]
            total += cf[L[s]] / k if L[s] != q else 0.0
            total += cl[F[s + m - 1]] / k if F[s + m - 1] != q else 0.0
            both = sum(cl[x] * cf[x] for x in cl) - sum(L[i] == F[i] != q for i in inner)
            total += (k - 1) * both / (k * (k - 1))
        return total

    def base(self, rng):
        F, L, one = self.F[:], self.L[:], self.one[:]
        for slots in self.groups.values():
            src = slots[:]
            rng.shuffle(src)
            for dst, s in zip(slots, src):
                F[dst], L[dst], one[dst] = self.F[s], self.L[s], self.one[s]
        return F, L, one


def zscore(obs, draws):
    mean = sum(draws) / len(draws)
    sd = math.sqrt(sum((x - mean) ** 2 for x in draws) / len(draws))
    return (obs - mean) / sd if sd else 0.0, mean, sd


def screen(cell, F, L, picks):
    """MI z, same z, same O/E of one word arrangement over prepared permutations."""
    mi, same, _ = cell.observed(F, L)
    LK = [x * cell.K for x in L]
    draws = [cell.stats(LK, F, p) for p in picks]
    mz = zscore(mi, [d[0] for d in draws])[0]
    sz, mean, _ = zscore(same, [d[1] for d in draws])
    return mz, sz, same / mean


class Tables:
    """Pooled F given previous L, and pooled F, by letter."""

    def __init__(self, lines):
        given, first = {}, Counter()
        for ln in lines:
            w = ln["words"]
            for word in w:
                if word[0] != "?":
                    first[word[0]] += 1
            for a, b in zip(w, w[1:]):
                if a[-1] != "?" and b[0] != "?":
                    given.setdefault(a[-1], Counter())[b[0]] += 1
        self.given, self.first = given, first

    def coded(self, cell):
        def cum(counter, drop=None):
            keys, acc, total = [], [], 0
            for k in sorted(counter):
                if k != drop and k in cell.code:
                    total += counter[k]
                    keys.append(cell.code[k])
                    acc.append(total)
            return (keys, acc) if keys else None
        given = [cum(self.given.get(c, {})) for c in cell.letters]
        other = [cum(self.first, drop=c) for c in cell.letters]
        return given, other


def plant(cell, F, L, one, table, strength, kind, rng):
    F, L = F[:], L[:]
    for s, m in cell.spans:
        for i in range(s + 1, s + m):
            prev = L[i - 1]
            if kind == "mi":
                pick = table[0][prev]
                if pick is None or rng.random() >= strength:
                    continue
            else:
                if F[i] != prev or prev == cell.q or rng.random() >= strength:
                    continue
                pick = table[1][prev]
            F[i] = rng.choices(pick[0], cum_weights=pick[1])[0]
            if one[i]:
                L[i] = F[i]
    return F, L


def one_base(cell, table, strength, tag):
    """[unplanted MI z, unplanted same z, planted MI z, planted same z]."""
    F, L, one = cell.base(random.Random(tag + "|base"))
    picks = list(cell.orders(random.Random(tag + "|perm"), PERMS))
    plain = screen(cell, F, L, picks)
    F1, L1 = plant(cell, F, L, one, table, strength[0], "mi", random.Random(tag + "|mi"))
    F2, L2 = plant(cell, F, L, one, table, strength[1], "same", random.Random(tag + "|same"))
    return [plain[0], plain[1], screen(cell, F1, L1, picks)[0], screen(cell, F2, L2, picks)[1]]


def real_blocks(cell, tag):
    mi, same, junctions = cell.observed(cell.F, cell.L)
    LK = [x * cell.K for x in cell.L]
    rng = random.Random(tag + "|real")
    blocks = []
    for _ in range(BLOCKS):
        draws = [cell.stats(LK, cell.F, p) for p in cell.orders(rng, PERMS)]
        mz = zscore(mi, [d[0] for d in draws])[0]
        sz, mean, _ = zscore(same, [d[1] for d in draws])
        blocks.append([mz, sz, same / mean])
    return blocks


def percentile(values, p):
    v = sorted(values)
    pos = (len(v) - 1) * p
    lo = int(pos)
    hi = min(lo + 1, len(v) - 1)
    return v[lo] + (v[hi] - v[lo]) * (pos - lo)


def mean_sd(v):
    m = sum(v) / len(v)
    return m, math.sqrt(sum((x - m) ** 2 for x in v) / (len(v) - 1))


def gates(rows, tag):
    rng = random.Random(tag + "|resample")
    out = {}
    for name, plain, planted, p, sign in (("mi", 0, 2, 0.95, 1), ("same", 1, 3, 0.05, -1)):
        bars, counts = [], []
        for _ in range(RESAMPLES):
            pick = rng.choices(rows, k=20)
            bar = percentile([r[plain] for r in pick], p)
            bars.append(bar)
            counts.append(sum(sign * (r[planted] - bar) > 0 for r in pick))
        pooled_bar = percentile([r[plain] for r in rows], p)
        found = sum(sign * (r[planted] - pooled_bar) > 0 for r in rows)
        rate = (found + 0.5) / (len(rows) + 1)
        bar_mean, bar_sd = mean_sd(bars)
        count_mean, count_sd = mean_sd(counts)
        first_bar = percentile([r[plain] for r in rows[:20]], p)
        out[name] = {
            "bar": bar_mean, "bar_se": bar_sd, "count": count_mean,
            "count_se": max(count_sd, math.sqrt(20 * rate * (1 - rate))),
            "count_share_16": sum(c >= 16 for c in counts) / RESAMPLES,
            "first20_bar": first_bar,
            "first20_count": sum(sign * (r[planted] - first_bar) > 0 for r in rows[:20])}
    return out


def run_exact(lines_of):
    out = {}
    for reading in FILES:
        lines = lines_of[reading]
        groups = [(c, [ln for ln in lines if in_cell(ln, c)]) for c in CELLS]
        groups += [("pooled " + g, pooled_lines(lines, g)) for g in "AB"]
        for name, sub in groups:
            cell = Cell(sub)
            _, same, junctions = cell.observed(cell.F, cell.L)
            e = cell.exact_expectation(cell.F, cell.L)
            out[f"{reading}|{name}"] = {
                "lines": len(sub), "words": cell.n, "junctions": junctions,
                "pages": len({ln["page"] for ln in sub if len(ln["words"]) > 1}),
                "O": same, "E": e, "OE": same / e}
    return out


def run_cell(lines, reading, name):
    cell = Cell([ln for ln in lines if in_cell(ln, name)])
    lang = "A" if name in ("1", "A-1") else "B"
    table = Tables(pooled_lines(lines, lang)).coded(cell)
    tag = f"t1264|{reading}|{name}"
    real = real_blocks(cell, tag)
    rows = [one_base(cell, table, STRENGTH[reading, lang], f"{tag}|{i}") for i in range(BASES)]
    return {"real": real, "bases": rows, "gates": gates(rows, tag)}


def run_pooled(lines, reading, lang):
    sub = pooled_lines(lines, lang)
    cell = Cell(sub)
    table = Tables(sub).coded(cell)
    tag = f"t1264|{reading}|pooled {lang}"
    real = real_blocks(cell, tag)
    rows = [one_base(cell, table, STRENGTH[reading, lang], f"{tag}|{i}") for i in range(CAL_BASES)]
    cal = {}
    for name, k, plain, planted in (("mi", 0, 0, 2), ("same", 1, 1, 3)):
        unplanted = sum(r[plain] for r in rows) / len(rows)
        target = (unplanted + LOGGED[reading, lang][k]) / 2
        mean, sd = mean_sd([r[planted] - (r[plain] + LOGGED[reading, lang][k]) / 2 for r in rows])
        cal[name] = {"unplanted": unplanted, "target": target, "planted": target + mean,
                     "se": sd / math.sqrt(len(rows))}
    return {"real": real, "bases": rows, "calibration": cal}


def interval(v):
    return percentile(v, 0.025), percentile(v, 0.975)


def run_boot(lines_of):
    out = {}
    for reading in FILES:
        pages = {}
        for h in "123":
            sub = [ln for ln in lines_of[reading] if in_cell(ln, h)]
            cell = Cell(sub)
            by = {}
            for ln, span in zip(sub, cell.spans):
                by.setdefault(ln["page"], []).append(span)
            pages[h] = []
            for spans in by.values():
                A = [a for s, m in spans for a in range(s, s + m - 1)]
                if A:
                    o = sum(cell.L[a] == cell.F[a + 1] != cell.q for a in A)
                    pages[h].append((o, cell.exact_expectation(cell.F, cell.L, spans)))
        def ratio(rows):
            return sum(r[0] for r in rows) / sum(r[1] for r in rows)
        seeds = []
        for seed in range(40):
            rng = random.Random(f"t1264|boot|{reading}|{seed}")
            diffs = {"3-1": [], "3-2": [], "3-12": []}
            for _ in range(2000):
                d = {h: rng.choices(pages[h], k=len(pages[h])) for h in "123"}
                three = ratio(d["3"])
                diffs["3-1"].append(three - ratio(d["1"]))
                diffs["3-2"].append(three - ratio(d["2"]))
                diffs["3-12"].append(three - ratio(d["1"] + d["2"]))
            seeds.append({k: [*interval(v), 100 * sum(x > 0 for x in v) / len(v)]
                          for k, v in diffs.items()})
        obs = {"3-1": ratio(pages["3"]) - ratio(pages["1"]),
               "3-2": ratio(pages["3"]) - ratio(pages["2"]),
               "3-12": ratio(pages["3"]) - ratio(pages["1"] + pages["2"])}
        out[reading] = {k: {"observed": obs[k],
                            "draws": [mean_sd([s[k][i] for s in seeds]) for i in range(3)]}
                        for k in obs}
    return out


def main():
    out, mode = sys.argv[1], sys.argv[2]
    os.makedirs(out, exist_ok=True)
    lines_of = {r: parse(r) for r in FILES}
    if mode == "exact":
        name, result = "exact", run_exact(lines_of)
    elif mode == "cell":
        reading, cell = sys.argv[3], sys.argv[4]
        name, result = f"cell_{reading}_{cell}", run_cell(lines_of[reading], reading, cell)
    elif mode == "pooled":
        reading, lang = sys.argv[3], sys.argv[4]
        name, result = f"pooled_{reading}_{lang}", run_pooled(lines_of[reading], reading, lang)
    else:
        name, result = "boot", run_boot(lines_of)
    with open(os.path.join(out, name + ".json"), "w") as fh:
        json.dump(result, fh, indent=1, sort_keys=True)
        fh.write("\n")


if __name__ == "__main__":
    main()

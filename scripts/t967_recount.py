"""Recount of T951's word-class statistic. Usage: t967_recount.py DL OUTDIR"""
import ctypes
import heapq
import math
import operator
import os
import random
import re
import statistics
import sys
from collections import Counter

READINGS = (("ZL3b", "ZL3b-n.txt"), ("IT2a", "IT2a-n.txt"))
NTARGET, NCONTEXT, NALIKE, NSHUFFLE = 300, 80, 10, 100

DEFAULTS = {
    "locus": "P",          # first letter of the locus type
    "gaps": True,          # <-> and <~> separate words
    "comma": True,         # comma separates words
    "alternative": 0,      # which of [a:b]
    "apostrophe": "drop",  # or "strip"
    "lower": True,
    "ties": "first",       # commonest-type ties: "first" seen or "alpha"
    "place_base": 0,
    "pooled": "all",       # or "targets"
    "sd": "sample",        # or "population"
    "folio": "any",        # or "numbered": only pages named like f12r or f85v2
    "order": "file",       # page order: "file" or "name"
}
# conventions of the reviewed code, read after the first recount
REVIEWED = dict(DEFAULTS, pooled="targets", sd="population", folio="numbered", order="name",
                lower=False)


def below_normal():
    if os.name == "nt":
        kernel = ctypes.windll.kernel32
        kernel.GetCurrentProcess.restype = ctypes.c_void_p
        kernel.SetPriorityClass.argtypes = (ctypes.c_void_p, ctypes.c_uint32)
        if not kernel.SetPriorityClass(kernel.GetCurrentProcess(), 0x4000):
            raise OSError("cannot lower priority")
    else:
        os.nice(10)


def words_of(text, opt):
    text = re.sub(r"<![^>]*>", "", text)
    text = re.sub(r"<[-~]>", "." if opt["gaps"] else "", text)
    text = re.sub(r"<[^>]*>", "", text)

    def choose(match):
        choices = match.group(1).split(":")
        return choices[min(opt["alternative"], len(choices) - 1)]

    text = re.sub(r"\[([^\]]*)\]", choose, text)
    text = text.replace("{", "").replace("}", "")
    text = text.replace(",", "." if opt["comma"] else "")
    if opt["apostrophe"] == "strip":
        text = text.replace("'", "")
    if opt["lower"]:
        text = text.lower()
    return [w for w in re.split(r"[.\s]+", text) if re.fullmatch(r"[a-z]+", w)]


def b_lines(path, opt):
    pages, language, page = {}, None, None
    with open(path, encoding="latin-1") as handle:
        for raw in handle:
            if raw.startswith("#"):
                continue
            head = re.match(r"<(f[^.,>]+)>(.*)", raw)
            if head:
                page = head.group(1)
                found = re.search(r"\$L=(\w)", head.group(2))
                language = found.group(1) if found else None
                continue
            locus = re.match(r"<f[^.>]+\.[^,>]+,.(\w)[^>]*>(.*)", raw)
            if not (locus and language == "B" and locus.group(1) in opt["locus"]):
                continue
            if opt["folio"] == "numbered" and not re.fullmatch(r"f\d+[rv]\d?", page):
                continue
            words = words_of(locus.group(2), opt)
            if words:
                pages.setdefault(page, []).append(words)
    names = sorted(pages) if opt["order"] == "name" else list(pages)
    return [line for name in names for line in pages[name]]


class Types:
    """Targets, contexts and eligible pairs. Fixed under within-line shuffling."""

    def __init__(self, lines, opt):
        counts = Counter(w for line in lines for w in line)
        if opt["ties"] == "alpha":
            ranked = sorted(counts, key=lambda w: (-counts[w], w))
        else:
            ranked = [w for w, _ in counts.most_common()]
        self.targets = ranked[:NTARGET]
        self.target = {w: i for i, w in enumerate(self.targets)}
        self.context = {w: i for i, w in enumerate(ranked[:NCONTEXT])}
        units = [re.findall(r"ch|sh|[a-z]", w) for w in self.targets]
        self.eligible = [
            [u for u, b in enumerate(units) if u != t and b[0] != a[0] and b[-1] != a[-1]]
            for t, a in enumerate(units)
        ]


def vectors(lines, types, step, opt):
    """Unit residual rows for the neighbor at offset step (-1 left, +1 right)."""
    size = NCONTEXT + 1
    observed = [[0] * size for _ in types.targets]
    places = [Counter() for _ in types.targets]
    pooled = {}
    base = opt["place_base"]
    for line in lines:
        n = len(line)
        for i, word in enumerate(line):
            if not 0 <= i + step < n:
                continue
            key = (min(i + base, 5), min(n - 1 - i + base, 3))
            c = types.context.get(line[i + step], NCONTEXT)
            t = types.target.get(word)
            if t is not None:
                observed[t][c] += 1
                places[t][key] += 1
            if t is not None or opt["pooled"] == "all":
                if key not in pooled:
                    pooled[key] = [0] * size
                pooled[key][c] += 1
    shares = {k: [x / sum(v) for x in v] for k, v in pooled.items()}
    rows = []
    for t in range(len(types.targets)):
        expected = [0.0] * size
        for key in sorted(places[t]):
            m = places[t][key]
            expected = [e + m * s for e, s in zip(expected, shares[key])]
        row = [(o - e) / math.sqrt(e + .5) for o, e in zip(observed[t], expected)]
        norm = math.sqrt(sum(x * x for x in row))
        rows.append([x / norm for x in row] if norm else row)
    return rows


def likeness(rows):
    sim = [[0.0] * len(rows) for _ in rows]
    for a, row in enumerate(rows):
        for b in range(a + 1, len(rows)):
            sim[a][b] = sim[b][a] = sum(map(operator.mul, row, rows[b]))
    return sim


def one_side(alike, other, eligible):
    scores = []
    for t, pool in enumerate(eligible):
        if not pool:
            continue
        near = alike[t]
        best = heapq.nsmallest(NALIKE, pool, key=lambda u: (-near[u], u))
        far = other[t]
        scores.append(sum(far[u] for u in best) / len(best) - sum(far[u] for u in pool) / len(pool))
    return sum(scores) / len(scores)


def statistic(lines, types, opt):
    left = likeness(vectors(lines, types, -1, opt))
    right = likeness(vectors(lines, types, 1, opt))
    a = one_side(left, right, types.eligible)
    b = one_side(right, left, types.eligible)
    return (a + b) / 2, a, b


def shuffles(lines, types, opt, seed, count):
    rng = random.Random(seed)
    values = []
    for _ in range(count):
        mixed = [list(line) for line in lines]
        for line in mixed:
            rng.shuffle(line)
        values.append(statistic(mixed, types, opt)[0])
    return values


def recount(path, reading, opt, count=NSHUFFLE):
    lines = b_lines(path, opt)
    types = Types(lines, opt)
    n, a, b = statistic(lines, types, opt)
    row = {"reading": reading, "tokens": sum(map(len, lines)), "lines": len(lines),
           "N": n, "left_alike": a, "right_alike": b}
    values = shuffles(lines, types, opt, f"967:{reading}", count) if count else []
    if values:
        spread = statistics.stdev if opt["sd"] == "sample" else statistics.pstdev
        mean, sd = statistics.fmean(values), spread(values)
        row.update(shuffle_mean=mean, shuffle_sd=sd, z=(n - mean) / sd)
    return row, values


def write_csv(path, header, rows):
    with open(path, "w", encoding="ascii", newline="") as handle:
        for row in [header] + rows:
            handle.write(",".join(str(x) for x in row) + "\n")


def main(dl, out):
    below_normal()
    os.makedirs(out, exist_ok=True)
    header = ["reading", "tokens", "lines", "N", "left_alike", "right_alike",
              "shuffle_mean", "shuffle_sd", "z"]
    rows, draws = [], []
    for reading, name in READINGS:
        row, values = recount(os.path.join(dl, "ivtff", name), reading, REVIEWED)
        rows.append([row[k] for k in header])
        draws += [[reading, i, v] for i, v in enumerate(values)]
    write_csv(os.path.join(out, "recount.csv"), header, rows)
    write_csv(os.path.join(out, "shuffles.csv"), ["reading", "draw", "N"], draws)


if __name__ == "__main__":
    main(*sys.argv[1:3])

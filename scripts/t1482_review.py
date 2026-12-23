"""Recount sheet distances and order controls from the normalized ZL transcription."""
import csv
import hashlib
import math
import random
import re
import sys
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import accumulate, chain, combinations, islice, permutations, product
from pathlib import Path
from statistics import fmean

DRAWS = 10000
SEEDS = range(21, 26)
ORDERS = ("nest", "binding", "shuffle")
GLYPH = re.compile(r"c[tkpf]h|[cs]h|[a-z]")
SOURCE = "bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc"


def save(path, rows):
    with path.open("w", newline="") as file:
        writer = csv.writer(file, lineterminator="\n")
        for row in rows:
            writer.writerow([format(x, ".11f") if isinstance(x, float) else x for x in row])


@lru_cache(None)
def units(word):
    return tuple(GLYPH.findall(word))


def manuscript(lines, keep):
    meta, pages = {}, defaultdict(list)
    for line in lines:
        h = re.match(r"<(f\d+[rv])\d?>\s*<!(.*)>", line)
        if h:
            meta.setdefault(h[1], dict(re.findall(r"\$(\w)=(\w+)", h[2])))
        m = re.match(r"<(f\d+[rv])\d?\.\d+,[@+*=~&]?P\w?>\s*(.*)", line)
        if not m:
            continue
        t = re.sub(r"\[([^\]:]*)(?::[^\]]*)?\]", r"\1", m[2])
        t = re.sub(r"<[^>]*>", "", t.replace("<->", "."))
        t = re.sub(r"\{([^}]*)\}", r"\1" if keep else "", t)
        words = [units(w) for w in re.split("[.,]", t) if re.fullmatch("[a-z]+", w)]
        if words:
            pages[m[1]].extend(words)
    quires = list(dict.fromkeys(meta[p]["Q"] for p in pages))
    capacity = {p: w for p, w in pages.items()
                if len(w) >= 30 and meta[p].get("L") in ("A", "B")}
    return meta, capacity, quires


def layout(meta, pages):
    sides = {}
    halves = [defaultdict(list), defaultdict(list)]
    for p in pages:
        h = meta[p]
        if "B" in h and h["F"] in "abcdefuvwxyz":
            side = int(h["F"] in "uvwxyz")
            key = (h["Q"], h["L"], int(h["B"]))
            halves[side][key].append(p)
            sides[p] = key + (side,)
    pairs = defaultdict(list)
    for left, right in product(*halves):
        i, j = left[2], right[2]
        if left[:2] == right[:2] and i != j:
            label = left[0] + left[1] + str(i + j)
            matches = list(product(halves[0][left], halves[1][right]))
            pairs[label].append((abs(i-j), matches))
    return sides, {k: g for k, g in pairs.items() if len(set(x for x, _ in g)) > 1}


def template(lines):
    sizes, freq = [], Counter()
    active = False
    for line in lines:
        if re.match(r"<f\w+>\s+<!", line):
            active = "$L=B" in line
            if active:
                sizes.append([])
        m = re.match(r"<f\w+\.\d+\w*,.P[^>]*>\s*(.*)", line)
        if active and m:
            text = re.sub(r"<![^>]*>", "", m[1])
            text = re.sub(r"<[^>]*>", " ", text)
            text = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", text)
            text = re.sub(r"@\d+;?", "?", re.sub("[{}]", "", text))
            parts = re.split(r"[.,\s]+", re.sub("[!%]", "", text))
            words = [w for w in parts if re.fullmatch("[a-z]+", w)]
            if words:
                sizes[-1].append(len(words))
                freq.update(words)
    bank, weights = zip(*freq.most_common(147))
    return [s for s in sizes if len(s) > 1], bank, list(accumulate(weights))


# The order of the local edit inventory determines the seeded draws.
EDITS = [x.split("/") for x in (
    "e/ee ee/e ee/eee ch/sh sh/ch k/t t/k a/o o/a ol/or or/ol al/ar ar/al ol/al or/ar "
    "dy$/y$ y$/dy$ aiin/ain ain/aiin ^o/^qo ^qo/^o ^/^o ^ch/^ ^/^ch ^/^l ch/che "
    "che/ch k/ckh t/cth y$/$ $/y$ d/l l/r r/l edy$/ey$ ey$/edy$ in$/r$ ^d/^ ^/^d "
    "^s/^ ^y/^ p/t f/k").split()]
ENDS = [("y","am"), ("in","m"), ("r","m"), ("l","m"), ("","g")]
CUTS = "aiin ain ar or al ol am dy s y".split()


def edit(r, word):
    marked = "^" + word + "$"
    for _ in range(8):
        a, b = r.choice(EDITS)
        at = [i for i in range(len(marked)) if marked.startswith(a, i)]
        if at:
            i = r.choice(at)
            changed = (marked[:i] + b + marked[i+len(a):])[1:-1]
            if changed != word and 1 <= len(changed) <= 12:
                return changed
    return word


def stylize(r, w, row, width, force):
    if force or r.random() > .5366996019084022:
        w = edit(r, w)
        if r.random() < .21820374076429747:
            w = edit(r, w)
    if row and r.random() < .626016378321292:
        last = row[-1][-1]
        if last == "y" and w.startswith("o"):
            w = "q" + w
        elif ((last in "rlns" and w.startswith("qo")) or
              (last in "rl" and w.startswith("d") and len(w) > 2)):
            w = w[1:]
    if not row and r.random() < .98:
        w = r.choice("dsyptoqk") + w[int(r.random() < .5 and len(w) > 2):]
    if len(row) + 1 == width and row and r.random() < .3466925582439685:
        for a, b in r.sample(ENDS, len(ENDS)):
            if w.endswith(a) and len(w) > len(a):
                w = w[:len(w)-len(a)] + b
                break
    if len(row) + 1 < width and len(w) >= 4 and r.random() < .23628795930373034:
        for c in r.sample(CUTS, len(CUTS)):
            if w.endswith(c) and len(w)-len(c) >= 2:
                return [w[:-len(c)], c]
    return [w]


def stream(pattern, seed):
    sizes, bank, weights = pattern
    above = .013301853025000561
    near = above + .058541988311086486
    local = near + .32892691907481036
    while True:
        r = random.Random(seed)
        previous = []
        for lengths in sizes:
            written, prior, cursor = [], [], None
            for width in lengths:
                row = []
                while len(row) < width:
                    u, force = r.random(), False
                    if (cursor is not None and cursor + 2 < len(written)
                            and r.random() < .3169532607899566):
                        cursor += 1
                        word = written[cursor]
                    elif prior and u < above:
                        pos = len(row) + r.choice([-1, 0, 0, 1])
                        word = prior[max(0, min(len(prior)-1, pos))]
                    elif row and u < near:
                        word = row[-1 if len(row) < 3 else -r.choice([1, 1, 2, 3])]
                        force = True
                    elif written and u < local:
                        cursor = max(0, len(written)-1-int(r.expovariate(1/60)))
                        word = written[cursor]
                    elif previous and r.random() < .8:
                        word = r.choice(previous)
                    else:
                        word = r.choices(bank, cum_weights=weights)[0]
                    pieces = stylize(r, word, row, width, force)
                    written.extend(pieces)
                    row.extend(pieces)
                    yield from map(units, pieces)
                prior = row
            previous = written
        seed += 1000


def arrange(meta, pages, quires, sides, seed, mode, streams):
    ranks = {}
    r = random.Random(seed)
    for q in sorted({v[0] for v in sides.values()}):
        sheets = sorted({v[2] for v in sides.values() if v[0] == q})
        if mode == "shuffle":
            r.shuffle(sheets)
        ranks.update({(q, s): i for i, s in enumerate(sheets, 1)})

    def key(p):
        q = meta[p]["Q"]
        if mode == "binding" or p not in sides:
            return quires.index(q), 0, meta[p]["P"]
        _, _, s, half = sides[p]
        return quires.index(q), ranks[q, s], 2*half + int(p.endswith("v"))

    supply = {k: iter(v) for k, v in streams.items()}
    return {p: list(islice(supply[meta[p]["L"]], len(pages[p]))) for p in sorted(pages, key=key)}


def moments(pages):
    all_words = list(chain.from_iterable(pages.values()))
    grams = [(0, 1, 1, 8), (-1, None, 1, 6), (0, 2, 2, 8), (-2, None, 2, 8), (0, None, 1, 10)]
    glyphs = [g for g, _ in Counter(chain.from_iterable(all_words)).most_common(14)]
    markers = []
    for a, b, minimum, top in grams:
        counts = Counter(w[a:b] for w in all_words if len(w) >= minimum)
        markers.extend((a, b, x) for x, _ in counts.most_common(top))

    def vector(w):
        return ([w.count(g)/len(w) for g in glyphs] +
                [int(w[a:b] == x) for a, b, x in markers] + [len(w)])

    vecs = {w: vector(w) for w in dict.fromkeys(all_words)}
    result = {}
    for p, words in pages.items():
        cols = zip(*(vecs[w] for w in words))
        result[p] = len(words), [(sum(c), sum(v*v for v in c)) for c in cols]
    return result


def d2(first, second):
    n, a = first
    m, b = second
    terms = []
    for (x, xx), (y, yy) in zip(a, b):
        var = (xx+yy)/(n+m) - ((x+y)/(n+m))**2
        if var > 1e-12:
            terms.append((x/n-y/m)**2/var)
    return 1000*(fmean(terms) - 1/n - 1/m)


def distances(sides, corpus):
    stats = {}
    for lang in "AB":
        stats.update(moments({p: corpus[p] for p, v in sides.items() if v[1] == lang}))
    return lambda a, b: d2(stats[a], stats[b])


def canonical(path):
    return min(path, path[::-1])


def seriate(sides, metric):
    mapping, by_sheet = {}, defaultdict(list)
    for p, (q, _, s, half) in sides.items():
        if q == "M":
            by_sheet[s].append(p)
            if half == 0:
                mapping[int(p[1:-1])] = s
    sheets = tuple(sorted(by_sheet))
    edges = {frozenset([i,j]): fmean(metric(a,b) for a,b in product(by_sheet[i], by_sheet[j]))
             for i,j in combinations(sheets, 2)}
    ranked = sorted((sum(edges[frozenset(edge)] for edge in zip(path, path[1:])), path)
                    for path in permutations(sheets) if path == canonical(path))
    named = [sheets] + [canonical(tuple(mapping[f] for f in order))
                        for order in [(77,78,75,76,79), (76,77,79,75,78)]]
    ranks = [i+1 for p in named for i, (_, path) in enumerate(ranked) if path == p]
    return (len(sheets), len(ranked), *ranks, "-".join(map(str,ranked[0][1])))


@lru_cache(None)
def shuffles(lengths, draws):
    rng = random.Random(5)
    # Index each permuted stratum once. Reuse the index schedule across texts.
    pools = [list(permutations(range(n))) for n in sorted(set(lengths))]
    codes = {len(pool[0]): {perm: i for i, perm in enumerate(pool)} for pool in pools}
    columns = [[] for n in lengths]
    for _ in range(draws):
        for n, col in zip(lengths, columns):
            idx = list(range(n))
            rng.shuffle(idx)
            col.append(codes[n][tuple(idx)])
    return columns


def estimate(groups, draws=DRAWS):
    columns = shuffles(tuple(map(len, groups)), draws)
    denom, obs = 0, 0
    contributions = []
    for g, idx in zip(groups, columns):
        x, y = zip(*g)
        mx, my = fmean(x), fmean(y)
        dx = [v-mx for v in x]
        denom += sum(d*d for d in dx)
        scores = [sum(a*b for a, b in zip(dx, order))
                  for order in permutations([v-my for v in y])]
        obs += scores[0]
        contributions.append(map(scores.__getitem__, idx))
    upper = lower = 0
    for sample in map(sum, zip(*contributions)):
        upper += sample >= obs - denom*1e-12
        lower += sample <= obs + denom*1e-12
    return obs/denom, (upper+1)/(draws+1), (lower+1)/(draws+1), upper, lower


def recount(lines, out, mode, supplies):
    meta, pages, quires = manuscript(lines, mode == "keep")
    sides, groups = layout(meta, pages)
    rows = [("name", "slope", "p", "reverse", "upper", "lower")]
    paths = [("name", "sheets", "paths", "nest", "table14", "table15", "best")]
    detail = [("stratum", "distance", "pages", "mean_d2_x1000")]
    pools = defaultdict(list)

    def evaluate(name, words, rank=False):
        metric = distances(sides, words)
        if rank:
            paths.append((name, *seriate(sides, metric)))
        values = {}
        for k, entries in groups.items():
            values[k] = []
            for x, pairs in entries:
                y = fmean(metric(a, b) for a, b in pairs)
                if name == "all":
                    detail.append((k, x, " ".join(a+"-"+b for a,b in pairs), y))
                values[k].append((x, y))
        rows.append((name, *estimate(list(values.values()))))
        return values

    for seed in SEEDS:
        for kind in ORDERS:
            book = arrange(meta, pages, quires, sides, seed, kind, supplies[seed])
            pool = pools[kind]
            pool.extend(evaluate(kind+str(seed), book, kind=="nest").values())
            if seed in (23,25):
                rows.append((kind+str(seed-20), *estimate(pool)))
    tests = {r[0]: r for r in rows}
    pos = sum(tests["nest"+str(i)][2] < .05 for i in SEEDS)
    neg = [2*min(tests[k+"5"][2:4]) for k in ORDERS[1:]]
    print(mode, "controls", pos, neg, "pass", pos >= 4 and min(neg) >= .05, flush=True)
    data = evaluate("all", pages, True)
    print(mode, rows[-1], paths[-1], flush=True)
    for name in ["langA", "langB", *sorted({k[0] for k in data})]:
        rows.append((name, *estimate([g for k,g in data.items() if name in (k[0], "lang"+k[1])])))
    for suffix, table in zip(("scores", "paths", "pairs"), (rows, paths, detail)):
        save(out/(mode+"_"+suffix+".csv"), table)


def main(data, out):
    raw = (data/"ivtff/ZL3b-n.txt").read_bytes()
    if hashlib.sha256(raw).hexdigest() != SOURCE:
        raise SystemExit("Unexpected transcription")
    lines = raw.decode().splitlines()
    pattern = template(raw.decode("latin-1").splitlines())
    needed = Counter()
    for flag in (True, False):
        h, pages, _ = manuscript(lines, flag)
        for lang in "AB":
            needed[lang] = max(needed[lang], sum(len(ws) for p,ws in pages.items() if h[p]["L"] == lang))
    supplies = {s: {k: list(islice(stream(pattern, s+offset), needed[k]))
                    for k, offset in (("A", 0), ("B", 100))} for s in SEEDS}
    for mode in ("delete", "keep"):
        recount(lines, out, mode, supplies)


def toy(mutate):
    m = [(1,1), (0,0)]
    if not math.isclose(
            d2((2,m), (2,[(0,0),(0,0)])), 1000/3):
        raise SystemExit("variance")
    if units("cthchsh") != ("cth","ch","sh"):
        raise SystemExit("units")
    b, p, q, hi, lo = estimate([[(1,1),(3,5)]], 100)
    if b != (3 if mutate else 2) or q != 1 or p != (1+hi)/101 or lo != 100:
        raise SystemExit("shuffle")
    if len({canonical(p) for p in permutations(range(5))}) != 60:
        raise SystemExit("paths")


if __name__ == "__main__":
    if sys.argv[1:] in (["--verify"], ["--mutate"]):
        toy(sys.argv[1] == "--mutate")
    else:
        main(*map(Path, sys.argv[1:]))

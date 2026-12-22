"""T806. Do touching words in B lean to the same length? Plan: results/t806/plan.md.

Usage: t806_tie.py IVTFF_DIR OUTDIR fixture|gate|placebo|score
Residuals are taken from the page mean and then from the mean at the same position in the line.
A D call needs p <= .05 and D >= E1/2. L is the tie among touching pairs of two long words.
The gate exchanges words within their cells before anything reads who touches whom.
"""
import hashlib
import json
import re
import sys
from pathlib import Path
from random import Random

import numpy as np

SEED, RUNS, DRAWS, ALPHA = 806, 200, 999, .05
FILES = {"ZL": "ZL3b-n.txt", "IT": "IT2a-n.txt"}
DRIFT_WORDS, SPLIT = 10, .06
SHORTEN = {"ZL": .045, "IT": .010}  # glyphs per word, F771's B interior slopes
HEADER = re.compile(r"<(f\w+)>\s+<!(.*?)>")
LOCUS = re.compile(r"<(f\w+)\.\w+,[@+*=&~/!]P\w?>\s*(.*)")


def check(ok, message):
    if not ok:
        sys.exit(f"check failed: {message}")


def parse(text):
    """One locus as a list of (glyph units, segment); a drawing gap starts a new segment.

    Every written word keeps its place, so none of its neighbors come to touch. One with nothing
    left to read becomes ("?",), which is never eligible.
    """
    text = re.sub(r"<!.*?>", "", text).replace("<~>", "<->")
    text = re.sub(r"<(?!->)[^>]*>", "", text)
    text = re.sub(r"\[([^:\]]*):[^\]]*\]", lambda m: m[1] or "'", text)
    segments = [s for s in (s.strip(" .,") for s in text.split("<->")) if s]
    return [(tuple(re.findall(r"@\d+;|c[tkpf]h|ch|sh|.", re.sub(r"[{}']", "", w))) or ("?",), g)
            for g, s in enumerate(segments) for w in re.split(r"[.,\s]+", s)]


def read(lines, language):
    """Pages of one Currier language, each a list of (words, paragraph first line)."""
    pages, keep = {}, None
    for line in lines:
        if m := HEADER.match(line):
            keep = m[1] if dict(re.findall(r"\$(\w)=(\w)", m[2])).get("L") == language else None
        elif (m := LOCUS.match(line)) and m[1] == keep:
            if words := parse(m[2]):
                pages.setdefault(keep, []).append((words, "<%>" in m[2]))
    return list(pages.values())


class Layout:
    """The eligible word slots, their pairs at each distance and their exchange cells."""

    def __init__(self, pages):
        page, line, pos, index, first, length, cell, cells = [], [], [], [], [], [], [], {}
        self.slots, self.tokens = [], []
        at, line_id, running, self.words = {}, 0, 0, 0
        for p, rows in enumerate(pages):
            for n, (words, starts) in enumerate(rows):
                for k, (w, g) in enumerate(words):
                    self.words += 1
                    running += 1
                    gap = any(words[j][1] != g for j in (k - 1, k + 1) if 0 <= j < len(words))
                    if not 2 <= k < len(words) - 1 or gap or any("?" in u for u in w):
                        continue
                    at[p, n, k] = (len(page), g)
                    self.slots.append((p, n, k))
                    self.tokens.append(w)
                    page.append(p)
                    line.append(line_id)
                    pos.append(k)
                    index.append(running)
                    first.append(starts)
                    length.append(len(w))
                    cell.append(cells.setdefault((p, w[0], starts), len(cells)))
                line_id += 1
        self.page, self.line, self.pos = map(np.array, (page, line, pos))
        self.index, self.cell = np.array(index), np.array(cell)
        self.length = np.array(length, float)
        self.pairs, self.apart = [], []
        for k in (1, 2, 3):
            same = [(i, at[p, n, c + k][0]) for (p, n, c), (i, g) in at.items()
                    if (p, n, c + k) in at and at[p, n, c + k][1] == g]
            below = [(i, at[p, n + 2, c + k][0]) for (p, n, c), (i, _) in at.items() if (p, n + 2, c + k) in at]
            self.pairs.append(np.array(same).reshape(-1, 2).T)
            self.apart.append(np.array(below).reshape(-1, 2).T)
        self.order = np.argsort(self.cell, kind="stable")
        counts = np.bincount(self.page)
        self.counts = counts[self.page]
        self.onehot = np.zeros((len(self.pos), self.pos.max() + 1))
        self.onehot[np.arange(len(self.pos)), self.pos] = 1
        self.onehot /= np.maximum(self.onehot.sum(0), 1)

    def shuffles(self, rng, draws):
        """Index arrays that exchange the values within cells."""
        out = np.empty((draws, len(self.cell)), np.int32)
        for d in range(draws):
            out[d, np.argsort(self.cell + rng.random(len(self.cell)) * .999999)] = self.order
        return out

    def median(self, x):
        order = np.lexsort((x, self.page))
        sizes = np.bincount(self.page)
        start = np.cumsum(sizes) - sizes
        kept = sizes > 0
        mid = np.zeros(len(sizes))
        mid[kept] = (x[order][start[kept] + (sizes[kept] - 1) // 2] + x[order][start[kept] + sizes[kept] // 2]) / 2
        return mid[self.page]


def residuals(layout, data, mean):
    """Rows of lengths less the page mean, then less the mean at the same position in the line."""
    data = data - mean
    return data - (data @ layout.onehot)[:, layout.pos]


def test(layout, x, shuffles, pairs=None):
    """E1-E3, D and L against the exchange null, with one-sided p values."""
    pairs = layout.pairs if pairs is None else pairs
    mean = np.bincount(layout.page, x)[layout.page] / layout.counts
    long = x > layout.median(x)
    s = np.empty((3, len(shuffles) + 1))
    both = np.empty(len(shuffles) + 1)
    for start in range(0, len(shuffles) + 1, 100):
        block = shuffles[max(start - 1, 0):start + 99]
        data, flags = x[block], long[block]
        if start == 0:
            data, flags = np.vstack([x, data]), np.vstack([long, flags])
        data = residuals(layout, data, mean)
        if start == 0:
            v = np.mean(data[0] ** 2)
        for k, (i, j) in enumerate(pairs):
            product = data[:, i] * data[:, j]
            s[k, start:start + len(data)] = product.mean(1)
            if k == 0:
                mask = flags[:, i] & flags[:, j]
                both[start:start + len(data)] = (product * mask).sum(1) / mask.sum(1)
    e = (s - s[:, 1:].mean(1, keepdims=True)) / v
    d = e[0] - (e[1] + e[2]) / 2
    ell = (both - both[1:].mean()) / v
    p = lambda values: float((1 + np.sum(values[1:] >= values[0] - 1e-12)) / len(values))
    return {"E1": float(e[0, 0]), "E2": float(e[1, 0]), "E3": float(e[2, 0]), "D": float(d[0]),
            "L": float(ell[0]), "pE1": p(e[0]), "pE2": p(e[1]), "pD": p(d), "pL": p(ell)}


def d_call(got):
    return got["pD"] <= ALPHA and got["D"] >= got["E1"] / 2


def latent(layout, kind, weight, rng):
    """A score per slot with the wanted tie: lag-1 matching, slow drift or one level per line."""
    noise = rng.standard_normal(len(layout.cell))
    if kind == "match":
        e = rng.standard_normal(layout.words + 2)
        shared = (e[layout.index] + e[layout.index + 1]) / np.sqrt(2)
    elif kind == "drift":
        rho = np.exp(-1 / DRIFT_WORDS)
        steps = rng.standard_normal(layout.words + 1) * np.sqrt(1 - rho * rho)
        walk = np.empty_like(steps)
        walk[0] = rng.standard_normal()
        for t in range(1, len(walk)):
            walk[t] = rho * walk[t - 1] + steps[t]
        shared = walk[layout.index]
    else:
        shared = rng.standard_normal(layout.line[-1] + 1)[layout.line]
    return np.sqrt(weight) * shared + np.sqrt(1 - weight) * noise


def assign(layout, x, score):
    """Hand each cell's lengths to its slots in the order of the score."""
    out = np.empty_like(x)
    out[np.lexsort((score, layout.cell))] = x[np.lexsort((x, layout.cell))]
    return out


class Arm:
    def __init__(self, layout, shuffles):
        self.layout, self.shuffles = layout, shuffles
        self.mean = np.bincount(layout.page, layout.length)[layout.page] / layout.counts
        self.v = np.mean(residuals(layout, layout.length[None], self.mean) ** 2)
        i, j = layout.pairs[0]
        null = residuals(layout, layout.length[shuffles[:200]], self.mean)
        self.null1 = np.mean(null[:, i] * null[:, j])

    def e1(self, x):
        r = residuals(self.layout, x[None], self.mean)[0]
        i, j = self.layout.pairs[0]
        return (np.mean(r[i] * r[j]) - self.null1) / self.v

    def plant(self, kind, weight, rng):
        x = self.layout.length[self.layout.shuffles(rng, 1)[0]]
        if kind == "nothing":
            return x
        if kind == "shorten":
            return x - weight * (self.layout.pos - self.layout.pos.mean())
        return assign(self.layout, x, latent(self.layout, kind, weight, rng))

    def weight(self, kind, target, seed):
        """The latent weight that gives the target E1 on average, from 40 pilot exchanges."""
        low, high = 0., 1.
        for _ in range(14):
            mid = (low + high) / 2
            rng = np.random.default_rng(seed)
            got = np.mean([self.e1(self.plant(kind, mid, rng)) for _ in range(40)])
            low, high = (mid, high) if got < target else (low, mid)
        check(high < 1, f"{kind} cannot reach {target}")
        return (low + high) / 2


def split_words(pages, layout, rng):
    """The pages after one exchange, with a share of all words cut in two."""
    moved = {slot: layout.tokens[source] for slot, source in zip(layout.slots, layout.shuffles(rng, 1)[0])}
    out = []
    for p, rows in enumerate(pages):
        page = []
        for n, (words, starts) in enumerate(rows):
            row = []
            for k, (w, g) in enumerate(words):
                w = moved.get((p, n, k), w)
                if len(w) > 1 and rng.random() < SPLIT:
                    cut = rng.integers(1, len(w))
                    row += [(w[:cut], g), (w[cut:], g)]
                else:
                    row.append((w, g))
            page.append((row, starts))
        out.append(page)
    return out


def stream(*parts):
    """A numpy generator drawn from Random(806) and a label."""
    return np.random.default_rng(Random(" ".join(map(str, (SEED, *parts)))).getrandbits(64))


def load(ivtff, name, language):
    raw = (ivtff / FILES[name]).read_bytes()
    pages = read(raw.decode("latin-1").splitlines(), language)
    layout = Layout(pages)
    meta = {"file": FILES[name], "sha256": hashlib.sha256(raw).hexdigest(), "pages": len(pages),
            "words": layout.words, "eligible": len(layout.cell), "pairs": [len(i) for i, _ in layout.pairs],
            "apart": [len(i) for i, _ in layout.apart]}
    return pages, layout, meta


def save(out, name, result):
    (out / f"{name}.json").write_text(json.dumps(result, indent=1) + "\n")


ARMS = {  # plant, target E1, statistic, bound on calls, whether it is a floor
    "match-half": ("match", .035, "D", 160, True),
    "match": ("match", .07, "L", 150, True),
    "nothing": ("nothing", 0, "D", 20, False),
    "drift": ("drift", .07, "D", 20, False),
    "line": ("line", .07, "D", 20, False),
    "shorten": ("shorten", None, "D", 20, False),
    "split": ("split", None, "L", 20, False),
}


def gate(ivtff, out):
    result = {"runs": RUNS, "draws": DRAWS, "pass": True}
    for name in FILES:
        pages, layout, meta = load(ivtff, name, "B")
        arm = Arm(layout, layout.shuffles(stream(name, "null"), DRAWS))
        result[name] = {"input": meta, "arms": {}}
        for label, (kind, target, statistic, bound, floor) in ARMS.items():
            weight = SHORTEN[name] if kind == "shorten" else 0
            if target:
                weight = arm.weight(kind, target, Random(f"{SEED} {name} {label} pilot").getrandbits(64))
            rng, got = stream(name, label), []
            for _ in range(RUNS):
                if kind == "split":
                    cut = Layout(split_words(pages, layout, rng))
                    got.append(test(cut, cut.length, cut.shuffles(rng, DRAWS)))
                else:
                    got.append(test(layout, arm.plant(kind, weight, rng), arm.shuffles))
            calls = {"D": sum(map(d_call, got)), "L": sum(g["pL"] <= ALPHA for g in got),
                     "E1": sum(g["pE1"] <= ALPHA for g in got)}
            passed = calls[statistic] >= bound if floor else calls[statistic] <= bound
            result["pass"] &= passed
            result[name]["arms"][label] = {
                "weight": weight, "mean": {k: float(np.mean([g[k] for g in got])) for k in ("E1", "E2", "E3", "D", "L")},
                "calls": calls, "judged": statistic, "bound": (">=" if floor else "<=") + str(bound), "pass": passed}
            print(name, label, calls, "pass" if passed else "FAIL", flush=True)
    print("gate", "pass" if result["pass"] else "FAIL")
    save(out, "gate", result)


def placebo(ivtff, out):
    result = {"testable": True}
    for name in FILES:
        _, layout, meta = load(ivtff, name, "B")
        got = test(layout, layout.length, layout.shuffles(stream(name, "null"), DRAWS), layout.apart)
        result[name] = {"input": meta, **got}
        result["testable"] &= got["pD"] > ALPHA and got["pE1"] > ALPHA
        print(name, {k: round(v, 4) for k, v in got.items()})
    print("testable", result["testable"])
    save(out, "placebo", result)


def score(ivtff, out):
    for name, key in (("gate", "pass"), ("placebo", "testable")):
        path = out / f"{name}.json"
        check(path.exists() and json.loads(path.read_text())[key], f"{name} has not passed")
    result = {}
    for language in "BA":
        for name in FILES:
            _, layout, meta = load(ivtff, name, language)
            got = test(layout, layout.length, layout.shuffles(stream(name, "null", language), DRAWS))
            result.setdefault(language, {})[name] = {"input": meta, **got, "call": d_call(got)}
            print(language, name, {k: round(v, 4) for k, v in got.items()}, "call", d_call(got))
    b = result["B"].values()
    result["verdict"] = ("supported" if all(g["call"] for g in b) else
                         "refuted" if all(g["pE1"] > ALPHA for g in b) else "undecided")
    result["long_pairs"] = all(g["pL"] <= ALPHA for g in b)
    print("verdict", result["verdict"], "long pairs", result["long_pairs"])
    save(out, "score", result)


def brute(layout, shuffles):
    """E1, E2, E3, D and L written out word by word, as a check on test()."""
    n = len(layout.cell)
    rows = [layout.length.tolist()] + [layout.length[s].tolist() for s in shuffles]
    totals, longs = [[], [], []], []
    for x in rows:
        r, long = list(x), [False] * n
        for p in set(layout.page.tolist()):
            own = [i for i in range(n) if layout.page[i] == p]
            values = sorted(x[i] for i in own)
            median = (values[(len(values) - 1) // 2] + values[len(values) // 2]) / 2
            for i in own:
                r[i] = x[i] - sum(values) / len(values)
                long[i] = x[i] > median
        for k in set(layout.pos.tolist()):
            own = [i for i in range(n) if layout.pos[i] == k]
            shift = sum(r[i] for i in own) / len(own)
            for i in own:
                r[i] -= shift
        if not longs:
            v = sum(a * a for a in r) / n
        for k, (i, j) in enumerate(layout.pairs):
            totals[k].append(sum(r[a] * r[b] for a, b in zip(i, j)) / len(i))
        both = [r[a] * r[b] for a, b in zip(*layout.pairs[0]) if long[a] and long[b]]
        longs.append(sum(both) / len(both))
    centred = lambda values: (values[0] - sum(values[1:]) / len(shuffles)) / v
    e = [centred(t) for t in totals]
    return {"E1": e[0], "E2": e[1], "E3": e[2], "D": e[0] - (e[1] + e[2]) / 2, "L": centred(longs)}


def made_up(rng, pages, lines, tied):
    """IVTFF lines of ten words; tied, places 1-2, 3-4 and so on hold one length twice."""
    out = []
    for p in range(1, pages + 1):
        out.append(f"<f{p}r>      <! $L=B>")
        for n in range(1, lines + 1):
            if tied:
                lengths = [v for v in (rng.randint(2, 8) for _ in range(5)) for _ in range(2)]
            else:
                lengths = [rng.randint(2, 8) for _ in range(10)]
            out.append(f"<f{p}r.{n},@P0>   " + ".".join("o" * v for v in lengths))
    return out


def fixture(ivtff, out):
    got = parse("<%>daiin.cthol,shedy<->qo@221;y.[cph:ckh]y.{c'h}y<!a.b><~><@H=2>?ol.[:y].dal<$>")
    check(got == [(tuple("daiin"), 0), (("cth", "o", "l"), 0), (("sh", "e", "d", "y"), 0),
                  (("q", "o", "@221;", "y"), 1), (("cph", "y"), 1), (("ch", "y"), 1),
                  (("?", "o", "l"), 2), (("?",), 2), (tuple("dal"), 2)], f"parse {got}")

    words = "ol.or.al.ar.dy.?.ey.am.an.ot.ok.os"
    layout = Layout(read(["<f1r>  <! $L=B>", f"<f1r.1,@P0>  <%>{words}<$>"], "B"))
    check(layout.pos.tolist() == [2, 3, 4, 6, 7, 8, 9, 10], f"eligible {layout.pos}")
    touching = {(int(layout.pos[i]), int(layout.pos[j])) for i, j in zip(*layout.pairs[0])}
    check(touching == {(2, 3), (3, 4), (6, 7), (7, 8), (8, 9), (9, 10)}, f"a dropped word joined {touching}")
    gapped = Layout(read(["<f1r>  <! $L=B>", "<f1r.1,@P0>  ol.or.al.ar.dy<->ey.am.an.ot.ok"], "B"))
    check(gapped.pos.tolist() == [2, 3, 6, 7, 8], f"gap {gapped.pos}")
    check([len(i) for i, _ in gapped.pairs] == [3, 1, 0], "a pair crossed the gap")

    small = Layout(read(made_up(Random(SEED), 3, 6, True), "B"))
    shuffles = small.shuffles(stream("fixture"), 19)
    mine, direct = test(small, small.length, shuffles), brute(small, shuffles)
    for key, value in direct.items():
        check(abs(mine[key] - value) < 1e-9, f"{key}: {mine[key]} against {value}")

    result = {}
    for tied in (True, False):
        layout = Layout(read(made_up(Random(SEED), 40, 20, tied), "B"))
        got = test(layout, layout.length, layout.shuffles(stream("fixture", tied), DRAWS))
        result["tied" if tied else "loose"] = got
        print("tied" if tied else "loose", {k: round(v, 4) for k, v in got.items()}, "call", d_call(got))
    # Of the six eligible touching pairs on a line, three hold one length twice.
    check(d_call(result["tied"]) and .4 < result["tied"]["E1"] < .6 and abs(result["tied"]["E2"]) < .1, "tie missed")
    check(not d_call(result["loose"]) and abs(result["loose"]["E1"]) < .1, "tie seen where none is")
    save(out, "fixture", result)
    print("fixture pass")


def main():
    check(len(sys.argv) == 4 and sys.argv[3] in ("fixture", "gate", "placebo", "score"), __doc__)
    ivtff, out = Path(sys.argv[1]), Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    {"fixture": fixture, "gate": gate, "placebo": placebo, "score": score}[sys.argv[3]](ivtff, out)


if __name__ == "__main__":
    main()

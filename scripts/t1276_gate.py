"""T806's gate arms, rebuilt after its code was read. None of them decides the verdict."""
import math
import random
import statistics
from operator import mul

from t1276_recount import FILES, NAMES, Null, Text, ratios, read_pages, rows

RUNS, FIXED_DRAWS, OWN_DRAWS = 200, 999, 199
SHORTEN = {"ZL": .045, "IT2a": .010}
ARMS = {  # plant, target E1, statistic judged
    "match-half": ("match", .035, "D"),
    "match": ("match", .07, "L"),
    "nothing": ("nothing", None, "D"),
    "drift": ("drift", .07, "D"),
    "line": ("line", .07, "D"),
    "shorten": ("shorten", None, "D"),
    "split": ("split", None, "L"),
}


def assign(text, x, score):
    """Hand each cell's lengths to its slots in the order of the score."""
    slots = sorted(range(text.n), key=lambda i: (text.cell_of[i], score[i]))
    values = sorted(range(text.n), key=lambda i: (text.cell_of[i], x[i]))
    out = x[:]
    for slot, source in zip(slots, values):
        out[slot] = x[source]
    return out


def latent(text, kind, weight, rng):
    gauss = rng.gauss
    if kind == "match":
        e = [gauss(0, 1) for _ in range(text.words + 2)]
        shared = [(e[i] + e[i + 1]) / math.sqrt(2) for i in text.index]
    elif kind == "drift":
        rho = math.exp(-1 / 10)
        walk = [gauss(0, 1)]
        for _ in range(text.words):
            walk.append(rho * walk[-1] + math.sqrt(1 - rho * rho) * gauss(0, 1))
        shared = [walk[i] for i in text.index]
    else:
        level = [gauss(0, 1) for _ in range(text.lines)]
        shared = [level[i] for i in text.line]
    a, b = math.sqrt(weight), math.sqrt(1 - weight)
    return [a * s + b * gauss(0, 1) for s in shared]


def plant(text, kind, weight, rng):
    x = text.exchange(rng)
    if kind == "nothing":
        return x
    if kind == "shorten":
        middle = statistics.fmean(text.pos)
        return [v - weight * (pos - middle) for v, pos in zip(x, text.pos)]
    return assign(text, x, latent(text, kind, weight, rng))


def tune(text, kind, target, null1, v, seed):
    """The latent weight giving the target E1 on average over 40 pilot plants."""
    i, j = text.pairs[1]

    def e1(x):
        r = text.residuals(x, text.frame[0])
        return (sum(map(mul, map(r.__getitem__, i), map(r.__getitem__, j))) / len(i) - null1) / v

    low, high = 0.0, 1.0
    for _ in range(14):
        mid = (low + high) / 2
        rng = random.Random(seed)
        got = statistics.fmean(e1(plant(text, kind, mid, rng)) for _ in range(40))
        low, high = (mid, high) if got < target else (low, mid)
    assert high < 1, (kind, target)
    return (low + high) / 2


def judged(text, x, moments=None, rng=None, draws=0):
    """One run: E1 to L and their p values, against a given null or one drawn from x."""
    frame = text.frame_of(x)
    observed = text.moments(x, text.pairs, frame)
    if moments is None:
        moments = [text.moments(text.exchange(rng, x), text.pairs, frame) for _ in range(draws)]
    return Null(moments, observed[4]).judge(ratios(observed, observed[4]))


def split_book(book, text, rng):
    """One exchange, then 6% of all words cut in two."""
    moved = {w: book[w[0]][w[1]][0][w[2]][0] for w in text.where}
    order = text.exchange(rng, list(range(text.n)))
    swapped = {slot: moved[text.where[source]] for slot, source in zip(text.where, order)}
    out = []
    for p, lines in enumerate(book):
        page = []
        for n, (row, opens) in enumerate(lines):
            new = []
            for i, (units, segment) in enumerate(row):
                units = swapped.get((p, n, i), units)
                if len(units) > 1 and rng.random() < .06:
                    cut = rng.randrange(1, len(units))
                    new += [(units[:cut], segment), (units[cut:], segment)]
                else:
                    new.append((units, segment))
            page.append((new, opens))
        out.append(page)
    return out


def summary(got, statistic):
    d = sum(g["D"]["p"] <= .05 and g["D"]["value"] >= g["E1"]["value"] / 2 for g in got)
    calls = {"D": d, "L": sum(g["L"]["p"] <= .05 for g in got), "E1": sum(g["E1"]["p"] <= .05 for g in got)}
    mean = {k: statistics.fmean(g[k]["value"] for g in got) for k in NAMES}
    sd = {k: statistics.stdev(g[k]["value"] for g in got) for k in NAMES}
    return {"calls": calls, "judged": statistic, "mean": mean, "sd": sd}


def gate(data):
    result = {"runs": RUNS, "fixed_null_draws": FIXED_DRAWS, "own_null_draws": OWN_DRAWS}
    for name, file in FILES.items():
        book = rows(read_pages(data / file), "B")
        text = Text(book)
        rng = random.Random(f"1276 {name} null")
        # exchanging a plant that only permutes within cells gives the same null in every run
        fixed = [text.moments(text.exchange(rng), text.pairs, text.frame) for _ in range(FIXED_DRAWS)]
        null1 = statistics.fmean(m[0] for m in fixed)
        v = text.moments(text.length, text.pairs, text.frame)[4]
        result[name] = {}
        for label, (kind, target, statistic) in ARMS.items():
            weight = SHORTEN[name] if kind == "shorten" else 0
            if target:
                weight = tune(text, kind, target, null1, v, f"1276 {name} {label} pilot")
            rng, got = random.Random(f"1276 {name} {label}"), []
            for _ in range(RUNS):
                if kind == "split":
                    cut = Text(split_book(book, text, rng))
                    got.append(judged(cut, cut.length, rng=rng, draws=OWN_DRAWS))
                elif kind == "shorten":
                    got.append(judged(text, plant(text, kind, weight, rng), rng=rng, draws=OWN_DRAWS))
                else:
                    got.append(judged(text, plant(text, kind, weight, rng), moments=fixed))
            result[name][label] = {"weight": weight, **summary(got, statistic)}
            print(name, label, result[name][label]["calls"], flush=True)
    return result

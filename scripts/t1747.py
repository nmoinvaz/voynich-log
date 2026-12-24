"""T1747: does one page's abbreviation z predict the next page's?

Method: results/t1747/plan.md.

Usage: t1747.py check
       t1747.py counts DL OUT
       t1747.py forecast OUT PART SCRATCH      then  t1747.py merge OUT SCRATCH
       t1747.py control OUT
       t1747.py score DL OUT
"""
import math
import random
import re
import sys
from collections import Counter
from operator import itemgetter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t1736  # noqa: E402

t = t1736.t
# every page cell is built, and the 5-token floor is applied here
t.t1663.MIN_V = 1e-12

PERMS, NULL_SEED, FORECAST_SEED, CONTROL_SEED, NEGATIVE_SEED = 10000, 1747, 17471, 17472, 17473
RHO, COPIES, NEED_COPIES, DRAWS, NEED_DRAWS, MOST_FALSE = 0.3, 1000, 970, 20, 18, 1
FLOOR, MIN_PAIRS, MIN_QUALIFY, ALPHA, SLACK = 5, 3, 4, 0.01, 1e-9
VOYNICH = {"consecutive_r": 0.459, "far_r": 0.139, "D": 0.320}
# the most orders that may reach the observed with p still below ALPHA
MOST_HITS = math.ceil(ALPHA * (PERMS + 1) - 1) - 1


def sides(label):
    """(first, last) page side of a folio label such as 2r or F1v-F2r, or None."""
    parts = [re.fullmatch(r"F?(\d+)([rv])", p) for p in label.split("-")]
    if len(parts) > 2 or not all(parts):
        return None
    at = [2 * int(p[1]) + (p[2] == "v") for p in parts]
    return (at[0], at[-1]) if at[0] <= at[-1] else None


def places_of(ms):
    """The sides of each page in file order, or None if the order cannot be read."""
    if ms["language"] != "Middle Dutch":
        return [(i, i) for i in range(len(ms["pages"]))]
    out = [sides(page["id"].split("/")[1]) for page in ms["pages"]]
    if None in out or any(b[0] < a[0] for a, b in zip(out, out[1:])):
        return None
    return out


def turns(places):
    """Place pairs (a, b) with b the next page after a."""
    first = {}
    for i, (start, _) in enumerate(places):
        first.setdefault(start, []).append(i)
    return [(a, b) for a, (_, end) in enumerate(places) for b in first.get(end + 1, ())]


def pairs_in(order, pairs, scored):
    """The page pairs of one order: order[k] is the page put at place k."""
    a, b = [], []
    for i, j in pairs:
        u, v = order[i], order[j]
        if scored[u] and scored[v]:
            a.append(u)
            b.append(v)
    return a, b


def pearson(x, y):
    n = len(x)
    sx, sy = sum(x), sum(y)
    vx = n * math.sumprod(x, x) - sx * sx
    vy = n * math.sumprod(y, y) - sy * sy
    if vx <= 0 or vy <= 0:
        return None
    return (n * math.sumprod(x, y) - sx * sy) / math.sqrt(vx * vy)


class Orders:
    """A manuscript's observed pairs and its 10,000 shuffled page orders."""

    def __init__(self, places, scored, perms=PERMS, seed=NULL_SEED):
        pairs = turns(places)
        pages = list(range(len(places)))
        self.pairs = pairs_in(pages, pairs, scored)
        self.getters = []
        if len(self.pairs[0]) < MIN_PAIRS:
            return
        self.observed = (itemgetter(*self.pairs[0]), itemgetter(*self.pairs[1]))
        rng = random.Random(seed)
        for _ in range(perms):
            rng.shuffle(pages)
            a, b = pairs_in(pages, pairs, scored)
            self.getters.append((itemgetter(*a), itemgetter(*b)) if len(a) >= MIN_PAIRS else None)

    def r(self, z, getters=None):
        x, y = getters or self.observed
        return pearson(x(z), y(z))

    def hits(self, z, observed, stop=None):
        """Orders with r at or above `observed`, counting up to `stop`."""
        out = 0
        for getters in self.getters:
            r = self.r(z, getters) if getters else None
            if r is None or r >= observed - SLACK:
                out += 1
                if out == stop:
                    break
        return out


def series(n, rho, rng):
    z = [rng.gauss(0, 1)]
    step = math.sqrt(1 - rho * rho)
    for _ in range(n - 1):
        z.append(rho * z[-1] + step * rng.gauss(0, 1))
    return z


def below_alpha(orders, z):
    r = orders.r(z)
    return r is not None and orders.hits(z, r, MOST_HITS + 1) <= MOST_HITS


def copies_below(orders, n, rho, copies, seed):
    if not orders.getters:
        return 0
    rng = random.Random(seed)
    return sum(below_alpha(orders, series(n, rho, rng)) for _ in range(copies))


# counts

def cells_of(design):
    """page id -> (tokens, observed, E, V)."""
    return {c["page"]: (c["tokens"], o, e, v)
            for c, o, e, v in zip(design["cells"], design["observed"], design["E"], design["V"])}


def record(ms, twins):
    places = places_of(ms)
    cells = cells_of(t1736.build(ms, twins))
    pages = []
    for i, page in enumerate(ms["pages"]):
        tokens, _, _, v = cells.get(page["id"], (0, 0, 0.0, 0.0))
        pages.append([page["id"], list(places[i]) if places else None, tokens, v])
    scored = [p[2] >= FLOOR for p in pages]
    pairs = len([1 for a, b in turns(places) if scored[a] and scored[b]]) if places else 0
    return {"language": ms["language"], "twins": len(twins), "order_read": places is not None,
            "pages": len(pages), "scored_pages": sum(scored), "consecutive_pairs": pairs, "cells": pages}


def counts(dl, out):
    corpus = t.t1731_load.corpus(dl)
    theirs = t.load_json(t.t1731_load.ROOT / "results" / "t1731", "counts.json")
    cells = t.load_json(t.t1731_load.ROOT / "results" / "t1736", "counts.json")
    ours, compared = {}, 0
    for key, ms in corpus.items():
        twins = t.twins_of(ms)
        if [[w, f, a] for w, (f, a) in twins.items()] != \
                [[x["word"], x["full"], x["abbreviated"]] for x in theirs[key]["twins"]]:
            raise ValueError(f"{key}: twin list differs from T1731's")
        ours[key] = record(ms, twins)
        mine = {p[0]: (p[2], p[3]) for p in ours[key]["cells"]}
        for page, _, tokens, v in cells[key]["cells"]:
            if tokens >= FLOOR:
                if mine[page][0] != tokens or abs(mine[page][1] - v) > 1e-9:
                    raise ValueError(f"{key}: {page} differs from T1736's cell")
                compared += 1
    print("twin lists equal T1731's;", compared, "cells equal T1736's")
    t.dump(out, "order.json", list(corpus))
    t.dump(out, "counts.json", ours)


# forecast and controls, from counts alone

def orders_of(entry):
    cells = entry["cells"]
    scored = [c[2] >= FLOOR for c in cells]
    return Orders([tuple(c[1]) for c in cells], scored)


def forecast_one(entry):
    if not entry["order_read"] or entry["consecutive_pairs"] < MIN_PAIRS:
        above = 0
    else:
        above = copies_below(orders_of(entry), entry["pages"], RHO, COPIES, FORECAST_SEED)
    return {"pages": entry["pages"], "scored_pages": entry["scored_pages"],
            "consecutive_pairs": entry["consecutive_pairs"], "copies": COPIES, "below_alpha": above,
            "need": NEED_COPIES, "pass": above >= NEED_COPIES}


def forecast(out, part, scratch):
    counted, order = t.load_json(out, "counts.json"), t.load_json(out, "order.json")
    results = {}
    for key in order[part::t.PARTS]:
        results[key] = forecast_one(counted[key])
        print(key, "done", flush=True)
    t.dump(scratch, f"forecast_{part}.json", results)


def merge(out, scratch):
    merged = {}
    for part in range(t.PARTS):
        merged.update(t.load_json(scratch, f"forecast_{part}.json"))
    t.dump(out, "forecast.json", merged)


def qualifying(out):
    forecasts, order = t.load_json(out, "forecast.json"), t.load_json(out, "order.json")
    return [key for key in order if forecasts[key]["pass"]]


def control(out):
    passed = qualifying(out)
    if len(passed) < MIN_QUALIFY:
        raise SystemExit(f"{len(passed)} manuscripts qualify, so nothing more is run")
    key = passed[0]
    entry = t.load_json(out, "counts.json")[key]
    orders = orders_of(entry)
    planted = copies_below(orders, entry["pages"], RHO, DRAWS, CONTROL_SEED)
    false = copies_below(orders, entry["pages"], 0.0, DRAWS, NEGATIVE_SEED)
    t.dump(out, "control.json", {
        "manuscript": key, "copies": DRAWS,
        "positive_below_alpha": planted, "positive_need": NEED_DRAWS,
        "negative_below_alpha": false, "negative_most": MOST_FALSE,
        "pass": planted >= NEED_DRAWS and false <= MOST_FALSE})


# score

def reading(places, pages, design, floor=None):
    """r of consecutive pages' z against its null. `floor` None keeps pages with V of 2 or more."""
    cells = cells_of(design)
    z, scored = [0.0] * len(pages), [False] * len(pages)
    for i, page in enumerate(pages):
        tokens, o, e, v = cells.get(page["id"], (0, 0, 0.0, 0.0))
        if (tokens >= floor and v > 0) if floor else v >= 2:
            z[i], scored[i] = (o - e) / math.sqrt(v), True
    orders = Orders(places, scored)
    out = {"scored_pages": sum(scored), "consecutive_pairs": len(orders.pairs[0])}
    r = orders.r(z) if orders.getters else None
    if r is None:
        return {**out, "r": None, "p": None}
    hits = orders.hits(z, r)
    null = sorted(x for x in (orders.r(z, g) for g in orders.getters if g) if x is not None)
    return {**out, "r": r, "hits": hits, "p": (1 + hits) / (1 + PERMS), "null_median": t.t1663.quantile(null, 50),
            "null_q99": t.t1663.quantile(null, 99), "null_orders_defined": len(null)}


def score_one(ms, twins):
    places, pages = places_of(ms), ms["pages"]
    result = reading(places, pages, t1736.build(ms, twins), FLOOR)
    result["pass"] = result["p"] is not None and result["p"] < ALPHA
    side = {"V_floor_2": reading(places, pages, t1736.build(ms, twins))}
    if ms["language"] == "Middle Dutch":
        side["scribe_and_work_held"] = reading(places, pages, t1736.build(ms, twins, context=True), FLOOR)
        side["ground_truth_pages_only"] = reading(places, pages, t1736.build(ms, twins, gt=True), FLOOR)
        side["machine_read_pages_only"] = reading(places, pages, t1736.build(ms, twins, gt=False), FLOOR)
    return {"language": ms["language"], **result, "not_deciding": side}


def verdict(passes, total):
    if total < MIN_QUALIFY:
        return "undecided"
    return "supported" if 2 * passes >= total else "refuted" if passes == 0 else "mixed"


def score(dl, out):
    if not t.load_json(out, "control.json")["pass"]:
        raise SystemExit("a control failed, so nothing is scored")
    corpus, counted = t.t1731_load.corpus(dl), t.load_json(out, "counts.json")
    results = {}
    for key in qualifying(out):
        twins = t.twins_of(corpus[key])
        if record(corpus[key], twins) != counted[key]:
            raise ValueError(f"{key}: counts differ from the committed file")
        results[key] = score_one(corpus[key], twins)
        print(key, "done", flush=True)
    passes = sum(m["pass"] for m in results.values())
    t.dump(out, "score.json", {"manuscripts": results, "qualifying": len(results), "passes": passes,
                               "verdict": verdict(passes, len(results)), "voynich_T1701_IT2a": VOYNICH})


def check():
    assert MOST_HITS == 99 and (1 + MOST_HITS) / (1 + PERMS) < ALPHA <= (2 + MOST_HITS) / (1 + PERMS)
    assert sides("2r") == (4, 4) and sides("2v") == (5, 5) and sides("14v-15r") == (29, 30)
    assert sides("F1v-F2r") == (3, 4) and sides("23v-24v") == (47, 49) and sides("x") is None
    assert turns([(4, 4), (5, 5), (6, 6), (10, 10), (11, 11)]) == [(0, 1), (1, 2), (3, 4)]
    assert turns([(29, 30), (31, 32), (35, 36)]) == [(0, 1)]
    assert pairs_in([2, 0, 1], [(0, 1), (1, 2)], [True, False, True]) == ([2], [0])
    assert abs(pearson([1, 2, 3], [10, 20, 30]) - 1) < 1e-12 and pearson([1, 1, 1], [1, 2, 3]) is None
    z = series(200000, RHO, random.Random(1))
    assert abs(pearson(z[:-1], z[1:]) - RHO) < 0.01
    # labels to z: pages of 20 tokens whose abbreviated count drifts slowly, then the same counts shuffled
    ones = [4, 5, 6, 8, 9, 11, 12, 14, 15, 16] * 3
    lines, rows = [], []
    for page, k in enumerate(ones[:10] + ones[:10][::-1] + ones[:10]):
        for i in range(20):
            middle = ("dē", True, "de") if i < k else ("de", False, None)
            lines.append((page, [("x", False, None), middle, ("y", False, None), ("x", False, None)],
                          ("s", "w")))
        rows.append({"id": f"H/{page // 2 + 1}{'rv'[page % 2]}/i", "gt": True})
    ms = {"language": "Middle Dutch", "pages": rows, "lines": lines, "stats": {}}
    twins = t.twins_of(ms)
    got = reading(places_of(ms), rows, t1736.build(ms, twins), FLOOR)
    assert got["scored_pages"] == 30 and got["consecutive_pairs"] == 29 and got["r"] > 0.9 and got["p"] < ALPHA
    assert record(ms, twins)["consecutive_pairs"] == 29
    null = Orders(places_of(ms), [True] * 30, perms=2000)
    rng = random.Random(3)
    false = [null.hits(x, null.r(x)) <= 99 for x in (series(30, 0.0, rng) for _ in range(100))]
    assert sum(false) <= 12, sum(false)
    assert verdict(0, 3) == "undecided" and verdict(2, 4) == "supported"
    assert verdict(0, 4) == "refuted" and verdict(1, 4) == "mixed"
    print("check passed")


if __name__ == "__main__":
    phase, *args = sys.argv[1:]
    if phase == "forecast":
        forecast(args[0], int(args[1]), args[2])
    else:
        {"check": check, "counts": counts, "merge": merge, "control": control, "score": score}[phase](*args)

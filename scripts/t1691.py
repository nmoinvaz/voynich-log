"""T1691: within a page, are neighboring paragraphs' twin leans more alike than distant ones?
Method: results/t1691/plan.md.

Usage: t1691.py check | cells|forecast|control|score FILE DL [--out DIR]
"""
import itertools
import math
import random
import sys
from collections import Counter
from operator import itemgetter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import t1663  # noqa: E402
import t1671  # noqa: E402
import t1678  # noqa: E402

CARRY, NOISE_SD = .7, .6
PERMS, NULL_SEED, FORECAST_SEED, CONTROL_SEED, NULL_ARM_SEED = 10000, 1691, 16911, 16912, 16913
COPIES, NEED_COPIES, DRAWS, NEED_DRAWS = 1000, 970, 20, 18
MIN_V, MIN_PARAGRAPHS, ALPHA, SLACK = 1, 3, .01, 1e-9


def layout(paras, design):
    """Scored paragraphs in file order, grouped by page, from the cells' V alone."""
    cells = {}
    for i, cell in enumerate(design["cells"]):
        cells.setdefault((cell["page"], cell["paragraph"]), []).append(i)
    pages = {}
    for page, number, fields, _ in paras:
        ids = cells.get((page, number), [])
        v = math.fsum(design["V"][i] for i in ids)
        if v >= MIN_V - SLACK:
            pages.setdefault(page, []).append(
                {"page": page, "paragraph": number, "language": fields.get("L", "?"), "V": v, "ids": ids,
                 "tokens": sum(design["cells"][i]["tokens"] for i in ids),
                 "pairs": [design["cells"][i]["pair"] for i in ids]})
    return [rows for rows in pages.values() if len(rows) >= MIN_PARAGRAPHS]


def neighbors(a, b):
    return abs(a["paragraph"] - b["paragraph"]) == 1


class Order:
    """The neighbor products of a page layout, as written and under shuffles of each page's order.

    The sum over all pairs of a page does not change with order, so the statistic rises with the
    neighbor sum alone.
    """

    def __init__(self, pages, perms=PERMS, seed=NULL_SEED):
        self.pages = pages
        self.pairs, self.near, where, offset = [], [], [], 0
        for rows in pages:
            n = len(rows)
            index = {}
            for i, j in itertools.combinations(range(n), 2):
                index[i, j] = index[j, i] = len(self.pairs)
                self.pairs.append((offset + i, offset + j))
            self.near.append([(i, j) for i, j in itertools.combinations(range(n), 2) if neighbors(rows[i], rows[j])])
            where.append(index)
            offset += n
        self.paragraphs = offset
        self.n_near = sum(map(len, self.near))
        self.n_far = len(self.pairs) - self.n_near
        zero = len(self.pairs)  # a 0.0 slot, read twice so that itemgetter always returns a tuple
        self.written = itemgetter(*[w[p] for w, near in zip(where, self.near) for p in near], zero, zero)
        rng = random.Random(seed)
        self.orders, self.shuffled = [], []
        for _ in range(perms):
            order = [rng.sample(range(len(rows)), len(rows)) for rows in pages]
            self.orders.append(order)
            self.shuffled.append(itemgetter(
                *[w[o[i], o[j]] for w, o, near in zip(where, order, self.near) for i, j in near], zero, zero))

    def products(self, scores):
        return [scores[i] * scores[j] for i, j in self.pairs] + [0.0]

    def statistic(self, near_sum, total):
        return near_sum / self.n_near - (total - near_sum) / self.n_far

    def judge(self, scores):
        values = self.products(scores)
        total = sum(values)
        observed = sum(self.written(values))
        null = [sum(get(values)) for get in self.shuffled]
        hits = sum(v >= observed - SLACK for v in null)
        null.sort()
        return {"observed": self.statistic(observed, total),
                "neighbor_mean": observed / self.n_near, "distant_mean": (total - observed) / self.n_far,
                "hits": hits, "p": (1 + hits) / (1 + len(null)),
                "null_mean": self.statistic(math.fsum(null) / len(null), total),
                "null_q99": self.statistic(t1663.quantile(null, 99), total),
                "null_max": self.statistic(null[-1], total)}


def scores(order, design, a_counts):
    """Per paragraph, summed O minus E over the root of summed V; up is toward sh, qo and k."""
    return [-math.fsum(a_counts[i] - design["E"][i] for i in row["ids"]) / math.sqrt(row["V"])
            for rows in order.pages for row in rows]


def drift(units, rng):
    """A log-odds per paragraph: .7 of the one above on the same page, plus noise."""
    out, page, value = [], None, 0.0
    for unit in units:
        if unit[0] != page:
            page, value = unit[0], rng.gauss(0, NOISE_SD / math.sqrt(1 - CARRY ** 2))
        else:
            value = CARRY * value + rng.gauss(0, NOISE_SD)
        out.append(value)
    return out


def draw(weights, ones, rng):
    """`ones` of the tokens, each set taken with chance proportional to the product of its weights."""
    n = len(weights)
    total = [[1.0] + [0.0] * ones for _ in range(n + 1)]
    for i in range(n - 1, -1, -1):
        for k in range(1, ones + 1):
            total[i][k] = total[i + 1][k] + weights[i] * total[i + 1][k - 1]
    out, left = [], ones
    for i in range(n):
        # the second test cannot fail by rounding when only the tokens left can make up the count
        if left and (n - i == left or rng.random() * total[i][left] < weights[i] * total[i + 1][left - 1]):
            out.append(i)
            left -= 1
    return out


def planted(design, units, rng):
    """A counts per cell after a redeal within each stratum under the drift, margins kept."""
    odds = [math.exp(x) for x in drift(units, rng)]
    out = [0] * (len(design["cells"]) + 1)
    for ids, numbers, ones in design["strata"]:
        if ones == 0 or ones == len(ids):
            if ones:
                for c in ids:
                    out[c] += 1
            continue
        for i in draw([odds[u] for u in numbers], ones, rng):
            out[ids[i]] += 1
    return out


def design_of(dl, name):
    paras, tokens, design = t1671.design_of(dl, name)
    stored = t1671.load_json(ROOT / "results" / "t1678", f"cells_{name}.json")
    if t1671.cells_record(paras, tokens, design) != stored:
        raise ValueError("cells differ from T1678's")
    return paras, design


def pair_list(order, near):
    return [[rows[0]["page"], a["paragraph"], b["paragraph"]]
            for rows in order.pages for a, b in itertools.combinations(rows, 2) if neighbors(a, b) == near]


def cells_record(order):
    rows = [{k: v for k, v in row.items() if k != "ids"} for page in order.pages for row in page]
    return {"paragraphs": rows,
            "neighbor_pairs": pair_list(order, True), "distant_pairs": pair_list(order, False),
            "counts": {"pages": len(order.pages), "paragraphs": order.paragraphs,
                       "neighbor_pairs": order.n_near, "distant_pairs": order.n_far,
                       "tokens": sum(r["tokens"] for r in rows),
                       "pages_by_language": dict(Counter(p[0]["language"] for p in order.pages))}}


def committed(dl, name, out, perms=PERMS):
    paras, design = design_of(dl, name)
    order = Order(layout(paras, design), perms)
    if t1671.load_json(out, f"cells_{name}.json") != cells_record(order):
        raise ValueError("paragraphs differ from the committed file")
    if not order.n_near or not order.n_far:
        raise SystemExit(f"{name}: no neighbor or no distant pair, so undecided")
    return paras, design, order


def run_cells(dl, name, out):
    paras, design = design_of(dl, name)
    t1671.dump(out, f"cells_{name}.json", cells_record(Order(layout(paras, design), 0)))


def arm(order, design, copies, seed, make):
    rng = random.Random(seed)
    results = [order.judge(scores(order, design, make(rng))) for _ in range(copies)]
    return [r["p"] for r in results], [r["observed"] for r in results]


def summary(values):
    values = sorted(values)
    return {"min": values[0], "median": t1663.quantile(values, 50), "max": values[-1]}


def run_forecast(dl, name, out):
    paras, design, order = committed(dl, name, out)
    p, statistic = arm(order, design, COPIES, FORECAST_SEED, lambda rng: planted(design, paras, rng))
    below = sum(v < ALPHA for v in p)
    t1671.dump(out, f"forecast_{name}.json", {
        "copies": COPIES, "p_below_01": below, "p_below_05": sum(v < .05 for v in p), "need": NEED_COPIES,
        "pass": below >= NEED_COPIES, "p": summary(p), "statistic": summary(statistic)})


def passed(out, stage, name):
    path = out / f"{stage}_{name}.json"
    return path.exists() and t1671.load_json(out, path.name)["pass"]


def run_control(dl, name, out):
    if not passed(out, "forecast", name):
        raise SystemExit(f"{name}: the forecast failed, so nothing more is run")
    paras, design, order = committed(dl, name, out)
    p, statistic = arm(order, design, DRAWS, CONTROL_SEED, lambda rng: planted(design, paras, rng))
    below = sum(v < ALPHA for v in p)
    t1671.dump(out, f"control_{name}.json", {"p": p, "statistic": statistic, "p_below_01": below,
                                             "need": NEED_DRAWS, "pass": below >= NEED_DRAWS})
    p, statistic = arm(order, design, DRAWS, NULL_ARM_SEED, lambda rng: t1663.redeal(design, rng))
    t1671.dump(out, f"null_arm_{name}.json", {"p": p, "statistic": statistic,
                                              "p_below_01": sum(v < ALPHA for v in p),
                                              "p_above_05": sum(v > .05 for v in p)})


def first_paragraph(order, values):
    """Mean over pages of the first paragraph's score less the page's mean score."""
    blocks, offset = [], 0
    for number, rows in enumerate(order.pages):
        page = values[offset:offset + len(rows)]
        offset += len(rows)
        if rows[0]["paragraph"] == 1:
            blocks.append((number, page, math.fsum(page) / len(page)))
    if not blocks:
        return {"pages": 0}
    gaps = [page[0] - mean for _, page, mean in blocks]
    observed = math.fsum(gaps) / len(gaps)
    hits = sum(abs(math.fsum(page[o[n][0]] - mean for n, page, mean in blocks) / len(blocks))
               >= abs(observed) - SLACK for o in order.orders)
    return {"pages": len(blocks), "pages_above_mean": sum(g > 0 for g in gaps), "mean_gap": observed,
            "p_two_sided": (1 + hits) / (1 + len(order.orders))}


def run_score(dl, name, out):
    for gate in sorted({"IT2a", name}):
        if not (passed(out, "forecast", gate) and passed(out, "control", gate)):
            raise SystemExit(f"{gate}: no passed forecast and control, so {name} is not scored")
    paras, design, order = committed(dl, name, out)
    values = scores(order, design, design["observed"])
    groups = {"all": order.judge(values)}
    for language in sorted({rows[0]["language"] for rows in order.pages}):
        part = Order([rows for rows in order.pages if rows[0]["language"] == language])
        if part.n_near and part.n_far:
            groups[f"language {language}"] = part.judge(scores(part, design, design["observed"]))
        sizes = {"pages": len(part.pages), "neighbor_pairs": part.n_near, "distant_pairs": part.n_far}
        groups.setdefault(f"language {language}", {}).update(sizes)
    groups["all"].update({"pages": len(order.pages), "neighbor_pairs": order.n_near, "distant_pairs": order.n_far})
    rows = [{"page": r["page"], "paragraph": r["paragraph"], "score": s}
            for r, s in zip((r for page in order.pages for r in page), values)]
    t1671.dump(out, f"score_{name}.json", {
        "groups": groups, "scores": rows, "verdict": t1671.verdict(groups["all"]["p"]),
        "first_paragraph": first_paragraph(order, values)})


def check():
    t1678.check()
    paras = [("a", k, {"L": "A"}, []) for k in (1, 2, 3, 4)] + [("b", k, {"L": "B"}, []) for k in (1, 2)]
    design = {"cells": [{"page": p, "paragraph": k, "pair": "ch", "tokens": 4}
                        for p, k in (("a", 1), ("a", 2), ("a", 3), ("a", 4), ("b", 1), ("b", 2))],
              "V": [1.0, 1.0, .5, 1.0, 1.0, 1.0], "E": [2.0] * 6}
    # paragraph 3 is under the V floor; page b has only 2 paragraphs
    order = Order(layout(paras, design), 2000, 1)
    assert [r["paragraph"] for r in order.pages[0]] == [1, 2, 4] and len(order.pages) == 1
    assert (order.n_near, order.n_far) == (1, 2)
    values = scores(order, design, [3, 4, 0, 1, 0, 0])
    assert values == [-1.0, -2.0, 1.0]
    got = order.judge(values)
    assert got["observed"] == 2 - (-1 - 2) / 2 and got["neighbor_mean"] == 2 and got["distant_mean"] == -1.5
    # of the three pairs that can be the neighbors only one has the product 2
    assert got["hits"] == sum({o[0][0], o[0][1]} == {0, 1} for o in order.orders)
    assert abs(first_paragraph(order, values)["mean_gap"] + 1 / 3) < 1e-12
    rng = random.Random(2)
    weights, seen = [1.0, 2.0, 3.0, 4.0], Counter()
    for _ in range(60000):
        seen[tuple(draw(weights, 2, rng))] += 1
    total = sum(weights[i] * weights[j] for i, j in itertools.combinations(range(4), 2))
    for i, j in itertools.combinations(range(4), 2):
        assert abs(seen[i, j] / 60000 - weights[i] * weights[j] / total) < .006
    chains = [drift([("a",)] * 3 + [("b",)], rng) for _ in range(40000)]

    def mean_product(i, j):
        return sum(c[i] * c[j] for c in chains) / len(chains)

    variance = NOISE_SD ** 2 / (1 - CARRY ** 2)
    for i, j, want in ((0, 0, 1), (2, 2, 1), (0, 1, CARRY), (0, 2, CARRY ** 2), (2, 3, 0)):
        assert abs(mean_product(i, j) - want * variance) < .02, (i, j)
    print("t1691 check passed")


def main():
    args = sys.argv[1:]
    out = ROOT / "results" / "t1691"
    if "--out" in args:
        i = args.index("--out")
        out = Path(args[i + 1])
        del args[i:i + 2]
    if args == ["check"]:
        return check()
    t1678.configure()
    phase, name, dl = args
    {"cells": run_cells, "forecast": run_forecast, "control": run_control, "score": run_score}[phase](dl, name, out)


if __name__ == "__main__":
    main()

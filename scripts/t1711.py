"""T1711: do a paragraph's sh, qo and k leans move together beyond its page's?
Method: results/t1711/plan.md.

Usage: t1711.py check | counts|forecast|control|score FILE DL [--out DIR]
"""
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
import t1675  # noqa: E402
import t1678  # noqa: E402
import t1680  # noqa: E402

PAIRS, COUPLES, ORDER = t1663.GLYPHS, t1675.COUPLES, t1680.NAMED_ORDER
MIN_SHARED = 3
OWN, SHARED = t1678.SHIFT, 0.4
GRID = (0.5, 0.6, 0.7, 0.8, 0.9, 1.0, 1.2, 1.4, 1.6, 2.0)
NULL_SEED, FORECAST_SEED, CONTROL_SEED, UNPLANTED_SEED = 1711, 17111, 17112, 17113
PERMS, COPIES, NEED_COPIES, DRAWS, NEED_DRAWS = t1663.PERMS, 1000, 970, 20, 18


def thetas(rng, units, shared):
    """pair -> one log-odds shift per paragraph: its own sign times OWN plus a common sign times `shared`."""
    common = [rng.choice((-1, 1)) for _ in range(units)]
    return {p: [OWN * rng.choice((-1, 1)) + shared * c for c in common] for p in PAIRS}


def redraw(design, rng, shift):
    """Left-form counts per cell after a redeal with each paragraph's odds moved, stratum margins kept."""
    out = [0] * (len(design["cells"]) + 1)
    for (ids, units, ones), pair in zip(design["strata"], design["pair_of_stratum"]):
        n = len(ids)
        if ones == 0 or ones == n:
            if ones:
                for c in ids:
                    out[c] += 1
            continue
        odds = ones / (n - ones)
        tilt = [shift[pair][u] for u in units]
        middle = math.fsum(tilt) / n  # a factor common to a stratum leaves the draw's law unchanged
        probs = [1 / (1 + math.exp(middle - t) / odds) for t in tilt]
        random_ = rng.random
        while True:  # rejecting draws with the wrong total gives Fisher's noncentral hypergeometric
            hits = [c for c, q in zip(ids, probs) if random_() < q]
            if len(hits) == ones:
                break
        for c in hits:
            out[c] += 1
    return out


def planted(design, rng, shared):
    return redraw(design, rng, thetas(rng, design["pages"], shared))


def configure():
    t1663.MIN_V = t1678.MIN_V


def turned(tokens):
    """The label turned so that 1 is sh, qo or k."""
    return [(unit, pair, key, 1 - label) for unit, pair, key, label in tokens]


def build(paras, rows):
    design = t1671.build(paras, iter(rows))
    design["pair_of_stratum"] = [key[1] for key in sorted({r[2] for r in rows})]
    design["root_V"] = [math.sqrt(v) for v in design["V"]]
    return design


def design_of(dl, name, once=True):
    """T1678's paragraph cells; with `once`, each word in two twin lists counts in one pair (T1680)."""
    pages, paras = t1671.read_paragraphs(dl, name)
    index = t1663.twin_index()
    if once:
        index, _ = t1680.assign(index, ORDER)
    rows = turned(t1671.stream(paras, index))
    mine = Counter((key[-1], pair, key[:-1], label) for _, pair, key, label in rows)
    theirs = Counter((pages[n][0], pair, key, label) for n, pair, key, label in turned(t1663.tokens(pages, index)))
    if mine != theirs:
        raise ValueError("tokens differ from T1663's")
    return paras, build(paras, rows)


def layout(design):
    """Paragraphs with at least 2 pairs scored, and per two pairs the (cell, cell) rows."""
    by_paragraph = {}
    for i, c in enumerate(design["cells"]):
        by_paragraph.setdefault((c["page"], c["paragraph"]), {})[c["pair"]] = i
    entered = {k: v for k, v in by_paragraph.items() if len(v) >= 2}
    rows = {(a, b): [(v[a], v[b]) for v in entered.values() if a in v and b in v] for a, b in COUPLES}
    return {"paragraphs": entered, "rows": rows}


def picks_of(design, rows):
    """Per two pairs: getters of both z columns, and the tokens that weigh its r."""
    tokens = [c["tokens"] for c in design["cells"]]
    return {couple: (itemgetter(*[i for i, _ in r]), itemgetter(*[j for _, j in r]),
                     sum(tokens[i] + tokens[j] for i, j in r))
            for couple, r in rows.items() if len(r) >= MIN_SHARED}


def groups_of(design, lay):
    cells = design["cells"]
    out = {"all": picks_of(design, lay["rows"])}
    for lang in sorted({c["language"] for c in cells}):
        rows = {couple: [r for r in v if cells[r[0]]["language"] == lang] for couple, v in lay["rows"].items()}
        out[f"language {lang}"] = picks_of(design, rows)
    return {k: v for k, v in out.items() if v}


def residuals(design, counts):
    return [(o - e) / s for o, e, s in zip(counts, design["E"], design["root_V"])]


def statistic(z, picks):
    """(token-weighted mean of the couples' r, each couple's r)."""
    each = {couple: t1675.pearson(x(z), y(z)) for couple, (x, y, _) in picks.items()}
    total = sum(weight for _, _, weight in picks.values())
    return math.fsum(each[couple] * picks[couple][2] for couple in picks) / total, each


def name_of(couple):
    return " ".join(couple)


def null_values(design, groups):
    """group -> "mean" and each couple -> its sorted values over the redeals."""
    rng = random.Random(NULL_SEED)
    out = {g: {k: [] for k in ["mean", *map(name_of, picks)]} for g, picks in groups.items()}
    for _ in range(PERMS):
        z = residuals(design, t1663.redeal(design, rng))
        for g, picks in groups.items():
            mean, each = statistic(z, picks)
            out[g]["mean"].append(mean)
            for couple, r in each.items():
                out[g][name_of(couple)].append(r)
    for values in out.values():
        for v in values.values():
            v.sort()
    return out


def planted_means(design, picks, shared, seed, number):
    rng = random.Random(seed)
    return [statistic(residuals(design, planted(design, rng, shared)), picks)[0] for _ in range(number)]


def summary(values, q99):
    ordered = sorted(values)
    return {"copies": len(values), "above_q99": sum(v > q99 for v in values), "min": ordered[0],
            "median": t1663.quantile(ordered, 50), "max": ordered[-1]}


def counted(paras, design, lay):
    cells = design["cells"]
    language = {key: cells[min(v.values())]["language"] for key, v in lay["paragraphs"].items()}
    picks = picks_of(design, lay["rows"])
    return {"paragraphs": len(paras),
            "paragraphs_with_a_cell": len({(c["page"], c["paragraph"]) for c in cells}),
            "paragraphs_with_2_or_more_pairs": len(lay["paragraphs"]),
            "paragraphs_with_3_pairs": sum(len(v) == 3 for v in lay["paragraphs"].values()),
            "pages_holding_them": len({page for page, _ in lay["paragraphs"]}),
            "by_language": dict(Counter(language.values())),
            "cells_per_pair": {p: sum(c["pair"] == p for c in cells) for p in PAIRS},
            "shared_paragraphs": {name_of(c): len(v) for c, v in lay["rows"].items()},
            "weight_tokens": {name_of(c): w for c, (_, _, w) in picks.items()},
            "tokens_in_strata": design["tokens"]}


def record_of(dl, name):
    paras, design = design_of(dl, name)
    record = counted(paras, design, layout(design))
    record["cells"] = design["cells"]
    return design, record


def run_counts(dl, name, out):
    _, record = record_of(dl, name)
    paras, kept = design_of(dl, name, once=False)
    if kept["cells"] != t1663.load_json(ROOT / "results" / "t1678", f"cells_{name}.json")["cells"]:
        raise ValueError("cells with shared words kept differ from T1678's")
    record["shared_words_kept_not_used"] = counted(paras, kept, layout(kept))
    t1663.dump(out, f"counts_{name}.json", record)


def committed(dl, name, out):
    design, record = record_of(dl, name)
    stored = t1663.load_json(out, f"counts_{name}.json")
    del stored["shared_words_kept_not_used"]
    if stored != record:
        raise ValueError("counts differ from the committed file")
    return design, layout(design)


def run_forecast(dl, name, out):
    design, lay = committed(dl, name, out)
    groups = groups_of(design, lay)
    null = null_values(design, {"all": groups["all"]})["all"]["mean"]
    q99 = t1663.quantile(null, 99)
    record = {"null_q99": q99, "null_median": t1663.quantile(null, 50), "null_max": null[-1], "need": NEED_COPIES,
              "own_shift": OWN, "shared_shift": SHARED,
              "planted": summary(planted_means(design, groups["all"], SHARED, FORECAST_SEED, COPIES), q99)}
    record["pass"] = record["planted"]["above_q99"] >= NEED_COPIES
    if not record["pass"]:
        grid = [{"shared_shift": s} | summary(planted_means(design, groups["all"], s, FORECAST_SEED, COPIES), q99)
                for s in GRID]
        record["grid"] = grid
        record["shift_for_need"] = next((g["shared_shift"] for g in grid if g["above_q99"] >= NEED_COPIES), None)
    t1663.dump(out, f"forecast_{name}.json", record)


def run_control(dl, name, out):
    forecast = t1663.load_json(out, f"forecast_{name}.json")
    if not forecast["pass"]:
        raise SystemExit(f"{name}: the forecast failed, so nothing more is run")
    design, lay = committed(dl, name, out)
    picks, q99 = groups_of(design, lay)["all"], forecast["null_q99"]
    positive = planted_means(design, picks, SHARED, CONTROL_SEED, DRAWS)
    unplanted = planted_means(design, picks, 0.0, UNPLANTED_SEED, DRAWS)
    above = sum(v > q99 for v in positive)
    t1663.dump(out, f"control_{name}.json", {
        "null_q99": q99, "need": NEED_DRAWS, "positive": summary(positive, q99) | {"draws": positive},
        "unplanted_not_deciding": summary(unplanted, q99) | {"draws": unplanted}, "pass": above >= NEED_DRAWS})


def verdict(p):
    return "supported" if p < .01 else "refuted" if p > .05 else "mixed"


def run_score(dl, name, out):
    for gate in sorted({"IT2a", name}):
        path = out / f"control_{gate}.json"
        if not path.exists() or not t1663.load_json(out, path.name)["pass"]:
            raise SystemExit(f"{gate}: no passed positive control, so {name} is not scored")
    design, lay = committed(dl, name, out)
    groups = groups_of(design, lay)
    null = null_values(design, groups)
    if t1663.quantile(null["all"]["mean"], 99) != t1663.load_json(out, f"forecast_{name}.json")["null_q99"]:
        raise ValueError("null differs from the forecast's")
    z = residuals(design, design["observed"])
    result = {}
    for g, picks in groups.items():
        mean, each = statistic(z, picks)
        result[g] = {"mean": t1663.judge(mean, null[g]["mean"])}
        for couple, r in each.items():
            result[g][name_of(couple)] = t1663.judge(r, null[g][name_of(couple)])
    values = null["all"]["mean"]
    width = (values[-1] - values[0]) / 60
    bins = [0] * 60
    for v in values:
        bins[min(59, int((v - values[0]) / width))] += 1
    cells = [{"page": c["page"], "paragraph": c["paragraph"], "pair": c["pair"], "z": v}
             for c, v in zip(design["cells"], z)]
    t1663.dump(out, f"score_{name}.json", {
        "groups": result, "cells": cells, "verdict": verdict(result["all"]["mean"]["p"]),
        "null_histogram": {"low": values[0], "width": width, "counts": bins}})


def check():
    configure()
    assert turned([(0, "ch", ("A",), 1)]) == [(0, "ch", ("A",), 0)]
    # 100 pages of 2 paragraphs, 16 tokens a pair, half of them left-form
    paras = [(f"p{u // 2}", u % 2 + 1, {"L": "AB"[u // 2 % 2]}, []) for u in range(200)]
    rows = [(u, p, ("AB"[u // 2 % 2], p, 0, t // 2, paras[u][0]), t % 2) for u in range(200) for p in PAIRS
            for t in range(16)]
    design = build(paras, rows)
    lay = layout(design)
    assert len(lay["paragraphs"]) == 200 and [len(v) for v in lay["rows"].values()] == [200, 200, 200]
    assert design["pair_of_stratum"][:2] == ["ch", "ch"] and len(design["pair_of_stratum"]) == 2400
    groups = groups_of(design, lay)
    assert list(groups) == ["all", "language A", "language B"]
    picks = groups["all"]
    assert [w for _, _, w in picks.values()] == [6400, 6400, 6400]
    z = [1.0 if design["cells"][i]["paragraph"] == 1 else -1.0 for i in range(600)]
    assert abs(statistic(z, picks)[0] - 1) < 1e-12
    # weights 1 and 3 on r of 1 and -1
    two = {("ch", "o"): (itemgetter(0, 1, 2), itemgetter(0, 1, 2), 1),
           ("ch", "t"): (itemgetter(0, 1, 2), itemgetter(2, 1, 0), 3)}
    assert abs(statistic([1.0, 2.0, 3.0], two)[0] + .5) < 1e-12

    values = {round(v, 9) for t in thetas(random.Random(1), 400, SHARED).values() for v in t}
    assert values == {-1.0, -.2, .2, 1.0}, values
    assert {round(v, 9) for t in thetas(random.Random(1), 400, 0.0).values() for v in t} == {-.6, .6}
    counts = planted(design, random.Random(2), SHARED)
    # each page keeps its 16 left forms a pair, split between its two paragraphs
    assert all(counts[i] + counts[i + 3] == 16 for page in range(100) for i in range(6 * page, 6 * page + 3))
    assert any(counts[i] != 8 for i in range(600))
    # 1 left form among 1 token of one paragraph and 2 of another: the exact chance it is the first's
    one = {"cells": [None, None], "strata": [([0, 1, 1], [0, 1, 1], 1)], "pair_of_stratum": ["ch"]}
    rng = random.Random(4)
    got = sum(redraw(one, rng, {"ch": [1.0, -1.0]})[0] for _ in range(20000)) / 20000
    assert abs(got - math.e / (math.e + 2 / math.e)) < .01, got
    mean = lambda v: sum(v) / len(v)
    assert abs(mean(planted_means(design, picks, 0.0, 3, 50))) < .03
    assert mean(planted_means(design, picks, 1.0, 3, 50)) > .15
    assert [verdict(.005), verdict(.01), verdict(.05), verdict(.06)] == ["supported", "mixed", "mixed", "refuted"]
    print("t1711 check passed")


def main():
    args = sys.argv[1:]
    if args == ["check"]:
        return check()
    out = ROOT / "results" / "t1711"
    if "--out" in args:
        i = args.index("--out")
        out = Path(args[i + 1])
        del args[i:i + 2]
    configure()
    phase, name, dl = args
    {"counts": run_counts, "forecast": run_forecast, "control": run_control,
     "score": run_score}[phase](dl, name, out)


if __name__ == "__main__":
    main()

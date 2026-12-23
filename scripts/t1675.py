"""T1675: do a page's sh, qo and k leans move together? Method: results/t1675/plan.md.

Usage: t1675.py check | cells|forecast|control|scores|result FILE DL [--out DIR]
"""
import json
import math
import random
import sys
from collections import Counter
from operator import itemgetter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import t1663  # noqa: E402

t1663.SHA["ZL3b"] = "bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc"
PAIRS = t1663.GLYPHS
COUPLES = (("ch", "o"), ("ch", "t"), ("o", "t"))
PERMS, NULL_SEED, SLACK, SD, MAX_HITS = 10000, 1675, 1e-9, 0.4, 99
FORECAST_SEED, POSITIVE_SEED, NEGATIVE_SEED, BOTH_SEED = 16751, 16752, 16753, 16754
FORECAST_COPIES, FORECAST_NEED, DRAWS, NEED, ALLOW, BOTH_COPIES = 1000, 970, 20, 18, 1, 200


def split_index(index):
    """(words in one pair only, words in two)."""
    return ({w: v for w, v in index.items() if len(v) == 1}, {w: v for w, v in index.items() if len(v) > 1})


def stream_of(pages, index, section_hand=False):
    """t1663.tokens with the label turned so that 1 is the left form (sh, qo, k)."""
    for page, pair, key, label in t1663.tokens(pages, index, section_hand):
        yield page, pair, key, 1 - label


def design_from(pages, stream):
    stream = list(stream)
    design = t1663.build(pages, iter(stream))
    design["pair_of_stratum"] = [key[-3] for key in sorted({s[2] for s in stream})]
    return design


def design_of(dl, name, section_hand=False):
    pages = t1663.read_pages(dl, name)
    single, _ = split_index(t1663.twin_index())
    design = design_from(pages, stream_of(pages, single, section_hand))
    design["block"] = {page: (fields.get("I", "?"), fields.get("L", "?"), fields.get("H", "?")) if section_hand
                       else (fields.get("L", "?"),) for page, fields, _ in pages}
    return design


def layout(design):
    """Entered pages, each pair's cells among them, and the pages each two pairs share."""
    count = Counter(c["page"] for c in design["cells"])
    ids = {p: [i for i, c in enumerate(design["cells"]) if c["pair"] == p and count[c["page"]] >= 2] for p in PAIRS}
    where = {p: {design["cells"][i]["page"]: n for n, i in enumerate(ids[p])} for p in PAIRS}
    shared = {(a, b): [(n, where[b][page]) for page, n in where[a].items() if page in where[b]] for a, b in COUPLES}
    return {"pages": sorted(page for page, n in count.items() if n >= 2), "ids": ids, "where": where, "shared": shared}


def usable(lay):
    return all(len(v) >= 3 for v in lay["shared"].values())


def scores(design, lay, left_counts):
    E, V = design["E"], design["V"]
    return {p: [(left_counts[i] - E[i]) / math.sqrt(V[i]) for i in lay["ids"][p]] for p in PAIRS}


def pearson(x, y):
    n, sx, sy = len(x), sum(x), sum(y)
    top = n * math.sumprod(x, y) - sx * sy
    bottom = (n * math.sumprod(x, x) - sx * sx) * (n * math.sumprod(y, y) - sy * sy)
    return top / math.sqrt(bottom) if bottom > 0 else 0.0


def permutations(design, lay):
    """Per permutation, pair -> the source position of each position, shuffled within block."""
    rng = random.Random(NULL_SEED)
    groups = {}
    for p in PAIRS:
        blocks = {}
        for n, i in enumerate(lay["ids"][p]):
            blocks.setdefault(design["block"][design["cells"][i]["page"]], []).append(n)
        groups[p] = [blocks[k] for k in sorted(blocks)]
    out = []
    for _ in range(PERMS):
        deal = {}
        for p in PAIRS:
            source = list(range(len(lay["ids"][p])))
            for members in groups[p]:
                moved = members[:]
                rng.shuffle(moved)
                for n, m in zip(members, moved):
                    source[n] = m
            deal[p] = source
        out.append(deal)
    return out


def getters(deals, shared):
    """Per couple, one (first, second) itemgetter pair per permutation."""
    return {c: [(itemgetter(*[d[c[0]][i] for i, _ in rows]), itemgetter(*[d[c[1]][j] for _, j in rows]))
                for d in deals] for c, rows in shared.items()}


def plain(z, shared):
    return {(a, b): pearson([z[a][i] for i, _ in rows], [z[b][j] for _, j in rows]) for (a, b), rows in shared.items()}


def mean(values):
    return math.fsum(values) / len(values)


def passes(z, shared, table):
    """(mean r, whether at most MAX_HITS permutations reach it)."""
    observed = mean(plain(z, shared).values())
    bar, hits = observed - SLACK, 0
    (a1, b1), (a2, b2), (a3, b3) = COUPLES
    za1, zb1, za2, zb2, za3, zb3 = z[a1], z[b1], z[a2], z[b2], z[a3], z[b3]
    for (x1, y1), (x2, y2), (x3, y3) in zip(table[a1, b1], table[a2, b2], table[a3, b3]):
        total = pearson(x1(za1), y1(zb1)) + pearson(x2(za2), y2(zb2)) + pearson(x3(za3), y3(zb3))
        if total / 3 >= bar:
            hits += 1
            if hits > MAX_HITS:
                return observed, False
    return observed, True


def thetas(rng, pages, arm):
    """pair -> one log-odds shift per page."""
    draw = lambda: [rng.gauss(0, SD) for _ in range(pages)]
    shared = draw() if arm != "independent" else [0.0] * pages
    if arm == "shared":
        return {p: shared for p in PAIRS}
    return {p: [s + o for s, o in zip(shared, draw())] for p in PAIRS}


def planted(design, rng, arm):
    """Left-form counts per cell after a redeal with each page's odds moved, stratum margins kept."""
    shift = thetas(rng, design["pages"], arm)
    out = [0] * (len(design["cells"]) + 1)
    for (ids, pages, ones), pair in zip(design["strata"], design["pair_of_stratum"]):
        n = len(ids)
        if ones == 0 or ones == n:
            if ones:
                for c in ids:
                    out[c] += 1
            continue
        odds = ones / (n - ones)
        tilt = shift[pair]
        chance = {}
        for page in pages:
            if page not in chance:
                o = odds * math.exp(tilt[page])
                chance[page] = o / (1 + o)
        probs = [chance[page] for page in pages]
        random_ = rng.random
        while True:
            hits = [c for c, q in zip(ids, probs) if random_() < q]
            if len(hits) == ones:
                break
        for c in hits:
            out[c] += 1
    return out


def copies(design, lay, table, seed, number, arm):
    rng = random.Random(seed)
    got = [passes(scores(design, lay, planted(design, rng, arm)), lay["shared"], table) for _ in range(number)]
    values = sorted(r for r, _ in got)
    return {"copies": number, "p_below_01": sum(ok for _, ok in got), "mean_r_min": values[0],
            "mean_r_median": values[(number - 1) // 2], "mean_r_max": values[-1]}


def dump(out, name, data):
    t1663.dump(out, name, data)


def cells_record(design, lay):
    keep = {i for p in PAIRS for i in lay["ids"][p]}
    language = lambda page: next(c["language"] for c in design["cells"] if c["page"] == page)
    return {"cells": [c for i, c in enumerate(design["cells"]) if i in keep],
            "cells_on_one_pair_pages": len(design["cells"]) - len(keep),
            "pages": len(lay["pages"]), "pages_by_language": dict(Counter(map(language, lay["pages"]))),
            "pages_with_three": len(set.intersection(*(set(lay["where"][p]) for p in PAIRS))),
            "cells_per_pair": {p: len(lay["ids"][p]) for p in PAIRS},
            "shared_pages": {f"{a} {b}": len(rows) for (a, b), rows in lay["shared"].items()},
            "tokens_in_strata": design["tokens"]}


def dropped(dl, name):
    """Mid-line tokens of the words in two pairs, and those left per pair."""
    single, double = split_index(t1663.twin_index())
    out, left = Counter(), Counter()
    for _, _, lines in t1663.read_pages(dl, name):
        for _, _, words in lines:
            for w in words[1:-1]:
                if w in double:
                    out[w] += 1
                elif w in single:
                    left[single[w][0][0]] += 1
    return {"words": dict(out), "tokens": sum(out.values()), "tokens_left_per_pair": dict(left)}


def run_cells(dl, name, out):
    design = design_of(dl, name)
    record = cells_record(design, layout(design))
    record["dropped"] = dropped(dl, name)
    dump(out, f"cells_{name}.json", record)


def committed(dl, name, out):
    design = design_of(dl, name)
    lay = layout(design)
    stored = t1663.load_json(out, f"cells_{name}.json")
    stored.pop("dropped")
    if stored != json.loads(json.dumps(cells_record(design, lay))):
        raise ValueError("cells differ from the committed file")
    return design, lay


def run_forecast(dl, name, out):
    design, lay = committed(dl, name, out)
    if not usable(lay):
        record = {"pass": False, "reason": "two pairs share fewer than 3 pages"}
    else:
        table = getters(permutations(design, lay), lay["shared"])
        record = copies(design, lay, table, FORECAST_SEED, FORECAST_COPIES, "shared")
        record.update(need=FORECAST_NEED, **{"pass": record["p_below_01"] >= FORECAST_NEED})
    dump(out, f"forecast_{name}.json", record)


def run_control(dl, name, out):
    if not t1663.load_json(out, f"forecast_{name}.json")["pass"]:
        raise SystemExit(f"{name}: the forecast failed, so nothing more is run")
    design, lay = committed(dl, name, out)
    table = getters(permutations(design, lay), lay["shared"])
    positive = copies(design, lay, table, POSITIVE_SEED, DRAWS, "shared")
    negative = copies(design, lay, table, NEGATIVE_SEED, DRAWS, "independent")
    positive["need"], negative["at_most"] = NEED, ALLOW
    dump(out, f"control_{name}.json", {
        "positive": positive, "negative": negative,
        "pass": positive["p_below_01"] >= NEED and negative["p_below_01"] <= ALLOW})


def gates(out, name):
    for gate in {"IT2a", name}:
        if not t1663.load_json(out, f"control_{gate}.json")["pass"]:
            raise SystemExit(f"{gate}: a control failed, so {name} is not scored")


def score_rows(design, lay, z):
    return [{"page": design["cells"][i]["page"], "language": design["cells"][i]["language"], "pair": p, "z": v}
            for p in PAIRS for i, v in zip(lay["ids"][p], z[p])]


def run_scores(dl, name, out):
    gates(out, name)
    design, lay = committed(dl, name, out)
    dump(out, f"scores_{name}.json", {"scores": score_rows(design, lay, scores(design, lay, design["observed"]))})


def judge(observed, null):
    hits = sum(v >= observed - SLACK for v in null)
    ordered = sorted(null)
    return {"r": observed, "hits": hits, "p": (1 + hits) / (1 + len(null)), "null_mean": mean(null),
            "null_q95": t1663.quantile(ordered, 95), "null_q99": t1663.quantile(ordered, 99)}


def reading(z, shared, deals):
    """Each couple's r and the mean of the three, judged against the permutations."""
    table = getters(deals, shared)
    null = {c: [pearson(x(z[c[0]]), y(z[c[1]])) for x, y in table[c]] for c in COUPLES}
    observed = plain(z, shared)
    out = {f"{a} {b}": judge(observed[a, b], null[a, b]) | {"pages": len(shared[a, b])} for a, b in COUPLES}
    means = [mean(three) for three in zip(*(null[c] for c in COUPLES))]
    out["mean"] = judge(mean(observed.values()), means)
    return out, means


def agreement(z, lay):
    pages = [page for page in lay["pages"] if all(page in lay["where"][p] for p in PAIRS)]
    signs = [[z[p][lay["where"][p][page]] for p in PAIRS] for page in pages]
    agree = sum(all(v > 0 for v in three) or all(v < 0 for v in three) for three in signs)
    return {"pages": len(pages), "agree": agree, "share": agree / len(pages) if pages else None}


def run_result(dl, name, out):
    gates(out, name)
    design, lay = committed(dl, name, out)
    z = scores(design, lay, design["observed"])
    if t1663.load_json(out, f"scores_{name}.json")["scores"] != json.loads(json.dumps(score_rows(design, lay, z))):
        raise ValueError("scores differ from the committed file")
    deals = permutations(design, lay)
    all_pages, null = reading(z, lay["shared"], deals)
    p = all_pages["mean"]["p"]
    languages, agree = {}, {"all": agreement(z, lay)}
    for lang in sorted({c["language"] for c in design["cells"]}):
        keep = {design["cells"][i]["page"] for c in PAIRS for i in lay["ids"][c]
                if design["cells"][i]["language"] == lang}
        shared = {(a, b): [(i, j) for i, j in rows if design["cells"][lay["ids"][a][i]]["page"] in keep]
                  for (a, b), rows in lay["shared"].items()}
        if all(len(v) >= 3 for v in shared.values()):
            languages[lang] = reading(z, shared, deals)[0]
        else:
            languages[lang] = {"too_few_shared_pages": {f"{a} {b}": len(v) for (a, b), v in shared.items()}}
        agree[lang] = agreement(z, dict(lay, pages=sorted(keep)))
    strict = design_of(dl, name, section_hand=True)
    strict_lay = layout(strict)
    if usable(strict_lay):
        held = reading(scores(strict, strict_lay, strict["observed"]), strict_lay["shared"],
                       permutations(strict, strict_lay))[0]
    else:
        held = {"too_few_shared_pages": {f"{a} {b}": len(v) for (a, b), v in strict_lay["shared"].items()}}
    low, high = min(null), max(null)
    width = (high - low) / 60
    bins = [0] * 60
    for v in null:
        bins[min(59, int((v - low) / width))] += 1
    dump(out, f"result_{name}.json", {
        "verdict": "supported" if p < .01 else "refuted" if p > .05 else "mixed",
        "all": all_pages, "languages": languages, "agreement": agree,
        "null_histogram": {"low": low, "width": width, "counts": bins},
        "section_hand_not_deciding": held,
        "both_arm_not_deciding": copies(design, lay, getters(deals, lay["shared"]), BOTH_SEED, BOTH_COPIES, "both")})


def check():
    assert abs(pearson([1, 2, 3], [2, 4, 6]) - 1) < 1e-12 and abs(pearson([1, 2, 3], [3, 2, 1]) + 1) < 1e-12
    assert pearson([1, 1, 1], [1, 2, 3]) == 0.0
    words = {"chy": [("ch", 0, 1)], "chckhy": [("ch", 1, 1), ("t", 0, 0)]}
    single, double = split_index(words)
    assert list(single) == ["chy"] and list(double) == ["chckhy"]
    pages = [(f"p{i}", {"L": "A"}, [("A", "1", ["x", "chy", "x"])]) for i in range(2)]
    assert [s[3] for s in stream_of(pages, single)] == [0, 0]

    # 60 pages, 3 pairs, 40 tokens a cell, half of them left-form
    pages = [(f"p{i}", {"L": "AB"[i % 2]}, []) for i in range(60)]
    stream = [(i, p, ("AB"[i % 2], p, 0, 0), t % 2) for i in range(60) for p in PAIRS for t in range(40)]
    design = design_from(pages, iter(stream))
    design["block"] = {f"p{i}": ("AB"[i % 2],) for i in range(60)}
    assert design["pair_of_stratum"] == ["ch", "o", "t", "ch", "o", "t"]
    lay = layout(design)
    assert len(lay["pages"]) == 60 and [len(v) for v in lay["shared"].values()] == [60, 60, 60] and usable(lay)
    deals = permutations(design, lay)
    for p in PAIRS:
        for deal in deals[:20]:
            assert sorted(deal[p]) == list(range(60))
            assert all(design["cells"][lay["ids"][p][n]]["language"] == design["cells"][lay["ids"][p][m]]["language"]
                       for n, m in enumerate(deal[p]))
    table = getters(deals, lay["shared"])
    rng = random.Random(1)
    counts = planted(design, rng, "shared")
    for (ids, _, ones) in design["strata"]:
        assert sum(counts[i] for i in set(ids)) == ones
    z = scores(design, lay, counts)
    r, ok = passes(z, lay["shared"], table)
    full = reading(z, lay["shared"], deals)[0]["mean"]
    assert r == full["r"] and ok == (full["hits"] <= MAX_HITS) and ok and r > .4, (r, ok, full)
    z = scores(design, lay, planted(design, rng, "independent"))
    r, ok = passes(z, lay["shared"], table)
    full = reading(z, lay["shared"], deals)[0]["mean"]
    assert ok == (full["hits"] <= MAX_HITS) and abs(r) < .3, (r, full)
    one = {p: [1.0 if i == 0 else -1.0 for i in range(60)] for p in PAIRS}
    assert agreement(one, lay) == {"pages": 60, "agree": 60, "share": 1.0}
    print("check passed")


def main():
    args = sys.argv[1:]
    out = ROOT / "results" / "t1675"
    if "--out" in args:
        i = args.index("--out")
        out = Path(args[i + 1])
        del args[i:i + 2]
    if args == ["check"]:
        return check()
    phase, name, dl = args
    {"cells": run_cells, "forecast": run_forecast, "control": run_control,
     "scores": run_scores, "result": run_result}[phase](dl, name, out)


if __name__ == "__main__":
    main()

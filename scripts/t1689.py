"""T1689: does the run-length lean run on from one page to the next? Method: results/t1689/plan.md.

Usage: t1689.py check | cells|forecast|control|pages|score FILE DL [--out DIR]
Loader, twins, cells and signed page score are T1679's. The pairs, statistic, permutations and
planted run-on lean are copied from T1674's scripts/t1674.py at 98b81473.
"""
import math
import random
import re
import sys
from operator import itemgetter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import t1663  # noqa: E402
import t1679  # noqa: E402

FILES = ("IT2a", "GC2a")
SHA = {
    "scripts/t1679.py": "3cf0bb556dfea559be128ff9166d5c7289b672137eeceea2ba7a5392c409d6e1",
    "results/t1679/cells_IT2a.json": "a11ff22c3d92aa38bed66fd6f0a50a9f86977d442922f7c7035163bd6da007cb",
    "results/t1679/cells_GC2a.json": "9734e2467fc4e104a2b1dc7cba7999536b29df4c1dbb0d29b05ef51ffb3ec832",
    "results/t1679/score_IT2a.json": "69d55d1120d716540f72fdcfd5ac7275179d9b7cf50a6edca3cc52c454b21244",
    "results/t1679/score_GC2a.json": "be5c4c1b39c0dba6582bbabe62556341abe188f66a45d66dc7534eaadf1a4443",
}
PERMS, NULL_SEED, SLACK = 10000, 1689, 1e-9
FORECAST_SEED, CONTROL_SEED, NULL_ARM_SEED = 16891, 16892, 16893
SECOND_SEED, INDEPENDENT_SEED, NO_FLOOR_SEED = 16894, 16895, 16896
COPIES, NEED_COPIES, DRAWS, NEED_DRAWS, INDEPENDENTS = 1000, 970, 20, 18, 200
PHI, SD, MIN_PAGE_V, FAR, LAGS, ALPHA = .7, .6, 4, 3, 10, .01
PAGE = re.compile(r"f(\d+)([rv])(\d?)")
# (share of the previous page's lean, noise SD, SD of a quire's first page)
PLANTS = {"run-on": (PHI, SD, SD / math.sqrt(1 - PHI * PHI)),
          "run-on, marginal SD": (PHI, SD * math.sqrt(1 - PHI * PHI), SD),
          "independent": (0.0, SD / math.sqrt(1 - PHI * PHI), SD / math.sqrt(1 - PHI * PHI))}


def meta_of(pages):
    """One record per page in file order; `at` is its place among all pages of its quire."""
    out, seen = [], {}
    for name, fields, _ in pages:
        quire = fields.get("Q")
        if quire is None:
            raise ValueError(f"{name}: no quire")
        match = PAGE.fullmatch(name)
        out.append({"page": name, "quire": quire, "at": seen.get(quire, 0), "language": fields.get("L", "?"),
                    "leaf": int(match[1]) if match else None, "side": match[2] if match else None})
        seen[quire] = seen.get(quire, 0) + 1
    last = {}
    for m in out:
        if m["leaf"] is not None:
            if m["leaf"] < last.get(m["quire"], 0):
                raise ValueError(f"{m['page']}: file order is not folio order")
            last[m["quire"]] = m["leaf"]
    return out


def scored_pages(design, meta, classes=t1679.CLASSES):
    """[{page number, cell numbers, summed E, root of summed V}] for pages with summed V of MIN_PAGE_V."""
    where = {m["page"]: i for i, m in enumerate(meta)}
    cells = {}
    for i, cell in enumerate(design["cells"]):
        if cell["pair"] in classes:
            cells.setdefault(where[cell["page"]], []).append(i)
    out = []
    for number in sorted(cells):
        ids = cells[number]
        v = math.fsum(design["V"][i] for i in ids)
        if v >= MIN_PAGE_V:
            out.append({"number": number, "cells": ids, "E": math.fsum(design["E"][i] for i in ids),
                        "V": v, "root": math.sqrt(v),
                        "tokens": sum(design["cells"][i]["tokens"] for i in ids)})
    return out


def page_scores(scored, a_counts):
    return [(sum(a_counts[i] for i in page["cells"]) - page["E"]) / page["root"] for page in scored]


def pair_class(a, b):
    if a["leaf"] is None or b["leaf"] is None:
        return "other"
    if a["leaf"] == b["leaf"] and (a["side"], b["side"]) == ("r", "v"):
        return "same leaf"
    if a["leaf"] != b["leaf"] and (a["side"], b["side"]) == ("v", "r"):
        return "facing"
    return "other"


def current_order(meta):
    order = {}
    for number, m in enumerate(meta):
        order.setdefault(m["quire"], []).append(number)
    return order


def pair_lists(meta, index, lag=None):
    """Consecutive and far pairs of scored pages, as (earlier, later) positions in `index`.

    `index` maps a page number to its score position. Both pages of a pair share a quire and a
    Currier language. With `lag`, the first list holds the pairs that many pages apart."""
    near, far = [], []
    for _, numbers in sorted(current_order(meta).items()):
        for i, a in enumerate(numbers):
            for j in range(i + 1, len(numbers)):
                b = numbers[j]
                if a not in index or b not in index or meta[a]["language"] != meta[b]["language"]:
                    continue
                if j - i == (lag or 1):
                    near.append((index[a], index[b]))
                if j - i >= FAR:
                    far.append((index[a], index[b]))
    return near, far


def pick(ids):
    """itemgetter that returns a tuple for any number of positions."""
    if len(ids) > 1:
        return itemgetter(*ids)
    return lambda values: tuple(values[i] for i in ids)


def pearson(x, y):
    n = len(x)
    if n < 3:
        return None
    sx, sy = sum(x), sum(y)
    top = n * math.sumprod(x, y) - sx * sy
    bottom = (n * math.sumprod(x, x) - sx * sx) * (n * math.sumprod(y, y) - sy * sy)
    return top / math.sqrt(bottom) if bottom > 0 else None


class Pairs:
    def __init__(self, pairs):
        self.n = len(pairs)
        self.left, self.right = pick([a for a, _ in pairs]), pick([b for _, b in pairs])

    def r(self, values):
        return pearson(self.left(values), self.right(values))


def permutations_of(scored, meta):
    """PERMS itemgetters, each shuffling scores among the scored pages of one quire and language."""
    groups = {}
    for position, page in enumerate(scored):
        m = meta[page["number"]]
        groups.setdefault((m["quire"], m["language"]), []).append(position)
    rng = random.Random(NULL_SEED)
    out = []
    for _ in range(PERMS):
        order = list(range(len(scored)))
        for key in sorted(groups):
            members = groups[key]
            drawn = members.copy()
            rng.shuffle(drawn)
            for place, source in zip(members, drawn):
                order[place] = source
        out.append(pick(order))
    return out


def difference(near, far, values):
    a, b = near.r(values), far.r(values)
    if a is None or b is None:
        raise ValueError("a correlation is undefined")
    return a - b


def test(values, near, far, perms, stop_at=None):
    """Observed difference and how many permutations reach it; `stop_at` ends once a copy has failed."""
    observed = difference(near, far, values)
    hits, null = 0, []
    for perm in perms:
        v = difference(near, far, perm(values))
        null.append(v)
        hits += v >= observed - SLACK
        if hits == stop_at:
            break
    return observed, hits, null


def passes_at():
    """The smallest number of hits whose p is not below ALPHA."""
    return next(h for h in range(PERMS + 1) if (1 + h) / (1 + PERMS) >= ALPHA)


def judge(values, near, far, perms):
    observed, hits, null = test(values, near, far, perms)
    ordered = sorted(null)
    return {"r_consecutive": near.r(values), "r_far": far.r(values), "consecutive_pairs": near.n,
            "far_pairs": far.n, "difference": observed, "hits": hits, "p": (1 + hits) / (1 + len(null)),
            "null_mean": math.fsum(null) / len(null), "null_q95": t1663.quantile(ordered, 95),
            "null_q99": t1663.quantile(ordered, 99)}


def thetas(meta, rng, phi, noise, start):
    """Planted log-odds per page: an autoregression along each quire's pages."""
    out, last = [0.0] * len(meta), {}
    for number, m in enumerate(meta):
        quire = m["quire"]
        out[number] = phi * last[quire] + rng.gauss(0, noise) if quire in last else rng.gauss(0, start)
        last[quire] = out[number]
    return out


def planted(design, theta, rng):
    """A redeal with each page's odds of the longer form moved by exp(theta), stratum margins kept.

    A common shift of all odds in a stratum leaves the draw given its total unchanged, so the shift
    is chosen to centre the total on K and few draws are rejected."""
    out = [0] * (len(design["cells"]) + 1)
    random_ = rng.random
    for ids, pages, ones in design["strata"]:
        n = len(ids)
        if ones == 0 or ones == n:
            if ones:
                for c in ids:
                    out[c] += 1
            continue
        lean = [theta[p] for p in pages]
        shift = math.log(ones / (n - ones)) - math.fsum(lean) / n
        for _ in range(8):
            probs = [1 / (1 + math.exp(-(shift + t))) for t in lean]
            step = (math.fsum(probs) - ones) / math.fsum(q * (1 - q) for q in probs)
            shift -= max(-1.0, min(1.0, step))
        probs = [1 / (1 + math.exp(-(shift + t))) for t in lean]
        while True:
            hits = [c for c, q in zip(ids, probs) if random_() < q]
            if len(hits) == ones:
                break
        for c in hits:
            out[c] += 1
    return out


def checked(name):
    path = ROOT / name
    if t1663.sha(path) != SHA[name]:
        raise SystemExit(f"{name}: unexpected SHA-256")
    return path


def variant(design, meta, classes=t1679.CLASSES):
    """The scored pages of one design and their pairs."""
    scored = scored_pages(design, meta, classes)
    index = {page["number"]: i for i, page in enumerate(scored)}
    near, far = pair_lists(meta, index)
    return {"design": design, "meta": meta, "scored": scored, "index": index, "near": near, "far": far}


def setup(dl, name):
    """variant name -> scored pages and pairs; `main` decides."""
    if name not in FILES:
        raise SystemExit(f"{name}: not a file of this task")
    checked("scripts/t1679.py")
    t1679.apply_rule()
    checked(f"results/t1679/cells_{name}.json")
    design = t1663.committed_design(dl, name, ROOT / "results" / "t1679")
    meta = meta_of(t1663.read_pages(dl, name))
    held = t1679.design_of(dl, name, section_hand=True)
    t1663.MIN_V = 0
    no_floor = t1679.design_of(dl, name)
    t1663.MIN_V = t1679.MIN_V
    return {"main": variant(design, meta), "e": variant(design, meta, ("e",)),
            "i": variant(design, meta, ("i",)), "section_hand": variant(held, meta),
            "no_cell_floor": variant(no_floor, meta)}


def cells_record(s):
    meta = s["meta"]
    pages = [{"page": meta[p["number"]]["page"], "quire": meta[p["number"]]["quire"],
              "place": meta[p["number"]]["at"], "language": meta[p["number"]]["language"],
              "tokens": p["tokens"], "V": p["V"]} for p in s["scored"]]

    def rows(pairs):
        out = []
        for a, b in pairs:
            x, y = meta[s["scored"][a]["number"]], meta[s["scored"][b]["number"]]
            out.append([x["page"], y["page"], x["quire"], x["language"], pair_class(x, y)])
        return out

    near = rows(s["near"])
    classes = {}
    for row in near:
        classes[f"{row[4]}, {row[3]}"] = classes.get(f"{row[4]}, {row[3]}", 0) + 1
    return {"pages_scored": len(pages), "scored": pages, "consecutive": near, "far": rows(s["far"]),
            "consecutive_by_class_language": classes}


def records(variants):
    return {key: cells_record(s) for key, s in variants.items()}


def committed(dl, name, out):
    variants = setup(dl, name)
    if t1663.load_json(out, f"cells_{name}.json") != records(variants):
        raise ValueError("pages or pairs differ from the committed file")
    return variants


def run_cells(dl, name, out):
    t1663.dump(out, f"cells_{name}.json", records(setup(dl, name)))


def testable(s):
    return len(s["near"]) >= 3 and len(s["far"]) >= 3


def copies_of(s, draw, count, perms, full=False):
    """Copies from `draw`: how many reach p below ALPHA, and their differences. `full` also counts
    p below .05, which needs every permutation."""
    near, far = Pairs(s["near"]), Pairs(s["far"])
    stop, passed, at_05, differences, hits_list = passes_at(), 0, 0, [], []
    for _ in range(count):
        observed, hits, _ = test(page_scores(s["scored"], draw()), near, far, perms,
                                 None if full else stop)
        differences.append(observed)
        hits_list.append(hits)
        passed += hits < stop
        at_05 += full and (1 + hits) / (1 + PERMS) < .05
    ordered = sorted(differences)
    out = {"copies": count, "p_below_01": passed, "difference_min": ordered[0],
           "difference_median": t1663.quantile(ordered, 50), "difference_max": ordered[-1]}
    if full:
        out["p_below_05"] = at_05
    return out, differences, hits_list


def plant_draw(s, plant, seed):
    rng = random.Random(seed)
    return lambda: planted(s["design"], thetas(s["meta"], rng, *PLANTS[plant]), rng)


def run_forecast(dl, name, out):
    variants = committed(dl, name, out)
    s = variants["main"]
    if not testable(s):
        t1663.dump(out, f"forecast_{name}.json", {"pass": False, "need": NEED_COPIES, "too_few_pairs": True})
        return
    perms = permutations_of(s["scored"], s["meta"])

    def run(plant, seed, count, full=False):
        return copies_of(s, plant_draw(s, plant, seed), count, perms, full)[0]

    main_ = run("run-on", FORECAST_SEED, COPIES)
    other = variants["no_cell_floor"]
    t1663.dump(out, f"forecast_{name}.json", {
        "run_on": main_, "need": NEED_COPIES, "pass": main_["p_below_01"] >= NEED_COPIES,
        "not_deciding_marginal_sd": run("run-on, marginal SD", SECOND_SEED, COPIES),
        "not_deciding_independent_pages": run("independent", INDEPENDENT_SEED, INDEPENDENTS, True),
        "not_deciding_no_cell_floor": copies_of(other, plant_draw(other, "run-on", NO_FLOOR_SEED), COPIES,
                                                permutations_of(other["scored"], other["meta"]))[0]})


def run_control(dl, name, out):
    if not t1663.load_json(out, f"forecast_{name}.json")["pass"]:
        raise SystemExit(f"{name}: the forecast failed, so nothing more is run")
    s = committed(dl, name, out)["main"]
    perms = permutations_of(s["scored"], s["meta"])
    summary, differences, hits = copies_of(s, plant_draw(s, "run-on", CONTROL_SEED), DRAWS, perms)
    rng = random.Random(NULL_ARM_SEED)
    arm = copies_of(s, lambda: t1663.redeal(s["design"], rng), DRAWS, perms, True)[0]
    t1663.dump(out, f"control_{name}.json", {
        "differences": differences, "hits_counted_to_the_failing_number": hits,
        "p_below_01": summary["p_below_01"], "need": NEED_DRAWS, "pass": summary["p_below_01"] >= NEED_DRAWS,
        "not_deciding_unplanted_null_arm": arm})


def gates(name, out):
    for gate in ("IT2a", name):
        if not t1663.load_json(out, f"control_{gate}.json")["pass"]:
            raise SystemExit(f"{gate}: the positive control failed, so {name} is not scored")


def pages_record(name, variants):
    out = {}
    for key, s in variants.items():
        a = s["design"]["observed"]
        out[key] = [{"page": s["meta"][p["number"]]["page"],
                     "O_minus_E": sum(a[i] for i in p["cells"]) - p["E"], "V": p["V"], "z": z}
                    for p, z in zip(s["scored"], page_scores(s["scored"], a))]
    # the main scores must be T1679's signed page scores, from its committed cell z
    cells = t1663.load_json(ROOT / "results" / "t1679", checked(f"results/t1679/score_{name}.json").name)["cells"]
    design = variants["main"]["design"]
    variances = {(c["page"], c["pair"]): v for c, v in zip(design["cells"], design["V"])}
    theirs = t1679.page_scores(cells, variances)
    if any(abs(theirs[row["page"]][1] - row["z"]) > 1e-9 for row in out["main"]):
        raise ValueError("page scores differ from T1679's")
    return out


def run_pages(dl, name, out):
    gates(name, out)
    t1663.dump(out, f"pages_{name}.json", pages_record(name, committed(dl, name, out)))


def lag_profile(s, values, perms):
    """Correlation of page scores at each distance in pages, with the permutations' middle 95%."""
    out = []
    for lag in range(1, LAGS + 1):
        pairs = pair_lists(s["meta"], s["index"], lag)[0]
        if len(pairs) < 3:
            out.append({"distance": lag, "pairs": len(pairs)})
            continue
        lagged = Pairs(pairs)
        null = sorted(lagged.r(perm(values)) for perm in perms)
        out.append({"distance": lag, "pairs": len(pairs), "r": lagged.r(values),
                    "null_mean": math.fsum(null) / len(null), "null_q025": t1663.quantile(null, 2.5),
                    "null_q975": t1663.quantile(null, 97.5)})
    return out


def pair_report(s, values, perms, near, far):
    """judge() where both lists hold 3 pairs, else their sizes."""
    if len(near) >= 3 and len(far) >= 3:
        return judge(values, Pairs(near), Pairs(far), perms)
    return {"consecutive_pairs": len(near), "far_pairs": len(far)}


def full_report(s, values):
    """All consecutive pairs, each pair class and each Currier language."""
    meta, scored = s["meta"], s["scored"]
    perms = permutations_of(scored, meta)

    def number(position):
        return scored[position]["number"]

    def of_class(pairs, kind):
        return [(a, b) for a, b in pairs if pair_class(meta[number(a)], meta[number(b)]) == kind]

    out = {"all": pair_report(s, values, perms, s["near"], s["far"])}
    for kind in ("same leaf", "facing", "other"):
        out[kind] = pair_report(s, values, perms, of_class(s["near"], kind), s["far"])
    for language in sorted({meta[p["number"]]["language"] for p in scored}):
        near, far = ([(a, b) for a, b in pairs if meta[number(a)]["language"] == language]
                     for pairs in (s["near"], s["far"]))
        out[f"language {language}"] = {
            "all": pair_report(s, values, perms, near, far),
            "same leaf": pair_report(s, values, perms, of_class(near, "same leaf"), far),
            "facing": pair_report(s, values, perms, of_class(near, "facing"), far)}
    return out


def run_score(dl, name, out):
    gates(name, out)
    variants = committed(dl, name, out)
    record = pages_record(name, variants)
    if t1663.load_json(out, f"pages_{name}.json") != record:
        raise ValueError("page scores differ from the committed file")
    s = variants["main"]
    values = [row["z"] for row in record["main"]]
    perms = permutations_of(s["scored"], s["meta"])
    observed, hits, null = test(values, Pairs(s["near"]), Pairs(s["far"]), perms)
    p = (1 + hits) / (1 + PERMS)
    low, high = min(null), max(null)
    width = (high - low) / 60
    bins = [0] * 60
    for v in null:
        bins[min(59, int((v - low) / width))] += 1
    t1663.dump(out, f"score_{name}.json", {
        "main": full_report(s, values),
        "verdict": "supported" if p < .01 else "refuted" if p > .05 else "mixed",
        "null_histogram": {"low": low, "width": width, "counts": bins},
        "not_deciding": {key: full_report(variants[key], [row["z"] for row in record[key]])
                         for key in variants if key != "main"},
        "not_deciding_by_distance": lag_profile(s, values, perms)})


def check():
    """Made-up data only."""
    assert abs(pearson((1, 2, 3, 4), (2, 4, 6, 8)) - 1) < 1e-12 and abs(pearson((1, 2, 3), (3, 2, 1)) + 1) < 1e-12
    assert pearson((1, 1, 1), (1, 2, 3)) is None and pearson((1, 2), (1, 2)) is None
    assert passes_at() == 100 and (1 + 99) / 10001 < .01 <= (1 + 100) / 10001
    pages = [(n, {"Q": "A", "L": "A"}, []) for n in ("f1r", "f1v", "f2r", "f2v", "f3r", "f3v")]
    pages[4] = ("f3r", {"Q": "A", "L": "B"}, [])
    meta = meta_of(pages)
    near, far = pair_lists(meta, {i: i for i in range(6)})
    assert near == [(0, 1), (1, 2), (2, 3)], near  # f3r is the other language
    assert far == [(0, 3), (0, 5), (1, 5), (2, 5)], far
    assert [pair_class(meta[a], meta[b]) for a, b in near] == ["same leaf", "facing", "same leaf"]
    near, far = pair_lists(meta, {0: 0, 2: 1, 3: 2, 5: 3})
    assert near == [(1, 2)] and far == [(0, 2), (0, 3), (1, 3)], (near, far)  # an unscored page breaks a pair
    assert pair_lists(meta, {i: i for i in range(6)}, 2)[0] == [(0, 2), (1, 3), (3, 5)]
    design = {"cells": [{"page": "f1r", "pair": "e", "tokens": 9}, {"page": "f1r", "pair": "i", "tokens": 8},
                        {"page": "f1v", "pair": "e", "tokens": 7}],
              "E": [1.0, 2.0, 3.0], "V": [2.5, 1.5, 3.5]}
    scored = scored_pages(design, meta)
    assert [(p["number"], p["cells"], p["tokens"]) for p in scored] == [(0, [0, 1], 17)]
    assert page_scores(scored, [3, 5, 0]) == [2.5] and scored_pages(design, meta, ("e",)) == []
    cells = [{"page": "f1r", "pair": "e", "z": 2 / math.sqrt(2.5)}, {"page": "f1r", "pair": "i", "z": 3 / math.sqrt(1.5)}]
    assert abs(t1679.page_scores(cells, {("f1r", "e"): 2.5, ("f1r", "i"): 1.5})["f1r"][1] - 2.5) < 1e-12
    scored = [{"number": i} for i in range(6)]
    drawn = [perm((0, 1, 2, 3, 4, 5)) for perm in permutations_of(scored, meta)]
    assert len(drawn) == PERMS and all(d[4] == 4 and sorted(d) == list(range(6)) for d in drawn)
    assert abs(sum(d[0] == 0 for d in drawn) / PERMS - .2) < .02
    rng = random.Random(1)
    long = [{"quire": "A"}] * 20000
    t = thetas(long, rng, *PLANTS["run-on"])
    assert abs(math.sqrt(sum(v * v for v in t) / len(t)) - SD / math.sqrt(.51)) < .03
    assert abs(pearson(t[:-1], t[1:]) - .7) < .02
    t = thetas(long, rng, *PLANTS["run-on, marginal SD"])
    assert abs(math.sqrt(sum(v * v for v in t) / len(t)) - SD) < .03
    design = {"cells": [{}, {}], "strata": [([0, 1], [0, 1], 1)]}
    hits = sum(planted(design, [0.0, 1.0], rng)[0] for _ in range(40000))
    assert abs(hits / 40000 - 1 / (1 + math.e)) < .01
    design = {"cells": [{}, {}], "strata": [([0] * 5 + [1] * 5, [0] * 5 + [1] * 5, 9)]}
    assert all(sum(planted(design, [3.0, -3.0], rng)[:2]) == 9 for _ in range(100))
    correlated = [math.sin(i / 3) + rng.gauss(0, .2) for i in range(60)]
    long = meta_of([(f"f{i // 2 + 1}{'rv'[i % 2]}", {"Q": "A", "L": "A"}, []) for i in range(60)])
    near, far = map(Pairs, pair_lists(long, {i: i for i in range(60)}))
    perms = permutations_of([{"number": i} for i in range(60)], long)
    assert test(correlated, near, far, perms)[1] < passes_at()
    assert test([rng.gauss(0, 1) for _ in range(60)], near, far, perms, passes_at())[1] == passes_at()
    print("t1689 check passed")


def main():
    args = sys.argv[1:]
    out = ROOT / "results" / "t1689"
    if "--out" in args:
        i = args.index("--out")
        out = Path(args[i + 1])
        del args[i:i + 2]
    if args == ["check"]:
        return check()
    phase, name, dl = args
    {"cells": run_cells, "forecast": run_forecast, "control": run_control,
     "pages": run_pages, "score": run_score}[phase](dl, name, out)


if __name__ == "__main__":
    main()

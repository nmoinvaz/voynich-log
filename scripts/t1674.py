"""T1674: does the twin lean run on from one page to the next? Method: results/t1674/plan.md.

Usage: t1674.py check | cells|pairs|forecast|control|pages|score FILE DL [--out DIR]
Loader, twin lists, strata and cells are T1663's, with its section and hand strata.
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

FILES = ("IT2a", "ZL3b")
t1663.SHA["ZL3b"] = "bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc"
PERMS, NULL_SEED, SLACK = 10000, 1674, 1e-9
FORECAST_SEED, CONTROL_SEED, NEGATIVE_SEED, SECOND_SEED = 16741, 16742, 16743, 16744
COPIES, NEED_COPIES, DRAWS, NEED_DRAWS, NEGATIVES = 1000, 970, 20, 18, 200
PHI, SD, MIN_PAGE_V, FAR, LAGS, ALPHA = .7, .4, 4, 3, 10, .01
PAGE = re.compile(r"f(\d+)([rv])(\d?)")
# Layfield and Davis, tables 14 and 15: bifolios of quire 13 one after another (S150)
S150 = {"S150 table 14": (77, 82, 78, 81, 75, 84, 76, 83, 79, 80),
        "S150 table 15": (76, 83, 77, 82, 79, 80, 75, 84, 78, 81)}
Q13 = "M"


def design_of(dl, name):
    """T1663's section and hand design with every page-pair cell kept, plus its pages."""
    if name not in FILES:
        raise SystemExit(f"{name}: not a file of this task")
    pages = t1663.read_pages(dl, name)
    t1663.MIN_V = 0
    design = t1663.build(pages, t1663.tokens(pages, t1663.twin_index(), section_hand=True))
    return pages, design


def meta_of(pages):
    """One record per page in file order; `at` is its place among all pages of its quire."""
    out, seen = [], {}
    for name, fields, _ in pages:
        quire = fields.get("Q")
        if quire is None:
            raise ValueError(f"{name}: no quire")
        match = PAGE.fullmatch(name)
        out.append({"page": name, "quire": quire, "at": seen.get(quire, 0), "language": fields.get("L", "?"),
                    "sheet": fields.get("B"), "leaf": int(match[1]) if match else None,
                    "side": match[2] if match else None})
        seen[quire] = seen.get(quire, 0) + 1
    last = {}
    for m in out:
        if m["leaf"] is not None:
            if m["leaf"] < last.get(m["quire"], 0):
                raise ValueError(f"{m['page']}: file order is not folio order")
            last[m["quire"]] = m["leaf"]
    return out


def scored_pages(design, meta, cell_floor=0):
    """[{page number, cell numbers, summed E, root of summed V}] for pages with summed V of MIN_PAGE_V."""
    where = {m["page"]: i for i, m in enumerate(meta)}
    cells = {}
    for i, cell in enumerate(design["cells"]):
        if design["V"][i] >= cell_floor:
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


def pair_lists(order, meta, index):
    """Consecutive and far pairs of scored pages, as (earlier, later) positions in `index`.

    `order` maps a quire to its page numbers in reading order; `index` maps a page number to its
    score position. Both pages of a pair share a Currier language."""
    near, far = [], []
    for quire in sorted(order):
        numbers = order[quire]
        for i, a in enumerate(numbers):
            for j in range(i + 1, len(numbers)):
                b = numbers[j]
                if a not in index or b not in index or meta[a]["language"] != meta[b]["language"]:
                    continue
                if j == i + 1:
                    near.append((index[a], index[b]))
                elif j - i >= FAR:
                    far.append((index[a], index[b]))
    return near, far


def current_order(meta):
    order = {}
    for number, m in enumerate(meta):
        order.setdefault(m["quire"], []).append(number)
    return order


def s150_order(meta, leaves):
    order = current_order(meta)
    rank = {leaf: i for i, leaf in enumerate(leaves)}
    if {meta[n]["leaf"] for n in order[Q13]} != set(rank):
        raise ValueError("quire 13's leaves differ from S150's")
    order[Q13] = sorted(order[Q13], key=lambda n: (rank[meta[n]["leaf"]], n))
    return order


def s90_pairs(meta, index):
    """Each folded sheet written straight through, sheets stacked by $B. Pairs across two sheets are
    never consecutive, since the sheets' order is unknown."""
    order, sheet = {}, {}
    for quire, numbers in current_order(meta).items():
        for n in numbers:
            sheet[n] = (quire, meta[n]["sheet"])
        order[quire] = sorted(numbers, key=lambda n: (int(meta[n]["sheet"]), n))
    page_at = {position: number for number, position in index.items()}
    near, far = pair_lists(order, meta, index)
    return [(a, b) for a, b in near if sheet[page_at[a]] == sheet[page_at[b]]], far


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
    """A redeal with each page's odds of the A form moved by exp(theta), stratum margins kept.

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


PLANTS = {"run-on": (PHI, SD, SD / math.sqrt(1 - PHI * PHI)),
          "run-on, marginal SD": (PHI, SD * math.sqrt(1 - PHI * PHI), SD),
          "independent": (0.0, SD / math.sqrt(1 - PHI * PHI), SD / math.sqrt(1 - PHI * PHI))}


def setup(dl, name):
    pages, design = design_of(dl, name)
    meta = meta_of(pages)
    scored = scored_pages(design, meta)
    index = {page["number"]: i for i, page in enumerate(scored)}
    near, far = pair_lists(current_order(meta), meta, index)
    return {"design": design, "meta": meta, "scored": scored, "index": index, "near": near, "far": far}


def cells_record(s):
    meta = s["meta"]
    pages = [{"page": meta[p["number"]]["page"], "quire": meta[p["number"]]["quire"],
              "place": meta[p["number"]]["at"], "language": meta[p["number"]]["language"],
              "tokens": p["tokens"], "V": p["V"]} for p in s["scored"]]
    return {"pages_in_file": len(meta), "pages_scored": len(pages), "scored": pages,
            "page_pair_cells": len(s["design"]["cells"]), "tokens_in_strata": s["design"]["tokens"],
            "tokens_scored": sum(p["tokens"] for p in pages), "strata": len(s["design"]["strata"])}


def pairs_record(s):
    meta, scored = s["meta"], s["scored"]

    def rows(pairs):
        out = []
        for a, b in pairs:
            x, y = meta[scored[a]["number"]], meta[scored[b]["number"]]
            out.append([x["page"], y["page"], x["quire"], x["language"], pair_class(x, y)])
        return out

    near = rows(s["near"])
    classes = {}
    for row in near:
        classes[f"{row[4]}, {row[3]}"] = classes.get(f"{row[4]}, {row[3]}", 0) + 1
    return {"consecutive": near, "far": rows(s["far"]), "consecutive_by_class_language": classes}


def committed(dl, name, out):
    s = setup(dl, name)
    for stem, record in (("cells", cells_record(s)), ("pairs", pairs_record(s))):
        if t1663.load_json(out, f"{stem}_{name}.json") != record:
            raise ValueError(f"{stem} differ from the committed file")
    return s


def run_cells(dl, name, out):
    t1663.dump(out, f"cells_{name}.json", cells_record(setup(dl, name)))


def run_pairs(dl, name, out):
    s = setup(dl, name)
    if t1663.load_json(out, f"cells_{name}.json") != cells_record(s):
        raise ValueError("cells differ from the committed file")
    t1663.dump(out, f"pairs_{name}.json", pairs_record(s))


def copies_of(s, plant, seed, count, perms):
    """Planted copies of the margins: how many reach p below ALPHA, and their differences."""
    phi, noise, start = PLANTS[plant]
    rng = random.Random(seed)
    near, far = Pairs(s["near"]), Pairs(s["far"])
    stop, passed, at_05, differences, hits_list = passes_at(), 0, 0, [], []
    exact = plant == "independent"  # the negative copies also report p below .05
    for _ in range(count):
        a_counts = planted(s["design"], thetas(s["meta"], rng, phi, noise, start), rng)
        observed, hits, _ = test(page_scores(s["scored"], a_counts), near, far, perms,
                                 None if exact else stop)
        differences.append(observed)
        hits_list.append(hits)
        passed += hits < stop
        at_05 += exact and (1 + hits) / (1 + PERMS) < .05
    ordered = sorted(differences)
    out = {"copies": count, "p_below_01": passed, "difference_min": ordered[0],
           "difference_median": t1663.quantile(ordered, 50), "difference_max": ordered[-1]}
    if exact:
        out["p_below_05"] = at_05
    return out, differences, hits_list


def run_forecast(dl, name, out):
    s = committed(dl, name, out)
    perms = permutations_of(s["scored"], s["meta"])
    main_, _, _ = copies_of(s, "run-on", FORECAST_SEED, COPIES, perms)
    second, _, _ = copies_of(s, "run-on, marginal SD", SECOND_SEED, COPIES, perms)
    negative, _, _ = copies_of(s, "independent", NEGATIVE_SEED, NEGATIVES, perms)
    t1663.dump(out, f"forecast_{name}.json", {
        "run_on": main_, "need": NEED_COPIES, "pass": main_["p_below_01"] >= NEED_COPIES,
        "not_deciding_marginal_sd": second, "not_deciding_independent_pages": negative})


def run_control(dl, name, out):
    if not t1663.load_json(out, f"forecast_{name}.json")["pass"]:
        raise SystemExit(f"{name}: the forecast failed, so nothing more is run")
    s = committed(dl, name, out)
    summary, differences, hits = copies_of(s, "run-on", CONTROL_SEED, DRAWS,
                                           permutations_of(s["scored"], s["meta"]))
    t1663.dump(out, f"control_{name}.json", {
        "differences": differences, "hits_counted_to_the_failing_number": hits,
        "p_below_01": summary["p_below_01"], "need": NEED_DRAWS, "pass": summary["p_below_01"] >= NEED_DRAWS})


def gates(name, out):
    for gate in ("IT2a", name):
        if not t1663.load_json(out, f"control_{gate}.json")["pass"]:
            raise SystemExit(f"{gate}: the positive control failed, so {name} is not scored")


def pages_record(s):
    a = s["design"]["observed"]
    z = page_scores(s["scored"], a)
    return {"pages": [{"page": s["meta"][p["number"]]["page"], "O_minus_E": sum(a[i] for i in p["cells"]) - p["E"],
                       "V": p["V"], "z": value} for p, value in zip(s["scored"], z)]}


def run_pages(dl, name, out):
    gates(name, out)
    t1663.dump(out, f"pages_{name}.json", pages_record(committed(dl, name, out)))


def lag_profile(s, values, perms):
    """Correlation of page scores at each distance in pages, with the permutations' middle 95%."""
    out = []
    order = current_order(s["meta"])
    for lag in range(1, LAGS + 1):
        pairs = []
        for quire in sorted(order):
            numbers = order[quire]
            for a, b in zip(numbers, numbers[lag:]):
                if a in s["index"] and b in s["index"] and s["meta"][a]["language"] == s["meta"][b]["language"]:
                    pairs.append((s["index"][a], s["index"][b]))
        lagged = Pairs(pairs)
        null = sorted(lagged.r(perm(values)) for perm in perms)
        out.append({"distance": lag, "pairs": len(pairs), "r": lagged.r(values),
                    "null_mean": math.fsum(null) / len(null), "null_q025": t1663.quantile(null, 2.5),
                    "null_q975": t1663.quantile(null, 97.5)})
    return out


def run_score(dl, name, out):
    gates(name, out)
    s = committed(dl, name, out)
    record = pages_record(s)
    if t1663.load_json(out, f"pages_{name}.json") != record:
        raise ValueError("page scores differ from the committed file")
    meta, scored, index = s["meta"], s["scored"], s["index"]
    values = [p["z"] for p in record["pages"]]
    perms = permutations_of(scored, meta)
    near, far = Pairs(s["near"]), Pairs(s["far"])
    observed, hits, null = test(values, near, far, perms)
    p = (1 + hits) / (1 + PERMS)

    def number(position):
        return scored[position]["number"]

    classes = {}
    for kind in ("same leaf", "facing", "other"):
        pairs = [(a, b) for a, b in s["near"] if pair_class(meta[number(a)], meta[number(b)]) == kind]
        if len(pairs) >= 3:
            classes[kind] = judge(values, Pairs(pairs), far, perms)
        else:
            classes[kind] = {"consecutive_pairs": len(pairs)}
    languages = {}
    for language in sorted({m["language"] for m in meta}):
        split = [[(a, b) for a, b in pairs if meta[number(a)]["language"] == language]
                 for pairs in (s["near"], s["far"])]
        if min(map(len, split)) >= 3:
            languages[language] = {"all": judge(values, Pairs(split[0]), Pairs(split[1]), perms)}
            for kind in ("same leaf", "facing"):
                pairs = [(a, b) for a, b in split[0] if pair_class(meta[number(a)], meta[number(b)]) == kind]
                if len(pairs) >= 3:
                    languages[language][kind] = judge(values, Pairs(pairs), Pairs(split[1]), perms)
        else:
            languages[language] = {"consecutive_pairs": len(split[0]), "far_pairs": len(split[1])}

    alternatives = {"S90 sheets written straight through": s90_pairs(meta, index)}
    for label, leaves in S150.items():
        alternatives[label] = pair_lists(s150_order(meta, leaves), meta, index)
    orders = {}
    for label, (alt_near, alt_far) in alternatives.items():
        fresh = sorted(set(alt_near) - set(s["near"]))
        lost = sorted(set(s["near"]) - set(alt_near))
        row = judge(values, Pairs(alt_near), Pairs(alt_far), perms)
        row["consecutive_pairs_added"] = [[meta[number(a)]["page"], meta[number(b)]["page"]] for a, b in fresh]
        row["consecutive_pairs_removed"] = len(lost)
        row["r_added_pairs"] = Pairs(fresh).r(values) if len(fresh) >= 3 else None
        orders[label] = row

    floored = scored_pages(s["design"], meta, cell_floor=2)
    where = {page["number"]: i for i, page in enumerate(floored)}
    floor_near, floor_far = pair_lists(current_order(meta), meta, where)
    floor_values = page_scores(floored, s["design"]["observed"])
    cell_floor = judge(floor_values, Pairs(floor_near), Pairs(floor_far), permutations_of(floored, meta))
    cell_floor["pages"] = len(floored)

    low, high = min(null), max(null)
    width = (high - low) / 60
    bins = [0] * 60
    for v in null:
        bins[min(59, int((v - low) / width))] += 1
    t1663.dump(out, f"score_{name}.json", {
        "main": judge(values, near, far, perms),
        "verdict": "supported" if p < .01 else "refuted" if p > .05 else "mixed",
        "null_histogram": {"low": low, "width": width, "counts": bins},
        "classes": classes, "languages": languages, "alternative_orders": orders,
        "not_deciding_cell_floor": cell_floor, "not_deciding_by_distance": lag_profile(s, values, perms)})


def check():
    assert abs(pearson((1, 2, 3, 4), (2, 4, 6, 8)) - 1) < 1e-12 and abs(pearson((1, 2, 3), (3, 2, 1)) + 1) < 1e-12
    assert pearson((1, 1, 1), (1, 2, 3)) is None and pearson((1, 2), (1, 2)) is None
    assert passes_at() == 100 and (1 + 99) / 10001 < .01 <= (1 + 100) / 10001
    names = ["f1r", "f1v", "f2r", "f2v", "f3r", "f3v"]
    pages = [(n, {"Q": "A", "L": "A", "B": "1"}, []) for n in names]
    pages[4] = ("f3r", {"Q": "A", "L": "B", "B": "1"}, [])
    meta = meta_of(pages)
    index = {0: 0, 1: 1, 2: 2, 3: 3, 4: 4, 5: 5}
    near, far = pair_lists(current_order(meta), meta, index)
    assert near == [(0, 1), (1, 2), (2, 3)], near  # f3r is the other language
    assert far == [(0, 3), (0, 5), (1, 5), (2, 5)], far
    assert [pair_class(meta[a], meta[b]) for a, b in near] == ["same leaf", "facing", "same leaf"]
    near, far = pair_lists(current_order(meta), meta, {0: 0, 2: 1, 3: 2, 5: 3})
    assert near == [(1, 2)] and far == [(0, 2), (0, 3), (1, 3)], (near, far)  # an unscored page breaks a pair
    sheets = meta_of([(n, {"Q": "A", "L": "A", "B": str(1 if n[1] in "14" else 2)}, [])
                      for n in ("f1r", "f1v", "f2r", "f2v", "f3r", "f3v", "f4r", "f4v")])
    near, far = s90_pairs(sheets, {i: i for i in range(8)})
    assert near == [(0, 1), (1, 6), (6, 7), (2, 3), (3, 4), (4, 5)], near  # 1v-4r on one sheet, no 4v-2r
    assert (0, 7) in far and (0, 6) not in far
    scored = [{"number": i} for i in range(6)]
    perms = permutations_of(scored, meta)
    values = (0, 1, 2, 3, 4, 5)
    drawn = [perm(values) for perm in perms]
    assert len(drawn) == PERMS and all(d[4] == 4 and sorted(d) == list(values) for d in drawn)
    assert abs(sum(d[0] == 0 for d in drawn) / PERMS - .2) < .02
    rng = random.Random(1)
    long = [{"quire": "A"}] * 20000
    t = thetas(long, rng, *PLANTS["run-on"])
    mean_square = sum(v * v for v in t) / len(t)
    assert abs(math.sqrt(mean_square) - SD / math.sqrt(.51)) < .02
    assert abs(pearson(t[:-1], t[1:]) - .7) < .02
    t = thetas(long, rng, *PLANTS["run-on, marginal SD"])
    assert abs(math.sqrt(sum(v * v for v in t) / len(t)) - SD) < .02
    design = {"cells": [{}, {}], "strata": [([0, 1], [0, 1], 1)]}
    theta = [0.0, 1.0]
    hits = sum(planted(design, theta, rng)[0] for _ in range(40000))
    assert abs(hits / 40000 - 1 / (1 + math.e)) < .01
    design = {"cells": [{}, {}], "strata": [([0] * 5 + [1] * 5, [0] * 5 + [1] * 5, 9)]}
    assert all(sum(planted(design, [3.0, -3.0], rng)[:2]) == 9 for _ in range(100))
    correlated = [math.sin(i / 3) + rng.gauss(0, .2) for i in range(60)]
    long = meta_of([(f"f{i // 2 + 1}{'rv'[i % 2]}", {"Q": "A", "L": "A"}, []) for i in range(60)])
    where = {i: i for i in range(60)}
    near, far = map(Pairs, pair_lists(current_order(long), long, where))
    perms = permutations_of([{"number": i} for i in range(60)], long)
    assert test(correlated, near, far, perms)[1] < passes_at()
    assert test([rng.gauss(0, 1) for _ in range(60)], near, far, perms, passes_at())[1] == passes_at()
    print("check passed")


def main():
    args = sys.argv[1:]
    out = ROOT / "results" / "t1674"
    if "--out" in args:
        i = args.index("--out")
        out = Path(args[i + 1])
        del args[i:i + 2]
    if args == ["check"]:
        return check()
    phase, name, dl = args
    {"cells": run_cells, "pairs": run_pairs, "forecast": run_forecast, "control": run_control,
     "pages": run_pages, "score": run_score}[phase](dl, name, out)


if __name__ == "__main__":
    main()

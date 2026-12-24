"""T1714: does the page lean fade with page distance?

Method: results/t1714/plan.md.

Usage: t1714_run.py check | cells|forecast|search|control|score FILE DL [--out DIR]
Page scores, strata, shuffle and pooling are T1701's; the pairs by distance are this task's.
"""
import math
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import t1663  # noqa: E402
import t1674  # noqa: E402
import t1701_run as t1701  # noqa: E402

LOCAL = {
    "scripts/t1701_run.py": "3e76f876167dde50f3862dd86ca0245fa3f31ed3b41f76bd92b8f583e7b7fcae",
    "results/t1701/pages_IT2a.json": "5abe4f4550095cbde9e4b59c8e51eb47724254552f88ae498508fb38f79115eb",
    "results/t1701/pages_GC2a.json": "50ae64133fbd8246d1aef573cf6cb941d056510727146d849657f1bbaa0ae889",
}
CLASSES, SLACK, PERMS = t1701.CLASSES, t1701.SLACK, t1701.PERMS
COPIES, NEED_COPIES, DRAWS, NEED_DRAWS = t1701.COPIES, t1701.NEED_COPIES, t1701.DRAWS, t1701.NEED_DRAWS
SECONDS, SEARCHES = t1701.SECONDS, t1701.SEARCHES
NULL_SEED = 1714
FORECAST_SEED, CONTROL_SEED, NULL_ARM_SEED, SECOND_SEED, BOOT_SEED = 17141, 17142, 17143, 17144, 17145
DISTANCES, FAR, BOOTS = tuple(range(1, 7)), 4, 10000
KEYS = DISTANCES + ("far",)
LAG1 = .459
MARGINAL = t1701.SD / math.sqrt(1 - t1701.PHI ** 2)  # T1701's page-lean SD, .840
SEARCH_LAGS = tuple(k / 100 for k in range(48, 92, 2))
t1701.NULL_SEED = NULL_SEED


def pinned():
    for path, digest in LOCAL.items():
        if t1663.sha(ROOT / path) != digest:
            raise SystemExit(f"{path}: unexpected SHA-256")


def distance_pairs(meta):
    """distance -> (earlier, later) places of one quire and language; "far" is FAR or more apart."""
    out = {key: [] for key in KEYS}
    order = t1674.current_order(meta)
    for quire in sorted(order):
        numbers = order[quire]
        for i, a in enumerate(numbers):
            for j in range(i + 1, len(numbers)):
                b = numbers[j]
                if meta[a]["language"] != meta[b]["language"]:
                    continue
                if j - i in DISTANCES:
                    out[j - i].append((a, b))
                if j - i >= FAR:
                    out["far"].append((a, b))
    return out


def setup(dl, name):
    pinned()
    s = t1701.setup(dl, name)
    s["lists"] = distance_pairs(s["meta"])
    return s


def sheets(s):
    """The pairs two apart, split by whether both pages are on one folded sheet ($B within a quire)."""
    meta = s["meta"]
    if any(m["sheet"] is None for m in meta):
        raise ValueError("a page has no $B")
    out = {"same sheet": [], "different sheets": []}
    for a, b in s["lists"][2]:
        out["same sheet" if meta[a]["sheet"] == meta[b]["sheet"] else "different sheets"].append((a, b))
    return out


def scored_pairs(cls, pairs):
    return [(a, b) for a, b in pairs if a in cls["index"] and b in cls["index"]]


def cells_record(s):
    meta = s["meta"]
    lists = {(f"d{key}" if key != "far" else key): pairs for key, pairs in s["lists"].items()}
    lists.update({f"d2 {label}": pairs for label, pairs in sheets(s).items()})
    classes, counts = {}, {key: {} for key in lists}
    for c in CLASSES:
        cls = s["classes"][c]
        classes[c] = {"pages": [{"page": meta[p]["page"], "quire": meta[p]["quire"], "place": meta[p]["at"],
                                 "sheet": meta[p]["sheet"], "language": meta[p]["language"], "tokens": n, "V": v}
                                for p, n, v in zip(cls["places"], cls["tokens"], cls["V"])], "pairs": {}}
        for key, pairs in lists.items():
            found = scored_pairs(cls, pairs)
            counts[key][c] = len(found)
            classes[c]["pairs"][key] = [[meta[a]["page"], meta[b]["page"]] for a, b in found]
    return {"pages_in_file": len(meta), "classes": classes, "counts": counts}


def committed(dl, name, out):
    s = setup(dl, name)
    if t1663.load_json(out, f"cells_{name}.json") != cells_record(s):
        raise ValueError("pages or pairs differ from the committed file")
    return s


def run_cells(dl, name, out):
    t1663.dump(out, f"cells_{name}.json", cells_record(setup(dl, name)))


def statistic(s, near=None):
    """D2's observed and shuffled arrangements (or those of another near list against the far pairs)."""
    return t1701.arrangements(s, s["lists"][2] if near is None else near, s["lists"]["far"])


def pair_sets(s, pairs):
    """Per class, the pairs as score positions, or None under 3."""
    out = []
    for c in CLASSES:
        index = s["classes"][c]["index"]
        found = [(index[a], index[b]) for a, b in pairs if a in index and b in index]
        out.append(t1674.Pairs(found) if len(found) >= 3 else None)
    return out


def pooled_r(values, sets):
    """Mean over classes of r, weighted by pairs; None where no class has one."""
    top = weight = 0
    for v, pairs in zip(values, sets):
        r = None if pairs is None else pairs.r(v)
        if r is not None:
            top += pairs.n * r
            weight += pairs.n
    return top / weight if weight else None


def chain_draw(s, seed, lag1, start=MARGINAL, noise=None):
    """One planted copy a call: page leans follow a first-order chain down each quire's pages."""
    rng = random.Random(seed)
    noise = start * math.sqrt(1 - lag1 * lag1) if noise is None else noise

    def draw():
        out = []
        for c in CLASSES:
            cls = s["classes"][c]
            theta = t1674.thetas(s["meta"], rng, lag1, noise, start)
            counts = t1674.planted(cls["design"], theta, rng)
            out.append(t1701.z_of(cls, [counts[p] for p in cls["places"]]))
        return out

    return draw


def median(values):
    return t1663.quantile(sorted(values), 50)


def copies_of(s, draw, count, arranged, full=False):
    """How many copies reach p below .01, with their D2 and r. `full` also counts p below .05."""
    observed_arr, arrs = arranged
    marks = {key: pair_sets(s, s["lists"][key]) for key in (1, 2, "far")}
    stop, passed, at_05, differences = t1701.passes_at(), 0, 0, []
    found = {key: [] for key in marks}
    for _ in range(count):
        values = draw()
        observed, hits = t1701.test(values, observed_arr, arrs, None if full else stop)
        differences.append(observed)
        passed += hits < stop
        at_05 += full and (1 + hits) / (1 + PERMS) < .05
        for key, sets in marks.items():
            found[key].append(pooled_r(values, sets))
    out = {"copies": count, "p_below_01": passed, "difference_min": min(differences),
           "difference_median": median(differences), "difference_max": max(differences),
           "r_median": {str(key): median(v) for key, v in found.items()}}
    if full:
        out["p_below_05"] = at_05
    return out


def run_forecast(dl, name, out):
    s = committed(dl, name, out)
    arranged = statistic(s)
    main_ = copies_of(s, chain_draw(s, FORECAST_SEED, LAG1), COPIES, arranged)
    start = t1701.SD / math.sqrt(1 - LAG1 * LAG1)
    second = copies_of(s, chain_draw(s, SECOND_SEED, LAG1, start, t1701.SD), SECONDS, arranged)
    t1663.dump(out, f"forecast_{name}.json", {
        "lag1": LAG1, "lean_sd": MARGINAL, "run_on": main_, "need": NEED_COPIES,
        "pass": main_["p_below_01"] >= NEED_COPIES, "not_deciding_noise_sd": second})


def run_search(dl, name, out):
    """The lag-1 that gives 97%, only after a failed forecast."""
    if t1663.load_json(out, f"forecast_{name}.json")["pass"]:
        raise SystemExit(f"{name}: the forecast passed, so there is nothing to search")
    s = committed(dl, name, out)
    arranged = statistic(s)
    steps, found = [], None
    for lag1 in SEARCH_LAGS:
        step = {"lag1": lag1, "search": copies_of(s, chain_draw(s, FORECAST_SEED, lag1), SEARCHES, arranged)}
        steps.append(step)
        print(name, lag1, step["search"]["p_below_01"], flush=True)
        if step["search"]["p_below_01"] * COPIES >= NEED_COPIES * SEARCHES:
            step["confirm"] = copies_of(s, chain_draw(s, FORECAST_SEED, lag1), COPIES, arranged)
            if step["confirm"]["p_below_01"] >= NEED_COPIES:
                found = lag1
                break
    t1663.dump(out, f"search_{name}.json", {"steps": steps, "lag1_for_97_percent": found, "need": NEED_COPIES})


def forecast_passed(name, out):
    return t1663.load_json(out, f"forecast_{name}.json")["pass"]


def run_control(dl, name, out):
    for gate in ("IT2a", name):
        if not forecast_passed(gate, out):
            raise SystemExit(f"{gate}: the forecast failed, so nothing more is run for {name}")
    s = committed(dl, name, out)
    arranged = statistic(s)
    positive = copies_of(s, chain_draw(s, CONTROL_SEED, LAG1), DRAWS, arranged, True)
    null = copies_of(s, t1701.redeal_draw(s, NULL_ARM_SEED), DRAWS, arranged, True)
    t1663.dump(out, f"control_{name}.json", {
        "positive": positive, "need": NEED_DRAWS, "pass": positive["p_below_01"] >= NEED_DRAWS,
        "not_deciding_unplanted_null_arm": null})


def moved(s, order, pairs):
    """Per class, the score positions of the pages the order puts at each pair of places."""
    out = []
    for c in CLASSES:
        index = s["classes"][c]["index"].get
        found = []
        for i, j in pairs:
            a, b = index(order[i]), index(order[j])
            if a is not None and b is not None:
                found.append((a, b))
        out.append(t1674.Pairs(found) if len(found) >= 3 else None)
    return out


def decay(excess, weights):
    """Least squares of excess(d) = a * b^(d-1) over d = 1..6, b on a grid of .01 from 0 to 1."""
    best = None
    for k in range(101):
        b = k / 100
        x = [b ** (d - 1) for d in DISTANCES]
        a = (math.fsum(w * u * y for w, u, y in zip(weights, x, excess))
             / math.fsum(w * u * u for w, u in zip(weights, x)))
        error = math.fsum(w * (y - a * u) ** 2 for w, u, y in zip(weights, x, excess))
        if best is None or error < best["squared_error"]:
            best = {"a": a, "b": b, "squared_error": error}
    return best


def bootstrap(s, values):
    """Quires drawn with replacement, one draw for every distance and class: r(d) and the decay fit."""
    meta = s["meta"]
    quires = sorted({meta[p]["quire"] for cls in s["classes"].values() for p in cls["places"]})
    split = {key: [{q: [] for q in quires} for _ in CLASSES] for key in KEYS}
    for key in KEYS:
        for k, c in enumerate(CLASSES):
            index = s["classes"][c]["index"]
            for a, b in scored_pairs(s["classes"][c], s["lists"][key]):
                split[key][k][meta[a]["quire"]].append((values[k][index[a]], values[k][index[b]]))
    rng = random.Random(BOOT_SEED)
    found, rates = {key: [] for key in KEYS}, []
    for _ in range(BOOTS):
        drawn = rng.choices(quires, k=len(quires))
        r, weights = {}, {}
        for key in KEYS:
            top = weight = 0
            for groups in split[key]:
                rows = [row for q in drawn for row in groups[q]]
                value = t1674.pearson(*zip(*rows)) if len(rows) >= 3 else None
                if value is not None:
                    top += len(rows) * value
                    weight += len(rows)
            r[key], weights[key] = (top / weight if weight else None), weight
            if weight:
                found[key].append(r[key])
        if all(r[key] is not None for key in KEYS):
            fit = decay([r[d] - r["far"] for d in DISTANCES], [weights[d] for d in DISTANCES])
            if fit["a"] > 0:
                rates.append(fit["b"])
    return found, rates


def interval(values):
    ordered = sorted(values)
    return [t1663.quantile(ordered, 2.5), t1663.quantile(ordered, 97.5)] if ordered else None


def profile(s, values):
    """Not deciding: r(d) with its quire bootstrap and shuffle intervals, and the decay fit."""
    null = {key: [] for key in KEYS}
    for order in t1701.orders(s["meta"]):
        for key in KEYS:
            r = pooled_r(values, moved(s, order, s["lists"][key]))
            if r is not None:
                null[key].append(r)
    booted, rates = bootstrap(s, values)
    rows = {}
    for key in KEYS:
        sets = pair_sets(s, s["lists"][key])
        rows[str(key)] = {
            "r": pooled_r(values, sets), "pairs": sum(p.n for p in sets if p is not None),
            "bootstrap_95": interval(booted[key]), "bootstrap_kept": len(booted[key]),
            "null_mean": math.fsum(null[key]) / len(null[key]) if null[key] else None,
            "null_95": interval(null[key]), "null_kept": len(null[key]),
            "classes": {c: None if p is None else {"r": p.r(v), "pairs": p.n}
                        for c, v, p in zip(CLASSES, values, sets)}}
    far = rows["far"]["r"]
    fit = decay([rows[str(d)]["r"] - far for d in DISTANCES], [rows[str(d)]["pairs"] for d in DISTANCES])
    fit["b_bootstrap_95"] = interval(rates)
    fit["b_bootstrap_kept"] = len(rates)
    return rows, fit


def judged(s, values, pairs=None, breakdown=False):
    """T1701's judge with the near list two apart, its names changed to match."""
    result, null = t1701.judge(values, *statistic(s, pairs), breakdown=breakdown)
    names = {"r_consecutive": "r_two_apart", "consecutive_pairs": "two_apart_pairs"}
    rename = lambda row: {names.get(k, k): v for k, v in row.items()}
    result["classes"] = {c: rename(v) for c, v in result["classes"].items()}
    return rename(result), null


def score_record(s, values):
    main_, null = judged(s, values)
    p = main_["p"]
    split = {}
    for label, pairs in sheets(s).items():
        counts = {c: len(scored_pairs(s["classes"][c], pairs)) for c in CLASSES}
        split[label] = judged(s, values, pairs, breakdown=True)[0] if max(counts.values()) >= 3 else {"pairs": counts}
    low, high = min(null), max(null)
    width = (high - low) / 60
    bins = [0] * 60
    for v in null:
        bins[min(59, int((v - low) / width))] += 1
    rows, fit = profile(s, values)
    return {"main": main_, "verdict": "supported" if p < .01 else "refuted" if p > .05 else "mixed",
            "null_histogram": {"low": low, "width": width, "counts": bins},
            "not_deciding_by_distance": rows, "not_deciding_decay": fit, "not_deciding_two_apart_by_sheet": split}


def run_score(dl, name, out):
    for gate in ("IT2a", name):
        if not (forecast_passed(gate, out) and t1663.load_json(out, f"control_{gate}.json")["pass"]):
            raise SystemExit(f"{gate}: a gate failed, so {name} is not scored")
    s = committed(dl, name, out)
    record = t1701.pages_record(s, name)
    if t1663.load_json(ROOT / "results" / "t1701", f"pages_{name}.json") != record:
        raise ValueError("page scores differ from T1701's")
    values = [[row["z"] for row in record[c]] for c in CLASSES]
    t1663.dump(out, f"score_{name}.json", score_record(s, values))


def check():
    """Made-up data only: the pairs, the chain, and the whole forecast and score paths."""
    meta = t1674.meta_of([(f"f{i // 2 + 1}{'rv'[i % 2]}",
                           {"Q": "A" if i < 30 else "B", "L": "A", "B": str(min(i % 30, 29 - i % 30) // 4 + 1)}, [])
                          for i in range(60)])
    lists = distance_pairs(meta)
    for d in DISTANCES:
        assert len(lists[d]) == 2 * (30 - d) and all(b - a == d for a, b in lists[d])
    assert len(lists["far"]) == 2 * sum(30 - d for d in range(FAR, 30))
    classes = {}
    for k, c in enumerate(CLASSES):
        places = list(range(k, 60))
        strata = [(list(range(60)) * 8, list(range(60)) * 8, 240)]
        classes[c] = {"places": places, "index": {p: n for n, p in enumerate(places)},
                      "E": [4.0] * len(places), "V": [2.0] * len(places), "tokens": [8] * len(places),
                      "design": {"cells": range(60), "strata": strata}}
    s = {"meta": meta, "classes": classes, "lists": lists}
    split = sheets(s)
    assert split["same sheet"] and len(split["same sheet"]) + len(split["different sheets"]) == 56
    assert cells_record(s)["counts"]["d2"]["ch"] == 56

    long = [{"quire": "A"}] * 40000
    theta = t1674.thetas(long, random.Random(1), LAG1, MARGINAL * math.sqrt(1 - LAG1 * LAG1), MARGINAL)
    assert abs(t1674.pearson(theta[:-1], theta[1:]) - LAG1) < .02
    assert abs(math.sqrt(sum(t * t for t in theta) / len(theta)) - MARGINAL) < .02 and abs(MARGINAL - .840) < .001
    assert chain_draw(s, 1, LAG1)() == chain_draw(s, 1, LAG1)()

    arranged = statistic(s)
    assert len(arranged[1]) == PERMS and t1701.passes_at() == 100
    got = copies_of(s, chain_draw(s, 1, .7), 3, arranged, True)
    assert got["p_below_01"] >= 2 and got["r_median"]["1"] > got["r_median"]["2"]
    assert copies_of(s, t1701.redeal_draw(s, 2), 2, arranged)["copies"] == 2

    rng = random.Random(3)
    values = [[math.sin(p / 2) + rng.gauss(0, .3) for p in classes[c]["places"]] for c in CLASSES]
    record = score_record(s, values)
    rows = record["not_deciding_by_distance"]
    main_ = record["main"]
    assert record["verdict"] in ("supported", "mixed", "refuted") and main_["two_apart_pairs"] == sum(
        len(scored_pairs(classes[c], lists[2])) for c in CLASSES)
    assert abs(main_["r_two_apart"] - main_["r_far"] - main_["difference"]) < 1e-12
    assert abs(rows["2"]["r"] - main_["r_two_apart"]) < 1e-12 and rows["1"]["r"] > rows["2"]["r"] > rows["3"]["r"]
    assert rows["1"]["bootstrap_95"][0] <= rows["1"]["bootstrap_95"][1] and rows["1"]["null_kept"] == PERMS
    fit = decay([.5 * .6 ** (d - 1) for d in DISTANCES], [1] * 6)
    assert fit["b"] == .6 and abs(fit["a"] - .5) < 1e-9

    sparse = {**s, "lists": {**lists, 2: lists[2][:2] + lists[2][28:30], 6: []}}
    assert pooled_r(values, pair_sets(sparse, [])) is None
    split = sheets(sparse)
    assert max(len(v) for v in split.values()) < 5
    assert pair_sets(sparse, sparse["lists"][6]) == [None] * len(CLASSES)
    few = judged(s, values, lists[2][:3] + lists[2][28:29], True)[0]
    assert few["kept"] <= PERMS
    print("t1714 check passed")


def main():
    args = sys.argv[1:]
    out = ROOT / "results" / "t1714"
    if "--out" in args:
        i = args.index("--out")
        out = Path(args[i + 1])
        del args[i:i + 2]
    if args == ["check"]:
        return check()
    phase, name, dl = args
    {"cells": run_cells, "forecast": run_forecast, "search": run_search, "control": run_control,
     "score": run_score}[phase](dl, name, out)


if __name__ == "__main__":
    main()

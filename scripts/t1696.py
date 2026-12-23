"""T1696: do the run-length twins of one stroke lean together on a page?

Method: results/t1696/plan.md. Cells and strata are T1679's, split by twin.

Usage: t1696.py check | cells|forecast|control|score FILE DL [--out DIR]
"""
import bisect
import ctypes
import json
import math
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import t1663  # noqa: E402
import t1679  # noqa: E402

SHA = {
    "scripts/t1679.py": "3cf0bb556dfea559be128ff9166d5c7289b672137eeceea2ba7a5392c409d6e1",
    "scripts/t1600.py": "d1d3a19c6fe7035771b65d3b8bbb633294d9d3efa9d158c504648839943e2237",
    "scripts/t442_ivtff.py": "0a5eb9421bd669ee12d9cb62cb44f7a42d082ed7c920e8a4a1035da1651317e4",
    "scripts/t442_load.py": "06c277702f5124df3a2ec4c79929b0aeae6c3889ed84715f79c3413f2364e339",
    "results/t1679/cells_IT2a.json": "a11ff22c3d92aa38bed66fd6f0a50a9f86977d442922f7c7035163bd6da007cb",
    "results/t1679/cells_GC2a.json": "9734e2467fc4e104a2b1dc7cba7999536b29df4c1dbb0d29b05ef51ffb3ec832",
}
CLASSES = ("e", "i")
NULL_SEED, FORECAST_SEED, CONTROL_SEED, NULL_ARM_SEED = 1696, 16961, 16962, 16963
INDEPENDENT_SEED, COIN_SEED = 16964, 16965
SD, MIN_V, COPIES, NEED_COPIES, DRAWS, NEED_DRAWS = 0.6, 1, 1000, 970, 20, 18
ALPHA, BETA = 0.01, 0.05
SD_GRID = [round(0.6 + 0.05 * i, 2) for i in range(1, 49)]  # .65 to 3.0


def below_normal():
    if sys.platform == "win32":
        kernel = ctypes.windll.kernel32
        kernel.GetCurrentProcess.restype = ctypes.c_void_p
        kernel.SetPriorityClass.argtypes = [ctypes.c_void_p, ctypes.c_uint]
        if not kernel.SetPriorityClass(kernel.GetCurrentProcess(), 0x4000):
            raise SystemExit("could not lower the priority")


def checked(name):
    path = ROOT / name
    if t1663.sha(path) != SHA[name]:
        raise SystemExit(f"{name}: unexpected SHA-256")
    return path


def setup():
    for name in SHA:
        checked(name)
    t1679.apply_rule()


def design_of(dl, name):
    """T1679's strata with one cell per page, class and twin."""
    t1663.GLYPHS = CLASSES
    base = t1679.design_of(dl, name)
    stored = json.loads(checked(f"results/t1679/cells_{name}.json").read_text(encoding="utf-8"))
    if stored != t1679.cells_record(base):
        raise ValueError("T1679's committed cells are not reproduced")
    lists = t1679.twin_lists(name)
    words = t1679.used(lists)
    units = [(cls, k) for cls in CLASSES for k in range(len(words[cls]))]
    pages = t1663.read_pages(dl, name)
    stream = [(page, (cls, key[-2]), key, label)
              for page, cls, key, label in t1663.tokens(pages, t1679.twin_index(lists))]
    design = build(pages, stream, units)
    if [s[1:] for s in design["strata"]] != [s[1:] for s in base["strata"]]:
        raise ValueError("strata differ from T1679's")
    design["words"] = words
    return design


def build(pages, stream, units):
    t1663.GLYPHS = units
    design = t1663.build(pages, iter(stream))
    design["keys"] = sorted({s[2] for s in stream})  # in the order of design["strata"]
    design["units"] = units
    return design


def groups(design):
    """group -> [cell ids of one page and class], only where two or more twins qualify."""
    rows = {}
    for i, c in enumerate(design["cells"]):
        rows.setdefault((c["page"], c["pair"][0], c["language"]), []).append(i)
    rows = [(cls, lang, ids) for (_, cls, lang), ids in rows.items() if len(ids) > 1]
    out = {"all": [ids for _, _, ids in rows]}
    langs = sorted({lang for _, lang, _ in rows})
    for cls in CLASSES:
        out[f"class {cls}"] = [ids for c, _, ids in rows if c == cls]
    for lang in langs:
        out[f"language {lang}"] = [ids for _, l, ids in rows if l == lang]
    for cls in CLASSES:
        for lang in langs:
            out[f"class {cls} language {lang}"] = [ids for c, l, ids in rows if (c, l) == (cls, lang)]
    return {k: v for k, v in out.items() if v}


def products(units):
    return sum(len(ids) * (len(ids) - 1) // 2 for ids in units)


def z_scores(design, a_counts):
    return [(o - e) / math.sqrt(v) for o, e, v in zip(a_counts, design["E"], design["V"])]


def statistics(design, grouped, a_counts):
    """group -> (mean product over all twin pairs, mean over page and class of each one's mean)."""
    z = z_scores(design, a_counts)
    out = {}
    for name, units in grouped.items():
        sums, means, count = [], [], 0
        for ids in units:
            values = [z[i] for i in ids]
            total = math.fsum(values)
            cross = (total * total - math.fsum(v * v for v in values)) / 2
            n = len(values) * (len(values) - 1) // 2
            sums.append(cross)
            means.append(cross / n)
            count += n
        out[name] = (math.fsum(sums) / count, math.fsum(means) / len(means))
    return out


def shared_leans(design, rng, sd):
    draws = {(p, cls): rng.gauss(0, sd) for p in range(design["pages"]) for cls in CLASSES}
    return {(p, cls, k): draws[p, cls] for p in range(design["pages"]) for cls, k in design["units"]}


def coin_leans(design, rng, sd):
    draws = {(p, cls): sd * rng.choice((-1, 1)) for p in range(design["pages"]) for cls in CLASSES}
    return {(p, cls, k): draws[p, cls] for p in range(design["pages"]) for cls, k in design["units"]}


def independent_leans(design, rng, sd):
    return {(p, cls, k): rng.gauss(0, sd) for p in range(design["pages"]) for cls, k in design["units"]}


def centered(logits, total):
    """Chances with a common shift that makes them sum near `total`; given the total, any shift draws alike."""
    shift = 0.0
    for _ in range(30):
        probs = [1 / (1 + math.exp(-(x + shift))) for x in logits]
        gap = math.fsum(probs) - total
        if abs(gap) < 0.25:
            break
        shift -= max(-2.0, min(2.0, gap / max(math.fsum(p * (1 - p) for p in probs), 1e-9)))
    return probs


def planted(design, rng, leans):
    """A counts per cell of a redeal with each token's odds moved by exp(lean), stratum margins kept."""
    out = [0] * (len(design["cells"]) + 1)
    random_ = rng.random
    for (ids, pages, ones), (_, cls, twin, _) in zip(design["strata"], design["keys"]):
        n = len(ids)
        if ones == 0 or ones == n:
            if ones:
                for c in ids:
                    out[c] += 1
            continue
        base = math.log(ones / (n - ones))
        probs = centered([base + leans[p, cls, twin] for p in pages], ones)
        while True:  # rejecting draws with the wrong total gives the noncentral hypergeometric
            hits = [c for c, q in zip(ids, probs) if random_() < q]
            if len(hits) == ones:
                break
        for c in hits:
            out[c] += 1
    return out


def null_values(design, grouped):
    """group -> (sorted pooled values, sorted unit-mean values)."""
    rng = random.Random(NULL_SEED)
    out = {k: ([], []) for k in grouped}
    for _ in range(t1663.PERMS):
        for k, values in statistics(design, grouped, t1663.redeal(design, rng)).items():
            out[k][0].append(values[0])
            out[k][1].append(values[1])
    for pooled, unit in out.values():
        pooled.sort()
        unit.sort()
    return out


def judge(observed, null):
    hits = len(null) - bisect.bisect_left(null, observed - t1663.SLACK)
    return {"observed": observed, "hits": hits, "p": (1 + hits) / (1 + len(null)),
            "null_mean": math.fsum(null) / len(null), "null_median": t1663.quantile(null, 50),
            "null_q99": t1663.quantile(null, 99), "null_max": null[-1]}


def arm(design, grouped, null, seed, copies, draw):
    """Pooled statistic and p of `copies` made-up manuscripts."""
    rng = random.Random(seed)
    one = {"all": grouped["all"]}
    rows = []
    for _ in range(copies):
        value = statistics(design, one, draw(rng))["all"][0]
        rows.append((value, judge(value, null)["p"]))
    return rows


def summary(rows):
    values = sorted(v for v, _ in rows)
    return {"copies": len(rows), "below_alpha": sum(p < ALPHA for _, p in rows),
            "above_beta": sum(p > BETA for _, p in rows), "min": values[0],
            "median": t1663.quantile(values, 50), "max": values[-1]}


def dump(out, name, data):
    out.mkdir(parents=True, exist_ok=True)
    (out / name).write_text(json.dumps(data, indent=1, sort_keys=True) + "\n", encoding="utf-8",
                            newline="\n")


def cells_record(design):
    rows = {}
    for c in design["cells"]:
        cls, number = c["pair"]
        longer, shorter = design["words"][cls][number]
        row = rows.setdefault((c["page"], cls), {"page": c["page"], "class": cls,
                                                 "language": c["language"], "twins": []})
        row["twins"].append({"longer": longer, "shorter": shorter, "tokens": c["tokens"], "V": c["V"]})
    grouped = groups(design)
    return {"page_classes": list(rows.values()),
            "twin_cells": len(design["cells"]),
            "tokens_in_strata": design["tokens"],
            "tokens_in_cells": sum(c["tokens"] for c in design["cells"]),
            "units_with_two_twins": {k: len(v) for k, v in grouped.items()},
            "pages_with_products": len({design["cells"][ids[0]]["page"] for ids in grouped.get("all", [])}),
            "products": {k: products(v) for k, v in grouped.items()}}


def committed_design(dl, name, out):
    design = design_of(dl, name)
    if t1663.load_json(out, f"cells_{name}.json") != cells_record(design):
        raise ValueError("cells differ from the committed file")
    return design


def run_cells(dl, name, out):
    dump(out, f"cells_{name}.json", cells_record(design_of(dl, name)))


def run_forecast(dl, name, out):
    design = committed_design(dl, name, out)
    grouped = groups(design)
    null = null_values(design, grouped)["all"][0]

    def power(leans, sd, seed):
        return summary(arm(design, grouped, null, seed, COPIES,
                           lambda rng: planted(design, rng, leans(design, rng, sd))))

    shared = power(shared_leans, SD, FORECAST_SEED)
    passed = shared["below_alpha"] >= NEED_COPIES
    result = {"sd": SD, "need": NEED_COPIES, "pass": passed, "shared": shared,
              "coin_not_deciding": power(coin_leans, SD, COIN_SEED),
              "null_q99": t1663.quantile(null, 99), "null_median": t1663.quantile(null, 50),
              "null_max": null[-1], "products": products(grouped["all"])}
    if not passed:
        tried, low, high = {}, 0, len(SD_GRID)
        while low < high:  # smallest grid SD reaching the bar, power rising with SD
            mid = (low + high) // 2
            count = power(shared_leans, SD_GRID[mid], FORECAST_SEED)["below_alpha"]
            tried[f"{SD_GRID[mid]:.2f}"] = count
            if count >= NEED_COPIES:
                high = mid
            else:
                low = mid + 1
        result["sd_needed"] = SD_GRID[low] if low < len(SD_GRID) else None
        result["sd_tried"] = tried
    dump(out, f"forecast_{name}.json", result)


def run_control(dl, name, out):
    if not t1663.load_json(out, f"forecast_{name}.json")["pass"]:
        raise SystemExit(f"{name}: the forecast failed, so nothing more is run")
    design = committed_design(dl, name, out)
    grouped = groups(design)
    null = null_values(design, grouped)["all"][0]
    arms = {
        "control": (CONTROL_SEED, lambda rng: planted(design, rng, shared_leans(design, rng, SD))),
        "null_arm": (NULL_ARM_SEED, lambda rng: t1663.redeal(design, rng)),
        "independent_arm": (INDEPENDENT_SEED,
                            lambda rng: planted(design, rng, independent_leans(design, rng, SD))),
    }
    for label, (seed, draw) in arms.items():
        rows = arm(design, grouped, null, seed, DRAWS, draw)
        record = {**summary(rows), "draws": [{"value": v, "p": p} for v, p in rows]}
        if label == "control":
            record.update(need=NEED_DRAWS, **{"pass": record["below_alpha"] >= NEED_DRAWS})
        dump(out, f"{label}_{name}.json", record)


def run_score(dl, name, out):
    for gate in sorted({"IT2a", name}):
        if not t1663.load_json(out, f"control_{gate}.json")["pass"]:
            raise SystemExit(f"{gate}: the positive control failed, so {name} is not scored")
    design = committed_design(dl, name, out)
    grouped = groups(design)
    null = null_values(design, grouped)
    if t1663.quantile(null["all"][0], 99) != t1663.load_json(out, f"forecast_{name}.json")["null_q99"]:
        raise ValueError("null differs from the forecast's")
    observed = statistics(design, grouped, design["observed"])
    result = {k: judge(observed[k][0], null[k][0]) for k in grouped}
    p = result["all"]["p"]
    cells = [{"page": c["page"], "class": c["pair"][0],
              "longer": design["words"][c["pair"][0]][c["pair"][1]][0], "z": z}
             for c, z in zip(design["cells"], z_scores(design, design["observed"]))]
    dump(out, f"score_{name}.json", {
        "groups": result, "cells": cells,
        "unit_mean_not_deciding": {k: judge(observed[k][1], null[k][1]) for k in grouped},
        "verdict": "supported" if p < ALPHA else "refuted" if p > BETA else "mixed"})


def check():
    t1679.check()
    setup()
    units = [("e", 0), ("e", 1), ("i", 0)]
    pages = [("a", {"L": "A"}, []), ("b", {"L": "A"}, [])]
    stream = [(page, (cls, k), ("A", cls, k, 0), int(i < ones))
              for cls, k in units
              for page, ones in ((0, 8), (1, 2)) for i in range(10)]
    design = build(pages, stream, units)
    v = 10 * 10 * 10 * 10 / (20 * 20 * 19)
    assert design["V"] == [v] * 6 and design["observed"][:6] == [8, 8, 8, 2, 2, 2]
    grouped = groups(design)
    assert grouped["all"] == [[0, 1], [3, 4]] and products(grouped["all"]) == 2
    assert "class i" not in grouped
    got = statistics(design, grouped, design["observed"])["all"]
    assert abs(got[0] - 9 / v) < 1e-12 and abs(got[1] - 9 / v) < 1e-12
    rows = [[0, 1, 2]] + [[3, 4]]
    three = statistics(design, {"x": rows}, [8, 8, 8, 2, 5, 0])["x"]
    assert abs(three[0] - (3 * 9 - 0) / v / 4) < 1e-12 and abs(three[1] - (9 + 0) / v / 2) < 1e-12
    rng = random.Random(1)
    assert all(sum(planted(design, rng, shared_leans(design, rng, 1.0))[:6]) <= 30 for _ in range(50))
    means = []
    for leans in (shared_leans, independent_leans):
        rng = random.Random(2)
        means.append(math.fsum(
            statistics(design, grouped, planted(design, rng, leans(design, rng, 1.5)))["all"][0]
            for _ in range(4000)) / 4000)
    assert means[0] > 0.5 and abs(means[1]) < 0.15, means
    # centering keeps the conditional distribution: two tokens, one longer, odds 4 to 1
    two = {"cells": [0, 0], "strata": [([0, 1], [0, 1], 1)], "keys": [("A", "e", 0, 0)]}
    rng = random.Random(4)
    leans = {(0, "e", 0): math.log(4) + 3, (1, "e", 0): 3}
    assert abs(sum(planted(two, rng, leans)[0] for _ in range(20000)) / 20000 - 0.8) < 0.01
    assert judge(3, [1, 2, 3, 4])["hits"] == 2 and judge(9, [1, 2])["p"] == 1 / 3
    print("t1696 check passed")


def main():
    below_normal()
    args = sys.argv[1:]
    out = ROOT / "results" / "t1696"
    if "--out" in args:
        i = args.index("--out")
        out = Path(args[i + 1])
        del args[i:i + 2]
    if args == ["check"]:
        return check()
    phase, name, dl = args
    setup()
    {"cells": run_cells, "forecast": run_forecast, "control": run_control,
     "score": run_score}[phase](dl, name, out)


if __name__ == "__main__":
    main()

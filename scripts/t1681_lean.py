"""T1681: does each line lean to one twin form beyond its paragraph, with coarse strata?
Method: results/t1681/plan.md. Reuses T1673's paragraph reader and T1663's twin lists, null deal and p.

Usage: t1681_lean.py check | cells|forecast|control|score FILE DL [--out DIR]
"""
import json
import math
import random
import sys
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import t1673 as w  # noqa: E402

base = w.base
GLYPHS = base.GLYPHS
PERMS, NULL_SEED, FORECAST_SEED, CONTROL_SEED, ARM_SEED, SIZE_SEED = 10000, 1681, 16811, 16812, 16813, 16814
SHIFT, COPIES, NEED_COPIES, DRAWS, NEED_DRAWS, ARM = 0.6, 1000, 970, 20, 18, 20
SIZE_GRID, SIZE_COPIES, SIZE_NEED = (0.2, 0.4, 0.6, 0.8, 1.0, 1.25, 1.5, 2.0, 2.5, 3.0), 300, 291
MIN_LINES = 500
THIRDS = 3


def tokens(paragraphs, index):
    """(line number, pair, stratum key, label) for every mid-line twin token, and the line records."""
    lines, stream = [], []
    for number, (page, lang, rows) in enumerate(paragraphs):
        for position, (locus, words) in enumerate(rows):
            line = len(lines)
            lines.append({"line": locus, "paragraph": number, "position": position,
                          "paragraph_lines": len(rows), "language": lang})
            n = len(words)
            for i in range(1, n - 1):
                for glyph, twin, label in index.get(words[i], ()):
                    stream.append((line, glyph, (glyph, twin, number, THIRDS * i // (n - 1)), label))
    return lines, stream


def build(lines, stream):
    """Cells (line x pair) with V above 0, the strata that can vary and their margins. `observed` holds
    the A count per cell and is only read when scoring."""
    strata = {}
    for line, glyph, key, label in stream:
        strata.setdefault(key, []).append((line, glyph, label))
    totals, cells, varying = {}, {}, 0
    for key in sorted(strata):
        rows = strata[key]
        total, ones = len(rows), sum(r[2] for r in rows)
        counts = {}
        for line, glyph, _ in rows:
            counts[line, glyph] = counts.get((line, glyph), 0) + 1
        for cell, n in counts.items():
            t = totals.setdefault(cell, [0, 0])
            t[0] += n
            if 0 < ones < total:
                t[1] += n
                c = cells.setdefault(cell, [Fraction(0), Fraction(0)])
                c[0] += Fraction(n * ones, total)
                c[1] += Fraction(n * (total - n) * ones * (total - ones), total * total * (total - 1))
        varying += 0 < ones < total
    kept = sorted((k for k, c in cells.items() if c[1] > 0), key=lambda k: (k[0], GLYPHS.index(k[1])))
    where = {cell: i for i, cell in enumerate(kept)}
    used = sorted({line for key in strata if 0 < sum(r[2] for r in strata[key]) < len(strata[key])
                   for line, _, _ in strata[key]})
    dense = {line: i for i, line in enumerate(used)}
    design = {"cells": [{**lines[l], "pair": g, "tokens": totals[l, g][0], "tokens_varying": totals[l, g][1],
                         "V": float(cells[l, g][1])} for l, g in kept],
              "E": [float(cells[k][0]) for k in kept], "V": [float(cells[k][1]) for k in kept],
              "pages": len(used), "strata": [], "observed": [0] * (len(kept) + 1),
              "tokens": len(stream), "strata_total": len(strata), "strata_vary": varying,
              "lines_with_tokens": len({r[0] for r in stream})}
    for key in sorted(strata):
        rows = strata[key]
        ones = sum(r[2] for r in rows)
        if not 0 < ones < len(rows):
            continue
        ids = [where.get((l, g), len(kept)) for l, g, _ in rows]
        design["strata"].append((ids, [dense[l] for l, _, _ in rows], ones))
        for i, (_, _, label) in zip(ids, rows):
            design["observed"][i] += label
    by_line = {}
    for i, c in enumerate(design["cells"]):
        by_line.setdefault((c["paragraph"], c["position"]), []).append(i)
    design["scored"] = sorted(by_line)
    design["line_cells"] = [by_line[k] for k in design["scored"]]
    design["line_V"] = [math.fsum(design["V"][i] for i in ids) for ids in design["line_cells"]]
    return design


def subsets(design):
    cells = design["cells"]
    out = {"all": list(range(len(cells)))}
    for glyph in GLYPHS:
        out[f"pair {glyph}"] = [i for i, c in enumerate(cells) if c["pair"] == glyph]
    for lang in sorted({c["language"] for c in cells}):
        out[f"language {lang}"] = [i for i, c in enumerate(cells) if c["language"] == lang]
    out["first lines"] = [i for i, c in enumerate(cells) if c["position"] == 0]
    out["later lines"] = [i for i, c in enumerate(cells) if c["position"] > 0]
    return {k: v for k, v in out.items() if v}


def group_v(design, groups):
    return {k: math.fsum(design["V"][i] for i in ids) for k, ids in groups.items()}


def lag_pairs(design):
    """Scored-line index pairs: consecutive kept lines of one paragraph, both with V above 0."""
    at = {k: i for i, k in enumerate(design["scored"])}
    return [(i, at[p, q + 1]) for i, (p, q) in enumerate(design["scored"]) if (p, q + 1) in at]


def statistics(design, groups, gv, a_counts, lags=()):
    """Per group: sum of (O - E)^2 over its cells over their summed V, which is the V-weighted mean of the
    line scores. With `lags`, also the lag-1 correlation of line scores."""
    d2 = [(o - e) * (o - e) for o, e in zip(a_counts, design["E"])]
    out = {k: math.fsum(d2[i] for i in ids) / gv[k] for k, ids in groups.items()}
    if lags:
        score = [math.fsum(d2[i] for i in ids) / v for ids, v in zip(design["line_cells"], design["line_V"])]
        out["lag-1 r"] = pearson([score[i] for i, _ in lags], [score[j] for _, j in lags])
    return out


def pearson(x, y):
    n = len(x)
    if n < 2:
        return 0.0
    mx, my = math.fsum(x) / n, math.fsum(y) / n
    sx, sy = math.fsum((a - mx) ** 2 for a in x), math.fsum((b - my) ** 2 for b in y)
    if sx == 0 or sy == 0:
        return 0.0
    return math.fsum((a - mx) * (b - my) for a, b in zip(x, y)) / math.sqrt(sx * sy)


def planted(design, rng, shift):
    """A redeal with each line's odds of the A form moved by exp(+-shift), stratum margins kept."""
    signs = [rng.choice((-1, 1)) for _ in range(design["pages"])]
    out = [0] * (len(design["cells"]) + 1)
    for ids, lines, ones in design["strata"]:
        n = len(ids)
        odds = ones / (n - ones)
        chance = {s: odds * math.exp(shift * s) / (1 + odds * math.exp(shift * s)) for s in (-1, 1)}
        probs = [chance[signs[p]] for p in lines]
        random_ = rng.random
        while True:  # rejecting draws with the wrong total gives Fisher's noncentral hypergeometric
            hits = [c for c, q in zip(ids, probs) if random_() < q]
            if len(hits) == ones:
                break
        for c in hits:
            out[c] += 1
    return out


def null_values(design, groups, gv, lags, perms=PERMS):
    rng = random.Random(NULL_SEED)
    out = {}
    for _ in range(perms):
        for k, v in statistics(design, groups, gv, base.redeal(design, rng), lags).items():
            out.setdefault(k, []).append(v)
    for values in out.values():
        values.sort()
    return out


def design_of(dl, name):
    lines, stream = tokens(w.read_paragraphs(dl, name), base.twin_index())
    return build(lines, stream)


def quantiles(values):
    values = sorted(values)
    return {"min": values[0], "median": base.quantile(values, 50), "max": values[-1]}


def cells_record(design):
    groups = subsets(design)
    gv = group_v(design, groups)
    return {"cells": design["cells"], "scored_lines": len(design["scored"]),
            "paragraphs": len({c["paragraph"] for c in design["cells"]}),
            "lines_with_tokens": design["lines_with_tokens"], "tokens": design["tokens"],
            "tokens_in_cells": sum(c["tokens"] for c in design["cells"]),
            "tokens_varying_in_cells": sum(c["tokens_varying"] for c in design["cells"]),
            "strata": design["strata_total"], "strata_that_vary": design["strata_vary"],
            "lag_pairs": len(lag_pairs(design)), "cell_V": quantiles([c["V"] for c in design["cells"]]),
            "line_V": quantiles(design["line_V"]), "cells_per_group": {k: len(v) for k, v in groups.items()},
            "V_per_group": gv}


def json_round(data):
    return json.loads(json.dumps(data, sort_keys=True))


def committed_design(dl, name, out):
    design = design_of(dl, name)
    if base.load_json(out, f"cells_{name}.json") != json_round(cells_record(design)):
        raise ValueError("cells differ from the committed file")
    return design


def run_cells(dl, name, out):
    base.dump(out, f"cells_{name}.json", cells_record(design_of(dl, name)))


def run_forecast(dl, name, out):
    design = committed_design(dl, name, out)
    only = {"all": subsets(design)["all"]}
    gv = group_v(design, only)
    null = null_values(design, only, gv, ())["all"]
    q99 = base.quantile(null, 99)
    rng = random.Random(FORECAST_SEED)
    values = [statistics(design, only, gv, planted(design, rng, SHIFT))["all"] for _ in range(COPIES)]
    above = sum(v > q99 for v in values)
    values.sort()
    sizes = []
    for k, shift in enumerate(SIZE_GRID):
        rng = random.Random(SIZE_SEED + k)
        hits = sum(statistics(design, only, gv, planted(design, rng, shift))["all"] > q99 for _ in range(SIZE_COPIES))
        sizes.append({"shift": shift, "copies": SIZE_COPIES, "above_q99": hits, "share": hits / SIZE_COPIES})
    enough = [s["shift"] for s in sizes if s["above_q99"] >= SIZE_NEED]
    base.dump(out, f"forecast_{name}.json", {
        "null_q99": q99, "null_median": base.quantile(null, 50), "null_max": null[-1], "shift": SHIFT,
        "copies": COPIES, "above_q99": above, "need": NEED_COPIES, "pass": above >= NEED_COPIES,
        "planted_min": values[0], "planted_median": base.quantile(values, 50), "planted_max": values[-1],
        "plant_size_grid": sizes, "smallest_grid_shift_at_97": enough[0] if enough else None})


def run_control(dl, name, out):
    forecast = base.load_json(out, f"forecast_{name}.json")
    if not forecast["pass"]:
        raise SystemExit(f"{name}: the forecast failed, so nothing more is run")
    design = committed_design(dl, name, out)
    only = {"all": subsets(design)["all"]}
    gv = group_v(design, only)
    rng = random.Random(CONTROL_SEED)
    values = [statistics(design, only, gv, planted(design, rng, SHIFT))["all"] for _ in range(DRAWS)]
    rng = random.Random(ARM_SEED)
    arm = [statistics(design, only, gv, base.redeal(design, rng))["all"] for _ in range(ARM)]
    q99 = forecast["null_q99"]
    base.dump(out, f"control_{name}.json", {
        "null_q99": q99, "draws": values, "above_q99": sum(v > q99 for v in values), "need": NEED_DRAWS,
        "pass": sum(v > q99 for v in values) >= NEED_DRAWS,
        "unplanted_arm": arm, "unplanted_above_q99": sum(v > q99 for v in arm),
        "unplanted_mean": math.fsum(arm) / len(arm)})


def run_score(dl, name, out):
    for gate in ("GC2a", name):
        if not base.load_json(out, f"control_{gate}.json")["pass"]:
            raise SystemExit(f"{gate}: the positive control failed, so {name} is not scored")
    design = committed_design(dl, name, out)
    groups, lags = subsets(design), lag_pairs(design)
    gv = group_v(design, groups)
    null = null_values(design, groups, gv, lags)
    if base.quantile(null["all"], 99) != base.load_json(out, f"forecast_{name}.json")["null_q99"]:
        raise ValueError("null differs from the forecast's")
    observed = statistics(design, groups, gv, design["observed"], lags)
    result = {k: base.judge(observed[k], null[k]) for k in observed}
    result["lag-1 r"].update({"p_low": (1 + sum(v <= observed["lag-1 r"] + base.SLACK for v in null["lag-1 r"])) / (1 + PERMS),
                              "null_q025": base.quantile(null["lag-1 r"], 2.5),
                              "null_q975": base.quantile(null["lag-1 r"], 97.5), "pairs": len(lags)})
    p = result["all"]["p"]
    verdict = "undecided" if len(design["scored"]) < MIN_LINES else "supported" if p < .01 else "refuted" if p > .05 else "mixed"
    base.dump(out, f"score_{name}.json", {"groups": result, "verdict": verdict, "scored_lines": len(design["scored"]),
                                          "V_per_group": gv})


def check():
    index = {"chy": [("ch", 0, 1)], "shy": [("ch", 0, 0)], "ody": [("o", 3, 1)]}
    paras = [("f1r", "B", [("f1r.1", ["x", "chy", "chy", "a", "b", "c", "shy", "shy", "x"]),
                           ("f1r.2", ["x", "chy", "shy", "a", "b", "c", "shy", "shy", "x"]),
                           ("f1r.3", ["x", "a", "b", "c", "d"])])]
    lines, stream = tokens(paras, index)
    assert [(s[0], s[3]) for s in stream] == [(0, 1), (0, 1), (0, 0), (0, 0), (1, 1), (1, 0), (1, 0), (1, 0)], stream
    assert [s[2] for s in stream] == [("ch", 0, 0, t) for t in (0, 0, 2, 2, 0, 0, 2, 2)], [s[2] for s in stream]
    stream = []
    for line in range(8):
        for _ in range(4):
            stream.append((line, "ch", ("ch", 0, line // 4, 2), int((line % 4) < 2)))
    lines = [{"line": f"l{i}", "paragraph": i // 4, "position": i % 4, "paragraph_lines": 4, "language": "B"} for i in range(8)]
    design = build(lines, stream)
    assert len(design["cells"]) == 8 and all(c["tokens"] == 4 for c in design["cells"])
    assert design["E"] == [2.0] * 8
    n, k = 16, 8
    v = 4 * (n - 4) * k * (n - k) / (n * n * (n - 1))
    assert all(abs(x - v) < 1e-12 for x in design["V"]) and len(design["strata"]) == 2
    assert design["observed"][:8] == [4, 4, 0, 0, 4, 4, 0, 0]
    groups, lags = subsets(design), lag_pairs(design)
    gv = group_v(design, groups)
    assert len(lags) == 6 and groups["first lines"] == [0, 4] and len(groups["later lines"]) == 6
    assert abs(statistics(design, groups, gv, design["observed"])["all"] - 8 * 4 / (8 * v)) < 1e-12
    rng = random.Random(3)
    means = [statistics(design, {"all": groups["all"]}, {"all": gv["all"]}, base.redeal(design, rng))["all"] for _ in range(3000)]
    assert abs(sum(means) / 3000 - 1) < .05
    one = [(line, "ch", ("ch", 0, 0, third), int(line < 5)) for line in range(10) for third in (0, 1)]
    lines = [{"line": f"l{i}", "paragraph": 0, "position": i, "paragraph_lines": 10, "language": "A"} for i in range(10)]
    design = build(lines, one)
    assert all(abs(x - 50 / 100) < 1e-12 for x in design["V"]) and design["E"] == [1.0] * 10
    groups = subsets(design)
    gv = group_v(design, groups)
    assert abs(statistics(design, groups, gv, design["observed"])["all"] - 2) < 1e-12
    shifted = [planted(design, random.Random(i), SHIFT)[:10] for i in range(2000)]
    assert all(sum(s) == 10 for s in shifted)
    same = [(planted(design, random.Random(i), .4), base.planted(design, random.Random(i))) for i in range(50)]
    assert all(a == b for a, b in same)
    only, ov = {"all": groups["all"]}, {"all": gv["all"]}
    shifted_mean = sum(statistics(design, only, ov, planted(design, random.Random(i), 1.0))["all"] for i in range(2000)) / 2000
    null_mean = sum(statistics(design, only, ov, base.redeal(design, random.Random(i)))["all"] for i in range(2000)) / 2000
    assert shifted_mean > null_mean + .1 and abs(null_mean - 1) < .05, (shifted_mean, null_mean)
    score = [d * d / v for d, v in zip(design["observed"], design["V"])]
    assert len(design["line_cells"]) == 10 and design["line_V"] == design["V"]
    assert abs(pearson([1, 2, 3], [2, 4, 6]) - 1) < 1e-12 and pearson([1, 1], [1, 2]) == 0.0
    print("check passed")


def main():
    args = sys.argv[1:]
    out = ROOT / "results" / "t1681"
    if "--out" in args:
        i = args.index("--out")
        out = Path(args[i + 1])
        del args[i:i + 2]
    if args == ["check"]:
        return check()
    w.lower_priority()
    phase, name, dl = args
    {"cells": run_cells, "forecast": run_forecast, "control": run_control, "score": run_score}[phase](dl, name, out)


if __name__ == "__main__":
    main()

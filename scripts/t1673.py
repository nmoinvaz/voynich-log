"""T1673: with the word held fixed, does each line lean to one twin form beyond its paragraph?
Method: results/t1673/plan.md. Reuses T1663's twin lists, null deal and planted deal.

Usage: t1673.py check | cells|forecast|control|score FILE DL [--out DIR]
"""
import math
import os
import random
import re
import sys
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import t1600  # noqa: E402
import t1663 as base  # noqa: E402
import t442_load  # noqa: E402

GLYPHS = base.GLYPHS


def lf_sha(path):
    return base.hashlib.sha256(Path(path).read_bytes().replace(b"\r\n", b"\n")).hexdigest()


base.sha = lf_sha  # a Windows checkout turns committed files into CRLF; digests are of the LF text

PERMS, NULL_SEED, FORECAST_SEED, CONTROL_SEED, ARM_SEED = 10000, 1673, 16731, 16732, 16733
COPIES, NEED_COPIES, DRAWS, NEED_DRAWS, ARM = 1000, 970, 20, 18, 20
MIN_V, MIN_LINES, MIN_CELLS = Fraction(1, 2), 3, 50
COMMENT = re.compile(r"<!.*?>")


def lower_priority():
    if os.name == "nt":
        import ctypes
        ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x4000)


def read_paragraphs(dl, name):
    """Paragraphs of kept lines: [(page, language, [(locus, words)])]. T1607's loader is called once per
    P locus, so each kept line keeps its page, locus and paragraph."""
    path = Path(dl) / "ivtff" / f"{name}-n.txt"
    if base.sha(path) != base.SHA[name]:
        raise SystemExit(f"{name}: unexpected SHA-256")
    raw = path.read_text(encoding="utf-8").splitlines(keepends=True)
    table = t442_load.tables()["GC"] if name == "GC2a" else None
    return paragraphs_of(raw, table)


def paragraphs_of(raw, table):
    headers, paragraphs, kept_all = {}, [], []
    page, ender = None, True
    for line in raw:
        header = t1600.HEADER.match(line)
        if header:
            headers[header[1]] = line
            continue
        locus = t1600.LOCUS.match(line.rstrip("\n"))
        if not locus or not locus[4].startswith("P"):
            continue
        text = COMMENT.sub("", locus[5])
        if locus[1] != page or ender or "<%>" in text:
            paragraphs.append([locus[1], "?", []])
        page, ender = locus[1], "<$>" in text
        kept = t1600.load(([headers[locus[1]]] if locus[1] in headers else []) + [line], table)
        if kept:
            lang, _, words = kept[0]
            paragraphs[-1][1] = lang
            paragraphs[-1][2].append((f"{locus[1]}.{locus[2]}", words))
            kept_all.append(kept[0])
    if kept_all != t1600.load(raw, table):
        raise ValueError("line-wise loading differs from T1607's loader")
    return [tuple(p) for p in paragraphs if len(p[2]) >= MIN_LINES]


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
                    stream.append((line, glyph, (lang, glyph, twin, 5 * i // (n - 1), number), label))
    return lines, stream


def build(lines, stream):
    """Cells (line x pair) with V at least 1/2, strata that can vary, and their margins. `observed`
    holds the A count per cell and is only read when scoring."""
    strata = {}
    for line, glyph, key, label in stream:
        strata.setdefault(key, []).append((line, glyph, label))
    totals, cells = {}, {}
    for key in sorted(strata):
        rows = strata[key]
        total, ones = len(rows), sum(r[2] for r in rows)
        counts = {}
        for line, glyph, _ in rows:
            counts[line, glyph] = counts.get((line, glyph), 0) + 1
        for cell, n in counts.items():
            totals[cell] = totals.get(cell, 0) + n
            if 0 < ones < total:
                c = cells.setdefault(cell, [Fraction(0), Fraction(0)])
                c[0] += Fraction(n * ones, total)
                c[1] += Fraction(n * (total - n) * ones * (total - ones), total * total * (total - 1))
    kept = sorted((k for k, c in cells.items() if c[1] >= MIN_V), key=lambda k: (k[0], GLYPHS.index(k[1])))
    where = {cell: i for i, cell in enumerate(kept)}
    used = sorted({line for line, _ in totals})
    dense = {line: i for i, line in enumerate(used)}
    design = {"cells": [{**lines[l], "pair": g, "tokens": totals[l, g], "V": float(cells[l, g][1])} for l, g in kept],
              "E": [float(cells[k][0]) for k in kept], "V": [float(cells[k][1]) for k in kept],
              "pages": len(used), "strata": [], "observed": [0] * (len(kept) + 1), "tokens": len(stream)}
    for key in sorted(strata):
        rows = strata[key]
        ones = sum(r[2] for r in rows)
        if not 0 < ones < len(rows):
            continue
        ids = [where.get((l, g), len(kept)) for l, g, _ in rows]
        design["strata"].append((ids, [dense[l] for l, _, _ in rows], ones))
        for i, (_, _, label) in zip(ids, rows):
            design["observed"][i] += label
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


def lag_pairs(design):
    """Cell index pairs: same paragraph and pair, lines next to each other in the paragraph's kept order."""
    at = {(c["paragraph"], c["pair"], c["position"]): i for i, c in enumerate(design["cells"])}
    return [(i, at[c["paragraph"], c["pair"], c["position"] + 1]) for i, c in enumerate(design["cells"])
            if (c["paragraph"], c["pair"], c["position"] + 1) in at]


def pearson(x, y):
    n = len(x)
    if n < 2:
        return 0.0
    mx, my = math.fsum(x) / n, math.fsum(y) / n
    sx, sy = math.fsum((a - mx) ** 2 for a in x), math.fsum((b - my) ** 2 for b in y)
    if sx == 0 or sy == 0:
        return 0.0
    return math.fsum((a - mx) * (b - my) for a, b in zip(x, y)) / math.sqrt(sx * sy)


def statistics(design, groups, a_counts, lags=()):
    z2 = base.squares(design, a_counts)
    out = {k: math.fsum(z2[i] for i in ids) / len(ids) for k, ids in groups.items()}
    if lags:
        z = [(o - e) / math.sqrt(v) for o, e, v in zip(a_counts, design["E"], design["V"])]
        out["lag-1 r"] = pearson([z[i] for i, _ in lags], [z[j] for _, j in lags])
    return out


def null_values(design, groups, lags):
    rng = random.Random(NULL_SEED)
    out = {}
    for _ in range(PERMS):
        for k, v in statistics(design, groups, base.redeal(design, rng), lags).items():
            out.setdefault(k, []).append(v)
    for values in out.values():
        values.sort()
    return out


def design_of(dl, name):
    lines, stream = tokens(read_paragraphs(dl, name), base.twin_index())
    return build(lines, stream)


def cells_record(design):
    groups = subsets(design)
    return {"cells": design["cells"], "paragraphs": len({c["paragraph"] for c in design["cells"]}),
            "lines": len({(c["paragraph"], c["position"]) for c in design["cells"]}),
            "lines_with_tokens": design["pages"], "tokens_in_strata": design["tokens"],
            "tokens_in_cells": sum(c["tokens"] for c in design["cells"]),
            "strata_that_vary": len(design["strata"]), "lag_pairs": len(lag_pairs(design)),
            "cells_per_group": {k: len(v) for k, v in groups.items()}}


def committed_design(dl, name, out):
    design = design_of(dl, name)
    if base.load_json(out, f"cells_{name}.json") != json_round(cells_record(design)):
        raise ValueError("cells differ from the committed file")
    return design


def json_round(data):
    import json
    return json.loads(json.dumps(data, sort_keys=True))


def run_cells(dl, name, out):
    base.dump(out, f"cells_{name}.json", cells_record(design_of(dl, name)))


def run_forecast(dl, name, out):
    design = committed_design(dl, name, out)
    groups, lags = subsets(design), lag_pairs(design)
    null = null_values(design, groups, lags)
    q99 = base.quantile(null["all"], 99)
    rng = random.Random(FORECAST_SEED)
    values = [statistics(design, {"all": groups["all"]}, base.planted(design, rng))["all"] for _ in range(COPIES)]
    above = sum(v > q99 for v in values)
    values.sort()
    base.dump(out, f"forecast_{name}.json", {
        "null_q99": q99, "null_median": base.quantile(null["all"], 50), "null_max": null["all"][-1],
        "copies": COPIES, "above_q99": above, "need": NEED_COPIES, "pass": above >= NEED_COPIES,
        "planted_min": values[0], "planted_median": base.quantile(values, 50), "planted_max": values[-1]})


def run_control(dl, name, out):
    forecast = base.load_json(out, f"forecast_{name}.json")
    if not forecast["pass"]:
        raise SystemExit(f"{name}: the forecast failed, so nothing more is run")
    design = committed_design(dl, name, out)
    only = {"all": subsets(design)["all"]}
    rng = random.Random(CONTROL_SEED)
    values = [statistics(design, only, base.planted(design, rng))["all"] for _ in range(DRAWS)]
    rng = random.Random(ARM_SEED)
    arm = [statistics(design, only, base.redeal(design, rng))["all"] for _ in range(ARM)]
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
    null = null_values(design, groups, lags)
    if base.quantile(null["all"], 99) != base.load_json(out, f"forecast_{name}.json")["null_q99"]:
        raise ValueError("null differs from the forecast's")
    observed = statistics(design, groups, design["observed"], lags)
    result = {k: base.judge(observed[k], null[k]) for k in observed}
    p = result["all"]["p"]
    verdict = "undecided" if len(groups["all"]) < MIN_CELLS else "supported" if p < .01 else "refuted" if p > .05 else "mixed"
    cells = [{"line": c["line"], "pair": c["pair"], "z": (o - e) / math.sqrt(v)}
             for c, o, e, v in zip(design["cells"], design["observed"], design["E"], design["V"])]
    lag_null = null["lag-1 r"]
    result["lag-1 r"].update({"p_low": (1 + sum(v <= observed["lag-1 r"] + base.SLACK for v in lag_null)) / (1 + len(lag_null)),
                              "null_q025": base.quantile(lag_null, 2.5), "null_q975": base.quantile(lag_null, 97.5),
                              "pairs": len(lags)})
    base.dump(out, f"score_{name}.json", {"groups": result, "cells": cells, "verdict": verdict})


def check():
    index = {"chy": [("ch", 0, 1)], "shy": [("ch", 0, 0)]}
    raw = ["<f1r>      <! $L=B $H=1>\n", "<f1r.1,@P0>   <%>x.chy.chy.a.b.c.shy.shy.x\n",
           "<f1r.2,+P0>   x.chy.shy.a.b.c.shy.shy.x\n", "<f1r.3,+P0>   x.a.b.c.d\n", "<f1r.4,*P0>   <%>x.a.b.c.d\n",
           "<f1r.5,+P0>   x.a.b.c.d\n", "<f1r.6,=Pt>   x.a.b.c.d<$>\n"]
    paras = paragraphs_of(raw, None)
    assert len(paras) == 1 and [r[0] for r in paras[0][2]] == ["f1r.1", "f1r.2", "f1r.3"] and paras[0][1] == "B"
    lines, stream = tokens(paras, index)
    assert len(lines) == 3 and [(s[0], s[3]) for s in stream] == [(0, 1), (0, 1), (0, 0), (0, 0), (1, 1), (1, 0), (1, 0), (1, 0)], stream
    assert stream[0][2] == ("B", "ch", 0, 0, 0) and stream[2][2][3] == 3 and stream[3][2][3] == 4
    stream = []
    for line in range(8):
        for _ in range(4):
            stream.append((line, "ch", ("B", "ch", 0, 2, line // 4), int((line % 4) < 2)))
    lines = [{"line": f"l{i}", "paragraph": i // 4, "position": i % 4, "paragraph_lines": 4, "language": "B"} for i in range(8)]
    design = build(lines, stream)
    assert len(design["cells"]) == 8 and all(c["tokens"] == 4 for c in design["cells"])
    assert design["E"] == [2.0] * 8
    n, k = 16, 8
    v = 4 * (n - 4) * k * (n - k) / (n * n * (n - 1))
    assert all(abs(x - v) < 1e-12 for x in design["V"]) and len(design["strata"]) == 2
    assert design["observed"][:8] == [4, 4, 0, 0, 4, 4, 0, 0]
    groups, lags = subsets(design), lag_pairs(design)
    assert len(lags) == 6 and groups["first lines"] == [0, 4] and len(groups["later lines"]) == 6
    rng = random.Random(3)
    draws = [base.redeal(design, rng)[0] for _ in range(20000)]
    assert abs(sum(draws) / 20000 - 2) < .05 and abs(sum((d - 2) ** 2 for d in draws) / 20000 - v) < .1
    rng = random.Random(4)
    means = [statistics(design, {"all": groups["all"]}, base.redeal(design, rng))["all"] for _ in range(3000)]
    assert abs(sum(means) / 3000 - 1) < .05
    assert abs(pearson([1, 2, 3], [2, 4, 6]) - 1) < 1e-12 and pearson([1, 1], [1, 2]) == 0.0
    print("check passed")


def main():
    args = sys.argv[1:]
    out = ROOT / "results" / "t1673"
    if "--out" in args:
        i = args.index("--out")
        out = Path(args[i + 1])
        del args[i:i + 2]
    if args == ["check"]:
        return check()
    lower_priority()
    phase, name, dl = args
    {"cells": run_cells, "forecast": run_forecast, "control": run_control, "score": run_score}[phase](dl, name, out)


if __name__ == "__main__":
    main()

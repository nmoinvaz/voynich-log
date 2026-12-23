"""T1663: with the word held fixed, does each page lean to one twin form? Method: results/t1663/plan.md.

Usage: t1663.py check | cells|forecast|control|score FILE DL [--out DIR]
"""
import hashlib
import json
import math
import random
import re
import sys
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import t1600  # noqa: E402
import t442_ivtff as iv  # noqa: E402
import t442_load  # noqa: E402

SHA = {"IT2a": "7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5",
       "GC2a": "b09570cb6c993bc2d87134d115e60a978650a8a6495483ddbb1f6005a586096f"}
PAIRS_SHA = "8ec2d1bbddac7bff2ba4aa80d90934f56f368eb202c8717d018e8582e0c01a5b"
GLYPHS = t1600.GLYPH_PAIRS
PERMS, NULL_SEED, FORECAST_SEED, CONTROL_SEED = 10000, 1663, 16631, 16632
SHIFT, MIN_V, COPIES, NEED_COPIES, DRAWS, NEED_DRAWS, SLACK = 0.4, 2, 1000, 970, 20, 18, 1e-9


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def read_pages(dl, name):
    """[(page, header fields, T1607 loader lines)] in file order."""
    path = Path(dl) / "ivtff" / f"{name}-n.txt"
    if sha(path) != SHA[name]:
        raise SystemExit(f"{name}: unexpected SHA-256")
    raw = path.read_text(encoding="utf-8").splitlines(keepends=True)
    table = t442_load.tables()["GC"] if name == "GC2a" else None
    headers, loci = {}, {}
    for line in raw:
        header = t1600.HEADER.match(line)
        if header:
            headers[header[1]] = line
            continue
        locus = t1600.LOCUS.match(line.rstrip("\n"))
        if locus:
            loci.setdefault(locus[1], []).append(line)
    out = []
    for page, lines in loci.items():
        head = [headers[page]] if page in headers else []
        fields = dict(re.findall(r"\$(\w)=(\w+)", head[0])) if head else {}
        out.append((page, fields, t1600.load(head + lines, table)))
    if [l for _, _, lines in out for l in lines] != t1600.load(raw, table):
        raise ValueError("page-wise loading differs from T1607's loader")
    return out


def twin_index():
    """word -> [(pair, twin number, 1 for the A form)] from T1607's committed GC2a lists."""
    path = ROOT / "results" / "t1607" / "pairs.json"
    if sha(path) != PAIRS_SHA:
        raise SystemExit("pairs.json: unexpected SHA-256")
    stored = json.loads(path.read_text())["GC2a"]["pairs"]
    index = {}
    for glyph in GLYPHS:
        seen = set()
        for number, (a, b, _, _) in enumerate(stored[glyph]):
            for word, label in ((a, 1), (b, 0)):
                if word in seen:
                    raise ValueError(f"{glyph}: {word} is in two twins")
                seen.add(word)
                index.setdefault(word, []).append((glyph, number, label))
    return index


def tokens(pages, index, section_hand=False):
    """(page number, pair, stratum key, label) for every mid-line twin token."""
    for number, (_, fields, lines) in enumerate(pages):
        for lang, _, words in lines:
            n = len(words)
            group = (fields.get("I", "?"), lang, fields.get("H", "?")) if section_hand else (lang,)
            for i in range(1, n - 1):
                for glyph, twin, label in index.get(words[i], ()):
                    yield number, glyph, (*group, glyph, twin, 5 * i // (n - 1)), label


def build(pages, stream):
    """Cells, strata and their margins. `observed` holds the A count per cell and is only read when scoring."""
    strata = {}
    for page, glyph, key, label in stream:
        strata.setdefault(key, []).append((page, glyph, label))
    cells = {}
    for key in sorted(strata):
        rows = strata[key]
        total, ones = len(rows), sum(r[2] for r in rows)
        counts = {}
        for page, glyph, _ in rows:
            counts[page, glyph] = counts.get((page, glyph), 0) + 1
        for cell, n in counts.items():
            c = cells.setdefault(cell, [0, Fraction(0), Fraction(0)])
            c[0] += n
            c[1] += Fraction(n * ones, total)
            if total > 1:
                c[2] += Fraction(n * (total - n) * ones * (total - ones), total * total * (total - 1))
    kept = sorted((k for k, c in cells.items() if c[2] >= MIN_V), key=lambda k: (k[0], GLYPHS.index(k[1])))
    where = {cell: i for i, cell in enumerate(kept)}
    design = {"cells": [{"page": pages[p][0], "pair": g, "language": pages[p][1].get("L", "?"),
                         "tokens": cells[p, g][0], "V": float(cells[p, g][2])} for p, g in kept],
              "E": [float(cells[k][1]) for k in kept], "V": [float(cells[k][2]) for k in kept],
              "pages": len(pages), "strata": [], "observed": [0] * (len(kept) + 1),
              "tokens": sum(len(rows) for rows in strata.values())}
    for key in sorted(strata):
        rows = strata[key]
        ids = [where.get((p, g), len(kept)) for p, g, _ in rows]
        design["strata"].append((ids, [p for p, _, _ in rows], sum(r[2] for r in rows)))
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
    return {k: v for k, v in out.items() if v}


def squares(design, a_counts):
    return [(o - e) * (o - e) / v for o, e, v in zip(a_counts, design["E"], design["V"])]


def statistics(design, groups, a_counts):
    z2 = squares(design, a_counts)
    return {k: math.fsum(z2[i] for i in ids) / len(ids) for k, ids in groups.items()}


def redeal(design, rng):
    """A counts per cell after labels are permuted within each stratum."""
    out = [0] * (len(design["cells"]) + 1)
    for ids, _, ones in design["strata"]:
        n = len(ids)
        if 2 * ones <= n:
            for c in rng.sample(ids, ones):
                out[c] += 1
        else:
            for c in ids:
                out[c] += 1
            for c in rng.sample(ids, n - ones):
                out[c] -= 1
    return out


def planted(design, rng):
    """A redeal with each page's odds of the A form moved by exp(+-SHIFT), stratum margins kept."""
    signs = [rng.choice((-1, 1)) for _ in range(design["pages"])]
    out = [0] * (len(design["cells"]) + 1)
    for ids, pages, ones in design["strata"]:
        n = len(ids)
        if ones == 0 or ones == n:
            if ones:
                for c in ids:
                    out[c] += 1
            continue
        odds = ones / (n - ones)
        chance = {s: odds * math.exp(SHIFT * s) / (1 + odds * math.exp(SHIFT * s)) for s in (-1, 1)}
        probs = [chance[signs[p]] for p in pages]
        random_ = rng.random
        while True:  # rejecting draws with the wrong total gives Fisher's noncentral hypergeometric
            hits = [c for c, q in zip(ids, probs) if random_() < q]
            if len(hits) == ones:
                break
        for c in hits:
            out[c] += 1
    return out


def null_values(design, groups):
    rng = random.Random(NULL_SEED)
    out = {k: [] for k in groups}
    for _ in range(PERMS):
        for k, v in statistics(design, groups, redeal(design, rng)).items():
            out[k].append(v)
    for values in out.values():
        values.sort()
    return out


def quantile(values, q):
    """The smallest value with at least q percent of the values at or below it."""
    return values[math.ceil(len(values) * q / 100) - 1]


def judge(observed, null):
    hits = sum(v >= observed - SLACK for v in null)
    return {"observed": observed, "hits": hits, "p": (1 + hits) / (1 + len(null)), "null_mean": math.fsum(null) / len(null),
            "null_median": quantile(null, 50), "null_q99": quantile(null, 99), "null_max": null[-1]}


def dump(out, name, data):
    out.mkdir(parents=True, exist_ok=True)
    (out / name).write_text(json.dumps(data, indent=1, sort_keys=True) + "\n", encoding="utf-8")


def load_json(out, name):
    return json.loads((out / name).read_text(encoding="utf-8"))


def design_of(dl, name, section_hand=False):
    pages = read_pages(dl, name)
    return build(pages, tokens(pages, twin_index(), section_hand))


def cells_record(design):
    return {"cells": design["cells"], "pages": len({c["page"] for c in design["cells"]}),
            "tokens_in_strata": design["tokens"], "tokens_in_cells": sum(c["tokens"] for c in design["cells"]),
            "cells_per_group": {k: len(v) for k, v in subsets(design).items()}}


def shared_tokens(dl, name):
    """Mid-line tokens that enter two pairs, and all mid-line tokens that enter any."""
    index, both, any_ = twin_index(), 0, 0
    for _, _, lines in read_pages(dl, name):
        for _, _, words in lines:
            for w in words[1:-1]:
                any_ += w in index
                both += len(index.get(w, ())) > 1
    return {"tokens": any_, "tokens_in_two_pairs": both}


def run_cells(dl, name, out):
    record = cells_record(design_of(dl, name))
    record["overlap"] = shared_tokens(dl, name)
    dump(out, f"cells_{name}.json", record)


def committed_design(dl, name, out):
    design = design_of(dl, name)
    stored = load_json(out, f"cells_{name}.json")
    if {k: v for k, v in stored.items() if k != "overlap"} != cells_record(design):
        raise ValueError("cells differ from the committed file")
    return design


def run_forecast(dl, name, out):
    design = committed_design(dl, name, out)
    groups = subsets(design)
    null = null_values(design, groups)
    q99 = quantile(null["all"], 99)
    rng = random.Random(FORECAST_SEED)
    values = [statistics(design, groups, planted(design, rng))["all"] for _ in range(COPIES)]
    above = sum(v > q99 for v in values)
    values.sort()
    dump(out, f"forecast_{name}.json", {
        "null_q99": q99, "null_median": quantile(null["all"], 50), "null_max": null["all"][-1],
        "copies": COPIES, "above_q99": above, "need": NEED_COPIES, "pass": above >= NEED_COPIES,
        "planted_min": values[0], "planted_median": quantile(values, 50), "planted_max": values[-1]})


def run_control(dl, name, out):
    forecast = load_json(out, f"forecast_{name}.json")
    if not forecast["pass"]:
        raise SystemExit(f"{name}: the forecast failed, so nothing more is run")
    design = committed_design(dl, name, out)
    groups = subsets(design)
    rng = random.Random(CONTROL_SEED)
    values = [statistics(design, groups, planted(design, rng))["all"] for _ in range(DRAWS)]
    above = sum(v > forecast["null_q99"] for v in values)
    dump(out, f"control_{name}.json", {"null_q99": forecast["null_q99"], "draws": values, "above_q99": above,
                                       "need": NEED_DRAWS, "pass": above >= NEED_DRAWS})


def ranks(values):
    order = sorted(range(len(values)), key=values.__getitem__)
    out, i = [0.0] * len(values), 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and values[order[j + 1]] == values[order[i]]:
            j += 1
        for k in order[i:j + 1]:
            out[k] = (i + j) / 2 + 1
        i = j + 1
    return out


def spearman(x, y):
    rx, ry = ranks(x), ranks(y)
    mx, my = math.fsum(rx) / len(rx), math.fsum(ry) / len(ry)
    top = math.fsum((a - mx) * (b - my) for a, b in zip(rx, ry))
    return top / math.sqrt(math.fsum((a - mx) ** 2 for a in rx) * math.fsum((b - my) ** 2 for b in ry))


def t1632_pages(dl):
    """page -> (e share minus its T1632 stratum's, total variation distance from the stratum mix), GC2a."""
    path = Path(dl) / "ivtff" / "GC2a-n.txt"
    if sha(path) != SHA["GC2a"]:
        raise SystemExit("GC2a: unexpected SHA-256")
    table = t442_load.tables()["GC"]
    meta, loci = iv.read(path)
    counts = {}
    for locus in loci:
        if locus["ltype"][0] != "P":
            continue
        row = counts.setdefault(locus["page"], [0, 0, 0, 0])
        for units in locus["toks"]:
            for vowel in re.findall(r"(?:ch|sh)([eoay])", iv.eva_word(units, table)):
                row["eoay".index(vowel)] += 1
    strata = {}
    for page, row in counts.items():
        if sum(row) >= 20:
            strata.setdefault(tuple(meta[page].get(f, "?") for f in "ILH"), []).append((page, row))
    out = {}
    for _, members in sorted(strata.items()):
        if len(members) < 2:
            continue
        pooled = [sum(r[v] for _, r in members) for v in range(4)]
        for page, row in members:
            diff = [row[v] / sum(row) - pooled[v] / sum(pooled) for v in range(4)]
            out[page] = (diff[0], sum(map(abs, diff)) / 2)
    if len(out) != 182:
        raise ValueError(f"T1632 scored 182 GC2a pages, this found {len(out)}")
    return out


def run_score(dl, name, out):
    for gate in {"IT2a", name}:
        if not load_json(out, f"control_{gate}.json")["pass"]:
            raise SystemExit(f"{gate}: the positive control failed, so {name} is not scored")
    design = committed_design(dl, name, out)
    groups = subsets(design)
    null = null_values(design, groups)
    if quantile(null["all"], 99) != load_json(out, f"forecast_{name}.json")["null_q99"]:
        raise ValueError("null differs from the forecast's")
    observed = statistics(design, groups, design["observed"])
    result = {k: judge(observed[k], null[k]) for k in groups}
    p = result["all"]["p"]
    cells = [{"page": c["page"], "pair": c["pair"], "z": (o - e) / math.sqrt(v)}
             for c, o, e, v in zip(design["cells"], design["observed"], design["E"], design["V"])]
    vowel = t1632_pages(dl)
    joined = [(c["z"], *vowel[c["page"]]) for c in cells if c["pair"] == "ch" and c["page"] in vowel]
    z, share, distance = (list(column) for column in zip(*joined))
    strict = design_of(dl, name, section_hand=True)
    strict_groups = subsets(strict)
    strict_observed = statistics(strict, strict_groups, strict["observed"])
    strict_null = null_values(strict, strict_groups)
    low, high = min(null["all"]), max(null["all"])
    width = (high - low) / 60
    bins = [0] * 60
    for v in null["all"]:
        bins[min(59, int((v - low) / width))] += 1
    dump(out, f"score_{name}.json", {
        "groups": result, "cells": cells,
        "verdict": "supported" if p < .01 else "refuted" if p > .05 else "mixed",
        "null_histogram": {"low": low, "width": width, "counts": bins},
        "t1632": {"pages": len(joined), "spearman_z_e_share": spearman(z, share),
                  "spearman_abs_z_distance": spearman([abs(v) for v in z], distance)},
        "section_hand_not_deciding": {k: judge(strict_observed[k], strict_null[k]) for k in strict_groups},
        "section_hand_cells": {k: len(v) for k, v in strict_groups.items()}})


def check():
    pages = [("a", {"L": "A"}, []), ("b", {"L": "A"}, [])]
    stream = [(page, "ch", ("A", "ch", 0, 0), int(i < ones))
              for page, ones in ((0, 7), (1, 3)) for i in range(10)]
    design = build(pages, iter(stream))
    v = 10 * 10 * 10 * 10 / (20 * 20 * 19)
    assert [c["tokens"] for c in design["cells"]] == [] and v < 2
    stream = [(page, "ch", ("A", "ch", 0, 0), int(i < ones))
              for page, ones in ((0, 14), (1, 6)) for i in range(20)]
    design = build(pages, iter(stream))
    v = 20 * 20 * 20 * 20 / (40 * 40 * 39)
    assert [c["tokens"] for c in design["cells"]] == [20, 20] and design["V"] == [v, v] and design["E"] == [10, 10]
    assert design["observed"][:2] == [14, 6]
    assert abs(statistics(design, subsets(design), design["observed"])["all"] - 16 / v) < 1e-12
    rng = random.Random(1)
    draws = [redeal(design, rng)[0] for _ in range(20000)]
    assert abs(sum(draws) / 20000 - 10) < .05 and abs(sum((d - 10) ** 2 for d in draws) / 20000 - v) < .1
    rng = random.Random(2)
    shifted = [planted(design, rng)[:2] for _ in range(2000)]
    assert all(sum(s) == 20 for s in shifted)
    # opposite page signs move about 2 of 20 labels
    gaps = [abs(a - b) for a, b in shifted]
    assert 3.3 < sorted(gaps)[-500] and sum(gaps) / 2000 > sum(abs(2 * d - 20) for d in draws) / 20000
    assert ranks([3, 1, 3, 2]) == [3.5, 1, 3.5, 2]
    assert abs(spearman([1, 2, 3], [10, 20, 30]) - 1) < 1e-12 and abs(spearman([1, 2, 3], [3, 2, 1]) + 1) < 1e-12
    assert quantile(list(range(10000)), 99) == 9899
    index = {"chy": [("ch", 0, 1)], "shy": [("ch", 0, 0)]}
    words = ["chy", "chy", "a", "b", "c", "shy", "shy"]
    got = list(tokens([("a", {"I": "H"}, [("B", "1", words)])], index))
    assert got == [(0, "ch", ("B", "ch", 0, 0), 1), (0, "ch", ("B", "ch", 0, 4), 0)], got
    assert list(tokens([("a", {"I": "H", "H": "2"}, [("B", "2", words)])], index, True))[0][2][:3] == ("H", "B", "2")
    print("check passed")


def main():
    args = sys.argv[1:]
    out = ROOT / "results" / "t1663"
    if "--out" in args:
        i = args.index("--out")
        out = Path(args[i + 1])
        del args[i:i + 2]
    if args == ["check"]:
        return check()
    phase, name, dl = args
    {"cells": run_cells, "forecast": run_forecast, "control": run_control, "score": run_score}[phase](dl, name, out)


if __name__ == "__main__":
    main()

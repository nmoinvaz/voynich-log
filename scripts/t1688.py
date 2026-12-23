"""T1688: does the run-length page lean survive with the neighboring glyphs held fixed?

Method: results/t1688/plan.md. Twins, cells, plant and gates are T1679's (through T1663's); the neighbor
keys and the paired statistic without keys are T1669's, rebuilt here for the e and i classes.

Usage: t1688.py check | cells|forecast|control|score FILE DL [--out DIR]
"""
import hashlib
import math
import random
import sys
from collections import Counter
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import t1600  # noqa: E402
import t1663  # noqa: E402
import t1679 as w  # noqa: E402


def lf_sha(path):
    """SHA-256 of the bytes with CRLF read as LF, so a Windows checkout hashes as the committed text."""
    return hashlib.sha256(Path(path).read_bytes().replace(b"\r\n", b"\n")).hexdigest()


t1663.sha = lf_sha
t1663.SHA["ZL3b"] = "bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc"
FILES = ("ZL3b", "IT2a")
LIST_FROM = "IT2a"
NULL_SEED, FORECAST_SEED, CONTROL_SEED, NULL_ARM_SEED, CALIBRATION_SEED = 1688, 16881, 16882, 16883, 16884
CALIBRATIONS = 200
SIDES, TOP, EDGE = ("previous", "next"), 5, "edge"
VARIANTS = {"both": (0, 1), "previous only": (0,), "next only": (1,)}


def apply():
    """Point T1663's functions at T1679's classes, floor, plant and twins, with this task's seeds and designs."""
    w.NULL_SEED, w.FORECAST_SEED, w.CONTROL_SEED, w.NULL_ARM_SEED = NULL_SEED, FORECAST_SEED, CONTROL_SEED, NULL_ARM_SEED
    w.apply_rule()
    t1663.design_of, t1663.cells_record = design_of, cells_record


def glyph_of(word, side):
    """The neighbor's last glyph (side 0) or first glyph (side 1); "dropped" is a word the loader drops."""
    if word == EDGE:
        return EDGE
    glyphs = t1600.GLYPH.findall(word) if word else []
    if not glyphs:
        return "dropped"
    return glyphs[-1] if side == 0 else glyphs[0]


def neighbors(words):
    """(previous, next) of each kept word by its place in a line that still holds the dropped words."""
    return [(words[i - 1] if i else EDGE, words[i + 1] if i + 1 < len(words) else EDGE)
            for i, word in enumerate(words) if word is not None]


def type_counts(pages):
    """Per side, glyph -> number of distinct word types ending (side 0) or beginning (side 1) with it."""
    types = sorted({word for _, _, lines in pages for _, _, words in lines for word in words})
    return [Counter(glyph_of(word, side) for word in types) for side in (0, 1)]


def top_classes(counts):
    return [g for g, _ in sorted(counts.items(), key=lambda item: (-item[1], item[0]))[:TOP]]


def parts_of(dl, name):
    """Pages, the mid-line twin tokens in T1663's order, each token's two neighbor classes, the classes."""
    if name not in FILES:
        raise SystemExit(f"{name}: not a file of this task")
    lists = w.twin_lists(LIST_FROM)
    index = w.twin_index(lists)
    pages = t1663.read_pages(dl, name)
    raw = (Path(dl) / "ivtff" / f"{name}-n.txt").read_text(encoding="utf-8").splitlines(keepends=True)
    placed = [row for row in t1600.load(raw, None, keep_places=True) if sum(x is not None for x in row[2]) >= 4]
    lines = [line for _, _, page_lines in pages for line in page_lines]
    if [(a, b, [x for x in words if x is not None]) for a, b, words in placed] != lines:
        raise ValueError("lines with places kept differ from T1607's loader")
    counts = type_counts(pages)
    top = [top_classes(c) for c in counts]
    near, values = [], [Counter(), Counter()]
    for (_, _, words), (_, _, with_gaps) in zip(lines, placed):
        around = neighbors(with_gaps)
        for i in range(1, len(words) - 1):
            for _ in index.get(words[i], ()):
                found = [glyph_of(word, side) for side, word in enumerate(around[i])]
                if EDGE in found:
                    raise ValueError("a mid-line token cannot stand at a line edge")
                for side, value in enumerate(found):
                    values[side][value] += 1
                near.append(tuple(v if v in top[side] else "other" for side, v in enumerate(found)))
    stream = list(t1663.tokens(pages, index))
    if len(stream) != len(near):
        raise ValueError("neighbors and tokens do not match")
    classes = {SIDES[side]: {"classes": [*top[side], "other"], "word_types": dict(counts[side]),
                             "tokens_by_glyph": dict(values[side])} for side in (0, 1)}
    midline = Counter(word for _, _, words in lines for word in words[1:-1])
    twins = {cls: [[a, b, midline[a], midline[b]] for a, b in pairs] for cls, pairs in w.used(lists).items()}
    if name == LIST_FROM:
        for cls, rows in w.used(lists).items():
            for (a, b), (_, _, na, nb) in zip(rows, [r for r in lists[cls] if (r[0], r[1]) != w.DROPPED]):
                if (midline[a], midline[b]) != (na, nb):
                    raise ValueError(f"{name}: {a}/{b} counts differ from T1639's")
    return pages, stream, near, classes, twins


def informative(stream, near, sides):
    """The tokens that share their keyed stratum with another: (keyed tokens, the same tokens without keys)."""
    keyed = [(page, pair, (*key, *(n[s] for s in sides)), label)
             for (page, pair, key, label), n in zip(stream, near)]
    size = Counter(t[2] for t in keyed)
    keep = [i for i, t in enumerate(keyed) if size[t[2]] > 1]
    return [keyed[i] for i in keep], [stream[i] for i in keep]


def every_cell(pages, stream):
    """T1663's design without its V bar, so it can be put onto another design's cells."""
    bar, t1663.MIN_V = t1663.MIN_V, 0
    try:
        return t1663.build(pages, iter(stream))
    finally:
        t1663.MIN_V = bar


def onto(design, cells):
    """The design with its cells renumbered to the given ones; all others go to the spare slot."""
    where = {(c["page"], c["pair"]): i for i, c in enumerate(cells)}
    spare = len(cells)
    new = [where.get((c["page"], c["pair"]), spare) for c in design["cells"]] + [spare]
    out = {**design, "cells": [None] * spare, "E": [0.0] * spare, "V": [0.0] * spare, "observed": [0] * (spare + 1),
           "strata": [([new[c] for c in ids], pages, ones) for ids, pages, ones in design["strata"]]}
    for old, i in enumerate(new[:-1]):
        if i < spare:
            out["cells"][i], out["E"][i], out["V"][i] = design["cells"][old], design["E"][old], design["V"][old]
    for ids, seen in zip(out["strata"], design["strata"]):
        assert len(ids[0]) == len(seen[0])
    for old, count in enumerate(design["observed"]):
        out["observed"][new[old]] += count
    if None in out["cells"]:
        raise ValueError("a cell of the keyed design has no token without keys")
    return out


def designs(pages, stream, near, sides):
    """(design with the neighbor keys, design without them on the same tokens and cells)."""
    keyed_stream, plain_stream = informative(stream, near, sides)
    keyed = t1663.build(pages, iter(keyed_stream))
    plain = onto(every_cell(pages, plain_stream), keyed["cells"])
    if plain["observed"][:-1] != keyed["observed"][:-1]:
        raise ValueError("the two designs count different A tokens")
    if any(v <= 0 for v in plain["V"]):
        raise ValueError("a cell has no variance without keys")
    return keyed, plain


def design_of(dl, name):
    pages, stream, near, classes, twins = parts_of(dl, name)
    keyed, plain = designs(pages, stream, near, VARIANTS["both"])
    keyed["extra"] = {"neighbor_classes": classes, "twins": twins, "mid_line_twin_tokens": len(stream),
                      "tokens_with_keys_in_shared_strata": keyed["tokens"],
                      "V_sum": math.fsum(keyed["V"]), "V_sum_without_keys": math.fsum(plain["V"]),
                      "V_without_keys": plain["V"]}
    return keyed


def cells_record(design):
    return {**BASE_RECORD(design), **design["extra"]}


BASE_RECORD = w.BASE_RECORD


def mean_square(design, a_counts):
    return math.fsum((o - e) * (o - e) / v
                     for o, e, v in zip(a_counts, design["E"], design["V"]) if v > 0) / sum(v > 0 for v in design["V"])


def run_calibration(dl, name, out):
    """A page lean that the neighbors play no part in: planted within the strata without keys, scored both ways."""
    pages, stream, near, _, _ = parts_of(dl, name)
    keyed, plain = designs(pages, stream, near, VARIANTS["both"])
    keyed_stream, plain_stream = informative(stream, near, VARIANTS["both"])
    strata = {}
    for i, (page, _, key, label) in enumerate(plain_stream):
        strata.setdefault(key, []).append((i, page, label))
    per_token = {"cells": range(len(plain_stream)), "pages": len(pages),
                 "strata": [([r[0] for r in rows], [r[1] for r in rows], sum(r[2] for r in rows))
                            for _, rows in sorted(strata.items())]}
    rng = random.Random(CALIBRATION_SEED)
    rows = []
    for _ in range(CALIBRATIONS):
        labels = t1663.planted(per_token, rng)
        copy = onto(every_cell(pages, [(*t[:3], labels[i]) for i, t in enumerate(keyed_stream)]), keyed["cells"])
        rows.append((mean_square(copy, copy["observed"]) - 1, mean_square(plain, copy["observed"]) - 1))
    with_keys, without = (math.fsum(column) / len(rows) for column in zip(*rows))
    ratios = sorted(a / b for a, b in rows)
    t1663.dump(out, f"calibration_{name}.json", {
        "copies": CALIBRATIONS, "mean_excess_with_keys": with_keys, "mean_excess_without_keys": without,
        "ratio_of_means": with_keys / without, "ratio_q05": t1663.quantile(ratios, 5),
        "ratio_median": t1663.quantile(ratios, 50), "ratio_q95": t1663.quantile(ratios, 95),
        "share_of_copies_at_half_or_more": sum(r >= .5 for r in ratios) / len(ratios),
        "share_of_copies_under_a_quarter": sum(r < .25 for r in ratios) / len(ratios)})


def run_forecast(dl, name, out):
    t1663.run_forecast(dl, name, out)
    run_calibration(dl, name, out)


def verdict(p, excess, without, p_without):
    if without <= 0 or p_without > .05:
        return "undecided"
    if p > .05 or excess < .25 * without:
        return "refuted"
    return "supported" if p < .01 and excess >= .5 * without else "mixed"


def compare(keyed, plain):
    groups = t1663.subsets(keyed)
    null, plain_null = t1663.null_values(keyed, groups), t1663.null_values(plain, groups)
    observed = t1663.statistics(keyed, groups, keyed["observed"])
    bare = t1663.statistics(plain, groups, plain["observed"])
    out = {}
    for k, ids in groups.items():
        excess, without = observed[k] - 1, bare[k] - 1
        out[k] = {"cells": len(ids), "with_keys": t1663.judge(observed[k], null[k]),
                  "without_keys": t1663.judge(bare[k], plain_null[k]), "excess": excess, "excess_without": without,
                  "ratio": excess / without if without > 0 else None}
    return out, null


def carried(keyed, plain, groups):
    """The statistic without keys on redeals within the keyed strata: what the neighbors alone would give."""
    rng = random.Random(t1663.NULL_SEED)
    values = {k: [] for k in groups}
    for _ in range(t1663.PERMS):
        for k, v in t1663.statistics(plain, groups, t1663.redeal(keyed, rng)).items():
            values[k].append(v)
    out = {}
    for k, v in values.items():
        v.sort()
        out[k] = {"mean": math.fsum(v) / len(v), "q99": t1663.quantile(v, 99), "max": v[-1]}
    return out


def run_score(dl, name, out):
    for gate in {"ZL3b", name}:
        if not t1663.load_json(out, f"control_{gate}.json")["pass"]:
            raise SystemExit(f"{gate}: the positive control failed, so {name} is not scored")
    committed = t1663.committed_design(dl, name, out)
    pages, stream, near, _, _ = parts_of(dl, name)
    result, cells, shape, neighbor_only = {}, [], {}, {}
    for variant, sides in VARIANTS.items():
        keyed, plain = designs(pages, stream, near, sides)
        result[variant], null = compare(keyed, plain)
        shape[variant] = {"tokens_in_shared_strata": keyed["tokens"], "cells": len(keyed["cells"]),
                          "V_sum": math.fsum(keyed["V"]), "V_sum_without_keys": math.fsum(plain["V"])}
        if variant != "both":
            continue
        if keyed["cells"] != committed["cells"]:
            raise ValueError("cells differ from the committed design")
        if t1663.quantile(null["all"], 99) != t1663.load_json(out, f"forecast_{name}.json")["null_q99"]:
            raise ValueError("null differs from the forecast's")
        neighbor_only = carried(keyed, plain, t1663.subsets(keyed))
        cells = [{"page": c["page"], "pair": c["pair"], "z": (o - e) / math.sqrt(v),
                  "z_without_keys": (o - e0) / math.sqrt(v0)}
                 for c, o, e, v, e0, v0 in zip(keyed["cells"], keyed["observed"], keyed["E"], keyed["V"],
                                               plain["E"], plain["V"])]
    whole = t1663.build(pages, iter(stream))
    groups = t1663.subsets(whole)
    null = t1663.null_values(whole, groups)
    observed = t1663.statistics(whole, groups, whole["observed"])
    main_row = result["both"]["all"]
    t1663.dump(out, f"score_{name}.json", {
        "variants": result, "shape": shape, "cells": cells, "neighbors_alone": neighbor_only,
        "verdict": verdict(main_row["with_keys"]["p"], main_row["excess"], main_row["excess_without"],
                           main_row["without_keys"]["p"]),
        "t1679_design_not_deciding": {k: {**t1663.judge(observed[k], null[k]), "cells": len(groups[k])}
                                      for k in groups}})


def check():
    t1663.check()
    apply()
    assert [glyph_of("qokchy", s) for s in (0, 1)] == ["y", "q"]
    assert [glyph_of("shor", s) for s in (0, 1)] == ["r", "sh"]
    assert glyph_of(None, 0) == "dropped" and glyph_of(EDGE, 1) == EDGE
    assert neighbors(["a", None, "b"]) == [(EDGE, None), (None, EDGE)]
    assert top_classes(Counter({"b": 2, "a": 2, "c": 3, "d": 1, "e": 1, "f": 1})) == ["c", "a", "b", "d", "e"]
    assert [verdict(*a) for a in ((.001, 1, 2, .001), (.001, .4, 2, .001), (.06, 2, 2, .001), (.001, .8, 2, .001),
                                  (.02, 2, 2, .001), (.5, 1, 0, .5), (.001, 1, 2, .2), (.5, 0, 2, .2))] \
        == ["supported", "refuted", "refuted", "mixed", "mixed", "undecided", "undecided", "undecided"]
    lists = w.twin_lists(LIST_FROM)
    index = w.twin_index(lists)
    assert [len(lists["e"]), len(lists["i"])] == [12, 9] and len(index) == 40 and "aiiin" not in index
    assert t1663.MIN_V == 1 and t1663.GLYPHS == ("e", "i") and t1663.NULL_SEED == 1688 and t1663.SHIFT == .6
    pages = [("a", {"L": "A"}, []), ("b", {"L": "A"}, [])]
    # the next glyph sets the label, and page a has more q neighbors than page b
    stream, near = [], []
    for page, q in ((0, 30), (1, 10)):
        for i in range(40):
            stream.append((page, "e", ("A", "e", 0, 0), int(i >= q)))
            near.append(("y", "q" if i < q else "o"))
    keyed, plain = designs(pages, stream, near, (1,))
    assert keyed["cells"] == [] and plain["cells"] == []
    stream = [(page, pair, key, label if i % 4 else 1 - label) for i, (page, pair, key, label) in enumerate(stream)]
    keyed, plain = designs(pages, stream, near, (1,))
    assert [c["tokens"] for c in keyed["cells"]] == [40, 40] and all(k < p for k, p in zip(keyed["V"], plain["V"]))
    assert mean_square(keyed, keyed["observed"]) < 1 < mean_square(plain, plain["observed"])
    alone, both = designs(pages, stream, near, ()), designs(pages, stream, near, (0,))
    assert alone[0]["E"] == alone[1]["E"] == both[0]["E"] == both[1]["E"] and alone[0]["V"] == alone[1]["V"]
    lone = informative([(0, "e", ("k",), 1), (0, "e", ("k",), 0)], [("y", "q"), ("y", "o")], (1,))
    assert lone == ([], [])
    assert every_cell(pages, stream)["cells"] and t1663.MIN_V == 1 and Fraction(0) < t1663.MIN_V
    print("t1688 check passed")


def lower_priority():
    if sys.platform == "win32":
        import ctypes
        ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x4000)


def main():
    args = sys.argv[1:]
    out = ROOT / "results" / "t1688"
    if "--out" in args:
        i = args.index("--out")
        out = Path(args[i + 1])
        del args[i:i + 2]
    lower_priority()
    if args == ["check"]:
        return check()
    phase, name, dl = args
    apply()
    {"cells": lambda dl_, n, o: t1663.dump(o, f"cells_{n}.json", cells_record(design_of(dl_, n))),
     "forecast": run_forecast, "control": w.run_control, "score": run_score}[phase](dl, name, out)


if __name__ == "__main__":
    main()

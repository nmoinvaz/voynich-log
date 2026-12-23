"""T1671: with the word held fixed, does the twin lean change between a page's paragraphs?
Method: results/t1671/plan.md.

Usage: t1671.py check | cells|forecast|control|score FILE DL [--out DIR]
"""
import json
import math
import random
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import t1600  # noqa: E402
import t1663  # noqa: E402
import t442_load  # noqa: E402

t1663.NULL_SEED = NULL_SEED = 1671
FORECAST_SEED, CONTROL_SEED = 16711, 16712
COPIES, NEED_COPIES, DRAWS, NEED_DRAWS = t1663.COPIES, t1663.NEED_COPIES, t1663.DRAWS, t1663.NEED_DRAWS


def split(raw):
    """[(page, header line, raw lines)] per paragraph, from <%> to <$>, over every P locus."""
    headers, out, open_ = {}, [], None
    for line in raw:
        header = t1600.HEADER.match(line)
        if header:
            headers[header[1]] = line
            continue
        locus = t1600.LOCUS.match(line.rstrip("\n"))
        if not locus or not locus[4].startswith("P"):
            continue
        if "<%>" in locus[5]:
            if open_ is not None:
                raise ValueError(f"{locus[1]}.{locus[2]}: paragraph opens inside a paragraph")
            open_ = (locus[1], [])
        if open_ is None or open_[0] != locus[1]:
            raise ValueError(f"{locus[1]}.{locus[2]}: paragraph line outside a paragraph")
        open_[1].append(line)
        if "<$>" in locus[5]:
            out.append((open_[0], headers.get(open_[0]), open_[1]))
            open_ = None
    if open_ is not None:
        raise ValueError("last paragraph is not closed")
    return out


def paragraphs(raw, table):
    """[(page, number on the page from 1, header fields, T1607 loader lines)]."""
    seen, out = Counter(), []
    for page, header, lines in split(raw):
        seen[page] += 1
        head = [header] if header else []
        fields = dict(t1663.re.findall(r"\$(\w)=(\w+)", header)) if header else {}
        out.append((page, seen[page], fields, t1600.load(head + lines, table)))
    return out


def read_paragraphs(dl, name):
    pages = t1663.read_pages(dl, name)
    raw = (Path(dl) / "ivtff" / f"{name}-n.txt").read_text(encoding="utf-8").splitlines(keepends=True)
    out = paragraphs(raw, t442_load.tables()["GC"] if name == "GC2a" else None)
    joined = {}
    for page, _, _, lines in out:
        joined.setdefault(page, []).extend(lines)
    if {p: v for p, v in joined.items() if v} != {p: v for p, _, v in pages if v}:
        raise ValueError("paragraph-wise loading differs from T1663's pages")
    return pages, out


def stream(paras, index):
    """T1663's tokens with the paragraph as the unit and the page added to the stratum."""
    for number, glyph, key, label in t1663.tokens(units(paras), index):
        yield number, glyph, (*key, paras[number][0]), label


def units(paras):
    return [((page, k), fields, lines) for page, k, fields, lines in paras]


def build(paras, tokens):
    design = t1663.build(units(paras), tokens)
    for cell in design["cells"]:
        cell["page"], cell["paragraph"] = cell["page"]
    return design


def subsets(design):
    out = t1663.subsets(design)
    for name, first in (("paragraph first", True), ("paragraph later", False)):
        ids = [i for i, c in enumerate(design["cells"]) if (c["paragraph"] == 1) == first]
        if ids:
            out[name] = ids
    return out


def design_of(dl, name):
    pages, paras = read_paragraphs(dl, name)
    index = t1663.twin_index()
    tokens = list(stream(paras, index))
    mine = Counter((key[-1], glyph, key[:-1], label) for _, glyph, key, label in tokens)
    theirs = Counter((pages[n][0], glyph, key, label) for n, glyph, key, label in t1663.tokens(pages, index))
    if mine != theirs:
        raise ValueError("tokens differ from T1663's")
    return paras, tokens, build(paras, iter(tokens))


def cells_record(paras, tokens, design):
    per_page = Counter(p[0] for p in paras)
    cells = design["cells"]
    return {"cells": cells,
            "counts": {"paragraphs": len(paras), "pages": len(per_page),
                       "pages_with_2_or_more_paragraphs": sum(n > 1 for n in per_page.values()),
                       "paragraphs_on_those_pages": sum(n for n in per_page.values() if n > 1),
                       "pages_with_cells": len({c["page"] for c in cells}),
                       "paragraphs_with_cells": len({(c["page"], c["paragraph"]) for c in cells}),
                       "tokens_in_strata": len(tokens),
                       "tokens_on_pages_with_2_or_more_paragraphs": sum(per_page[t[2][-1]] > 1 for t in tokens),
                       "tokens_in_cells": sum(c["tokens"] for c in cells)},
            "cells_per_group": {k: len(v) for k, v in subsets(design).items()}}


def dump(out, name, data):
    out.mkdir(parents=True, exist_ok=True)
    (out / name).write_text(json.dumps(data, indent=1, sort_keys=True) + "\n", encoding="utf-8", newline="\n")


def load_json(out, name):
    return json.loads((out / name).read_text(encoding="utf-8"))


def run_cells(dl, name, out):
    dump(out, f"cells_{name}.json", cells_record(*design_of(dl, name)))


def committed_design(dl, name, out):
    paras, tokens, design = design_of(dl, name)
    if load_json(out, f"cells_{name}.json") != cells_record(paras, tokens, design):
        raise ValueError("cells differ from the committed file")
    if not design["cells"]:
        raise SystemExit(f"{name}: no cell with V of 2 or more, so undecided")
    return design


def planted_values(design, groups, seed, copies):
    rng = random.Random(seed)
    return [t1663.statistics(design, groups, t1663.planted(design, rng))["all"] for _ in range(copies)]


def run_forecast(dl, name, out):
    design = committed_design(dl, name, out)
    groups = subsets(design)
    null = t1663.null_values(design, groups)["all"]
    q99 = t1663.quantile(null, 99)
    values = planted_values(design, groups, FORECAST_SEED, COPIES)
    above = sum(v > q99 for v in values)
    values.sort()
    dump(out, f"forecast_{name}.json", {
        "null_q99": q99, "null_median": t1663.quantile(null, 50), "null_max": null[-1],
        "copies": COPIES, "above_q99": above, "need": NEED_COPIES, "pass": above >= NEED_COPIES,
        "planted_min": values[0], "planted_median": t1663.quantile(values, 50), "planted_max": values[-1]})


def run_control(dl, name, out):
    forecast = load_json(out, f"forecast_{name}.json")
    if not forecast["pass"]:
        raise SystemExit(f"{name}: the forecast failed, so nothing more is run")
    design = committed_design(dl, name, out)
    values = planted_values(design, subsets(design), CONTROL_SEED, DRAWS)
    above = sum(v > forecast["null_q99"] for v in values)
    dump(out, f"control_{name}.json", {"null_q99": forecast["null_q99"], "draws": values, "above_q99": above,
                                       "need": NEED_DRAWS, "pass": above >= NEED_DRAWS})


def verdict(p):
    return "supported" if p < .01 else "refuted" if p > .05 else "mixed"


def run_score(dl, name, out):
    for gate in sorted({"IT2a", name}):
        path = out / f"control_{gate}.json"
        if not path.exists() or not load_json(out, path.name)["pass"]:
            raise SystemExit(f"{gate}: no passed positive control, so {name} is not scored")
    design = committed_design(dl, name, out)
    groups = subsets(design)
    null = t1663.null_values(design, groups)
    if t1663.quantile(null["all"], 99) != load_json(out, f"forecast_{name}.json")["null_q99"]:
        raise ValueError("null differs from the forecast's")
    observed = t1663.statistics(design, groups, design["observed"])
    result = {k: t1663.judge(observed[k], null[k]) for k in groups}
    cells = [{"page": c["page"], "paragraph": c["paragraph"], "pair": c["pair"], "z": (o - e) / math.sqrt(v)}
             for c, o, e, v in zip(design["cells"], design["observed"], design["E"], design["V"])]
    dump(out, f"score_{name}.json", {"groups": result, "cells": cells, "verdict": verdict(result["all"]["p"])})


def check():
    raw = ["<f1r>      <! $L=A>", "<f1r.1,@P0>  <%>x.chy.shy.x", "<f1r.2,=Pt>  x.chy.chy.x<$>",
           "<f1r.3,*P0>  <%>x.chy.chy.x", "<f1r.4,+P0>  x.shy.shy.x<$>", "<f2r.1,@P0>  <%>x.chy.shy.x<$>"]
    got = paragraphs(raw, None)
    assert [(p, k, [w for _, _, w in lines]) for p, k, _, lines in got] == [
        ("f1r", 1, [["x", "chy", "shy", "x"]]), ("f1r", 2, [["x", "shy", "shy", "x"]]),
        ("f2r", 1, [["x", "chy", "shy", "x"]])], got
    paras = [("a", 1, {"L": "A"}, []), ("a", 2, {"L": "A"}, []), ("b", 1, {"L": "A"}, []), ("c", 1, {"L": "A"}, [])]
    stream_ = [(u, "ch", ("A", "ch", 0, 0, paras[u][0]), int(i < ones))
               for u, ones in ((0, 14), (1, 6), (2, 18), (3, 2)) for i in range(20)]
    design = build(paras, iter(stream_))
    # pages b and c have one paragraph each: with the page held their lean counts for nothing
    v = 20 * 20 * 20 * 20 / (40 * 40 * 39)
    assert [(c["page"], c["paragraph"]) for c in design["cells"]] == [("a", 1), ("a", 2)]
    assert design["V"] == [v, v] and design["E"] == [10, 10] and design["observed"][:2] == [14, 6]
    groups = subsets(design)
    assert abs(t1663.statistics(design, groups, design["observed"])["all"] - 16 / v) < 1e-12
    assert groups["paragraph first"] == [0] and groups["paragraph later"] == [1]
    rng = random.Random(1)
    assert all(sum(t1663.redeal(design, rng)[:2]) == 20 for _ in range(100))
    assert all(sum(t1663.planted(design, rng)[:2]) == 20 for _ in range(100))
    assert t1663.NULL_SEED == 1671
    assert [verdict(.005), verdict(.01), verdict(.05), verdict(.06)] == ["supported", "mixed", "mixed", "refuted"]
    t1663.check()
    print("t1671 check passed")


def main():
    args = sys.argv[1:]
    out = ROOT / "results" / "t1671"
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

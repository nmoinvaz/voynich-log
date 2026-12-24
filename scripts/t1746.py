"""T1746: does a page shift its run-length twins from its top half to its bottom half?

Method: results/t1746/plan.md. Twins, loader and strata are T1712's, imported unedited.

Usage: t1746.py check | cells|size|forecast|search|control|score FILE DL [--out DIR]
"""
import json
import math
import random
import sys
from functools import lru_cache
from operator import add
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import t1663  # noqa: E402
import t1679  # noqa: E402
import t1696  # noqa: E402

LOCAL = {"scripts/t1696.py": "2fd19feb3fc109669358e652b5eaddcf0c568fed9a869760475a0dad35207f9a"}
FILES = ("IT2a", "GC2a")
NULL_SEED, SIZE_SEED, FORECAST_SEED, CONTROL_SEED = 1746, 17461, 17462, 17463
HALF_SIZE_SEED, NO_LEAN_SEED, LENGTH_SEED = 17464, 17465, 17466
PERMS, CHUNK, SLACK = 10000, 1000, 1e-9
SD, SHIFT = 0.6, 0.3
DECIDED = 100  # hits at which p is no longer below .01
MIXED = 500    # hits from which p is above .05
COPIES, MOST_SIZE, NEED_COPIES, DRAWS, NEED_DRAWS, SCREEN, SIDE = 1000, 20, 970, 20, 18, 200, 200
GRID = [round(0.35 + 0.05 * i, 2) for i in range(24)]  # .35 to 1.50


def split(line, lines):
    """(0 top, 1 bottom or None, place among the page's kept lines) of a line."""
    m = lines // 2
    if line < m:
        return 0, line
    if line >= lines - m:
        return 1, line - (lines - 2 * m)
    return None, None


def tokens_of(pages, index):
    """(page number, line number, stratum key, label) for every mid-line twin token."""
    for number, (_, _, lines) in enumerate(pages):
        for at, (lang, _, words) in enumerate(lines):
            n = len(words)
            for i in range(1, n - 1):
                for cls, twin, label in index.get(words[i], ()):
                    yield number, at, (lang, cls, twin, 5 * i // (n - 1)), label


def build(pages, index, words):
    """Tokens, strata, page-twin cells and the zero-count shares. No label is split by half here."""
    rows = list(tokens_of(pages, index))
    strata = {}
    for t, (_, _, key, _) in enumerate(rows):
        strata.setdefault(key, []).append(t)
    keys = sorted(strata)
    place = [split(line, len(pages[p][2])) for p, line, _, _ in rows]
    cells, margin = {}, {}
    for t, (p, _, key, label) in enumerate(rows):
        lang, cls, twin, _ = key
        row = margin.setdefault((cls, twin, lang), [0, 0])
        row[0] += label
        row[1] += 1
        if place[t][0] is not None:
            cells.setdefault((p, cls, twin), []).append(t)
    order = sorted(cells)
    return {
        "pages": pages, "words": words, "rows": rows, "keys": keys,
        "strata": [(strata[k], sum(rows[t][3] for t in strata[k])) for k in keys],
        "units": [(cls, k) for cls in t1696.CLASSES for k in range(len(words[cls]))],
        "half": [h for h, _ in place],
        "line": [(rows[t][0], at) for t, (_, at) in enumerate(place)],
        "lines": [len(lines) // 2 for _, _, lines in pages],
        "cells": [{"key": key, "tokens": cells[key], "language": rows[cells[key][0]][2][0]} for key in order],
        "q": {key: (k + .5) / (n + 1) for key, (k, n) in margin.items()},
        "observed": [row[3] for row in rows],
    }


def draws(design):
    """(page, kept line) -> per chunk an int with a 16-bit slot a draw, 1 where the line is bottom.

    Chunk 0 is the true split alone; the other chunks hold the 10,000 shuffles."""
    used = {design["line"][t] for c in design["cells"] for t in c["tokens"]}
    sizes = [1] + [CHUNK] * (PERMS // CHUNK)
    buffers = {line: [bytearray(2 * size) for size in sizes] for line in used}
    for (p, at), chunks in buffers.items():
        chunks[0][0] = at >= design["lines"][p]
    rng = random.Random(NULL_SEED)
    for draw in range(PERMS):
        chunk, slot = 1 + draw // CHUNK, 2 * (draw % CHUNK)
        for p, m in enumerate(design["lines"]):
            if not m:
                continue
            for at in rng.sample(range(2 * m), m):
                got = buffers.get((p, at))
                if got:
                    got[chunk][slot] = 1
    return sizes, {line: [int.from_bytes(b, "little") for b in chunks] for line, chunks in buffers.items()}


@lru_cache(maxsize=None)
def table(n, a, q):
    """Indexed by bottom tokens * (n + 1) + bottom longer forms: complex(d / v, 1 / v)."""
    out = [0j] * (n + 1) ** 2
    for nb in range(1, n):
        for ab in range(max(0, a - (n - nb)), min(a, nb) + 1):
            d, w = shift_of(a - ab, n - nb, ab, nb, q)
            out[nb * (n + 1) + ab] = complex(d * w, w)
    return out


def shift_of(at, nt, ab, nb, q):
    """(bottom minus top log-odds, inverse of its variance)."""
    top = at + q, nt - at + 1 - q
    bottom = ab + q, nb - ab + 1 - q
    d = math.log(bottom[0] / bottom[1]) - math.log(top[0] / top[1])
    return d, 1 / (1 / top[0] + 1 / top[1] + 1 / bottom[0] + 1 / bottom[1])


class Null:
    """The same line shuffles of one file, applied to any labels."""

    def __init__(self, design):
        self.design = design
        self.sizes, self.lines = draws(design)
        self.ind = {t: self.lines[design["line"][t]] for c in design["cells"] for t in c["tokens"]}
        # cells whose tokens sit on one line never have a token in each half
        self.cells = [c for c in design["cells"] if len({design["line"][t] for t in c["tokens"]}) > 1]
        for c in self.cells:
            n = len(c["tokens"])
            c["base"] = [(n + 1) * sum(self.ind[t][k] for t in c["tokens"]) for k in range(len(self.sizes))]

    def values(self, labels, chunk, cells, half=False):
        """T of every draw of one chunk, or of the true split for chunk 0."""
        size, q = self.sizes[chunk], self.design["q"]
        total = [0j] * size
        for c in cells:
            p, cls, twin = c["key"]
            long_ = [t for t in c["tokens"] if labels[t]]
            code = c["base"][chunk]
            for t in long_:
                code += self.ind[t][chunk]
            values = table(len(c["tokens"]), len(long_), .5 if half else q[cls, twin, c["language"]])
            codes = memoryview(code.to_bytes(2 * size, sys.byteorder)).cast("H")
            total = list(map(add, total, map(values.__getitem__, codes)))
        return [z.real / z.imag if z.imag else 0.0 for z in total]

    def test(self, labels, cells=None, half=False, stop=None, keep=None):
        """(T, draws with |T| as large). With `stop`, ends once that many are found."""
        cells = self.cells if cells is None else cells
        observed = self.values(labels, 0, cells, half)[0]
        bar, hits = abs(observed) - SLACK, 0
        for chunk in range(1, len(self.sizes)):
            drawn = self.values(labels, chunk, cells, half)
            if keep is not None:
                keep.extend(drawn)
            hits += sum(abs(v) >= bar for v in drawn)
            if stop and hits >= stop:
                break
        return observed, hits


def p_of(hits):
    return (1 + hits) / (1 + PERMS)


def planted(design, rng, shift, sd=SD):
    """Labels redealt within each stratum: a lean per page and twin, and `shift` for bottom tokens."""
    leans = {(p, cls, k): rng.gauss(0, sd) for p in range(len(design["pages"])) for cls, k in design["units"]} if sd else {}
    out = [0] * len(design["rows"])
    random_ = rng.random
    rows, half = design["rows"], design["half"]
    for (ids, ones), (_, cls, twin, _) in zip(design["strata"], design["keys"]):
        n = len(ids)
        if ones == 0 or ones == n:
            if ones:
                for t in ids:
                    out[t] = 1
            continue
        base = math.log(ones / (n - ones))
        probs = t1696.centered([base + leans.get((rows[t][0], cls, twin), 0.0) + (shift if half[t] == 1 else 0.0)
                                for t in ids], ones)
        while True:  # rejecting draws with the wrong total gives the noncentral hypergeometric
            hits = [t for t, q in zip(ids, probs) if random_() < q]
            if len(hits) == ones:
                break
        for t in hits:
            out[t] = 1
    return out


def arm(null, seed, copies, shift, sd=SD, half=False, stop=DECIDED):
    """(T, hits) of `copies` made-up manuscripts; hits stop at `stop`."""
    rng = random.Random(seed)
    return [null.test(planted(null.design, rng, shift, sd), half=half, stop=stop) for _ in range(copies)]


def summary(rows):
    values = sorted(v for v, _ in rows)
    below = [v for v, hits in rows if hits < DECIDED]
    return {"copies": len(rows), "below_01": len(below), "below_01_T_above_0": sum(v > 0 for v in below),
            "T_min": values[0], "T_median": t1663.quantile(values, 50), "T_max": values[-1],
            "T_mean": math.fsum(values) / len(values)}


def setup(dl, name):
    if name not in FILES:
        raise SystemExit(f"{name}: not a file of this task")
    for path, digest in LOCAL.items():
        if t1663.sha(ROOT / path) != digest:
            raise SystemExit(f"{path}: unexpected SHA-256")
    t1696.setup()
    base = t1696.design_of(dl, name)  # checks T1679's strata
    lists = t1679.twin_lists(name)
    design = build(t1663.read_pages(dl, name), t1679.twin_index(lists), t1679.used(lists))
    rows = design["rows"]
    mine = [([rows[t][0] for t in ids], ones) for ids, ones in design["strata"]]
    if design["keys"] != base["keys"] or mine != [(pages, ones) for _, pages, ones in base["strata"]]:
        raise ValueError("strata differ from T1712's")
    return design


def longer(design, cell):
    _, cls, twin = cell["key"]
    return design["words"][cls][twin][0]


def cells_record(design):
    """Counts alone: no longer form is split by half."""
    half, rows, pages = design["half"], design["rows"], design["pages"]
    cells = []
    for c in design["cells"]:
        p, cls, _ = c["key"]
        top = sum(half[t] == 0 for t in c["tokens"])
        cells.append({"page": pages[p][0], "class": cls, "longer": longer(design, c), "language": c["language"],
                      "top": top, "bottom": len(c["tokens"]) - top})
    both = [c for c in cells if c["top"] and c["bottom"]]

    def count(keep):
        kept = [c for c in both if keep(c)]
        return {"cells": len(kept), "pages": len({c["page"] for c in kept}),
                "top_tokens": sum(c["top"] for c in kept), "bottom_tokens": sum(c["bottom"] for c in kept)}

    lines = {side: [] for side in (0, 1)}
    for _, _, page_lines in pages:
        for at, (_, _, words) in enumerate(page_lines):
            side, _ = split(at, len(page_lines))
            if side is not None:
                lines[side].append(len(words))
    return {
        "pages": len(pages), "pages_with_two_lines": sum(m > 0 for m in design["lines"]),
        "lines": {"top": len(lines[0]), "bottom": len(lines[1]),
                  "middle_or_single": sum(len(p[2]) for p in pages) - len(lines[0]) - len(lines[1])},
        "words_per_line": {"top": sum(lines[0]) / len(lines[0]), "bottom": sum(lines[1]) / len(lines[1])},
        "tokens": {"all": len(rows), "top": half.count(0), "bottom": half.count(1), "left_out": half.count(None)},
        "both_halves": count(lambda c: True),
        "both_halves_by": {**{f"class {k}": count(lambda c, k=k: c["class"] == k) for k in t1696.CLASSES},
                           **{f"language {k}": count(lambda c, k=k: c["language"] == k)
                              for k in sorted({c["language"] for c in cells})}},
        "cells": cells,
    }


def committed(dl, name, out):
    design = setup(dl, name)
    if t1663.load_json(out, f"cells_{name}.json") != cells_record(design):
        raise ValueError("cells differ from the committed file")
    return design


def require(out, kind, name):
    """A phase of `name` runs only when IT2a and `name` passed the gate before it."""
    for gate in sorted({"IT2a", name}):
        if not (out / f"{kind}_{gate}.json").exists() or not t1663.load_json(out, f"{kind}_{gate}.json")["pass"]:
            raise SystemExit(f"{gate}: {kind} not passed, so this phase of {name} is not run")


def run_cells(dl, name, out):
    record = cells_record(setup(dl, name))
    if not record["both_halves"]["cells"]:
        raise SystemExit(f"{name}: no cell with a token in each half, so undecided")
    t1696.dump(out, f"cells_{name}.json", record)


def run_size(dl, name, out):
    null = Null(committed(dl, name, out))
    rows = summary(arm(null, SIZE_SEED, COPIES, 0.0))
    t1696.dump(out, f"size_{name}.json", {**rows, "most": MOST_SIZE, "pass": rows["below_01"] <= MOST_SIZE})


def run_forecast(dl, name, out):
    require(out, "size", name)
    null = Null(committed(dl, name, out))
    rows = summary(arm(null, FORECAST_SEED, COPIES, SHIFT))
    t1696.dump(out, f"forecast_{name}.json", {
        **rows, "shift": SHIFT, "need": NEED_COPIES, "pass": rows["below_01_T_above_0"] >= NEED_COPIES,
        "not_deciding_no_page_lean": summary(arm(null, NO_LEAN_SEED, SIDE, SHIFT, sd=0)),
        "not_deciding_add_one_half": {
            "no_shift": summary(arm(null, HALF_SIZE_SEED, SIDE, 0.0, half=True)),
            "shifted": summary(arm(null, FORECAST_SEED, SIDE, SHIFT, half=True))}})


def run_search(dl, name, out):
    """The shift that gives 970 of 1,000, only after the forecast missed."""
    if t1663.load_json(out, f"forecast_{name}.json")["pass"]:
        raise SystemExit(f"{name}: the forecast passed, so there is nothing to search")
    null = Null(committed(dl, name, out))
    steps, found = [], None
    for shift in GRID:
        step = {"shift": shift, "screen": summary(arm(null, FORECAST_SEED, SCREEN, shift))}
        steps.append(step)
        if step["screen"]["below_01_T_above_0"] * COPIES >= NEED_COPIES * SCREEN:
            step["confirm"] = summary(arm(null, FORECAST_SEED, COPIES, shift))
            if step["confirm"]["below_01_T_above_0"] >= NEED_COPIES:
                found = shift
                break
    t1696.dump(out, f"search_{name}.json", {"steps": steps, "shift_for_970": found})


def run_control(dl, name, out):
    require(out, "forecast", name)
    null = Null(committed(dl, name, out))
    rows = arm(null, CONTROL_SEED, DRAWS, SHIFT, stop=None)
    record = summary(rows)
    t1696.dump(out, f"control_{name}.json", {
        **record, "draws": [{"T": v, "hits": h, "p": p_of(h)} for v, h in rows],
        "need": NEED_DRAWS, "pass": record["below_01_T_above_0"] >= NEED_DRAWS})


def page_rows(null, labels):
    """Per page with a cell in both halves: its own T and bottom minus top words per line."""
    design = null.design
    pages = {}
    for c in null.cells:
        p, cls, twin = c["key"]
        sides = [[t for t in c["tokens"] if design["half"][t] == s] for s in (0, 1)]
        if all(sides):
            d, w = shift_of(sum(labels[t] for t in sides[0]), len(sides[0]), sum(labels[t] for t in sides[1]),
                            len(sides[1]), design["q"][cls, twin, c["language"]])
            row = pages.setdefault(p, [0.0, 0.0])
            row[0] += d * w
            row[1] += w
    out = []
    for p, (top, weight) in sorted(pages.items()):
        name, _, lines = design["pages"][p]
        words = [[len(w) for at, (_, _, w) in enumerate(lines) if split(at, len(lines))[0] == s] for s in (0, 1)]
        out.append({"page": name, "T": top / weight, "weight": weight,
                    "words_per_line_change": sum(words[1]) / len(words[1]) - sum(words[0]) / len(words[0])})
    return out


def length_link(rows):
    """Spearman of page T with the change in line length; p from shuffled pairings."""
    x = t1663.ranks([r["words_per_line_change"] for r in rows])
    y = t1663.ranks([r["T"] for r in rows])
    mean = (len(rows) + 1) / 2
    x, y = [v - mean for v in x], [v - mean for v in y]
    scale = math.sqrt(math.fsum(v * v for v in x) * math.fsum(v * v for v in y))
    if not scale:
        return {"pages": len(rows), "rho": None}
    rho =math.fsum(a * b for a, b in zip(x, y)) / scale
    rng = random.Random(LENGTH_SEED)
    hits = 0
    for _ in range(PERMS):
        rng.shuffle(x)
        hits += abs(math.fsum(a * b for a, b in zip(x, y)) / scale) >= abs(rho) - SLACK
    return {"pages": len(rows), "rho": rho, "p": p_of(hits),
            "mean_words_per_line_change": math.fsum(r["words_per_line_change"] for r in rows) / len(rows)}


def judged(null, labels, cells=None, half=False, keep=None):
    value, hits = null.test(labels, cells, half, keep=keep)
    return {"T": value, "hits": hits, "p": p_of(hits), "cells_that_can_count": len(null.cells if cells is None else cells)}


def histogram(values):
    low, high = min(values), max(values)
    width = (high - low) / 60
    bins = [0] * 60
    for v in values:
        bins[min(59, int((v - low) / width))] += 1
    return {"low": low, "width": width, "counts": bins}


def verdict(hits):
    return "supported" if hits < DECIDED else "refuted" if hits >= MIXED else "mixed"


def score_record(null, labels):
    design = null.design
    drawn = []
    decided = judged(null, labels, keep=drawn)
    groups = {f"class {k}": [c for c in null.cells if c["key"][1] == k] for k in t1696.CLASSES}
    for lang in sorted({c["language"] for c in null.cells}):
        groups[f"language {lang}"] = [c for c in null.cells if c["language"] == lang]
    cells = []
    for c in null.cells:
        sides = [[t for t in c["tokens"] if design["half"][t] == s] for s in (0, 1)]
        if all(sides):
            cells.append({"page": design["pages"][c["key"][0]][0], "longer": longer(design, c),
                          "top": [sum(labels[t] for t in sides[0]), len(sides[0])],
                          "bottom": [sum(labels[t] for t in sides[1]), len(sides[1])]})
    rows = page_rows(null, labels)
    sizes = sorted(map(abs, drawn))
    return {
        **decided, "verdict": verdict(decided["hits"]),
        "null_mean": math.fsum(drawn) / len(drawn), "null_abs_q95": t1663.quantile(sizes, 95),
        "null_abs_q99": t1663.quantile(sizes, 99), "null_histogram": histogram(drawn),
        "not_deciding_groups": {k: judged(null, labels, v) for k, v in groups.items() if v},
        "not_deciding_add_one_half": judged(null, labels, half=True),
        "not_deciding_line_length": length_link(rows),
        "page_shifts": rows, "cells": cells,
    }


def run_score(dl, name, out):
    require(out, "size", name)
    require(out, "forecast", name)
    require(out, "control", name)
    design = committed(dl, name, out)
    t1696.dump(out, f"score_{name}.json", score_record(Null(design), design["observed"]))


def direct(design, labels, bottom):
    """T from a set of bottom (page, kept line), one cell at a time."""
    top_sum = weight = 0.0
    for c in design["cells"]:
        _, cls, twin = c["key"]
        sides = [[t for t in c["tokens"] if (design["line"][t] in bottom) == s] for s in (False, True)]
        if all(sides):
            d, w = shift_of(sum(labels[t] for t in sides[0]), len(sides[0]), sum(labels[t] for t in sides[1]),
                            len(sides[1]), design["q"][cls, twin, c["language"]])
            top_sum += d * w
            weight += w
    return top_sum / weight


def check():
    """Made-up data only, down the whole score path."""
    assert [split(i, 5) for i in range(5)] == [(0, 0), (0, 1), (None, None), (1, 2), (1, 3)]
    assert split(0, 1) == (None, None) and split(1, 2) == (1, 1)
    d, w = shift_of(1, 1, 0, 1, .5)
    assert abs(d + 2 * math.log(3)) < 1e-12 and abs(w - 1 / (2 * (1 / 1.5 + 2))) < 1e-12
    assert [verdict(99), verdict(100), verdict(499), verdict(500)] == ["supported", "mixed", "mixed", "refuted"]
    assert p_of(99) < .01 <= p_of(100) and p_of(499) <= .05 < p_of(500)
    words = {"e": [("cheedy", "chedy"), ("okeey", "okey")], "i": [("daiin", "dain")]}
    index = {w: [(cls, k, label)] for cls, pairs in words.items() for k, pair in enumerate(pairs)
             for w, label in zip(pair, (1, 0))}
    rng = random.Random(1)
    vocabulary = sorted(index)

    def line():
        return ["x", *(rng.choice(vocabulary) for _ in range(6)), *["x"] * rng.randint(1, 3)]

    pages = [(f"p{n}", {}, [("AB"[n % 2], "?", line()) for _ in range(1 if n == 3 else 6 + n % 2)])
             for n in range(30)]
    design = build(pages, index, words)
    assert design["lines"][3] == 0 and design["lines"][1] == 3 and len(design["rows"]) == sum(6 * len(p[2]) for p in pages)
    record = cells_record(design)
    assert record["tokens"]["top"] == record["tokens"]["bottom"] and record["tokens"]["left_out"] == 6 * 15
    null = Null(design)
    labels = design["observed"]
    true = {line for line in null.lines if line[1] >= design["lines"][line[0]]}
    for half in (False, True):
        value = null.values(labels, 0, null.cells, half)[0]
        if not half:
            assert abs(value - direct(design, labels, true)) < 1e-12
    drawn = null.values(labels, 1, null.cells)
    for draw in (0, 1, 999):
        bottom = {line for line, chunks in null.lines.items() if chunks[1] >> 16 * draw & 1}
        assert abs(drawn[draw] - direct(design, labels, bottom)) < 1e-12
    pick = random.Random(NULL_SEED)
    m = design["lines"]
    first = {(p, at) for p in range(len(pages)) if m[p] for at in pick.sample(range(2 * m[p]), m[p])}
    assert {line for line, chunks in null.lines.items() if chunks[1] & 1} == first & set(null.lines)
    value, hits = null.test(labels)
    assert null.test(labels, stop=1)[1] <= hits
    made = planted(design, random.Random(3), SHIFT)
    for ids, ones in design["strata"]:
        assert sum(made[t] for t in ids) == ones
    value, hits = null.test(planted(design, random.Random(4), 3.0))
    assert value > 0 and hits < DECIDED, (value, hits)
    apart = arm(null, 5, 20, 0.0)
    assert sum(h < DECIDED for _, h in apart) <= 2, apart
    scored = score_record(null, labels)
    assert abs(scored["T"] - null.test(labels)[0]) < 1e-12 and len(scored["null_histogram"]["counts"]) == 60
    assert sum(scored["null_histogram"]["counts"]) == PERMS and set(scored["not_deciding_groups"]) == {
        "class e", "class i", "language A", "language B"}
    weights = math.fsum(r["weight"] for r in scored["page_shifts"])
    assert abs(math.fsum(r["T"] * r["weight"] for r in scored["page_shifts"]) / weights - scored["T"]) < 1e-12
    link = scored["not_deciding_line_length"]
    assert abs(link["rho"] - t1663.spearman([r["words_per_line_change"] for r in scored["page_shifts"]],
                                            [r["T"] for r in scored["page_shifts"]])) < 1e-12
    print("t1746 check passed")


def main():
    t1696.below_normal()
    args = sys.argv[1:]
    out = ROOT / "results" / "t1746"
    if "--out" in args:
        i = args.index("--out")
        out = Path(args[i + 1])
        del args[i:i + 2]
    if args == ["check"]:
        return check()
    phase, name, dl = args
    {"cells": run_cells, "size": run_size, "forecast": run_forecast, "search": run_search,
     "control": run_control, "score": run_score}[phase](dl, name, out)


if __name__ == "__main__":
    main()

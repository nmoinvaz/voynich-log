"""T1634: line drift on versos minus rectos. Method: results/t1634/plan.md.

Usage: t1634.py check | lists DL | control DL | score DL  [--out DIR]
"""
import json
import math
import random
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import t1600  # noqa: E402
import t442_load  # noqa: E402

FILES = {"GC2a": "GC2a-n.txt", "IT2a": "IT2a-n.txt"}
DECIDING = "GC2a"
GLYPHS, LABEL = t1600.GLYPH_PAIRS, t1600.LABEL
SIDES = ("r", "v")
JOINED = ("f101r", "f101v")
SEED, BOOTSTRAPS, DRAWS, NEED, BAND = 1634, 1000, 20, 18, 0.02
ARMS = {"planted": {"r": 0.02, "v": 0.05}, "equal": {"r": 0.035, "v": 0.035}}


def side_of(name):
    """r or v, or None for a foldout panel, a joined page or a page without a side."""
    m = re.fullmatch(r"f\d+([rv])", name)
    return m[1] if m and name not in JOINED else None


def split_pages(raw):
    """page name -> (header line, locus lines), in file order."""
    out = {}
    for line in raw:
        h = t1600.HEADER.match(line)
        if h:
            out[h[1]] = (line, [])
            continue
        m = t1600.LOCUS.match(line.rstrip("\n"))
        if m:
            out[m[1]][1].append(line)
    return out


def read(dl, name):
    """(kept pages, dropped pages) of one transcription; a page holds T1607's paragraph lines."""
    table = t442_load.tables()["GC"] if name == "GC2a" else None
    with open(Path(dl) / "ivtff" / FILES[name], encoding="utf-8") as f:
        raw = f.readlines()
    pages, dropped, every = [], [], []
    for page, (header, loci) in split_pages(raw).items():
        lines = t1600.load([header, *loci], table)
        every += lines
        side = side_of(page)
        meta = dict(re.findall(r"\$(\w)=(\w+)", header))
        row = {"page": page, "side": side, "language": meta.get("L", "?"), "hand": meta.get("H", "?"), "lines": lines}
        if side is None:
            dropped.append(row)
        elif lines:
            pages.append(row)
        else:
            dropped.append(row)
    if every != t1600.load(raw, table):
        raise ValueError(f"{name}: page by page loading differs from T1607's loader")
    return pages, dropped


def flat(pages):
    return [line for page in pages for line in page["lines"]]


def lists_of(pages):
    counts = t1600.mid_counts(flat(pages))
    return counts, t1600.twins(counts)


def weights_of(lists, counts):
    """Tokens behind each glyph's D: A plus B tokens summed over its twin pairs."""
    return {g: sum(counts[a] + counts[b] for a, b in lists[g]) for g in GLYPHS}


def page_cells(page_lines, tracked):
    return [[(w, n, s) for w, (n, s) in t1600.totals(lines).items() if w in tracked] for lines in page_lines]


def summed(cells, multiplicity):
    out = {}
    for page, times in multiplicity:
        for word, n, s in cells[page]:
            cell = out.setdefault(word, [0, 0.0])
            cell[0] += times * n
            cell[1] += times * s
    return out


def d_of(pairs, sums):
    d = t1600.statistic(pairs, sums)[0]
    if d is None:
        raise ValueError("no twin pair present")
    return d


def combined(weights, d):
    """Token-weighted mean over the glyphs of D on versos minus D on rectos; d[glyph][side]."""
    return sum(weights[g] * (d[g]["v"] - d[g]["r"]) for g in GLYPHS) / sum(weights[g] for g in GLYPHS)


def interval(values):
    """Central 95 percent: the 25th and 975th smallest of 1,000."""
    values = sorted(values)
    return values[math.ceil(len(values) * 25 / 1000) - 1], values[math.ceil(len(values) * 975 / 1000) - 1]


def draws_for(sizes):
    """The page draws every interval shares: per bootstrap and side, (page index, times)."""
    rnd = random.Random(SEED)
    out = []
    for _ in range(BOOTSTRAPS):
        out.append({s: sorted(Counter(rnd.choices(range(sizes[s]), k=sizes[s])).items()) for s in SIDES})
    return out


def measure(lists, weights, texts):
    """texts[glyph][side] = per-page line lists. D by glyph and side, the difference and its intervals."""
    sizes = {s: len(texts[GLYPHS[0]][s]) for s in SIDES}
    cells = {g: {s: page_cells(texts[g][s], {w for p in lists[g] for w in p}) for s in SIDES} for g in GLYPHS}
    d = {g: {s: d_of(lists[g], summed(cells[g][s], [(i, 1) for i in range(sizes[s])])) for s in SIDES}
         for g in GLYPHS}
    boot, per_glyph = [], {g: [] for g in GLYPHS}
    for draw in draws_for(sizes):
        b = {g: {s: d_of(lists[g], summed(cells[g][s], draw[s])) for s in SIDES} for g in GLYPHS}
        boot.append(combined(weights, b))
        for g in GLYPHS:
            per_glyph[g].append(b[g]["v"] - b[g]["r"])
    low, high = interval(boot)
    glyphs = {}
    for g in GLYPHS:
        lo, hi = interval(per_glyph[g])
        glyphs[g] = {"r": d[g]["r"], "v": d[g]["v"], "diff": d[g]["v"] - d[g]["r"], "low": lo, "high": hi}
    return {"diff": combined(weights, d), "low": low, "high": high, "glyphs": glyphs}


def excludes_zero(row):
    return row["low"] > 0 or row["high"] < 0


def verdict(row):
    if excludes_zero(row):
        return "supported"
    return "refuted" if -BAND <= row["low"] and row["high"] <= BAND else "mixed"


def by_side(pages):
    return {s: [p["lines"] for p in pages if p["side"] == s] for s in SIDES}


def split_back(lines, shape):
    out, i = [], 0
    for page in shape:
        out.append(lines[i:i + len(page)])
        i += len(page)
    assert i == len(lines)
    return out


def dump(out, name, data):
    (out / name).write_text(json.dumps(data, indent=1, sort_keys=True) + "\n", encoding="utf-8")


def fmt(v):
    return "-" if v is None else f"{v:+.4f}"


def run_lists(dl, out):
    data, pmd, md = {}, ["# T1634 pages by side", ""], ["# T1634 twin pairs", "",
                                                         "Mid-line token counts only; no position is read.", ""]
    for name in FILES:
        pages, dropped = read(dl, name)
        counts, lists = lists_of(pages)
        sides = {s: [p for p in pages if p["side"] == s] for s in SIDES}
        data[name] = {
            "pages": {s: [p["page"] for p in sides[s]] for s in SIDES},
            "dropped": {"no side or foldout": [p["page"] for p in dropped if p["side"] is None],
                        "no paragraph line": [p["page"] for p in dropped if p["side"] is not None]},
            "dropped_lines": sum(len(p["lines"]) for p in dropped),
            "pairs": {g: [[a, b, counts[a], counts[b]] for a, b in lists[g]] for g in GLYPHS}}
        pmd += [f"## {name}", "", "| Side | Pages | Lines | Mid-line tokens |", "|---|---:|---:|---:|"]
        for s in SIDES:
            lines = flat(sides[s])
            pmd.append(f"| {s} | {len(sides[s])} | {len(lines):,} | {sum(t1600.mid_counts(lines).values()):,} |")
        pmd.append("")
        for s in SIDES:
            pmd += [f"Kept, side {s}: " + " ".join(data[name]["pages"][s]) + ".", ""]
        for why, names in data[name]["dropped"].items():
            pmd += [f"Dropped, {why} ({len(names)}): " + (" ".join(names) or "none") + ".", ""]
        pmd += [f"Paragraph lines on dropped pages: {data[name]['dropped_lines']}.", ""]
        md += [f"## {name}", ""]
        for g in GLYPHS:
            md += [f"### {LABEL[g]}: {len(lists[g])} twin pairs", "", "| A | B | A tokens | B tokens |",
                   "|---|---|---:|---:|"]
            md += [f"| `{a}` | `{b}` | {counts[a]} | {counts[b]} |" for a, b in lists[g]]
            md.append("")
    dump(out, "lists.json", data)
    (out / "pages.md").write_text("\n".join(pmd).rstrip() + "\n", encoding="utf-8")
    (out / "pairs.md").write_text("\n".join(md).rstrip() + "\n", encoding="utf-8")


def stored(dl, out, name):
    """The pages and lists of one transcription, checked against the committed ones."""
    kept = json.loads((out / "lists.json").read_text())[name]
    pages, _ = read(dl, name)
    counts, lists = lists_of(pages)
    same = all([p["page"] for p in pages if p["side"] == s] == kept["pages"][s] for s in SIDES)
    if not same or any([[a, b, counts[a], counts[b]] for a, b in lists[g]] != kept["pairs"][g] for g in GLYPHS):
        raise ValueError(f"{name}: committed lists differ from the loader")
    return pages, counts, lists


def run_control(dl, out):
    pages, counts, lists = stored(dl, out, DECIDING)
    if any(len(lists[g]) < t1600.MIN_PAIRS for g in GLYPHS):
        raise ValueError("fewer than 5 twin pairs: undecided, no control")
    weights, shape = weights_of(lists, counts), by_side(pages)
    lines = {s: [l for page in shape[s] for l in page] for s in SIDES}
    plant = {}
    for g in GLYPHS:
        for arm, targets in ARMS.items():
            for s in SIDES:
                p, mean, short = t1600.calibrate(lines[s], lists[g], g, targets[s])
                plant[f"{g}:{arm}:{s}"] = {"target": targets[s], "p": p, "calibrated_D": mean, "short": short}
                print(f"calibrated {g} {arm} {s} p={p:.4f} D={mean:+.4f}", file=sys.stderr, flush=True)
    data = {"plant": plant, "weights": weights}
    for arm in ARMS:
        runs = []
        for k in range(DRAWS):
            texts = {g: {s: split_back(t1600.copy_of(lines[s], g, f"{SEED}:{arm}:{g}:{s}:{k}",
                                                      plant[f"{g}:{arm}:{s}"]["p"]), shape[s])
                         for s in SIDES} for g in GLYPHS}
            runs.append(measure(lists, weights, texts))
            print(f"{arm} copy {k} done", file=sys.stderr, flush=True)
        data[arm] = {"excludes": sum(excludes_zero(r) for r in runs), "above": sum(r["low"] > 0 for r in runs),
                     "includes": sum(not excludes_zero(r) for r in runs),
                     "within_band": sum(-BAND <= r["low"] and r["high"] <= BAND for r in runs),
                     "mean_diff": sum(r["diff"] for r in runs) / DRAWS,
                     "mean_half_width": sum((r["high"] - r["low"]) / 2 for r in runs) / DRAWS, "draws": runs}
    short = any(v["short"] for v in plant.values())
    data["passes"] = not short and data["planted"]["excludes"] >= NEED and data["equal"]["includes"] >= NEED
    dump(out, "control.json", data)
    md = ["# T1634 control", "", f"GC2a shuffled copies, {DRAWS} per arm. Difference is D on versos minus D on rectos.",
          "", "| Arm | Planted r / v | Mean difference | Mean half width | Excludes 0 | Above 0 | Includes 0 "
          f"| Within {BAND} | Bar |", "|---|---|---:|---:|---:|---:|---:|---:|---|"]
    bars = {"planted": ("excludes 0 in 18 or more", "excludes"), "equal": ("includes 0 in 18 or more", "includes")}
    for arm, targets in ARMS.items():
        a = data[arm]
        text, key = bars[arm]
        md.append(f"| {arm} | {fmt(targets['r'])} / {fmt(targets['v'])} | {fmt(a['mean_diff'])} | "
                  f"{a['mean_half_width']:.4f} | {a['excludes']} | {a['above']} | {a['includes']} | {a['within_band']} | "
                  f"{text}: {'met' if a[key] >= NEED else 'missed'} |")
    md += ["", f"Control: **{'passes' if data['passes'] else 'control-failed'}**.", "", "## Plant", "",
           "| Pair | Arm | Side | Target D | p | Mean D over 200 copies | Short of target |",
           "|---|---|---|---:|---:|---:|---|"]
    for key, v in plant.items():
        g, arm, s = key.split(":")
        md.append(f"| {LABEL[g]} | {arm} | {s} | {fmt(v['target'])} | {v['p']:.4f} | {fmt(v['calibrated_D'])} | "
                  f"{'yes' if v['short'] else 'no'} |")
    md += ["", "## Copies", "", "| Arm | Copy | Difference | Low | High |", "|---|---:|---:|---:|---:|"]
    for arm in ARMS:
        md += [f"| {arm} | {k} | {fmt(r['diff'])} | {fmt(r['low'])} | {fmt(r['high'])} |"
               for k, r in enumerate(data[arm]["draws"])]
    (out / "control.md").write_text("\n".join(md) + "\n", encoding="utf-8")


def real(pages, counts, lists):
    shape = by_side(pages)
    return measure(lists, weights_of(lists, counts), {g: shape for g in GLYPHS})


def run_score(dl, out):
    control = json.loads((out / "control.json").read_text())
    if not control["passes"]:
        raise ValueError("control-failed: the manuscript is not scored")
    data = {}
    for name in FILES:
        pages, counts, lists = stored(dl, out, name)
        groups = {"all": pages}
        for field, title in (("language", "Currier"), ("hand", "hand")):
            for value in sorted({p[field] for p in pages}):
                groups[f"{title} {value}"] = [p for p in pages if p[field] == value]
        data[name] = {}
        for label, subset in groups.items():
            n = {s: sum(p["side"] == s for p in subset) for s in SIDES}
            try:
                if not all(n.values()):
                    raise ValueError("no twin pair present")
                row = measure(lists, weights_of(lists, counts), {g: by_side(subset) for g in GLYPHS})
            except ValueError as err:
                if str(err) != "no twin pair present" or label == "all":
                    raise
                row = None
            data[name][label] = {"pages": n, "result": row}
    data["verdict"] = verdict(data[DECIDING]["all"]["result"])
    dump(out, "score.json", data)
    md = ["# T1634 score", "", f"Verdict: **{data['verdict']}**.", "",
          "Difference is D on versos minus D on rectos; the interval is the central 95% of 1,000 page bootstraps.", ""]
    for name in FILES:
        md += [f"## {name} ({'deciding row: all' if name == DECIDING else 'exploratory'})", "",
               "| Group | Pages r / v | Pair | D rectos | D versos | Difference | Low | High |",
               "|---|---|---|---:|---:|---:|---:|---:|"]
        for label, g_row in data[name].items():
            row, n = g_row["result"], g_row["pages"]
            head = f"| {label} | {n['r']} / {n['v']} |"
            if row is None:
                md.append(f"{head} - | - | - | - | - | - |")
                continue
            md.append(f"{head} **all three** | - | - | {fmt(row['diff'])} | {fmt(row['low'])} | {fmt(row['high'])} |")
            md += [f"{head} {LABEL[g]} | {fmt(v['r'])} | {fmt(v['v'])} | {fmt(v['diff'])} | {fmt(v['low'])} | "
                   f"{fmt(v['high'])} |" for g, v in row["glyphs"].items()]
        md.append("")
    (out / "score.md").write_text("\n".join(md).rstrip() + "\n", encoding="utf-8")


def check():
    t1600.check()
    assert [side_of(p) for p in ("f1r", "f1v", "f67r1", "fRos", "f101r")] == ["r", "v", None, None, None]
    toy = ["<f1r>      <! $L=A $H=1>\n", "<f1r.1,@P0>  o.o.o.o\n", "<f1v>      <! $L=B $H=2>\n"]
    assert [len(v[1]) for v in split_pages(toy).values()] == [1, 0]
    lists = {g: [("a", "b")] for g in GLYPHS}
    first = [("A", "1", ["x", "a", "b", "x"])]
    last = [("A", "1", ["x", "b", "a", "x"])]
    texts = {g: {"r": [first, first], "v": [last, last]} for g in GLYPHS}
    row = measure(lists, {"ch": 1, "o": 2, "t": 3}, texts)
    assert abs(row["diff"] - 2 / 3) < 1e-9 and abs(row["low"] - 2 / 3) < 1e-9 and excludes_zero(row)
    same = measure(lists, {g: 1 for g in GLYPHS}, {g: {"r": [first, last], "v": [first, last]} for g in GLYPHS})
    assert same["diff"] == 0 and not excludes_zero(same)
    d = {"ch": {"r": 0, "v": 1}, "o": {"r": 0, "v": 0}, "t": {"r": 0, "v": 0}}
    assert combined({"ch": 1, "o": 2, "t": 1}, d) == 0.25
    assert interval(range(1000)) == (24, 974)
    assert verdict({"low": 0.001, "high": 0.01}) == "supported" == verdict({"low": -0.03, "high": -0.001})
    assert verdict({"low": -0.02, "high": 0.02}) == "refuted" and verdict({"low": -0.01, "high": 0.021}) == "mixed"
    assert split_back([1, 2, 3], [[0], [0, 0]]) == [[1], [2, 3]]
    print("check passed")


def main():
    args = sys.argv[1:]
    out = ROOT / "results" / "t1634"
    if "--out" in args:
        i = args.index("--out")
        out = Path(args[i + 1])
        del args[i:i + 2]
    if args == ["check"]:
        return check()
    phase, dl = args
    out.mkdir(parents=True, exist_ok=True)
    {"lists": run_lists, "control": run_control, "score": run_score}[phase](dl, out)


if __name__ == "__main__":
    main()

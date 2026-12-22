"""T638. T611's and T635's paragraph splits with only the starts that a short line above supports. See results/t638/plan.md.
Usage: t638_recompute.py REPO BIBLES WORK DL"""
from contextlib import redirect_stdout
from io import StringIO
import json
from pathlib import Path
import re
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t611_openings as t611
import t632_shares as t632
import t635_adjacent as t635
import vx
from nulls_hapax_confirm import lines_from
from t385_common import headers
from t638_marks import FILES, OUT, Text, parse

t632.GLYPHS = t611.GLYPHS
RESULTS = OUT.parent
VIEWS = ("published", "short", "worst")


def splits(path):
    """The loader's lines of each section with the three ways to call a line first or later."""
    rows = parse(path)
    t = Text(rows)
    under = t.short(t.mark)
    out = {"A": [], "B": []}
    last = {}
    for i, r in enumerate(rows):
        if not r["kept"] or r["lang"] not in out:
            continue
        lg = r["lang"]
        first = r["start"] or last.get(lg) != r["page"]
        last[lg] = r["page"]
        full = first and r["mark"] and under[i] == 0
        out[lg].append((r["words"], dict(published="first" if first else "later",
                                         short="later" if not first else "first" if r["mark"] and under[i] == 1 else "out",
                                         worst="first" if first and not full else "later")))
    return out


def openings(split, view):
    lines = [(lg, pos[view], None, None, [tuple(w) for w in words]) for lg in "AB" for words, pos in split[lg]]
    est = t632.expected(lines)
    for lg, pos, _, _, words in lines:
        if words[0][0] in t632.GLYPHS:
            est[lg, "Paragraph " + pos, words[0][0]]["start"] += 1
    return {k: (int(c["start"]), int(c["total"]), float(c["mu"])) for k, c in est.items() if k[1] != "All" and c["total"]}


def t611_part(splits_by):
    published = {}
    lg = None
    for line in (RESULTS / "t611/t611.md").read_text().splitlines():
        if m := re.match(r"## ([AB]) openings", line):
            lg = m[1]
        if m := re.match(r"\| (Paragraph \w+) \| (\w+) \| (\d+) \| (\d+) \|", line):
            published[lg, m[1], m[2]] = int(m[4]), int(m[3])
    print("## T611 · Opening shares\n\nEach cell gives openings / words with that first glyph, the share, and the share a shuffled line gives.\n")
    print("| Reading | Section | Lines | Initial | As published | Short-line starts only | Full-line starts as later lines |\n|---|---|---|---|---:|---:|---:|")
    moves, flips = {}, []
    for name, split in splits_by.items():
        res = {v: openings(split, v) for v in VIEWS}
        if name == "ZL3b" and any(res["published"][k][:2] != v for k, v in published.items()):
            raise ValueError("T611 counts differ")
        for lg in "AB":
            for group in ("Paragraph first", "Paragraph later"):
                for g in t632.GLYPHS:
                    show, base = [], None
                    for v in VIEWS:
                        k, n, mu = res[v][lg, group, g]
                        show.append(f"{k}/{n} {k/n:.1%} ({mu/n:.1%})")
                        if v == "published":
                            base = k / n, k - mu
                            continue
                        moves.setdefault((name, lg, group, v), []).append((abs(k / n - base[0]), g, k / n - base[0]))
                        if (k - mu) * base[1] < 0:
                            flips.append(f"{name} {lg} {group.split()[1]} {g} ({v}, {base[1]:+.1f} to {k - mu:+.1f} openings)")
                    print(f"| {name} | {lg} | {group.split()[1]} | {g} | " + " | ".join(show) + " |")
    print("\n| Reading | Section | Lines | Largest move, short-line starts only | Largest move, worst case |\n|---|---|---|---:|---:|")
    for name in splits_by:
        for lg in "AB":
            for group in ("Paragraph first", "Paragraph later"):
                cell = []
                for v in VIEWS[1:]:
                    _, g, d = max(moves[name, lg, group, v])
                    cell.append(f"{100*d:+.1f} points ({g})")
                print(f"| {name} | {lg} | {group.split()[1]} | " + " | ".join(cell) + " |")
    print("\nInitials that change sides of the shuffled share: " + ("; ".join(flips) if flips else "none") + ".")


def gallows(d, flag):
    """Gallows pairs whose lower line carries the flag: observed, and expected when the page's lines are shuffled."""
    a, b = d.pairs(d.order())
    lower = flag & d.gal
    obs = int((d.gal[a] & lower[b]).sum())
    k, n = np.bincount(d.page, d.gal), np.bincount(d.page)
    return obs, float((((k - 1) / n)[d.page])[lower].sum()), int(flag[b].sum())


def t635_part(paths, splits_by):
    stored = (RESULTS / "t635/t635.md").read_text().split("## IT2a")
    bounds = (RESULTS / "t635/boundaries.md").read_text()
    ref = {lg: json.loads((t635.STORED / f"t586_{lg}.json").read_text())["F"] for lg in "AB"}
    print("\n## T635 · Gallows lines under gallows lines\n")
    print("| Reading | Section | Pairs | View | Lower lines | Observed | Expected | O/E |\n|---|---|---|---|---:|---:|---:|---:|")
    tail = []
    for name, path in paths.items():
        rows, hdr = lines_from(path), headers(path)
        for lg in "AB":
            d = t635.original.D(lg, rows, hdr)
            views = {v: np.array([pos[v] for _, pos in splits_by[name][lg]]) for v in VIEWS}
            if not np.array_equal(views["published"] == "first", d.pos == 0):
                raise ValueError("first lines differ from T586")
            for group, label in (("later", "Within"), ("first", "Across")):
                for v in VIEWS:
                    o, e, n = gallows(d, views[v] == group)
                    print(f"| {name} | {lg} | {label.lower()} | {v} | {n} | {o} | {e:.2f} | {o/e:.3f} |")
                    if v == "published" and name == "ZL3b" and f"| {lg} | {label} | {o} | {e:.3f} |" not in bounds:
                        raise ValueError("T635 boundary counts differ")
            for v in ("published", "worst"):
                d.pos = np.where(views[v] == "first", 0, np.maximum(d.pos, 1))
                with redirect_stdout(StringIO()) as text:
                    directed, *_ = t635.measure(d, ref[lg], name == "ZL3b" and v == "published")
                line = text.getvalue().strip()
                if v == "published" and line not in stored[name == "IT2a"]:
                    raise ValueError("T635 row differs")
                tail.append(f"| {name} | {v} {line} {min(r[4] for r in directed):.2f} |")
    print("\n## T635 · Inside paragraphs, full table\n")
    print("| Reading | View | Section | All | Unequal | Unequal MI | Null MI | MI z | Gallows pairs | Expected | O/E | Above 1.3 / 10 | Lowest directed O/E |")
    print("|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|\n" + "\n".join(tail))


if __name__ == "__main__":
    repo = Path(sys.argv[1])
    vx.setup(repo, sys.argv[4])
    if not json.loads((OUT / "controls.json").read_text())["gate"]:
        sys.exit("controls failed")
    paths = {k: repo / "voynich_20261028/data" / f for k, f in FILES.items()}
    by = {k: splits(p) for k, p in paths.items()}
    print("# T638 · Paragraph splits without the starts under full lines\n")
    print("| Reading | Section | First lines | Under a short line | Under a full line | Page or block top |\n|---|---|---:|---:|---:|---:|")
    for name, split in by.items():
        for lg in "AB":
            pos = [p for _, p in split[lg]]
            n = sum(p["published"] == "first" for p in pos)
            s = sum(p["short"] == "first" for p in pos)
            f = sum(p["published"] != p["worst"] for p in pos)
            print(f"| {name} | {lg} | {n} | {s} | {f} | {n-s-f} |")
    print()
    t611_part(by)
    t635_part(paths, by)

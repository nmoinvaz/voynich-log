"""Cell by cell comparison with T880's CSVs. Usage: python3 -I -B t1025_compare.py DATA_IVTFF TABLES_JSON OUT"""
import csv
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t1025_recount as r


def build(data, tables_path):
    tables = r.json.loads(Path(tables_path).read_text(encoding="utf-8"))
    loaded = {n: r.load(Path(data) / f, tables.get(n), r.CONVENTIONS) for n, f in r.FILES.items()}
    zl, it = loaded["ZL"], loaded["IT"]
    total, by_page, disputes, stats = r.reference(zl, it)
    ranked = r.rank(total, by_page, disputes, stats)
    out = {n: [] for n in ("reference", "baseline", "coverage", "margins", "score", "gate", "trials")}
    out["reference"] = [(k, stats[k]) for k in
                        ("aligned", "disputed", "identical", "ties", "unequal", "unpaired", "unreadable")]
    dists, scores = {}, {}
    for reader in ("FG", "CD"):
        older = loaded[reader]
        out["baseline"].append((reader, *r.side_rows(zl, it, older).split("/")))
        kept, loss = r.sites(ranked, zl, older)
        for arm, chosen in (("all", kept), ("equal", [s for s in kept if s[4]])):
            s = scores[reader, arm] = r.score(chosen)
            expected = s["expected_share"] / 100
            out["score"].append((reader, arm, s["sites"], s["pages"], len(kept) - len(chosen), s["x"],
                                 f"{float(s['expected_x']):.5f}", s["common"], f"{s['common'] / s['sites']:.7f}",
                                 f"{float(expected * s['sites']):.5f}", f"{float(expected):.7f}",
                                 f"{float(s['p']):.10g}", int(s["p"] <= r.Fraction(1, 20))))
        full = scores[reader, "all"]
        out["coverage"].append((reader, loss["missing"], loss["unequal"], loss["neither"], loss["kept"],
                                full["pages"], full["variable"]))
        out["margins"] += [(reader, page, k, n - k, m) for page, (n, k, m, _) in sorted(r.margins(kept).items())]
        dists[reader] = (r.distribution(r.margins(kept).values()), full["cutoff"])
    for (reader, odds), xs in r.draws(dists).items():
        cut = dists[reader][1]
        full = scores[reader, "all"]
        exact = full["false"] if odds == 1 else full["power"]
        calls = sum(x >= cut for x in xs)
        passed = (exact <= r.Fraction(1, 20) and calls <= 16) if odds == 1 else \
            (exact >= r.Fraction(4, 5) and calls >= 160)
        out["gate"].append((reader, odds, cut, calls, f"{float(exact):.10f}", int(passed)))
        out["trials"] += [(reader, odds, i, x, int(x >= cut)) for i, x in enumerate(xs)]
    return {name: [[str(v) for v in row] for row in rows] for name, rows in out.items()}


def mismatches(ours, theirs):
    cells = sum(a != b for x, y in zip(ours, theirs) for a, b in zip(x, y))
    shape = sum(len(x) != len(y) for x, y in zip(ours, theirs)) + abs(len(ours) - len(theirs))
    return cells + shape


def main(data, tables_path, out):
    rows = [("file", "rows", "cells", "mismatches", "control_detected")]
    for name, ours in build(data, tables_path).items():
        with open(HERE.parent / "results/t880" / (name + ".csv"), encoding="utf-8", newline="") as handle:
            theirs = list(csv.reader(handle))[1:]
        broken = [list(row) for row in ours]
        broken[-1][-1] += "x"
        found = mismatches(ours, theirs)
        rows.append((name, len(theirs), sum(map(len, theirs)), found,
                     mismatches(broken, theirs) == found + 1))
    r.write(Path(out) / "compare.csv", rows)
    print(*rows, sep="\n")


if __name__ == "__main__":
    main(*sys.argv[1:4])

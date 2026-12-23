"""T1041: compare the recount with T922's published numbers. Usage: t1041_compare.py DL REPO OUT"""
import csv
import sys
from collections import Counter
from fractions import Fraction
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t1041_recount as R  # noqa: E402

# published B units, moved, tied and A share
DECIDING = {("ZL3b", "B"): (7989, 1294, 1039), ("IT2a", "B"): (7686, 1142, 978)}
SHARES = {("ZL3b", "A"): "15.8", ("IT2a", "A"): "14.6"}


def detail(lines, section):
    """Per-page counts under T922's column names, plus pair totals and README claims."""
    pages, where, totals = {}, {}, Counter()
    own = [line for line in lines if line["section"] == section]
    for upper, lower in zip(own, own[1:]):
        if upper["page"] != lower["page"] or upper["gap"] or lower["gap"] or lower["start"] or upper["end"]:
            continue
        for k in range(1, len(lower["words"])):
            totals["pairs"] += 1
            totals["both"] += k < len(upper["words"]) and k != len(lower["words"]) - 1
    for upper, lower, k in R.units(lines, section):
        up, lo = upper["words"], lower["words"]
        r = R.census(up, lo, k)
        mine, total = sum(lo[:k]), sum(up)
        moved = r["moved"]
        pages.setdefault(lower["page"], Counter()).update(dict(
            n=1, moved=moved, to_index=r["ret"], other=r["other"], overlap=r["ret"] and r["other"],
            newly_outside=r["outside"], native_outside=mine + k >= total + len(up) - 1, lost_partner=0,
            narrow=r["low"], wide=r["high"], tied_at_one=r["tied"], moved_left=moved and r["one"] < k,
            moved_right=moved and r["one"] > k))
        where.setdefault(lower["page"], []).append(lower["lineno"])
        totals["return_not_tie_with_next"] += r["ret"] and not (r["tied"] and r["one"] == k + 1)
        totals["tie_unmoved"] += r["tied"] and not moved
        totals["shifted_flips"] += R.census(up, lo, k, tie_right=False)["moved"] != moved
    return pages, where, totals


def rows_of(path):
    with open(path, encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def main(dl, repo, out):
    theirs = repo / "results" / "t922"
    summary = {(r["reading"], r["section"]): r for r in rows_of(theirs / "summary.csv")}
    gate = {(r["reading"], r["section"]): r for r in rows_of(theirs / "gate.csv")}
    paged = {}
    for r in rows_of(theirs / "pages.csv"):
        paged.setdefault((r["reading"], r["section"]), {})[r["page"]] = r
    checks, calls = [], []

    def check(name, cell, weight, expected, got, failing=""):
        ok = str(expected) == str(got)
        checks.append([name, " ".join(cell), weight, expected, got, int(ok), "" if ok else failing])

    texts = {name: R.parse(dl / "ivtff" / f"{name}-n.txt") for name in ("ZL3b", "IT2a")}
    for cell in R.CELLS:
        name, section = cell
        pages, where, totals = detail(texts[name], section)
        sum_all = Counter()
        for counts in pages.values():
            for key, value in counts.items():
                sum_all[key] += value
        whole = f"{name}-n.txt"
        if cell in DECIDING:
            for key, want, col in zip(("units", "moved", "tied"), DECIDING[cell], ("n", "moved", "tied_at_one")):
                check(key, cell, "deciding", want, sum_all[col], whole)
            calls.append(20 * sum_all["moved"] <= sum_all["n"])
        else:
            check("share_1dp", cell, "deciding", SHARES[cell], f"{100 * sum_all['moved'] / sum_all['n']:.1f}", whole)
        row = summary[cell]
        for col in list(row)[2:]:
            got = f"{sum_all['moved'] / sum_all['n']:.6%}" if col == "share" else sum_all[col]
            check("summary." + col, cell, "beside", row[col], got, whole)
        check("page_set", cell, "beside", " ".join(sorted(paged[cell])), " ".join(sorted(pages)), whole)
        bad = []
        for page, their in paged[cell].items():
            mine = pages.get(page, Counter())
            if any(int(their[col]) != mine[col] for col in list(their)[3:]):
                bad += [f"{whole}:{n}" for n in sorted(set(where.get(page, [])))] or [f"{whole} {page}"]
        check("pages.csv_differing_lines", cell, "beside", 0, len(bad), ";".join(bad))
        check("pairs", cell, "beside", gate[cell]["pairs"], totals["pairs"], whole)
        check("pairs_both", cell, "beside", gate[cell]["both"], totals["both"], whole)
        check("units_pages", cell, "beside", gate[cell]["pages"], len(pages), whole)
        check("returns_without_tie_with_next_word", cell, "beside", 0, totals["return_not_tie_with_next"], whole)
        check("ties_that_do_not_move", cell, "beside", 0, totals["tie_unmoved"], whole)
        check("shifted_boundary_flips_some_unit", cell, "control", True, totals["shifted_flips"] > 0)
    call = "supported" if all(calls) else "refuted" if not any(calls) else "undecided"
    check("t922_call", ("B",), "beside", rows_of(theirs / "call.csv")[0]["verdict"], call)
    for r in rows_of(out / "crosscheck.csv"):
        check("exact_equals_endpoints", (r["reading"], r["section"]), "control", 0, r["failures"], r["cases"])
    for r in rows_of(out / "fixtures.csv"):
        if r["boundary"] == "native":
            check("fixture", (r["fixture"],), "control", 1, r["pass"])
    shifted = [r for r in rows_of(out / "fixtures.csv") if r["boundary"] == "shifted"]
    check("shifted_boundary_fails_fixtures", ("invented",), "control", True, any(r["pass"] == "0" for r in shifted))
    R.write(out / "checks.csv", ["check", "cell", "weight", "expected", "got", "pass", "failing"], checks)
    tally = Counter((c[2], c[5]) for c in checks)
    print(dict(tally), call)
    for c in checks:
        if not c[5]:
            print(c[:6], c[6][:300])


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:4]))

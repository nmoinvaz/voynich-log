"""T1085: checks.csv and unstated.csv. Usage: t1085_compare.py DL TABLES RUNDIR OUTDIR
RUNDIR holds review.json from t1085_review.py. OUTDIR gets checks.csv, unstated.csv, exact.json."""
import csv
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t1085_recount as R
import t1085_run as U

ISSUE = U.T752
TOL = dict(pairs=0, paragraphs=0, pages=0, cut=0, E=.05, mean_goal=.05, sd=.005, completed=0, detected=0, false=0)
SRC = "scripts/t1085_review.py"


def line_of(path, needle):
    for i, ln in enumerate(open(path, encoding="utf-8"), 1):
        if needle in ln:
            return i
    return 0


def main():
    R.low_priority()
    dl, tables, rundir, out = sys.argv[1:5]
    rev = json.load(open(os.path.join(rundir, "review.json")))
    base = R.opts(**R.REVIEWED)
    exact = {}
    rows = []
    for rd in ("FG2a", "CD2a"):
        lines, paras = R.pipeline(dl, tables, rd, base)
        dist, mean, var, exp = R.total_distribution(paras)
        cut, tails = R.cut_from(dist)
        n_enum, n_bad = U.enum_check(paras)
        exact[rd] = dict(E=float(exp), sd=var ** .5, cut=cut, tail_at_cut=tails[cut], tail_below=tails[cut - 1],
                         enum_paragraphs=n_enum, enum_mismatch=n_bad)
        r = rev[rd]
        want = ISSUE[rd]
        got = dict(pairs=r["pairs"], paragraphs=r["paragraphs"], pages=r["pages"], E=r["E"], sd=r["null_sd"], cut=r["cut"],
                   mean_goal=r["mean_goal"], completed=r["completed"], detected=r["detected"], false=r["false"])
        for k, tol in TOL.items():
            ok = abs(got[k] - want[k]) <= tol + 1e-9
            where = "" if ok else f"{SRC}:{line_of(os.path.join(os.path.dirname(os.path.abspath(__file__)), 't1085_review.py'), k if k != 'sd' else 'null_sd')}"
            rows.append((rd, k, got[k], want[k], tol, "pass" if ok else "FAIL", where))
        rows.append((rd, "testable_16_of_20", r["detected"], 16, "at least", "pass" if r["detected"] >= 16 else "FAIL", ""))
        rows.append((rd, "plant_fixed_lines_intact", r["intact"], True, "", "pass" if r["intact"] else "FAIL", ""))
        rows.append((rd, "exact_E_equals_enumeration", exact[rd]["enum_mismatch"], 0,
                     f"{exact[rd]['enum_paragraphs']} paragraphs", "pass" if exact[rd]["enum_mismatch"] == 0 else "FAIL", ""))
        rows.append((rd, "exact_E_vs_dp_mean", abs(float(exp) - mean), 0, 1e-9, "pass" if abs(float(exp) - mean) < 1e-9 else "FAIL", ""))
        rows.append((rd, "exact_sd_vs_sampled_sd", round(exact[rd]["sd"], 4), round(r["null_sd"], 4),
                     "descriptive; sampled null of 10,000 draws", "info", ""))
        rows.append((rd, "exact_cut_vs_sampled_cut", exact[rd]["cut"], r["cut"], "descriptive",
                     "info", ""))
    toy = list(csv.reader(open(os.path.join(os.path.dirname(rundir), "toy.csv"))))[1:]
    for name, mut, res, cases in toy:
        want_fail = mut != "none"
        ok = (("fails" in res) if want_fail else res == "pass")
        rows.append(("toy", f"{name}/{mut}", res, "fails as required" if want_fail else "pass", "", "pass" if ok else "FAIL", ""))
    with open(os.path.join(out, "checks.csv"), "w", newline="\n") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["reading", "check", "recount", "T752", "tolerance", "status", "failing_case_file:line"])
        w.writerows(rows)
    json.dump(exact, open(os.path.join(out, "exact.json"), "w"), indent=1, sort_keys=True)

    toggles = [("lang", "pages need `$L=A|B` in the header", dict(lang=False)),
               ("atstart", "locus marker `@` starts a paragraph", dict(atstart=False)),
               ("firstok", "line class from first readable token", dict(firstok="first")),
               ("unread", "line with no readable token is dropped", dict(unread="keep")),
               ("brace", "`{x}` keeps its letters", dict(brace=True)),
               ("ab", "`[a:b]` takes the first reading", dict(ab=False)),
               ("gapsplit", "`<->` splits tokens", dict(gapsplit=False)),
               ("npage", "paragraphs counted when one line long", dict(npage="para2")),
               ("compound", "FG units DZ HZ PZ FZ", dict(compound=False)),
               ("endflag", "`<$>` ends a paragraph", dict(endflag=False)),
               ("blind", "all of the above off (blind first pass)", {k: R.OPTS[k] for k in R.REVIEWED})]
    ur = [["convention", "reading", "pairs", "paragraphs", "pages", "E", "T752 pairs", "T752 paragraphs", "T752 pages",
           "counts exact", "E within .05"]]
    for key, text, change in [("reviewed", "reviewed conventions (all on)", {})] + toggles:
        o = R.opts(**{**R.REVIEWED, **change})
        for rd in ("FG2a", "CD2a"):
            lines, paras = R.pipeline(dl, tables, rd, o)
            s = R.summary(paras, o)
            e = sum(float(R.expectation(c)) for _, c in paras if len(c) >= 2)
            w = ISSUE[rd]
            ur.append([f"{key}: {text}" if key != "reviewed" else text, rd, s["pairs"], s["paragraphs"], s["pages"], f"{e:.3f}",
                       w["pairs"], w["paragraphs"], w["pages"],
                       (s["pairs"], s["paragraphs"], s["pages"]) == (w["pairs"], w["paragraphs"], w["pages"]),
                       abs(e - w["E"]) <= .05])
    with open(os.path.join(out, "unstated.csv"), "w", newline="\n") as fh:
        csv.writer(fh, lineterminator="\n").writerows(ur)
    print(open(os.path.join(out, "checks.csv")).read())


if __name__ == "__main__":
    main()

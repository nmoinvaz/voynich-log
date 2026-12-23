"""Compare F337 and T328's two reports with the recount. Usage: t1283_checks.py COUNTS.json OUT.csv"""
import csv, json, sys

counts = json.load(open(sys.argv[1]))
F = "findings.csv:338"
Z, I = "results/t328.md", "results/t328_it2a.md"
# file, key, printed value, report line, in F337, deciding
ROWS = [
    ("ZL", "gap_pairs", "732", 3, True, True), ("ZL", "gap_A", "518", 3, True, True),
    ("ZL", "gap_B", "214", 3, True, True), ("ZL", "gap_pages", "106", 3, True, True),
    ("ZL", "space_pool", "9476", 3, False, False), ("ZL", "break_pool", "1348", 3, False, False),
    ("ZL", "gap_z", "1.31", 7, True, True), ("ZL", "gap_oe", "0.98", 7, True, True),
    ("ZL", "space_p5", "6.57", 8, True, True), ("ZL", "space_median", "9.10", 8, True, True),
    ("ZL", "space_oe", "0.54", 8, True, True), ("ZL", "break_median", "2.00", 9, True, True),
    ("ZL", "break_p95", "3.36", 9, True, True), ("ZL", "break_oe", "0.92", 9, False, False),
    ("ZL", "control_pass", "True", 11, True, True), ("ZL", "verdict", "refuted", 12, True, True),
    ("IT", "gap_pairs", "769", 3, True, True), ("IT", "gap_A", "556", 3, False, False),
    ("IT", "gap_B", "213", 3, False, False), ("IT", "gap_pages", "107", 3, False, False),
    ("IT", "space_pool", "9521", 3, False, False), ("IT", "break_pool", "1279", 3, False, False),
    ("IT", "gap_z", "1.18", 7, True, True), ("IT", "gap_oe", "0.93", 7, True, True),
    ("IT", "space_p5", "6.09", 8, True, True), ("IT", "space_median", "8.68", 8, True, True),
    ("IT", "space_oe", "0.58", 8, False, False), ("IT", "break_median", "1.20", 9, True, True),
    ("IT", "break_p95", "2.86", 9, True, True), ("IT", "break_oe", "0.87", 9, False, False),
    ("IT", "control_pass", "True", 11, True, True), ("IT", "verdict", "refuted", 12, False, False),
]
with open(sys.argv[2], "w", newline="") as fh:
    w = csv.writer(fh, lineterminator="\n")
    w.writerow(["name", "source", "t328", "recount", "tolerance", "deciding", "pass"])
    for f, key, printed, line, in_f337, deciding in ROWS:
        got = counts[f][key]
        src = f"{Z if f == 'ZL' else I}:{line}" + (f" {F}" if in_f337 else "")
        se = counts[f].get(key + "_se")
        if se is not None:
            half = 0.5 * 10 ** -len(printed.split(".")[1])
            tol = 3 * se + half
            ok = abs(got - float(printed)) <= tol
            shown, tol = f"{got:.3f}", f"{tol:.3f}"
        else:
            shown = f"{got:.2f}" if isinstance(got, float) else str(got)
            ok, tol = shown == printed, "exact"
        w.writerow([f"{f} {key}", src, printed, shown, tol, "yes" if deciding else "no",
                    "pass" if ok else "FAIL"])
    for name, value in (("ZL smoke gap z, 50 shuffles", "1.67"), ("ZL smoke space z", "~10"),
                        ("ZL smoke break z", "~2.5"), ("ZL committed script, 50 shuffles", "1.17")):
        w.writerow([name, "tasks.csv:329" + (f" {F}" if value in ("1.67", "1.17") else ""), value,
                    "", "", "no", "not run"])

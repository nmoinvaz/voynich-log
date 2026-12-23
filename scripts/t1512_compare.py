"""T1512: compare t1512_recount.py output with T055's and T054's printed values.
Usage: t1512_compare.py RUNDIR [exact]
Writes RUNDIR/checks.csv (RUNDIR/checks_exact.csv with "exact", for a run made with --set shuf=reviewed,
where each shuffled value must print the same as the report to its last digit). Prints a summary."""
import csv, math, os, sys

# text -> (report file:line, words, excess); T055 report results/t048_055.md rows 3-10
GENRE = [
    ("Apicius", 3, 7733, 0.2), ("Macer", 4, 13967, -0.1), ("Dioscorides", 5, 30000, 0.9),
    ("Liber iuratus", 6, 30000, 0.8), ("Genealogies", 7, 5209, -0.5), ("Census lists", 8, 3923, -0.7),
    ("Psalms", 9, 2230, -1.5), ("Latin narrative", 10, 30000, -0.0),
]
# T054 report results/t054.md rows 3-4: real share, shuffled share, excess
VOY = [("Voynich A", 3, 23.1, 20.7, 2.4), ("Voynich B", 4, 23.6, 20.8, 2.8)]
BAR = 2.0


def main():
    d = sys.argv[1]
    exact = len(sys.argv) > 2 and sys.argv[2] == "exact"
    R = {}
    with open(os.path.join(d, "shares.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            R[r["text"]] = r
    rows = []

    def add(kind, text, case, own, target, tol, ok):
        rows.append([kind, text, case, own, target, tol, "pass" if ok else "FAIL"])

    for name, line, words, ex in GENRE:
        r = R[name]
        case = "results/t048_055.md:%d" % line
        add("words", name, case, r["words"], words, "exact", int(r["words"]) == words)
        se = float(r["se_mean5"])
        tol = 4 * math.sqrt(2) * se + 0.05
        own = float(r["excess"])
        if exact:
            add("excess_printed", name, case, "%+.4f" % own, "%+.1f" % ex, "last digit", "%+.1f" % own == "%+.1f" % ex)
        else:
            add("excess", name, case, "%+.3f" % own, "%+.1f" % ex, "%.3f" % tol, abs(own - ex) <= tol)
    for name, line, real, shuf, ex in VOY:
        r = R[name]
        case = "results/t054.md:%d" % line
        se = float(r["se_mean5"])
        tol = 4 * math.sqrt(2) * se + 0.05
        add("real_share", name, case, "%.3f" % float(r["real_share"]), "%.1f" % real, "printed digit",
            "%.1f" % float(r["real_share"]) == "%.1f" % real)
        own = float(r["shuf5_mean"])
        if exact:
            add("shuffled_share_printed", name, case, "%.4f" % own, "%.1f" % shuf, "last digit", "%.1f" % own == "%.1f" % shuf)
            own = float(r["excess"])
            add("excess_printed", name, case, "%+.4f" % own, "%+.1f" % ex, "last digit", "%+.1f" % own == "%+.1f" % ex)
        else:
            add("shuffled_share", name, case, "%.3f" % own, "%.1f" % shuf, "%.3f" % tol, abs(own - shuf) <= tol)
            own = float(r["excess"])
            add("excess", name, case, "%+.3f" % own, "%+.1f" % ex, "%.3f" % tol, abs(own - ex) <= tol)
    gmax = max(float(R[n]["excess"]) for n, *_ in GENRE)
    add("call", "no genre reaches the +2.0 bar", "results/t048_055.md:11", "%+.3f max" % gmax, "< +2.0", "bar", gmax < BAR)
    add("call", "Voynich A and B above the bar", "results/t054.md:3-4",
        "%+.3f / %+.3f" % (float(R["Voynich A"]["excess"]), float(R["Voynich B"]["excess"])), ">= +2.0", "bar",
        float(R["Voynich A"]["excess"]) >= BAR and float(R["Voynich B"]["excess"]) >= BAR)
    with open(os.path.join(d, "checks_exact.csv" if exact else "checks.csv"), "w", newline="\n", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["kind", "text", "case_file_line", "own", "target", "tolerance", "result"])
        w.writerows(rows)
    bad = [r for r in rows if r[-1] != "pass"]
    for r in rows:
        print(" | ".join(map(str, r)))
    print("deciding rows %d, failing %d" % (len(rows), len(bad)))


if __name__ == "__main__":
    main()

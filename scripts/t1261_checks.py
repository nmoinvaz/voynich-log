"""Compare T622's numbers with the recount tables; writes checks.csv to standard output."""
import csv
import math
import sys
from collections import Counter

MD, F695 = "results/t622/t622.md", "findings.csv:696"


def tables(path):
    out, header = [], None
    with open(path) as fh:
        for line in fh:
            row = line.rstrip("\n").split("\t")
            if row[0] == "reading":
                header = row
                out.append([])
            else:
                out[-1].append(dict(zip(header, row)))
    return out


def md_line(start):
    with open(MD) as fh:
        for n, line in enumerate(fh, 1):
            if line.startswith(start):
                return f"{MD}:{n}"
    raise SystemExit(f"no line {start}")


def main():
    real, _, control = tables(sys.argv[1])
    real = {(r["reading"], r["freq"]): r for r in real}
    out = csv.writer(sys.stdout, lineterminator="\n")
    out.writerow(["name", "source", "T622", "recount", "tolerance", "pass"])

    def check(name, source, theirs, mine, ok, tolerance="exact"):
        out.writerow([name, source, theirs, mine, tolerance, "yes" if ok else "no"])

    def exact(name, source, theirs, mine):
        check(name, source, theirs, mine, str(theirs) == str(mine))

    def p_value(name, source, theirs, mine):
        tol = 3 * math.sqrt(mine * (1 - mine) / 999)
        check(name, source, theirs, f"{mine:.3f}", abs(theirs - mine) <= tol, f"{tol:.4f}")

    for reading, freq, eligible, selected, excess, p in (
            ("ZL", "1", 1261, 63, "26.919", .006), ("ZL", "2-4", 1222, 61, "8.711", .151),
            ("IT2a", "1", 1290, 64, "24.501", .006), ("IT2a", "2-4", 1231, 62, "6.283", .192)):
        r, key = real[reading, freq], f"{reading} {freq}"
        src = md_line(f"| {reading} | {'1' if freq == '1' else '2–4'} |")
        exact(f"{key} eligible", src, eligible, int(r["eligible"]))
        exact(f"{key} selected", src, selected, int(r["selected"]))
        exact(f"{key} excess", src, excess, r["excess"])
        p_value(f"{key} p", src, p, float(r["p"]))
        flag = float(r["excess"]) > 0 and float(r["p"]) < .01
        check(f"{key} flag", src, freq == "1", flag, flag == (freq == "1"), "same")
        if freq == "1":
            exact(f"{key} eligible", F695, eligible, int(r["eligible"]))
            exact(f"{key} selected", F695, selected, int(r["selected"]))
            exact(f"{key} excess", F695, f"{float(excess):.1f}", f"{float(r['excess']):.1f}")
            p_value(f"{key} p", F695, p, float(r["p"]))
        else:
            p_value(f"{key} p", F695, round(p, 2), float(r["p"]))

    hits, runs = Counter(), Counter()
    for r in control:
        key = r["reading"], r["rate"], r["arm"]
        hits[key] += int(r["flag"])
        runs[key] += 1
    for reading, rate, concentrated, even in (("ZL", "0.03", 20, 0), ("IT2a", "0.03", 20, 0),
                                              ("ZL", "0.01", 17, 0), ("IT2a", "0.01", 16, 1)):
        src = md_line(f"| {reading} | {int(float(rate) * 100)}% |")
        for arm, theirs in (("cluster", concentrated), ("even", even)):
            k = hits[reading, rate, arm]
            q = (k + .5) / 21
            tol = 3 * math.sqrt(20 * q * (1 - q))
            sources = [src]
            if (rate, arm) != ("0.01", "even"):
                sources.append(F695)
            for source in sources:
                check(f"{reading} {rate} {arm} detections", source, theirs, k,
                      abs(theirs - k) <= tol, f"{tol:.2f}")
            exact(f"{reading} {rate} {arm} runs", src, 20, runs[reading, rate, arm])
        if rate == "0.03":
            ok = hits[reading, rate, "cluster"] >= 16 and hits[reading, rate, "even"] <= 2
            check(f"{reading} 3% gate", md_line("The 3% runs"), True, ok, ok, "same")
            swapped = hits[reading, rate, "even"] >= 16 and hits[reading, rate, "cluster"] <= 2
            check(f"{reading} swapped labels stop the gate", md_line("The 3% runs"), True, not swapped, not swapped, "same")

    mine = {(r["reading"], r["seed"], r["rate"], r["arm"]): r for r in control}
    with open("results/t622/controls.tsv") as fh:
        for n, r in enumerate(csv.DictReader(fh, delimiter="\t"), 2):
            key = r["reading"], r["seed"], r["rate"], r["arm"]
            for column in ("inserted", "eligible", "top"):
                exact(" ".join(key) + " " + column, f"results/t622/controls.tsv:{n}",
                      int(r[column]), int(mine[key][column]))


if __name__ == "__main__":
    main()

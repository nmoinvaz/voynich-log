#!/usr/bin/env python3
"""T1141: compare a recount's counts.csv with the published T406 rows, using the tolerances in plan.md.

usage: t1141_compare.py PUBLISHED_CSV COUNTS_CSV CHECKS_CSV [LABEL]
"""
import csv, math, sys

NDRAWS = 500
ISSUE = {("ZL", "C"): 2.14, ("IT", "C"): 2.13, ("ZL", "N"): 1.35, ("IT", "N"): 1.24}


def main(pub_path, cnt_path, out_path, label="run"):
    pub = list(csv.DictReader(open(pub_path, encoding="utf-8")))
    cnt = {(r["text"], r["lang"], r["class"]): r for r in csv.DictReader(open(cnt_path, encoding="utf-8"))}
    out = []
    srcs = {i + 2: p["src"] for i, p in enumerate(pub)}

    def add(i, row, role, stat, published, mine, tol, ok, line):
        case = "" if ok else f"results/t1141/published.csv:{line} ({srcs[line]})"
        out.append([label, row, role, stat, published, mine, tol, "pass" if ok else "FAIL", case])

    for i, p in enumerate(pub):
        line = i + 2
        key = (p["text"], p["lang"], p["class"])
        row = f"{p['text']} {p['lang']} {p['class']}"
        c = cnt[key]
        n, k = int(c["pairs"]), int(c["joined_count"])
        add(i, row, "decisive", "pairs", p["pairs"], n, "exact", n == int(p["pairs"]), line)
        add(i, row, "decisive", "joined", p["joined"], f"{k}/{n}={k / n:.4f}", "format .4f equal", f"{k / n:.4f}" == p["joined"], line)
        if p["class"] == "N":
            add(i, row, "decisive", "n_symbols", p["n_symbols"], c["n_symbols"], "exact", c["n_symbols"] == p["n_symbols"], line)
        jr = k / n
        mine_null, sd = float(c["null"]), float(c["sd"])
        se = sd / math.sqrt(NDRAWS)
        pn, pj, pe, pz = float(p["null"]), float(p["joined"]), float(p["excess"]), float(p["z"])
        tol_null = 3 * se + 0.00005
        add(i, row, "secondary", "null", p["null"], f"{mine_null:.4f}", f"{tol_null:.5f}", abs(mine_null - pn) <= tol_null, line)
        ex = jr - mine_null
        add(i, row, "secondary", "excess", p["excess"], f"{ex:+.4f}", f"{tol_null:.5f}", abs(ex - pe) <= tol_null, line)
        z = ex / sd if sd else 0.0
        se_z = math.sqrt(1 / NDRAWS + z * z / (2 * (NDRAWS - 1)))
        tol_z = 3 * se_z + 0.05
        add(i, row, "secondary", "z", p["z"], f"{z:.1f}", f"{tol_z:.2f}", abs(z - pz) <= tol_z, line)
        ratio = jr / mine_null
        se_r = ratio * se / mine_null
        pr = pj / pn
        tol_r = 3 * se_r + (pr * 0.00005 + 0.00005) / pn
        add(i, row, "decisive", "ratio", f"{pr:.4f}", f"{ratio:.4f}", f"{tol_r:.4f}", abs(ratio - pr) <= tol_r, line)
        if p["lang"] == "A+B":
            iv = ISSUE[(p["text"], p["class"])]
            tol_i = 3 * se_r + 0.005
            add(i, row, "decisive", "ratio_issue", f"{iv:.2f}", f"{ratio:.4f}", f"{tol_i:.4f}", abs(ratio - iv) <= tol_i, line)
        xn, xs = float(c["exact_null"]), float(c["exact_sd"])
        if xs:
            xse = xs / math.sqrt(NDRAWS)
            tol_xn = 3 * xse + 0.00005
            add(i, row, "secondary", "null_vs_exact", p["null"], f"{xn:.4f}", f"{tol_xn:.5f}", abs(xn - pn) <= tol_xn, line)
            xratio = jr / xn
            tol_xr = 3 * (xratio * xse / xn) + (pr * 0.00005 + 0.00005) / pn
            add(i, row, "secondary", "ratio_vs_exact", f"{pr:.4f}", f"{xratio:.4f}", f"{tol_xr:.4f}", abs(xratio - pr) <= tol_xr, line)
            xz = (jr - xn) / xs
            tol_xz = 3 * math.sqrt(1 / NDRAWS + xz * xz / (2 * (NDRAWS - 1))) + 0.05
            add(i, row, "secondary", "z_vs_exact", p["z"], f"{xz:.1f}", f"{tol_xz:.2f}", abs(xz - pz) <= tol_xz, line)
    with open(out_path, "w", newline="\n", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["run", "row", "role", "statistic", "published", "mine", "tolerance", "verdict", "case"])
        w.writerows(out)
    dec = [r for r in out if r[2] == "decisive"]
    sec = [r for r in out if r[2] == "secondary"]
    print(label, "decisive", sum(r[7] == "pass" for r in dec), "/", len(dec), "secondary", sum(r[7] == "pass" for r in sec), "/", len(sec))
    return 0


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:]))

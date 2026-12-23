"""Compare the recount with the numbers T1632 printed. Usage: t1649_check.py <resultsdir>"""
import csv
import json
import math
import sys
from pathlib import Path

README = "results/t1632/README.md"
PLAN = "results/t1632/plan.md"
PERMS = 10000
DRAWS = 20

STRATA = [
    (47, "H A 1", "89", "3642", "3.61", ".0001", "3.52", ".0001"),
    (48, "S B 3", "22", "3404", "3.46", ".0001", "3.32", ".0001"),
    (49, "B B 2", "19", "1965", "1.39", ".033", "1.44", ".019"),
    (50, "P A 1", "16", "768", "1.36", ".055", "1.25", ".12"),
    (51, "H B 2", "15", "530", "2.16", ".0002", "1.93", ".0005"),
    (52, "H B 5", "5", "165", "0.87", ".63", "1.14", ".31"),
    (53, "T B 2", "4", "494", "6.01", ".0001", "5.59", ".0001"),
    (54, "A ? 4", "3", "72", "1.52", ".13", "1.26", ".33"),
    (55, "H B 3", "3", "96", "1.30", ".25", "1.43", ".20"),
    (56, "S A 3", "2", "240", "7.00", ".0001", "5.13", ".0014"),
    (57, "C B 2", "2", "135", "0.28", ".86", "0.24", ".90"),
    (58, "C ? 4", "2", "58", "0.34", ".80", "0.45", ".75"),
]
PAIRS = [
    (69, "GC2a", "leaf", "72", ".153", ".194", ".0001"),
    (70, "GC2a", "facing", "48", ".166", ".188", ".036"),
    (71, "ZL3b", "leaf", "72", ".155", ".191", ".0001"),
    (72, "ZL3b", "facing", "48", ".165", ".187", ".038"),
]
EO = [(80, "GC2a", "162", "9599", "150", "3.66", ".0001"),
      (81, "ZL3b", "163", "9609", "151", "3.57", ".0001")]

rows = []


def half(text):
    digits = len(text.split(".")[1]) if "." in text else 0
    return 0.5 * 10 ** -digits


def add(name, target, own, tolerance, ok, deciding, where):
    rows.append([name, target, own, tolerance, "pass" if ok else "FAIL",
                 "yes" if deciding else "no", where])


def exact(name, target, own, where, deciding=False):
    tol = half(target)
    add(name, target, f"{own:g}" if isinstance(own, int) else f"{own:.6f}", f"{tol:g}",
        abs(own - float(target)) <= tol + 1e-12, deciding, where)


def near(name, target, own, se_target, se_own, where, deciding=False, places=4):
    tol = 4 * math.hypot(se_target, se_own) + half(target)
    add(name, target, f"{own:.{places}f}", f"{tol:.{places}f}", abs(own - float(target)) <= tol,
        deciding, where)


def shares_se(hits_t, n_t, hits_o, n_o):
    if hits_t in (0, n_t) or hits_o in (0, n_o):
        pbar = (hits_t + hits_o + 1) / (n_t + n_o + 2)
        return math.sqrt(pbar * (1 - pbar) / n_t), math.sqrt(pbar * (1 - pbar) / n_o)
    return tuple(math.sqrt(h / n * (1 - h / n) / n) for h, n in ((hits_t, n_t), (hits_o, n_o)))


def pvalue(name, target, hits_own, where, deciding=False):
    hits_t = max(round(float(target) * (PERMS + 1) - 1), 0)
    se_t, se_o = shares_se(hits_t, PERMS, hits_own, PERMS)
    near(name, target, (1 + hits_own) / (PERMS + 1), se_t, se_o, where, deciding, places=5)


def count(name, target, own, where, deciding=False):
    se_t, se_o = shares_se(int(target), DRAWS, own, DRAWS)
    tol = DRAWS * 4 * math.hypot(se_t, se_o) + 0.5
    add(name, target, str(own), f"{tol:.2f}", abs(own - int(target)) <= tol, deciding, where)


def claim(name, target, own, ok, where, deciding=False):
    add(name, target, own, "exact", ok, deciding, where)


def main():
    base = Path(sys.argv[1])
    res = {n: json.loads((base / f"recount_{n}.json").read_text()) for n in ("GC2a", "ZL3b")}
    headers = json.loads((base / "headers.json").read_text())
    g, z = res["GC2a"], res["ZL3b"]
    passing = {(n, k): sum(d["p"] < 0.01 for d in res[n][k])
               for n in res for k in ("positive", "negative")}
    spread = {(n, k): (min(d["ratio"] for d in res[n][k]), max(d["ratio"] for d in res[n][k]))
              for n in res for k in ("positive", "negative")}

    exact("GC2a eligible pages", "185", g["eligible"], f"{PLAN} Units table", True)
    exact("GC2a units", "11569", g["units"], f"{PLAN} Units table", True)
    exact("GC2a pages scored", "182", g["pages"], f"{README}:18", True)
    exact("GC2a df", "510", g["df"], f"{README}:23", True)
    exact("GC2a chi-square", "1502.3", g["chi2"], f"{README}:23", True)
    exact("GC2a ratio", "2.946", g["ratio"], f"{README}:23", True)
    exact("GC2a ratio, verdict text", "2.95", g["ratio"], f"{README}:5")
    pvalue("GC2a p", ".0001", g["hits"], f"{README}:19", True)
    near("GC2a null median", "1.000", g["null_median"], g["null_median_se"], g["null_median_se"],
         f"{README}:24", True)
    near("GC2a null 99th percentile", "1.155", g["null_p99"], g["null_p99_se"], g["null_p99_se"],
         f"{README}:24", True)
    near("GC2a null largest", "1.271", g["null_max"], g["null_max_se"], g["null_max_se"],
         f"{README}:24", True)
    near("GC2a null largest, verdict text", "1.27", g["null_max"], g["null_max_se"],
         g["null_max_se"], f"{README}:5")
    for name, line_pos, line_neg, line_lo, line_hi, pos_target, deciding in (
            ("GC2a", 16, 17, 25, 26, "20", True), ("ZL3b", 35, 36, None, None, "19", False)):
        count(f"{name} planted draws with p<.01", pos_target, passing[name, "positive"],
              f"{README}:{line_pos}", deciding)
        count(f"{name} permuted draws with p<.01", "0", passing[name, "negative"],
              f"{README}:{line_neg}", deciding)
    for kind, label, line, targets in (("positive", "planted", 25, ("1.229", "1.448")),
                                       ("negative", "permuted", 26, ("0.851", "1.092"))):
        se = g[f"{kind}_se"]
        for end, target, value, key in zip(("lowest", "highest"), targets, spread["GC2a", kind],
                                           ("se_low", "se_high")):
            near(f"GC2a {label} {end} ratio", target, value, se[key], se[key], f"{README}:{line}", True)
    claim("GC2a ratio above every planted draw", "yes",
          f"{g['ratio']:.3f} > {spread['GC2a', 'positive'][1]:.3f}",
          g["ratio"] > spread["GC2a", "positive"][1], f"{README}:28")

    exact("ZL3b pages scored", "180", z["pages"], f"{README}:37", True)
    exact("ZL3b df", "503", z["df"], f"{README}:38", True)
    exact("ZL3b chi-square", "1440.6", z["chi2"], f"{README}:38", True)
    exact("ZL3b ratio", "2.864", z["ratio"], f"{README}:38", True)
    pvalue("ZL3b p", ".0001", z["hits"], f"{README}:39")
    exact("ZL3b eligible pages", "183", z["eligible"], f"{PLAN} Units table")
    exact("ZL3b units", "11545", z["units"], f"{PLAN} Units table")

    for line, key, pages, units, g_ratio, g_p, z_ratio, z_p in STRATA:
        for name, ratio, p in (("GC2a", g_ratio, g_p), ("ZL3b", z_ratio, z_p)):
            s = {r["key"]: r for r in res[name]["strata"]}[key]
            exact(f"{name} {key} ratio", ratio, s["ratio"], f"{README}:{line}")
            pvalue(f"{name} {key} p", p, s["hits"], f"{README}:{line}")
            if name == "GC2a":
                exact(f"{name} {key} pages", pages, s["pages"], f"{README}:{line}")
                exact(f"{name} {key} units", units, s["units"], f"{README}:{line}")
    for name in res:
        claim(f"{name} strata listed", "12", str(len(res[name]["strata"])),
              len(res[name]["strata"]) == 12, f"{README}:43")

    for line, name, kind, n, distance, random_pages, p in PAIRS:
        r = res[name][kind]
        exact(f"{name} {kind} pairs", n, r["pairs"], f"{README}:{line}")
        exact(f"{name} {kind} distance", distance, r["distance"], f"{README}:{line}")
        near(f"{name} {kind} random pages", random_pages, r["random"], r["random_se"],
             r["random_se"], f"{README}:{line}")
        pvalue(f"{name} {kind} p", p, r["hits"], f"{README}:{line}")

    for line, name, pages, units, df, ratio, p in EO:
        r = res[name]["eo"]
        exact(f"{name} e-o pages", pages, r["pages"], f"{README}:{line}")
        exact(f"{name} e-o units", units, r["units"], f"{README}:{line}")
        exact(f"{name} e-o df", df, r["df"], f"{README}:{line}")
        exact(f"{name} e-o ratio", ratio, r["ratio"], f"{README}:{line}")
        pvalue(f"{name} e-o p", p, r["hits"], f"{README}:{line}")

    for name in res:
        # T1632's reader takes $H=@ as missing
        singles = [s.replace("@", "?") for s in res[name]["one_page_strata"]]
        claim(f"{name} one-page strata", "S B ?; T A 1; T B 5", "; ".join(singles),
              singles == ["S B ?", "T A 1", "T B 5"], f"{README}:91")
    shared = {f: [p for p in headers[f] if p != "f116v"] for f in "ILHQ"}
    claim("GC2a and ZL3b headers I L H Q agree on shared pages", "0 differences",
          str(sum(len(v) for v in shared.values())), not any(shared.values()), f"{PLAN} Units")

    for name, value, bar_ok, line in (
            ("gate: GC2a planted at least 18 of 20", passing["GC2a", "positive"],
             passing["GC2a", "positive"] >= 18, 16),
            ("gate: GC2a permuted at most 1 of 20", passing["GC2a", "negative"],
             passing["GC2a", "negative"] <= 1, 17),
            ("gate: at least 30 pages", g["pages"], g["pages"] >= 30, 18),
            ("call: p below .01", f"{g['p']:.5f}", g["p"] < 0.01, 19)):
        claim(name, "met", str(value), bar_ok, f"{README}:{line}", True)

    with (base / "checks.csv").open("w", newline="") as handle:
        out = csv.writer(handle, lineterminator="\n")
        out.writerow(["name", "t1632", "recount", "tolerance", "pass", "deciding", "where"])
        out.writerows(rows)
    failed = [r for r in rows if r[4] == "FAIL"]
    print(f"{len(rows)} checks, {len(failed)} failed, "
          f"{sum(r[5] == 'yes' for r in rows)} deciding, "
          f"{sum(r[5] == 'yes' for r in failed)} deciding failed")
    for row in failed:
        print(" | ".join(row))


if __name__ == "__main__":
    main()

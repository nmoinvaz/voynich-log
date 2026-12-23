#!/usr/bin/env python3
"""T1687: compare T1679's report with the recount. Usage: t1687_checks.py <dl> <countsdir> <outdir>"""
import csv
import json
import math
import random
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t1687 as own  # noqa: E402

REF = "origin/runs/i1282-t1679"
REPORT = "results/t1679/README.md"
FILES = ("IT2a", "GC2a")
N_PERM, N_FORE, N_CTRL = 10000, 1000, 20
rows = []


def theirs(path):
    out = subprocess.run(["git", "-C", str(own.ROOT), "show", f"{REF}:{path}"], capture_output=True, check=True)
    return json.loads(out.stdout)


def add(name, target, recount, tol, ok, line, deciding=False):
    rows.append([name, target, recount, tol, "yes" if ok else "no", "yes" if deciding else "no",
                 f"{REPORT}:{line}"])


def exact(name, target, value, line, deciding=False):
    add(name, target, value, "exact", str(target) == str(value), line, deciding)


def fixed(name, printed, value, line, deciding=False):
    """An exact value, matched at the digits T1679 printed."""
    digits = len(printed.split(".")[1])
    shown = f"{value:+.{digits}f}" if printed[0] in "+-" else f"{value:.{digits}f}"
    shown = shown.replace("+0.", "+.").replace("-0.", "-.")
    add(name, printed, shown, "exact", printed == shown, line, deciding)


def near(name, printed, value, se, line, deciding=False):
    digits = len(printed.split(".")[1])
    tol = 4 * math.sqrt(2) * se + .5 * 10**-digits
    add(name, printed, f"{value:.{digits + 1}f}", f"{tol:.5f}", abs(float(printed) - value) <= tol, line, deciding)


def share_tol(th, tn, oh, on):
    if th in (0, tn) or oh in (0, on):
        p = (th + oh + 1) / (tn + on + 2)
        pt = po = p
    else:
        pt, po = th / tn, oh / on
    return 4 * math.sqrt(pt * (1 - pt) / tn + po * (1 - po) / on)


def count(name, th, oh, n, line, deciding=False):
    tol = share_tol(th, n, oh, n) * n + .5
    add(name, f"{th} of {n}", f"{oh} of {n}", f"{tol:.3f} copies", abs(th - oh) <= tol, line, deciding)


def pvalue(name, printed, oh, line, deciding=False):
    digits = len(printed.split(".")[1])
    th = round(float(printed) * (N_PERM + 1) - 1) if printed != ".0001" else 0
    op = (1 + oh) / (N_PERM + 1)
    tol = share_tol(th, N_PERM, oh, N_PERM) + .5 * 10**-digits
    add(name, printed, f"{op:.5f}", f"{tol:.5f}", abs(float(printed) - op) <= tol, line, deciding)


def lower_median(values):
    return sorted(values)[(len(values) - 1) // 2]


def rebuild(dl):
    """IT2a's design again, for the lower medians and the sentences about copies."""
    table = json.loads((own.ROOT / "results/t442/t442b_tables.json").read_text())
    assert table["GC"]
    md = subprocess.run(["git", "-C", str(own.ROOT), "show", own.PAIRS_MD], capture_output=True, check=True)
    listed = own.listed_twins(own.checked(md.stdout, "pairs"))
    pages, lines = own.parse(own.checked((dl / "ivtff/IT2a-n.txt").read_bytes(), "IT2a"))
    twins = own.run_twins(listed["IT2a"], lines)
    design = own.Design(pages, own.mid_tokens(lines, twins), ("e", "i"), 1)
    null = own.null_run(design, N_PERM, 1679)["all"]
    rng = random.Random(16791)
    forecast = [design.stats(design.planted(rng))["all"] for _ in range(N_FORE)]
    return {"null": (own.median(null), lower_median(null)),
            "forecast": (own.median(forecast), lower_median(forecast))}


def main():
    dl, counts_dir, out_dir = Path(sys.argv[1]).expanduser(), Path(sys.argv[2]), Path(sys.argv[3])
    out = {f: json.loads((counts_dir / f"counts_{f}.json").read_text()) for f in FILES}
    it, gc = out["IT2a"], out["GC2a"]
    g = it["groups"]
    medians = rebuild(dl)

    # headline and deciding table
    fixed("IT2a mean z2 all, headline", "4.56", g["all"]["mean_z2"], 5, True)
    add("IT2a no permutation reaches it", "0 hits", f"{g['all']['hits']} hits", "floor rule",
        g["all"]["hits"] == 0, 6, True)
    count("IT2a forecast above q99", 1000, it["forecast"]["above"], N_FORE, 17, True)
    exact("IT2a forecast gate passes", True, it["forecast"]["above"] >= 970, 17, True)
    count("IT2a control above q99", 20, it["control"]["above"], N_CTRL, 18, True)
    exact("IT2a control gate passes", True, it["control"]["above"] >= 18, 18, True)
    pvalue("IT2a p all", ".0001", g["all"]["hits"], 19, True)
    exact("IT2a call", "supported", "supported" if g["all"]["p"] < .01 else
          "refuted" if g["all"]["p"] > .05 else "mixed", 19, True)
    count("IT2a null arm above q99", 0, it["null_arm"]["above"], N_CTRL, 21, True)

    exact("IT2a cells", 177, g["all"]["cells"], 25, True)
    exact("IT2a pages", 109, it["pages"], 25, True)
    fixed("IT2a mean z2 all", "4.560", g["all"]["mean_z2"], 25, True)
    se = it["se_null"]["all"]
    near("IT2a null median", "0.997", medians["null"][1], se["median"], 26)
    near("IT2a null q99 all", "1.258", g["all"]["q99"], se["q99"], 26, True)
    near("IT2a null largest", "1.477", g["all"]["max"], se["max"], 26)
    near("IT2a forecast lowest", "2.230", it["forecast"]["low"], it["se_forecast"]["low"], 27)
    near("IT2a forecast median", "2.879", medians["forecast"][1], it["se_forecast"]["median"], 27)
    near("IT2a forecast highest", "3.618", it["forecast"]["high"], it["se_forecast"]["high"], 27)
    near("IT2a control lowest", "2.298", it["control"]["low"], it["se_control"]["low"], 28)
    near("IT2a control highest", "3.248", it["control"]["high"], it["se_control"]["high"], 28)
    near("IT2a null arm lowest", "0.910", it["null_arm"]["low"], it["se_null_arm"]["low"], 29)
    near("IT2a null arm highest", "1.158", it["null_arm"]["high"], it["se_null_arm"]["high"], 29)
    top = max(it["forecast"]["high"], it["control"]["high"])
    add("IT2a above every planted copy", "above", "above" if g["all"]["mean_z2"] > top else "not", "exact",
        g["all"]["mean_z2"] > top, 31)
    exact("IT2a cells with |z| > 2", 53, it["over_2"], 31)

    # group table
    groups = (("all", "all", 40, 177, "4.56", "1.26", ".0001", "4.46", ".0001"),
              ("e", "e", 41, 91, "3.68", "1.38", ".0001", "3.53", ".0001"),
              ("i", "i", 42, 86, "5.49", "1.38", ".0001", "5.40", ".0001"),
              ("A", "Currier A", 43, 37, "1.51", "1.61", ".024", "1.53", ".019"),
              ("B", "Currier B", 44, 140, "5.37", "1.30", ".0001", "5.25", ".0001"),
              ("eA", "e A", 45, 18, "1.61", "1.85", ".041", "1.56", ".048"),
              ("eB", "e B", 46, 73, "4.19", "1.44", ".0001", "4.05", ".0001"),
              ("iA", "i A", 47, 19, "1.41", "1.97", ".115", "1.50", ".071"),
              ("iB", "i B", 48, 67, "6.65", "1.44", ".0001", "6.49", ".0001"))
    for key, label, line, cells, z2, q, p, gz2, gp in groups:
        decides = key in ("e", "i", "A", "B")
        exact(f"IT2a cells {label}", cells, g[key]["cells"], line, key == "all")
        fixed(f"IT2a mean z2 {label}", z2, g[key]["mean_z2"], line, decides or key == "all")
        near(f"IT2a null q99 {label}", q, g[key]["q99"], it["se_null"][key]["q99"], line)
        pvalue(f"IT2a p {label}", p, g[key]["hits"], line, key == "all")
        fixed(f"GC2a mean z2 {label}", gz2, gc["groups"][key]["mean_z2"], line, key == "all")
        pvalue(f"GC2a p {label}", gp, gc["groups"][key]["hits"], line)
    exact("GC2a cells", 183, gc["groups"]["all"]["cells"], 50)
    count("GC2a forecast above q99", 1000, gc["forecast"]["above"], N_FORE, 50)
    exact("GC2a forecast gate passes", True, gc["forecast"]["above"] >= 970, 50)
    count("GC2a control above q99", 20, gc["control"]["above"], N_CTRL, 50)
    exact("GC2a control gate passes", True, gc["control"]["above"] >= 18, 50)
    count("GC2a null arm above q99", 0, gc["null_arm"]["above"], N_CTRL, 50)

    # section and hand held
    held = (("all", "all", 57, 125, "4.81", ".0001", "4.58", ".0001"),
            ("e", "e", 58, 67, "3.31", ".0001", "3.31", ".0001"),
            ("i", "i", 59, 58, "6.54", ".0001", "5.93", ".0001"),
            ("A", "Currier A", 60, 23, "1.26", ".180", "1.11", ".322"),
            ("B", "Currier B", 61, 102, "5.61", ".0001", "5.34", ".0001"))
    for key, label, line, cells, z2, p, gz2, gp in held:
        exact(f"IT2a held cells {label}", cells, it["held"][key]["cells"], line)
        fixed(f"IT2a held mean z2 {label}", z2, it["held"][key]["mean_z2"], line)
        pvalue(f"IT2a held p {label}", p, it["held"][key]["hits"], line)
        fixed(f"GC2a held mean z2 {label}", gz2, gc["held"][key]["mean_z2"], line)
        pvalue(f"GC2a held p {label}", gp, gc["held"][key]["hits"], line)

    # correlations with T1663
    table = (("ei all", 74, "+.24", "+.36", "+.22", "+.38"), ("ei A", 75, "+.27", "+.11", "+.13", "+.08"),
             ("ei B", 76, "+.10", "+.40", "+.09", "+.43"), ("e all", 77, "+.14", "+.25", "+.14", "+.26"),
             ("i all", 78, "+.10", "+.42", "+.03", "+.39"))
    for key, line, *values in table:
        for name, data, pair in (("IT2a", it, values[:2]), ("GC2a", gc, values[2:])):
            fixed(f"{name} Spearman mean z2 {key}", pair[0], data["spearman"][key]["mean_z2"], line)
            fixed(f"{name} Spearman signed {key}", pair[1], data["spearman"][key]["signed"], line)
    exact("IT2a correlation pages", 104, it["spearman"]["ei all"]["pages"], 80)
    exact("GC2a correlation pages", 106, gc["spearman"]["ei all"]["pages"], 80)

    # shared tokens and twins
    exact("IT2a tokens shared with T1663 twins", 4644, it["size"]["shared"], 82)
    exact("IT2a run-length tokens", 5987, it["size"]["tokens"], 82)
    exact("GC2a tokens shared with T1663 twins", 4728, gc["size"]["shared"], 83)
    exact("GC2a run-length tokens", 6458, gc["size"]["tokens"], 83)
    both = all(["cheedy", "chedy"] in [list(p) for p in d["twins"]["e"]] for d in out.values())
    ch = subprocess.run(["git", "-C", str(own.ROOT), "show", f"{REF}:results/t1607/pairs.json"],
                        capture_output=True, check=True)
    stored = json.loads(ch.stdout)["GC2a"]["pairs"]
    md = subprocess.run(["git", "-C", str(own.ROOT), "show", own.PAIRS_MD], capture_output=True, check=True)
    assert own.listed_twins(md.stdout.decode())
    pages, lines = own.parse(own.checked((dl / "ivtff/GC2a-n.txt").read_bytes(), "GC2a"),
                             json.loads((own.ROOT / "results/t442/t442b_tables.json").read_text())["GC"])
    mine = own.glyph_twins(lines)
    same = all(sorted((a, b) for a, b, *_ in stored[k]) == sorted(mine[k]) for k in ("ch", "o", "t"))
    exact("glyph twin lists equal T1607 pairs.json", True, same, 82)
    add("cheedy is in an e twin and a ch twin", "yes",
        "yes" if both and ("cheedy", "sheedy") in mine["ch"] else "no", "exact",
        both and ("cheedy", "sheedy") in mine["ch"], 83)
    for name in FILES:
        size = out[name]["size"]
        exact(f"{name} e and i share no token", size["tokens"], size["places"], 105)

    # cell by cell against T1679's committed files
    for name in FILES:
        record = theirs(f"results/t1679/cells_{name}.json")["cells"]
        z = theirs(f"results/t1679/score_{name}.json")["cells"]
        cells = out[name]["cells"]
        a = [(c["page"], c["pair"], c["tokens"], c["V"]) for c in record]
        b = [(c["page"], c["class"], c["n"], c["V"]) for c in cells]
        exact(f"{name} cells with equal page, class, n and V", len(a), len(set(a) & set(b)) if len(a) == len(b) else -1,
              136)
        zt = {(c["page"], c["pair"]): c["z"] for c in z}
        worst = max(abs(zt[c["page"], c["class"]] - c["z"]) for c in cells)
        add(f"{name} largest z difference over cells", "0", f"{worst:.1e}", "1e-9",
            len(zt) == len(cells) and worst < 1e-9, 138)
        twins = theirs(f"results/t1679/cells_{name}.json")["twins"]
        exact(f"{name} run-length twin lists equal", True, twins == out[name]["twins"], 135)

    out_dir.mkdir(parents=True, exist_ok=True)
    with open(out_dir / "checks.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["name", "T1679", "recount", "tolerance", "pass", "deciding", "where"])
        w.writerows(rows)
    failed = [r for r in rows if r[4] == "no"]
    print(len(rows), "rows,", sum(r[5] == "yes" for r in rows), "deciding,", len(failed), "failed")
    for r in failed:
        print(r)
    for name, (mean_two, low) in medians.items():
        print(f"{name} median: average of two {mean_two:.6f}, lower {low:.6f}")


if __name__ == "__main__":
    main()

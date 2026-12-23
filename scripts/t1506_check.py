"""Compare T764's and F875's values with the recount and write checks.csv.
Usage: t1506_check.py REPO_ROOT DL OUT.csv"""
import csv
import json
import math
import re
import sys
from pathlib import Path

ROOT, DL, OUT = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3]
MINE = ROOT / "results/t1506"
R = json.loads((MINE / "reviewed.json").read_text())
ORDER = ("original", "text", "labels", "full")
PHI = math.exp(-2.5758293 ** 2 / 2) / math.sqrt(2 * math.pi)
rows = []


def add(name, target, ours, tol="exact", deciding="yes", where=""):
    ok = abs(float(target) - float(ours)) <= tol + 1e-12 if isinstance(tol, float) else str(target) == str(ours)
    rows.append([name, target, ours, f"{tol:.5f}" if isinstance(tol, float) else tol, deciding, "pass" if ok else "fail", where])


def tolerance(sigma, kind):
    se = sigma / math.sqrt(2000) if kind == "mean" else sigma * math.sqrt(.005 * .995 / 2000) / PHI
    return 4 * math.sqrt(2) * se + .0005


def draw_checks(prefix, v, matched, lo, hi, where):
    add(f"{prefix} matched share", matched, f"{v['matched']:.3f}", tolerance(v["sigma"], "mean"), where=where)
    add(f"{prefix} interval low", lo, f"{v['lo']:.3f}", tolerance(v["sigma"], "end"), where=where)
    add(f"{prefix} interval high", hi, f"{v['hi']:.3f}", tolerance(v["sigma"], "end"), where=where)


def cells(line):
    return [c.strip() for c in line.strip().strip("|").split("|")]


table = (ROOT / "results/t764/table.md").read_text().splitlines()
for n, line in enumerate(table, 1):
    if line.startswith(("| ZL |", "| GC |")):
        c, where = cells(line), f"results/t764/table.md:{n}"
        v = R[f"{c[0]} {c[1]} braces_kept"]
        p = f"table {c[0]} {c[1]}"
        for label, t, k in (("cuts", c[2], "cuts"), ("labels", c[3], "labels"), ("closed", c[4], "closed"),
                            ("text words", c[6], "text_words"), ("text closed", c[7], "text_closed")):
            add(f"{p} {label}", t, v[k], where=where)
        add(f"{p} share", c[5], f"{v['share']:.3f}", where=where)
        draw_checks(p, v, c[8], *c[9].split("-"), where)
        add(f"{p} T409 answer", c[10], v["answer"], where=where)
        add(f"{p} 10c", c[11], v["call"], where=where)

readme = (ROOT / "results/t764/README.md").read_text().splitlines()
seen = 0
for n, line in enumerate(readme, 1):
    where = f"results/t764/README.md:{n}"
    c = cells(line)
    if line.startswith(("| ZL3b |", "| GC2a |")) and len(c) == 7:
        join = ORDER[seen % 4]
        seen += 1
        v = R[f"{c[0][:2]} {join} braces_kept"]
        p = f"report {c[0]} {join}"
        add(f"{p} labels", c[2].replace(",", ""), v["labels"], where=where)
        add(f"{p} share", c[3], f"{v['share']:.3f}"[1:], where=where)
        lo, hi = c[5].split("–")
        draw_checks(p, v, "0" + c[4], "0" + lo, "0" + hi, where)
        add(f"{p} 10c", c[6].lower(), v["call"], where=where)
    elif line.startswith(("| ZL3b |", "| GC2a |")):
        a, b = R[f"{c[0][:2]} original braces_kept"], R[f"{c[0][:2]} text braces_kept"]
        add(f"report {c[0]} nonclosing as read", c[1].replace(",", ""), a["nonclosing"], where=where)
        add(f"report {c[0]} nonclosing joined", c[2].replace(",", ""), b["nonclosing"], where=where)
        add(f"report {c[0]} net change", c[3].replace("−", "-"), b["nonclosing"] - a["nonclosing"], where=where)

falls, shares = {}, {}
for g in ("ZL", "GC"):
    a, b = R[f"{g} original braces_kept"], R[f"{g} text braces_kept"]
    falls[g] = 1 - b["nonclosing"] / a["nonclosing"]
    shares[g] = ((a["nonclosing"] - b["nonclosing"]) / (a["text_words"] - b["text_words"]), a["nonclosing"] / a["text_words"])
add("report ZL fall is a fifth", "0.2", f"{falls['ZL']:.3f}", .005, where="results/t764/README.md:28")
add("report GC fall exceeds a quarter", "True", falls["GC"] > .25, where="results/t764/README.md:28")
for g in ("ZL", "GC"):
    add(f"report {g} removal disproportionately nonclosing", "True", shares[g][0] > shares[g][1], where="results/t764/README.md:26")
for n in ("ZL", "GC"):
    driven = R[f"{n} text braces_kept"]["call"] == "contradicts" and R[f"{n} labels braces_kept"]["call"] == "replicates"
    add(f"{n} classification", "running-text driven", "running-text driven" if driven else "other", where="results/t764/table.md:16")

f875 = "findings.csv F875"
for name, key, lo, hi, matched, share in (
        ("ZL original", "ZL original", "0.921", "0.957", "0.940", "0.924"),
        ("ZL text", "ZL text", "0.933", "0.965", None, "0.924"),
        ("ZL labels", "ZL labels", "0.920", "0.958", None, "0.922"),
        ("GC text", "GC text", "0.931", "0.967", "0.949", "0.925")):
    v = R[f"{key} braces_kept"]
    add(f"F875 {name} share", share, f"{v['share']:.3f}", where=f875)
    add(f"F875 {name} interval low", lo, f"{v['lo']:.3f}", tolerance(v["sigma"], "end"), where=f875)
    add(f"F875 {name} interval high", hi, f"{v['hi']:.3f}", tolerance(v["sigma"], "end"), where=f875)
    if matched:
        add(f"F875 {name} matched share", matched, f"{v['matched']:.3f}", tolerance(v["sigma"], "mean"), where=f875)
for g, a, b in (("ZL", 2091, 1672), ("GC", 2720, 1973)):
    add(f"F875 {g} nonclosing as read", a, R[f"{g} original braces_kept"]["nonclosing"], where=f875)
    add(f"F875 {g} nonclosing joined", b, R[f"{g} text braces_kept"]["nonclosing"], where=f875)

# Beside: the linked per-input reports, line by line, and the archived byte comparisons.
for g in ("ZL", "GC"):
    for join in ORDER:
        path = f"results/t764/{g}-{join}.md"
        theirs = {l for l in (ROOT / path).read_text().splitlines() if l.startswith(("| ZL", "| IT", "Verdict"))}
        ours = R[f"{g} {join} braces_kept"]["lines"]
        add(f"{g}-{join}.md result lines matched", len(theirs), sum(l in theirs for l in ours), deciding="no", where=path)
for join, old in (("ZL-original", "t646/zl"), ("GC-original", "t646/gc"), ("ZL-full", "t757/full/all/t409"), ("GC-full", "t734/all/t409")):
    same = (ROOT / f"results/t764/{join}.md").read_bytes() == (ROOT / f"results/{old}/t409.md").read_bytes()
    add(f"{join}.md equals results/{old}/t409.md", True, same, deciding="no", where=f"results/t764/{join}.md")

# Beside: the same table cells with braced letters deleted, and in the blind first pass.
first = json.loads((MINE / "first_pass.json").read_text())
for tag, data, key in (("braces deleted", R, "braces_deleted"), ("first pass", first, "logged"), ("first pass braces kept", first, "committed")):
    for n, line in enumerate(table, 1):
        if line.startswith(("| ZL |", "| GC |")):
            c, where = cells(line), f"results/t764/table.md:{n}"
            v = data[f"{c[0]} {c[1]} {key}"]
            p = f"{tag}: {c[0]} {c[1]}"
            add(f"{p} labels", c[3], v["labels"], deciding="no", where=where)
            add(f"{p} share", c[5], f"{v['share']:.3f}", deciding="no", where=where)
            add(f"{p} 10c", c[11], v["call"], deciding="no", where=where)

with open(OUT, "w", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["name", "T764", "recount", "tolerance", "deciding", "pass", "source"])
    w.writerows(rows)
for flag in ("yes", "no"):
    group = [r for r in rows if r[4] == flag]
    print("deciding" if flag == "yes" else "beside", sum(r[5] == "pass" for r in group), "of", len(group))
for r in rows:
    if r[4] == "yes" and r[5] == "fail":
        print("FAIL", r)

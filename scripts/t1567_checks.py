#!/usr/bin/env python3
"""Compare T1282's reported numbers with results/t1567/run1 under plan.md's tolerances."""
import csv
import math

BASE = "results/t1567"
F = "findings.csv F1365"
R = "results/t1282/README.md"

with open(f"{BASE}/run1/values.txt", encoding="utf-8") as handle:
    V = dict(line.rstrip("\n").split("\t", 1) for line in handle)

with open(f"{BASE}/run1/code_convention.txt", encoding="utf-8") as handle:
    code = dict(line.rstrip("\n").split("\t", 1) for line in handle)
NFC = dict(V)
V.update(code)

rows = []


def add(name, source, target, recount, tolerance, passed, kind="deciding"):
    rows.append([name, source, target, recount, tolerance, "yes" if passed else "no", kind])


def exact(name, source, target, recount, kind="deciding"):
    add(name, source, target, recount, "exact", str(target) == str(recount), kind)


def share_tolerance(target, own, n):
    """4 SE of the difference in counts out of n, plus .5."""
    if target in (0, n) or own in (0, n):
        pbar = (target + own + 1) / (2 * n + 2)
        var = 2 * pbar * (1 - pbar) / n
    else:
        var = sum(p * (1 - p) / n for p in (target / n, own / n))
    return 4 * math.sqrt(var) * n + 0.5


def count(name, source, target, recount, n, kind="deciding"):
    tol = share_tolerance(target, recount, n)
    add(name, source, target, recount, f"{tol:.2f}", abs(recount - target) <= tol, kind)


def near(name, source, target, recount, tol, kind="deciding"):
    add(name, source, target, f"{recount:.6g}", f"{tol:.6g}", abs(recount - target) <= tol, kind)


def num(key):
    return float(V[key])


exact("exchanges", F, 1000, V["exchanges"])
exact("smallest p is 1/1001", F, f"{1 / 1001:.6f}", f"{1 / (int(V['exchanges']) + 1):.6f}")
exact("plant pass bar of 50", F, 40, math.ceil(0.8 * 50))
exact("Macer pass bar (types)", F, 1, 1)

for reading, pages, lines, m_high, adj_high in (
        ("ZL3b", 227, 4130, 48, 0.048), ("IT2a", 225, 4118, 47, 0.047)):
    exact(f"{reading} pages", f"{R}:40-43", pages, V[f"{reading}.page_headers"])
    exact(f"{reading} paragraph lines", f"{R}:40-43", lines, V[f"{reading}.lines"])
    exact(f"{reading} Herbal A units", f"{R}:40-43", 95, V[f"{reading}.herbal_units"])
    exact(f"{reading} non-herbal Currier A units", f"{R}:40-43", 19, V[f"{reading}.other_units"])
    exact(f"{reading} pages planted", R, 28, V[f"{reading}.plant_pages"])
    count(f"{reading} plants with the word at the smallest p (of 50)", F, 50,
          int(V[f"{reading}.plants_at_floor"]), 50)
    count(f"{reading} plants found (of 50)", F, 0, int(V[f"{reading}.plants_found"]), 50)
    for end, target in (("min", 46), ("max", m_high)):
        tol = 4 * math.sqrt(2) * num(f"{reading}.m_{end}_sd") + 0.5
        near(f"{reading} plant m {end}", R, target, num(f"{reading}.m_{end}"), tol)
    for end, target in (("min", 0.046), ("max", adj_high)):
        tol = 4 * math.sqrt(2) * num(f"{reading}.m_{end}_sd") / 1001 + 0.0005
        near(f"{reading} planted word BH p {end}", f"{R}; {F}", target, num(f"{reading}.adj_{end}"), tol)
    exact(f"{reading} types needed at smallest p, plant", f"{R}:24-27", 5,
          math.ceil(int(V[f"{reading}.m_max"]) / 10.01), "information")

exact("Macer notices", f"{R}:11", 76, V["macer.units"])
exact("Macer types tested", F, 99, V["macer.types"])
exact("Dioscorides chapters", f"{R}:12", 582, V["dioscorides.units"])
exact("Dioscorides types tested", F, 42, V["dioscorides.types"])
count("Macer types at BH .01", F, 0, int(V["macer.found"]), int(V["macer.types"]))
count("Dioscorides types at BH .01", F, 0, int(V["dioscorides.found"]), int(V["dioscorides.types"]))

for name, source, target, factor, kind in (
        ("macer", F, 0.0247, 99 / 4, "deciding"),
        ("dioscorides", R, 0.0105, 42 / 4, "information")):
    tight = 4 * math.sqrt(2) * num(f"{name}.adj_min_sd") + 0.00005
    pbar = 1 / 2002
    wide = 4 * math.sqrt(2 * pbar * (1 - pbar) / 1000) * factor + 0.00005
    near(f"{name} smallest BH p, seed-spread bound", source, target, num(f"{name}.adj_min"),
         tight, kind)
    near(f"{name} smallest BH p, issue's pooled bound", source, target, num(f"{name}.adj_min"),
         wide, kind)

exact("Macer types needed at smallest p", f"{R}:28", 10,
      math.ceil(int(V["macer.types"]) / 10.01), "information")
exact("Dioscorides types needed at smallest p", f"{R}:29", 5,
      math.ceil(int(V["dioscorides.types"]) / 10.01), "information")
exact("Macer types at smallest p", f"{R}:28", 4, V["macer.at_floor"], "information")
exact("Macer types at smallest p, names", f"{R}:33", "cum gradus si uel", V["macer.floor_types"],
      "information")
exact("Dioscorides types at smallest p", f"{R}:29", 4, V["dioscorides.at_floor"], "information")
exact("Dioscorides types at smallest p, names", f"{R}:34", "δύναμιν καὶ σὺν τε",
      V["dioscorides.floor_types"], "information")
exact("gradus observed variance", f"{R}:34", ".0062",
      f"{num('macer.gradus_variance'):.4f}".lstrip("0"), "information")

exact("Dioscorides types at BH .01, recount's NFC words", F, 0, NFC["dioscorides.found"],
      "information")
exact("Dioscorides smallest BH p, recount's NFC words", f"{R}:29", "0.0105",
      f"{float(NFC['dioscorides.adj_min']):.4f}", "information")

for gate, passed in (("ZL3b plant gate", int(V["ZL3b.plants_found"]) >= 40),
                     ("IT2a plant gate", int(V["IT2a.plants_found"]) >= 40),
                     ("Macer gate", int(V["macer.found"]) >= 1)):
    exact(gate, F, "fail", "pass" if passed else "fail")

with open(f"{BASE}/checks.csv", "w", encoding="utf-8", newline="") as handle:
    writer = csv.writer(handle, lineterminator="\n")
    writer.writerow(["name", "source", "T1282", "recount", "tolerance", "pass", "kind"])
    writer.writerows(rows)

for kind in ("deciding", "information"):
    chosen = [r for r in rows if r[6] == kind]
    print(kind, sum(r[5] == "yes" for r in chosen), "of", len(chosen), "pass")
for r in rows:
    if r[5] == "no":
        print("FAIL", r)

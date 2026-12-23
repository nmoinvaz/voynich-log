"""Compare the T177 and F179 values with results/t1399/recount.csv. Usage: t1399_checks.py RECOUNT OUT"""
import csv
import sys

with open(sys.argv[1], newline="") as fh:
    got = {(r["variant"], r["set"]): r for r in csv.DictReader(fh)}
committed = "reviewed, committed loader (braces kept)"
logged = "logged-era loader (braces dropped)"
T177 = {"A": (114, 89, ".90"), "B": (82, 192, ".87"), "Latin": (352, 411, ".82"),
        "Dioscorides": (352, 280, ".89")}


def show(row, field):
    return f"{float(row[field]):.2f}".lstrip("0") if field == "median" else row[field]


rows = []


def check(name, target, mine, other, deciding="yes"):
    rows.append([name, target, mine, other, "exact", deciding, "yes" if str(target) == str(mine) else "no"])


for name, values in T177.items():
    for field, target in zip(("pages", "types", "median"), values):
        check(f"T177 {name} {field}", target, show(got[committed, name], field), show(got[logged, name], field))
for name, values in T177.items():
    check(f"F179 {name} median", values[2], show(got[committed, name], "median"), show(got[logged, name], "median"))


def call(variant):
    med = {n: float(got[variant, n]["median"]) for n in T177}
    bar = max(med["Latin"], med["Dioscorides"])
    voy = max(med["A"], med["B"])
    language = med["A"] <= bar and med["B"] <= bar
    generators = all(g >= voy + .05 for g in (.78, 1.01))
    return "text-like" if language and generators else "undecided"


check("F179 call (printed Timm .78, Naibbe 1.01)", "undecided", call(committed), call(logged))


def gap(variant):
    two = [round(float(got[variant, n]["median"]), 2) for n in ("A", "Dioscorides")]
    return f"{two[0] - two[1]:.2f}".lstrip("0")


check("F179 A misses the language bar by", ".01", gap(committed), gap(logged), "no")
for name, printed in (("Timm", "63 pages, 82 types, .78"), ("Naibbe", "204 pages, 177 types, 1.01")):
    rows.append([f"T177 {name} row", printed, "", "", "", "no", "not checked"])

with open(sys.argv[2], "w", newline="") as fh:
    out = csv.writer(fh, lineterminator="\n")
    out.writerow(["name", "T177", "recount", "logged_loader", "tolerance", "deciding", "pass"])
    out.writerows(rows)

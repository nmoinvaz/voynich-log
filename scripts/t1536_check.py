"""Compare results/t046_047.md, F052 and F053 with the recount (issue #1139).

Usage: t1536_check.py REPORT CACHE RECOUNT BLIND OUT
"""
import csv
import json
import re
import sys
from pathlib import Path

REPORT, CACHE, RECOUNT, BLIND, OUT = map(Path, sys.argv[1:6])
KEYS = ["pair order", "place info", "two-way pairs", "next-symbol bits", "symbols per unit",
        "top-5 share", "next word repeats", "next word one-off"]
PCT = {"pair order", "place info", "two-way pairs", "top-5 share"}


def load(path):
    return {r["name"]: r for r in csv.DictReader(open(path, newline=""))}


def fmt(k, v):
    return f"{v:.0%}" if k in PCT else f"{v:.2f}"


mine, blind = load(RECOUNT), load(BLIND)
ref = json.loads(CACHE.read_text())["ref"]
rows = []


def add(name, old, new, first, ok, tol="equal as printed", deciding="yes"):
    rows.append([name, old, new, first, tol, deciding, "yes" if ok else "no"])


seen = []
for line in REPORT.read_text(encoding="utf-8").splitlines():
    cells = [c.strip().strip("*") for c in line.strip().strip("|").split("|")]
    if len(cells) != 10 or cells[0] == "Text" or not cells[1] or cells[1].startswith("-"):
        continue
    name = cells[0]
    seen.append(name)
    for i, k in enumerate(KEYS):
        old = cells[i + 1]
        num, marked = old.replace("✗", "").strip(), "✗" in old
        values = []
        for r in (mine[name], blind[name]):
            values.append(fmt(k, float(r[k])))
        if k == "next word one-off":
            tol = 4 * 2 ** 0.5 * float(mine[name]["one-off sd"]) + 0.005
            ok = abs(float(num) - float(mine[name][k])) <= tol
            add(f"{name}: {k}", num, values[0], values[1], ok, f"{tol:.3f}")
        else:
            add(f"{name}: {k}", num, values[0], values[1], num == values[0])
        if not name.startswith("Voynich"):
            flag = [k in r["fails"].split(";") for r in (mine[name], blind[name])]
            add(f"{name}: {k} fail mark", marked, flag[0], flag[1], marked == flag[0], "exact")
    if cells[9]:
        a, b = (f"{r[name]['agrees']}/8" for r in (mine, blind))
        add(f"{name}: score", cells[9], a, b, cells[9] == a, "exact")
assert len(seen) == 13, seen

seven = ["Thai-tok", "Burmese", "Paite", "Chinantec-NT", "Ewe-NT", "Maori", "Cherokee-NT"]
tones, marks, viet = "Vietnamese, tones dropped", "Vietnamese, all marks dropped", "Vietnamese (reference)"


def claim(name, old, get, deciding="yes"):
    new, first = str(get(mine)), str(get(blind))
    add(name, old, new, first, str(old) == new, deciding=deciding)


def cell(name, k):
    return lambda t: fmt(k, float(t[name][k]))


def score(name):
    return lambda t: int(t[name]["agrees"])


for n in seven:
    claim(f"F052: {n} score", 3 if n == "Thai-tok" else 2, score(n))
    claim(f"F052: {n} fails next word repeats", True, lambda t: "next word repeats" in t[n]["fails"])
for end, f, old in (("low", min, "0.01"), ("high", max, "0.29")):
    claim(f"F052: repeats range {end}", old, lambda t: f(cell(n, "next word repeats")(t) for n in seven))
claim("F052: Voynich B repeats", "1.24", cell("Voynich B", "next word repeats"))
claim("F052: Voynich A repeats", "1.25", cell("Voynich A", "next word repeats"))
claim("F052: Vietnamese-tok score", 5, score("Vietnamese-tok"))
claim("F052: Vietnamese score", 5, score(viet))
claim("F052: references", 14, lambda t: len(ref))
claim("F052: Burmese symbols per unit", "11", lambda t: f"{float(t['Burmese']['symbols per unit']):.0f}")
claim("F052: none of the seven beats Vietnamese", True,
      lambda t: max(score(n)(t) for n in seven) <= score(viet)(t))
claim("F053: tones dropped score", 6, score(tones))
claim("F053: all marks dropped score", 5, score(marks))
for k, old in (("pair order", "81%"), ("two-way pairs", "16%"), ("next-symbol bits", "2.06"),
               ("top-5 share", "44%"), ("place info", "15%"), ("next word repeats", "0.22")):
    claim(f"F053: tones dropped {k}", old, cell(tones, k))
claim("F053: tones dropped fails", "place info;next word repeats", lambda t: t[tones]["fails"])
claim("F053: Voynich A place info", "19%", cell("Voynich A", "place info"))
claim("F053: Voynich B place info", "20%", cell("Voynich B", "place info"))
claim("F053: Voynich repeats (B)", "1.24", cell("Voynich B", "next word repeats"))

tested = seven + ["Vietnamese-tok", tones, marks, viet]
claim("call: T046 refuted (no new text reaches 7/8)", True,
      lambda t: max(score(n)(t) for n in seven + ["Vietnamese-tok"]) < 7)
claim("call: T047 refuted (no variant reaches 7/8)", True,
      lambda t: max(score(tones)(t), score(marks)(t)) < 7)

tol = {k: 0.15 * (max(m[k] for m in ref.values()) - min(m[k] for m in ref.values())) for k in KEYS}
voy = json.loads(CACHE.read_text())["voy"]


def cached_score(m):
    return sum(min(voy["A"][k], voy["B"][k]) - tol[k] <= m[k] <= max(voy["A"][k], voy["B"][k]) + tol[k]
               for k in KEYS)


timm = cached_score(ref["Timm generator"])
add("call: Timm control reaches 7/8", ">=7", timm, timm, timm >= 7, "exact")
best = max(cached_score(m) for n, m in ref.items() if n != "Timm generator")
add("F053: tones dropped is the best real text (cached references)", True,
    best < int(mine[tones]["agrees"]), best < int(blind[tones]["agrees"]),
    best < int(mine[tones]["agrees"]), "exact", "no")

with open(OUT, "w", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["name", "T046", "recount", "blind", "tolerance", "deciding", "pass"])
    w.writerows(rows)
fails = [r for r in rows if r[6] == "no"]
print(f"rows {len(rows)}, deciding {sum(r[5] == 'yes' for r in rows)}, failed {len(fails)}")
for r in fails:
    print("FAIL", r)
blind_off = [r for r in rows if r[5] == "yes" and str(r[1]) != str(r[3]) and r[4] in ("exact", "equal as printed") and r[1] != ">=7"]
print(f"blind pass mismatches {len(blind_off)}")
for r in blind_off:
    print("BLIND", r[0], r[1], r[3])

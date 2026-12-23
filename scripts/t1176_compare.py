"""Set every number in T741's README and F834 against the replay. Usage: t1176_compare.py TREE"""
import json
from pathlib import Path
import re
import sys

tree = Path(sys.argv[1]).resolve()
work = Path(__file__).resolve().parents[1]
out = work / "results/t1176/replay"
repo, dl = Path.home() / "Source/voynich-research", Path.home() / "Source/voynich-log/dl"
sys.argv = ["", str(repo), str(dl / "bible"), str(tree / "scripts"), str(dl)]
sys.path.insert(0, str(tree / "scripts"))
import t741_edges as e
import t741_after as a

cells = json.loads((out / "observed.json").read_text())["cells"]
after = [[c.strip() for c in l.strip("|").split("|")] for l in (out / "after.md").read_text().splitlines()
         if l.startswith("|")]
gate = json.loads((out / "observed.json").read_text())["gate"]
rows = []


def check(where, logged, value, places):
    got = f"{value:.{places}f}"
    half = abs(float(logged) - value) <= .5 * 10**-places + 1e-12
    rows.append((where, logged, got, "yes" if float(got) == float(logged) else "rounding" if half else "NO"))


def final(*key):
    return next(r for r in after if r[:len(key)] == list(key))


for name, label, D, rv, pooled in (("ZL", "ZL", ("-.017", "-.047", ".014"), (".035", ".052"), (".043", ".028", ".059")),
                                   ("GC", "GC2a", ("-.006", "-.043", ".029"), ("-.004", ".002"),
                                    ("-.001", "-.018", ".018"))):
    pos = cells[f"{name} All"]["position"]
    for stat, logged in (("D", D), ("Pooled", pooled)):
        for key, x in zip(("point", "lo", "hi"), logged):
            check(f"{label} {stat} {key}", x, pos[stat][key], 3)
    for side, x in zip(("recto", "verso"), rv):
        check(f"{label} {side} excess", x, pos["sides"][side], 3)
for key, logged in (("ZL All", 20), ("GC All", 19), ("ZL B", 17), ("GC B", 18), ("ZL A", 11), ("GC A", 9)):
    check(f"gate {key} detected (of 20)", str(logged), gate[key]["found"], 0)
for name, label, last in (("ZL", "ZL", (".071", ".054", ".088")), ("GC", "GC2a", (".019", ".005", ".034"))):
    r = cells[f"{name} All"]["last"]["Pooled"]
    for key, x in zip(("point", "lo", "hi"), last):
        check(f"{label} last gap alone {key}", x, r[key], 3)
data = e.load(repo, dl)
for name, label, logged in (("ZL", "ZL", ("-.003", "-.022", ".016")), ("GC", "GC2a", ("-.020", "-.038", "-.000"))):
    short = a.without_last(data[name])
    values = e.intervals(e.totals(short, "pos", [p["marked"] for p in short]))[1]
    shown = final(name, "All", "174", {"ZL": "1664", "GC": "1686"}[name], "Pooled")[5:]
    assert [f"{v:+.4f}" for v in values] == shown
    for key, x, v in zip(("point", "lo", "hi"), logged, values):
        check(f"{label} without last gap, pooled {key}", x, v, 3)
for name, label, top, bottom, lo, hi, p, other in (("ZL", "ZL", ".95", "1.25", ".97", "1.54", ".044", "1.05"),
                                                   ("GC", "GC2a", ".99", "1.33", "1.04", "1.66", ".022", "1.10")):
    edge = cells[f"{name} All"]["edges"]
    check(f"{label} top lines ratio", top, edge["Top"]["ratio"], 2)
    for key, x in (("ratio", bottom), ("lo", lo), ("hi", hi), ("p", p)):
        check(f"{label} bottom lines {key}", x, edge["Bottom"][key], 3 if key == "p" else 2)
    check(f"{label} other final lines ratio", other, float(final(name, "other-final", "All")[5]), 2)

for name in e.READINGS:
    for side, pages in zip("rv", ("88", "86")):
        check(f"{name} {side} pages", pages, cells[f"{name} All"]["counts"][side][0], 0)
check("single-leaf pages", "174", len(data["ZL"]), 0)
check("ZL paragraph lines on kept pages (with a position or not)", "3643",
      sum(1 for r in e.iv.read(repo / "voynich_20261028/data/ZL3b-n.txt")[1]
          if r["ltype"].startswith("P") and e.ordinary(r["page"])), 0)
raw = [m[1] for m in (re.match(r"<(f\w+)\.\d+,[@+*=~&]?P", l)
                      for l in open(repo / "voynich_20261028/data/ZL3b-n.txt", encoding="utf-8")) if m]
left = [p for p in raw if not e.ordinary(p)]
check("excluded pages", "33", len(set(left)), 0)
check("excluded paragraph lines", "487", len(left), 0)
listed = (work / "results/t741/plan.md").read_text().split("3,643 paragraph lines")[0]
listed = listed.split("paragraph lines:")[1].split(".\n\nKept")[0].split()
check("excluded pages in plan's list and in the file", "33", len(set(listed) & set(left)), 0)
for name, label, total in (("ZL3b-n", "ZL", "2460"), ("GC2a-n", "GC2a", "2242")):
    path = repo / f"voynich_20261028/data/{name}.txt" if label == "ZL" else dl / f"ivtff/{name}.txt"
    loci = e.iv.read(path)[1]
    check(f"{label} comma total (T680)", total,
          sum(r["seps"].count(",") for r in loci if r["ltype"].startswith("P")), 0)
for name in e.READINGS:
    finals = a.final_keys(repo / "voynich_20261028/data/ZL3b-n.txt" if name == "ZL" else dl / "ivtff/GC2a-n.txt")
    bottom = [k for p in data[name] for k, (s, t) in zip(p["keys"], p["spans"]) if p["bottom"][s]]
    check(f"{name} page-bottom lines not paragraph-final", "0", sum(k not in finals for k in bottom), 0)

print("| Number | Logged | Replayed | Match |\n|---|---:|---:|---|")
for r in rows:
    print("| " + " | ".join(r) + " |")
bad = [r for r in rows if r[3] == "NO"]
print(f"\n{len(rows)} compared, {sum(r[3] == 'yes' for r in rows)} equal, "
      f"{sum(r[3] == 'rounding' for r in rows)} within rounding, {len(bad)} differ.")

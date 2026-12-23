"""T1280: compare the recount with T763's counts.csv and README table. Usage: t1280_checks.py WORK OUT RUN
WORK is the checkout (results/t763, tasks.csv, scripts); RUN holds core_counts.csv and frame_counts.csv. Standard library only."""
import csv, re, sys
from pathlib import Path

work, out, run = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
mine = {}
for f in ("core_counts.csv", "frame_counts.csv"):
    for r in csv.DictReader(open(run / f)):
        if f.startswith("core"):
            mine[(r["reading"], r["unit"], r["scope"])] = (int(r["shifted"]), int(r["union"]))
        else:
            fi, rest = r["cell"].split(" ", 1)
            mine[(r["reading"], fi, rest)] = (int(r["shifted"]), int(r["union"]))

CORE = {"first": "first", "last": "last", "adjacent-last": "adj-last", "page-adjacent": "adj-first", "after": "after-gap",
        "gap": "gap-pair", "head": "head-t328", "page": "page-opener"}


def lookup(reading, fid, scope, unit):
    if unit in CORE and fid not in ("F084", "F373", "F380", "F415", "F159", "F203", "F296"):
        return mine.get((reading, CORE[unit], scope))
    if fid == "F371":
        return mine.get((reading, "page-opener", scope))
    if fid == "F084":
        return mine.get((reading, "F084", f"{scope} {unit}"))
    if fid == "F159" and unit == "title":
        return mine.get((reading, "F159", f"{scope} title"))
    if fid == "F203":
        return mine.get((reading, "F203", f"{scope} second"))
    if fid == "F296":
        return mine.get((reading, "F296", f"{scope} {unit}"))
    if fid == "F373":
        m = re.match(r"section-(\w)-(first|last)", unit)
        return mine.get((reading, "F373", f"{scope} section-{m[1]} {m[2]}")) if m else None
    if fid == "F380":
        return mine.get((reading, "F380", f"{scope} {unit}"))
    if fid == "F415":
        m = re.match(r"(herb-1|herb-2|other-1)(-window)?$", unit)
        return mine.get((reading, "F415", f"All {m[1]}{m[2] or ''}")) if m else None
    return None


DECIDE = {("F084", "A", "marked-head"), ("F124", "A", "page-adjacent"), ("F159", "A", "title"), ("F203", "A", "second"),
          ("F296", "All", "catch"), ("F371", "A", "page"), ("F373", "A", "section-H-first"), ("F380", "All", "plant-page"),
          ("F415", "All", "herb-1")}
rows, claimed_over, status = [], {}, {}
cf = work / "results/t763/counts.csv"
for n, r in enumerate(csv.DictReader(open(cf)), start=2):
    loc = f"results/t763/counts.csv:{n}"
    cells = []
    for reading, col in (("ZL3b", "ZL3b"), ("IT2a", "IT2a")):
        s, t = (int(x.replace(",", "")) for x in r[col].split("/"))
        cells.append((reading, s, t, lookup(reading, r["id"], r["scope"], r["unit"])))
    if r["over_2"] == "1":
        claimed_over.setdefault(r["id"], set()).add(r["use"])
    for reading, s, t, m in cells:
        key = (r["id"], r["scope"], r["unit"])
        dec = "deciding" if key in DECIDE and reading == "ZL3b" else "comparison"
        if m is None:
            rows.append((r["id"], r["task"], r["use"], r["scope"], r["unit"], reading, f"{s}/{t}", "", "not rebuilt", "", loc))
        else:
            ok = m == (s, t)
            rows.append((r["id"], r["task"], r["use"], r["scope"], r["unit"], reading, f"{s}/{t}", f"{m[0]}/{m[1]}",
                         "match" if ok else "FAIL", dec, "" if ok else loc))
# README table, ZL3b, and F876
readme = [("Page opener", "page-opener", "All", 15, 196), ("Head A explicit", "head-explicit", "A", 16, 234), ("Head B explicit", "head-explicit", "B", 7, 475),
          ("Head pooled explicit", "head-explicit", "All", 23, 709), ("Head pooled T328", "head-t328", "All", 23, 712),
          ("Line opener", "first", "All", 29, 4023), ("Line end", "last", "All", 24, 4023), ("Word after gap", "after-gap", "All", 2, 733)]
for nm, u, sc, s, t in readme:
    m = mine[("ZL3b", u, sc)]
    rows.append(("README", "T763", "table", sc, nm, "ZL3b", f"{s}/{t}", f"{m[0]}/{m[1]}", "match" if m == (s, t) else "FAIL", "deciding",
                 "" if m == (s, t) else "results/t763/README.md:11"))
    m2 = mine[("IT2a", u, sc)]
    rows.append(("README", "T763", "table", sc, nm, "IT2a", f"0/{m2[1]}", f"{m2[0]}/{m2[1]}", "match" if m2[0] == 0 else "FAIL", "deciding",
                 "" if m2[0] == 0 else "results/t763/README.md:19"))
share = {u: mine[("ZL3b", u, "All")] for u in ("first", "last", "after-gap")}
for u, (s, t) in share.items():
    rows.append(("F876", "T763", "claim", "All", u + " below 2%", "ZL3b", "<2%", f"{s}/{t}={s / t:.2%}", "match" if s * 50 <= t else "FAIL", "comparison",
                 "" if s * 50 <= t else "results/t763/README.md:1"))
# importers
tasks = {r["id"]: r for r in csv.DictReader(open(work / "tasks.csv"))}
pat = re.compile(r"^\s*(?:import[^#\n]*\bt328_gap_junction\b|from\s+t328_gap_junction\s+import)", re.M)
imp = []
for p in sorted((work / "scripts").glob("*.py")):
    if p.name.startswith("t1280") or not pat.search(p.read_text(encoding="utf-8", errors="replace")):
        continue
    m = re.match(r"t(\d+)", p.name)
    t = tasks.get("T" + m[1].lstrip("0").zfill(3)) if m else None
    f = [int(x[1:]) for x in t["finding_ids"].split() if x.startswith("F")] if t else []
    imp.append((p.name, bool(f) and max(f) <= 852))
frozen = sum(1 for _, k in imp if k)
rows.append(("importers", "T763", "count", "", "direct T328 importers, tasks with findings up to F852", "tree", "114", str(frozen),
             "match" if frozen == 114 else "FAIL", "deciding", "" if frozen == 114 else "results/t763/README.md:48"))
rows.append(("importers", "T763", "count", "", "direct importers, whole current tree (information)", "tree", "", str(len(imp)), "info", "comparison", ""))
# findings over 2% on a direct input unit, from rebuilt cells
over_input = sorted({r[0] for r in rows if r[2] == "input" and r[5] == "ZL3b" and r[8] == "match" and r[6] != "" and
                     int(r[6].split("/")[0]) * 50 > int(r[6].split("/")[1].replace(",", ""))})
nine = ["F084", "F124", "F159", "F203", "F296", "F371", "F373", "F380", "F415"]
claimed_input = sorted(f for f, u in claimed_over.items() if "input" in u)
rows.append(("flag-set", "T763", "set", "", "findings over 2% on an input unit, rebuilt cells", "ZL3b", " ".join(nine), " ".join(over_input),
             "match" if over_input == nine else "FAIL", "deciding", "" if over_input == nine else "results/t763/counts.csv"))
rows.append(("flag-set", "T763", "set", "", "findings over 2% on an input unit, counts.csv tally (not independent)", "ZL3b", " ".join(nine),
             " ".join(claimed_input), "match" if claimed_input == nine else "FAIL", "comparison", ""))
more = sorted(set(claimed_over) - set(nine))
rows.append(("flag-set", "T763", "set", "", "other findings with any flag in counts.csv (claim: nine, tally only)", "ZL3b", "9", f"{len(more)}: {' '.join(more)}",
             "match" if len(more) == 9 else "FAIL", "comparison", "" if len(more) == 9 else "results/t763/counts.csv"))
with open(out / "checks.csv", "w", newline="") as fh:
    w = csv.writer(fh, lineterminator="\n")
    w.writerow(["finding", "task", "use", "scope", "unit", "reading", "claim", "recount", "result", "role", "failing_case"])
    w.writerows(rows)
from collections import Counter
c = Counter((r[8], r[9]) for r in rows)
for k, v in sorted(c.items()): print(k, v)
for r in rows:
    if r[8] == "FAIL": print("FAIL", r)

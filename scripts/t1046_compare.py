"""T1046: compare the recount's pairs.csv with T832's published distances.csv and excluded.csv.
Usage: t1046_compare.py T832_DIR PAIRS_CSV OUT_CSV"""
import csv, sys

d832, pairs, out = sys.argv[1:4]
name = {"IT": "IT2a", "GC": "GC2a"}
mine = {}
for r in csv.DictReader(open(pairs)):
    mine[name[r["reading"]], r["id"]] = r
theirs = {}
for r in csv.DictReader(open(f"{d832}/distances.csv")):
    theirs[r["reading"], f"{r['page']}.{r['number']}"] = r
exc = {}
for r in csv.DictReader(open(f"{d832}/excluded.csv")):
    exc[r["reading"], f"{r['page']}.{r['number']}"] = r["reason"]
rows = []
diffs = []
for k, t in sorted(theirs.items()):
    m = mine.get(k)
    if m is None or m["status"] != "eligible":
        diffs.append((k, "not eligible in recount"))
        continue
    nominal = f"{float(t['nominal']):.4f}"
    if nominal != m["nominal_dist"]:
        diffs.append((k, f"nominal {t['nominal']} vs {m['nominal_dist']}"))
    if t["nearest_numbers"] != k[1].split(".", 1)[1] or m["result"] != "match":
        diffs.append((k, f"nearest {t['nearest_numbers']} vs {m['nearest']} {m['result']}"))
    if t["candidates"] != m["page_candidates"]:
        diffs.append((k, f"candidates {t['candidates']} vs {m['page_candidates']}"))
    if t["flag"] != m["flag"]:
        diffs.append((k, f"flag {t['flag']} vs {m['flag']}"))
extra = [k for k, m in mine.items() if m["status"] == "eligible" and k not in theirs]
bad_exc = [k for k, m in mine.items() if m["status"] != "eligible" and exc.get(k) != m["status"]]
bad_exc += [k for k in exc if k not in mine or mine[k]["status"] != exc[k]]
with open(out, "w", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["check", "expected", "observed", "result", "case"])
    w.writerow(["T832 distance rows compared", len(theirs), len(theirs) - len([d for d in diffs if "not eligible" in d[1]]), "", ""])
    w.writerow(["rows with a different nominal distance, nearest set, candidate count or flag", 0, len(diffs),
                "pass" if not diffs else "FAIL", " ".join(f"{a[0]}:{a[1]}" for a, b in diffs[:5])])
    w.writerow(["eligible in recount, absent from T832 distances.csv", 0, len(extra), "pass" if not extra else "FAIL", " ".join(map(str, extra[:5]))])
    w.writerow(["status differs from T832 excluded.csv (missing/short/duplicate)", 0, len(set(bad_exc)),
                "pass" if not bad_exc else "FAIL", " ".join(map(str, sorted(set(bad_exc))[:5]))])
print(open(out).read())

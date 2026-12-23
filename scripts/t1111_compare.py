"""Compare the numbers written in the T808 README and F896 with the replayed CSV files."""
import csv
import io
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NEW = ROOT / "results/t1111/replay"


def read(name):
    with (NEW / name).open(newline="") as f:
        return list(csv.DictReader(f))


exposure = {(r["order"], r["findings"], r["frame"]): r for r in read("exposure.csv")}
ranges = {(r["findings"], r["frame"], r["model"]): r for r in read("ranges.csv")}
flags, examples, orders, sources = (read(n + ".csv") for n in ("flags", "examples", "orders", "sources"))
NAMED = ("S062", "S036")
rows = []


def add(source, item, logged, replayed):
    rows.append((source, item, str(logged), str(replayed), "yes" if str(logged) == str(replayed) else "NO"))


def count(order, ids, frame):
    r = exposure[order, ids, frame]
    return f"{r['changed']}/{r['original']}"


def both(source, item, ids, frame, t14, t15=None):
    add(source, item + " Table14", t14, count("S062", ids, frame))
    add(source, item + " Table15", t15 or t14, count("S036", ids, frame))


both("README, F896", "F296 next page", "296", "next readable", "10/225")
both("README, F896", "F296 quire joins", "296", "quire transition", "2/17")
both("README, F896", "F743 facing ZL3b", "743", "ZL3b facing", "8/81")
both("README", "F743 facing IT2a", "743", "IT2a facing", "8/81")
both("README", "F743 facing GC2a", "743", "GC2a facing", "8/81")
for reading in ("ZL3b", "IT2a", "GC2a"):
    both("README, F896", "F743 same leaf " + reading, "743", reading + " turned", "0/86")
both("README, F896", "F198", "198", "turn B", "9/68")
both("README, F896", "F199", "199", "opening B", "8/23")
both("README, F896", "F270", "270", "B lag 1", "10/81")
both("README", "F294 F303 F305 F706", "294 303 305 706", "partner", "4/30")
for reading in ("ZL3b", "IT2a"):
    both("README, F896", "F690 " + reading, "690", reading + " eligible gaps", "9/15", "8/15")
both("README", "F877 ZL", "877", "ZL3b same page lag 1", "0/251")
both("README", "F877 IT", "877", "IT2a same page lag 1", "0/282")
both("README, F896", "F879", "879", "eligible sheets", "4/26")
both("README", "F893 ZL", "893", "ZL3b B slots", "0/9425")
both("README", "F893 IT", "893", "IT2a B slots", "0/9373")

# invariants over every order, not only the named ones
for ids in ("877", "893"):
    worst = max(int(r["changed"]) for (_, i, _), r in exposure.items() if i == ids)
    add("F896", f"F{ids} most units changed in any of 240 orders", 0, worst)

listed = "198 199 204 270 271 276 284 292 294 295 296 303 305 358 400 690 706 743 879"
physical = {r["finding"]: r for r in flags if r["scope"] == "physical"}
for column in ("Table14", "Table15"):
    got = " ".join(sorted((f[1:] for f, r in physical.items() if r[column] == "1"), key=int))
    add("README, F896", "19 findings over 5% under " + column, listed, got)
add("README, F896", "nesting-only additions", "F301 F302", " ".join(sorted(
    f for f, r in physical.items() if int(r["nested"]) and not int(r["Table14"]) | int(r["Table15"]))))


def units(order, frame, change):
    return " ".join(sorted(r["unit"] for r in examples
                           if (r["order"], r["frame"], r["change"]) == (order, frame, change)))


for order in NAMED:
    add("README", f"F296 quire joins lost {order}", "f73v f75r f84v f85r1", units(order, "quire transition", "lost"))
    add("README, F896", f"sheets dropped {order}", "M 1 M 2 M 3 M 4",
        " ".join(f"M {u.split()[1]}" for u in units(order, "eligible sheets", "lost").replace(" M", ",M").split(",")))
    for item, key, logged in (("old facing pairs leaving", "lost", 8), ("facing pairs entering", "new", 8),
                              ("entrants under the literal filter", None, 4)):
        r = exposure[order, "743", "ZL3b facing" if key else "ZL3b increasing"]
        add("README", f"{item} {order}", logged, r[key or "new"])

for tag, logged_unavailable, logged_max, original in (("nest leaves", 12, 12, 45), ("nest faces", 48, 48, 174)):
    s, n = ranges["301 302 305", tag, "S"], ranges["301 302 305", tag, "N"]
    add("README", f"{tag} without depth, sequential", f"{logged_unavailable}/{original}",
        f"{s['unavailable']}/{s['original']}")
    add("README", f"{tag} most changed, nesting", f"{logged_max}/{original}", f"{n['max']}/{n['original']}")
r = ranges["879", "bin only", "N"]
add("README", "F879 bin, most changed, nesting", "4/26", f"{r['max']}/{r['original']}")
add("README", "most eligible sheets lost under nesting", 1, ranges["879", "eligible sheets", "N"]["max"])

study = [r for r in sources if r["study"] == "S90"]
herb = {k: {r["members"] for r in study if r["line"] and r["label"] == k} for k in ("sheet", "bound")}
for item, logged, got in (("partner-leaf pairs", 26, len(herb["sheet"])), ("consecutive herbal pairs", 44, len(herb["bound"])),
                          ("shared pairs", 6, len(herb["sheet"] & herb["bound"])),
                          ("distinct pairs", 64, len(herb["sheet"] | herb["bound"]))):
    add("README", "S90 " + item, logged, got)
add("README", "contacts matched", 100, sum(r["path"].endswith("contacts.csv") for r in sources))
for kind, logged in (("S", 120), ("N", 24)):
    add("README", f"orders where f78v faces f81r, {kind}", logged,
        sum(int(r["pipe_facing"]) for r in orders if r["order"].startswith(kind)))
add("F896", "orders expanded", 240, len(orders))

out = io.StringIO()
w = csv.writer(out, lineterminator="\n")
w.writerow("source item logged replayed match".split())
w.writerows(rows)
(ROOT / "results/t1111/compare.csv").write_text(out.getvalue())
bad = [r for r in rows if r[-1] == "NO"]
print(len(rows), "compared,", len(bad), "differ", *bad, sep=" ")
sys.exit(bool(bad))

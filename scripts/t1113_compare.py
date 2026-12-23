"""T1113. Compare the replay of T819 with its committed results. Usage: t1113_compare.py

Writes compare.csv.gz (every JSON value side by side), files.csv (every file) and quoted.md (every
number T819 and findings.csv quote, against the value recomputed from the replay) into results/t1113.
"""
import csv
import filecmp
import gzip
import io
import json
import re
from collections import Counter
from math import comb, sqrt
from pathlib import Path

root = Path(__file__).resolve().parents[1]
old, new, out = root / "results/t819", root / "results/t1113/replay", root / "results/t1113"
TASKS = ("t653", "t765", "t661", "t679")
SEEDS = ["", *[f"_seed{s}" for s in range(8191, 8200)]]


def leaves(value, path=""):
    if isinstance(value, dict):
        for k, v in value.items():
            if k != "seconds":
                yield from leaves(v, f"{path}.{k}" if path else k)
    elif isinstance(value, list):
        for i, v in enumerate(value):
            yield from leaves(v, f"{path}[{i}]")
    else:
        yield path, value


def log_text(path):
    return re.sub(r"(?m)^wrote .*/", "wrote ", path.read_text())


def load(name):
    return json.loads((new / "runs" / f"{name}.json").read_text())


# every file
files, values, lists, total, differ = [], [], {}, 0, 0
names = sorted({p.name for d in (old, new) for p in (d / "runs").glob("*.json")})
for name in names:
    a, b = old / "runs" / name, new / "runs" / name
    if not (a.exists() and b.exists()):
        files.append((name, "json", "MISSING"))
        continue
    x, y = (dict(leaves(json.loads(p.read_text()))) for p in (a, b))
    bad = 0
    for key in dict.fromkeys([*x, *y]):
        equal = key in x and key in y and x[key] == y[key]
        bad += not equal
        list_key = re.sub(r"\[\d+\]$", "", key)
        if not equal or list_key == key:
            values.append((name, key, x.get(key), y.get(key), "yes" if equal else "NO"))
        else:
            lists.setdefault((name, list_key), []).append(x[key])
    total, differ = total + len(x.keys() | y.keys()), differ + bad
    files.append((name, "json", "equal" if not bad else f"{bad} values DIFFER"))
logs = sorted({p.name for d in (old, new) for p in (d / "runs").glob("t[0-9]*.log")})
for name in logs:
    a, b = old / "runs" / name, new / "runs" / name
    if a.exists() and b.exists():
        files.append((name, "log", "equal" if log_text(a) == log_text(b) else "DIFFERS"))
    else:
        files.append((name, "log", "only in replay" if b.exists() else "MISSING"))
exits = [Counter(x for x in (d / "runs/exits.txt").read_text().split("\n") if " exit " in x and x.startswith("t"))
         for d in (old, new)]
lost, extra = exits[0] - exits[1], exits[1] - exits[0]
files.append(("exits.txt", "exit lines, any order",
              "; ".join([f"missing {x}" for x in lost] + [f"only in replay {x}" for x in extra]) or "equal"))
files.append(("t819.csv", "cmp", None))

with io.StringIO() as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["file", "value", "t819", "replay", "equal"])
    w.writerows(values)
    for (name, key), v in lists.items():
        joined = " ".join(map(str, v))
        w.writerow([name, f"{key}[0..{len(v) - 1}]", joined, joined, "yes"])
    (out / "compare.csv.gz").write_bytes(gzip.compress(f.getvalue().encode(), 9, mtime=0))

# the report's table: rows with no fixed-seed repeats in the replay would differ
a, b = old / "t819.csv", new / "t819.csv"
files[-1] = ("t819.csv", "cmp", "identical" if filecmp.cmp(a, b, shallow=False) else "DIFFERS")
with open(out / "files.csv", "w", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["file", "compare", "result"])
    w.writerows(files)
tables = [list(csv.DictReader(open(p))) for p in (a, b)]
cells = [(i, k) for i, row in enumerate(tables[0]) for k in row]
cell_differ = sum(tables[0][i][k] != tables[1][i][k] for i, k in cells) + abs(len(tables[0]) - len(tables[1])) * len(tables[0][0])

# fixed runs against the producers' stored results
producers = []
for task in ("t653", "t661"):
    stored = (root / f"results/{task}/tables.md").read_text().split("\n")
    run = log_text(new / "runs" / f"{task}_fixed.log").split("\n")
    pattern = r"^\| (None|Opening|Any) \|" if task == "t653" else r"^\| (ZL3b|IT2a|GC2a) \|.*\| (pass|untestable) \|$"
    want = [x for x in run if re.match(pattern, x)]
    have = [x for x in stored if re.match(pattern, x)]
    producers.append((f"{task.upper()} tables.md control rows", len(have), sum(x not in want for x in have) + abs(len(have) - len(want))))


def trials(text):
    keep, rows = False, []
    for line in text.split("\n"):
        if line.startswith("## "):
            keep = line.endswith("control trials")
        elif keep and re.match(r"^\| \d", line) or line.startswith("Formula calls"):
            rows.append(line)
    return rows


have = trials((root / "results/t679/tables.md").read_text())
want = trials(log_text(new / "runs/t679_fixed.log"))
producers.append(("T679 tables.md control trials and call counts", len(have),
                  sum(x != y for x, y in zip(have, want)) + abs(len(have) - len(want))))
fixed765 = load("t765_fixed")["readings"]
for reading in ("ZL3b", "IT2a"):
    stored = dict(leaves(json.loads((root / f"results/t765/gate_{reading}.json").read_text())))
    run = dict(leaves(fixed765[reading]))
    producers.append((f"T765 gate_{reading}.json values", len(stored), sum(run.get(k, "absent") != v for k, v in stored.items())))

# quoted numbers
table = {(r["finding"], r["reading"], r["part"]): r for r in tables[1]}
quoted = []


def add(what, where, said, got):
    quoted.append((what, where, str(said), str(got)))


README, F921 = "README result table", "README 200-draw table"
result = {("F732", "ZL3b", "opening"): (20, 20, 20, 0), ("F732", "ZL3b", "any"): (20, 20, 20, 20),
          ("F757", "ZL3b", ""): (20, 20, 10, 8), ("F757", "IT2a", ""): (20, 20, 13, 4), ("F757", "GC2a", ""): (20, 20, 5, 9),
          ("F763", "ZL3b", ""): (20, 20, 20, 0), ("F763", "IT2a", ""): (20, 20, 20, 0), ("F763", "GC2a", ""): (20, 20, 20, 0),
          ("F857", "ZL3b", "A"): (20, 15, 18, 2), ("F857", "ZL3b", "B"): (19, 19, 19, 5),
          ("F857", "IT2a", "A"): (19, 19, 19, 6), ("F857", "IT2a", "B"): (19, 19, 16, 4)}
for key, said in result.items():
    r = table[key]
    where = README + (", F921" if key[0] != "F732" or key[2] == "opening" else "")
    for what, s, column in zip(("fixed, producer seed", "fixed, seed 819", "binomial", "weak"), said,
                               ("fixed_rerun", "fixed819", "binomial", "weak30")):
        add(f"{' '.join(filter(None, key))} {what}", where, s, r[column])
    met = {"F757": "no"}.get(key[0], "beside" if key[1] == "IT2a" and key[0] == "F857" else "yes")
    add(f"{' '.join(filter(None, key))} bar met", README, met, r["bar_met"])

pooled = {("F732", "ZL3b", "opening"): (199, "99.5", 200, None), ("F757", "ZL3b", ""): (117, "58.5", 200, 190),
          ("F757", "IT2a", ""): (93, "46.5", 200, 189), ("F757", "GC2a", ""): (88, "44.0", 200, 182),
          ("F763", "ZL3b", ""): (200, "100.0", 200, None), ("F763", "IT2a", ""): (200, "100.0", 200, None),
          ("F763", "GC2a", ""): (200, "100.0", 200, None), ("F857", "ZL3b", "A"): (173, "86.5", 174, None),
          ("F857", "ZL3b", "B"): (183, "91.5", 191, None), ("F857", "IT2a", "A"): (180, "90.0", 180, None),
          ("F857", "IT2a", "B"): (168, "84.0", 191, None)}
for key, (hits, percent, fixed, capped) in pooled.items():
    r, label = table[key], " ".join(filter(None, key))
    add(f"{label} binomial hits of 200", F921, f"{hits}/200", f"{r['explore_hits']}/{r['explore_draws']}")
    add(f"{label} binomial rate %", F921 + ", F921", percent, f"{100 * float(r['explore_rate']):.1f}")
    add(f"{label} fixed hits of 200", F921, f"{fixed}/200", f"{r['fixed819_hits']}/{r['fixed819_draws']}")
    if capped:
        add(f"{label} capped hits of 200", F921, f"{capped}/200", f"{r['capped_hits']}/{r['capped_draws']}")
        add(f"{label} capped rate %", F921, f"{capped / 2:.1f}", f"{100 * int(r['capped_hits']) / int(r['capped_draws']):.1f}")

add("F732 exact per-draw rate %", "README", "99.85", f"{100 * float(table[('F732', 'ZL3b', 'opening')]['exact_rate']):.2f}")
binomial = load("t653_binomial")
n, plant = binomial["universe"]["opening"], binomial["asked"]["opening"]
p = plant / n
sd = sqrt(n * p * (1 - p))
need = -(-4 * n // 100)
add("F732 eligible openings", "README", "3,939", f"{n:,}")
add("F732 planted openings", "README", 197, plant)
add("F732 binomial SD", "README", "13.7", f"{sd:.1f}")
add("F732 count the bar needs", "README", 158, need)
add("F732 SDs below the mean", "README", "2.9", f"{(plant - need) / sd:.1f}")
exact = float(table[("F732", "ZL3b", "opening")]["exact_rate"])
add("F732 chance of 20 of 20, %", "README (about 97)", "97", f"{100 * exact ** 20:.0f}")

fixed661 = load("t661_fixed819")["readings"]
for name, target, ceiling, gap in (("ZL3b", 128, 131, 3), ("IT2a", 126, 127, 1), ("GC2a", 124, 124, 0)):
    r = table[("F757", name, "")]
    add(f"F757 {name} fixed target", "README", target, r["target"])
    add(f"F757 {name} ceiling", "README", ceiling, r["ceiling"])
    add(f"F757 {name} target under ceiling", "README, F921", gap, int(r["ceiling"]) - int(r["target"]))
    row = next(x for x in fixed661[name]["rows"] if x[-1] == "pass")
    add(f"F757 {name} target less the untouched mean", "README (mean + 26)", 26, round(float(row[5])))

above, goal_sd = {}, {}
for name in ("ZL3b", "IT2a", "GC2a"):
    plants = [x for s in SEEDS for x in load(f"t661_binomial{s}")["readings"][name]["plants"]]
    above[name] = 100 * sum("miss" in x for x in plants) / len(plants)
    mean = sum(x["goal"] for x in plants) / len(plants)
    goal_sd[name] = sqrt(sum((x["goal"] - mean) ** 2 for x in plants) / (len(plants) - 1))
add("F757 binomial goals above the ceiling, % (ZL3b / IT2a / GC2a)", "README (30 to 70)", "within 30 to 70",
    ("within 30 to 70" if 29.5 <= min(above.values()) and max(above.values()) <= 70.5 else "outside") +
    " (" + " / ".join(f"{v:.1f}" for v in above.values()) + ")")
add("F757 binomial goal SD (ZL3b / IT2a / GC2a)", "README (about 11)", "about 11",
    ("about 11" if all(abs(v - 11) < 1 for v in goal_sd.values()) else "other") +
    " (" + " / ".join(f"{v:.1f}" for v in goal_sd.values()) + ")")

counts = load("t679_binomial")["readings"]["ZL3b"]
add("F763 ZL3b later edges", "README", 624, counts["edges"])
add("F763 ZL3b planted edges", "README", 374, counts["asked"])
q = counts["asked"] / counts["edges"]
add("F763 binomial SD", "README (about 12)", 12, round(sqrt(counts["edges"] * q * (1 - q))))
add("F763 formula calls on planted, all readings and binomial seeds", "README (every plant)", "600/600",
    f"{sum(r['planted'] for s in SEEDS for r in load(f't679_binomial{s}')['readings'].values())}/600")

fixed = load("t765_fixed")["readings"]
spread = []
for reading, sections in (("ZL3b", ("40.5", "56.0")), ("IT2a", ("39.7", "55.0"))):
    for section, said in zip("AB", sections):
        v = fixed[reading][section]
        add(f"F857 {reading} {section} mean accepted swaps", "README", said, f"{v['mean_swaps']:.1f}")
        add(f"F857 {reading} {section} swap loop equals Test.plant", "README, F921", True, v["reimplementation_matches"])
        spread.append(100 * sqrt((1 - v["mean_swaps"] / v["movable"]) / v["mean_swaps"]))
add("F857 binomial SD of the swap count, % of swaps", "README (13 to 16)", "13 to 16", f"{min(spread):.0f} to {max(spread):.0f}")
add("F857 ZL3b correlation the gate needs", "README", "+.029 +.029",
    " ".join(f"{fixed['ZL3b'][s]['needed']:+.3f}".replace("0.", ".") for s in "AB"))
for section, said in (("A", 88), ("B", 98)):
    r = float(table[("F857", "ZL3b", section)]["explore_rate"])
    add(f"F857 ZL3b {section} chance of 16 or more in 20, %", "README", said,
        round(100 * sum(comb(20, k) * r ** k * (1 - r) ** (20 - k) for k in range(16, 21))))

for task, said in (("t661", ["0", "0", "0"]), ("t679", ["0", "0", "0"])):
    got = [table[({"t661": "F757", "t679": "F763"}[task], n, "")]["binomial_false"] for n in ("ZL3b", "IT2a", "GC2a")]
    add(f"{task.upper()} binomial false alarms", "README", " ".join(said), " ".join(got))
got = [int(table[("F857", r, s)]["binomial_false"]) for r in ("ZL3b", "IT2a") for s in "AB"]
add("T765 binomial false alarms, range", "README", "0 to 2", f"{min(got)} to {max(got)}")

rates = [100 * float(table[k]["explore_rate"]) for k in pooled if k[0] == "F857"]
fixed_rates = [int(table[k]["fixed819_hits"]) / 2 for k in pooled if k[0] == "F857"]
add("F857 binomial rate range %", "F921", "84 to 91.5", f"{min(rates):g} to {max(rates):g}")
add("F857 binomial rate range %, rounded", "F857 row caveat", "84 to 92", f"{round(min(rates))} to {round(max(rates))}")
add("F857 fixed rate range %", "F921", "87 to 95.5", f"{min(fixed_rates):g} to {max(fixed_rates):g}")
for label, finding, said in (("F732", "F732", "backed"), ("F757", "F757", "flag"), ("F763", "F763", "backed"), ("F857", "F857", "backed")):
    add(f"{label} call", "README, F921", said, " ".join(sorted({r["call"] for r in tables[1] if r["finding"] == finding})))

lines = ["| Quantity | Quoted in | T819 | Replay | Same |", "|---|---|---:|---:|---|"]
same = lambda s, g: g == s or g.startswith(s + " (")
lines += [f"| {w} | {s} | {a} | {b} | {'yes' if same(a, b) else 'NO'} |" for w, s, a, b in quoted]
(out / "quoted.md").write_text("\n".join(lines) + "\n")

print(f"json files: {len(names)}, values compared {total}, differ {differ}")
kinds = Counter(r for _, k, r in files if k == "log")
print(f"logs: {len(logs)}, " + ", ".join(f"{r} {n}" for r, n in kinds.items()))
for f in files[-2:]:
    print(f"{f[0]} ({f[1]}): {f[2]}")
print(f"t819.csv cells: {len(cells)} compared, {cell_differ} differ")
for what, count, bad in producers:
    print(f"producer {what}: {count} compared, {bad} differ")
bad = [(w, a, b) for w, _, a, b in quoted if not same(a, b)]
print(f"quoted numbers: {len(quoted)} compared, {len(bad)} differ")
for w, a, b in bad:
    print("DIFF", w, "|", a, "|", b)

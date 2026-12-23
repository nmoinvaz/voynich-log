"""T1545: compare every number in F290 and results/t288.md with the recount, under the frozen tolerances.
Usage: t1545_check.py REPO_LOG (writes results/t1545/checks.csv and hashseeds.csv)"""
import ast, csv, json, math, re, statistics, sys
from pathlib import Path

root = Path(sys.argv[1]); out = root / "results/t1545"
md = (root / "results/t288.md").read_text().splitlines()
runs = {k: json.loads((out / f"run_h{k}.json").read_text()) for k in "01234"}
R = runs["0"]
SEPS = [24 * 2 ** j for j in range(9)]
COLS = ["style", "share", "gm glyph", "gm start", "gm end", "gm word"] + [f"D({s})" for s in SEPS] + ["rise"]


def cells(d):
    return [d["style"], 100 * d["share"], *d["gm"], *[d["cv"][str(s)] for s in SEPS], d["rise"]]


def parse_row(line):
    f = [x.strip() for x in line.strip().strip("|").split("|")]
    return f[0], [f[1], f[2].rstrip("%"), *[x.strip() for x in f[3].split("/")], *f[4:13], f[13]]


table, notes, lineno = {}, {}, {}
for i, line in enumerate(md, 1):
    if line.startswith("| ") and not line.startswith("| Text"):
        name, v = parse_row(line); table[name] = v; lineno[name] = i
    m = re.match(r"<!-- (.+?): S79 misses (\d+) (\[.*?\]), drift misses (\[.*?\]) -->", line)
    if m:
        notes[m[1]] = (int(m[2]), ast.literal_eval(m[3]), ast.literal_eval(m[4]), i)
    if line.startswith("Best settings:"):
        best_md, best_line = json.loads(line.split(":", 1)[1]), i
    if line.startswith("- Search:"):
        search_line = i
    if line.startswith("- Test seeds"):
        test_line, test_text = i, line
    if line.startswith("- Verdict:"):
        verdict_line, verdict_md = i, line.split(":", 1)[1].strip()

tests = [parse_row(md[lineno[f"test seed {s}"] - 1])[1] for s in (21, 22, 23)]
SE_a = [statistics.stdev(float(t[j]) for t in tests) for j in range(len(COLS))]
SE_b = [statistics.stdev(cells(t)[j] for t in R["tests"]) for j in range(len(COLS))]
miss_a = [notes.get(f"test seed {s}", (None,))[0] for s in (21, 22, 23)]
checks = []


def add(name, a, b, tol, deciding, ok):
    checks.append([name, a, b, tol, "yes" if deciding else "no", "pass" if ok else "fail"])


def exact(name, a, b, deciding=False):
    add(name, a, b, "exact", deciding, str(a) == str(b))


def draw(name, printed, mine, sa, sb, deciding=False):
    digits = len(printed.split(".")[1]) if "." in printed else 0
    tol = 4 * math.sqrt(sa * sa + sb * sb) + 0.5 * 10 ** -digits
    add(name, printed, f"{mine:.{digits + 2}f}", f"{tol:.4f}", deciding, abs(float(printed) - mine) <= tol)


def count(name, a, b, deciding=False, n=3):
    pa, pb = a / n, b / n
    if a in (0, n) or b in (0, n):
        p = (a + b + 1) / (2 * n + 2); se = math.sqrt(p * (1 - p) / n); sa = sb = se
    else:
        sa, sb = math.sqrt(pa * (1 - pa) / n), math.sqrt(pb * (1 - pb) / n)
    tol = n * 4 * math.sqrt(sa * sa + sb * sb) + 0.5
    add(name, a, b, f"{tol:.4f}", deciding, abs(a - b) <= tol)


for j, col in enumerate(COLS):
    printed = table["Voynich B"][j]
    digits = len(printed.split(".")[1]) if "." in printed else 0
    exact(f"Voynich B {col} (t288.md:{lineno['Voynich B']})", printed,
          f"{cells(R['voynich'])[j]:{'+' if col == 'rise' else ''}.{digits}f}")

# the report prints seeds' miss counts in the summary line only
per_seed = [int(x) for x in re.search(r"S79 misses ([\d, ]+) \(", test_text)[1].split(",")]
SE_miss_a = statistics.stdev(per_seed)
SE_miss_b = statistics.stdev(len(t["missed"]) for t in R["tests"])
for d in R["trials"] + R["tests"]:
    name = d["name"]; test = name.startswith("test")
    for j, col in enumerate(COLS):
        draw(f"{name} {col} (t288.md:{lineno[name]})", table[name][j], cells(d)[j], SE_a[j], SE_b[j],
             test and col in ("style", "rise"))
    if name in notes:
        n, missed, drift, ln = notes[name]
        draw(f"{name} S79 misses (t288.md:{ln})", str(n), len(d["missed"]), SE_miss_a, SE_miss_b)
        exact(f"{name} missed measures (t288.md:{ln})", " ".join(missed), " ".join(d["missed"]))
        exact(f"{name} drift misses (t288.md:{ln})", " ".join(drift), " ".join(d["drift"]))

for s, n, d in zip((21, 22, 23), per_seed, R["tests"]):
    draw(f"test seed {s} S79 misses (t288.md:{test_line})", str(n), len(d["missed"]), SE_miss_a, SE_miss_b, True)
mean = statistics.mean(len(d["missed"]) for d in R["tests"])
draw(f"mean S79 misses (t288.md:{test_line})", "8.0", mean, SE_miss_a / math.sqrt(3), SE_miss_b / math.sqrt(3))

for k, v in best_md.items():
    exact(f"best setting {k} (t288.md:{best_line})", v, R["best_settings"][k], True)
best = R["trials"][R["best_trial"]]
exact(f"search best trial S79 misses (t288.md:{search_line})", 7, len(best["missed"]))
exact(f"search best trial missed measures (t288.md:{search_line})",
      "repetition_immediate_rapport debut_de_ligne_bits fin_de_ligne_bits types_par_mot part_mots_uniques mots_existants formes_existantes",
      " ".join(best["missed"]))
exact(f"search best trial drift misses (t288.md:{search_line})", "-", " ".join(best["drift"]) or "-")

union = sorted({k for d in R["tests"] for k in d["missed"]})
exact(f"union of missed measures (t288.md:{test_line})",
      re.search(r"mean 8.0; (.*?)\)", test_text)[1].replace(",", ""), " ".join(union))
for k in ("mots_existants", "formes_existantes", "debut_de_ligne_bits", "fin_de_ligne_bits"):
    exact(f"{k} among test misses (t288.md:{test_line})", "yes", "yes" if k in union else "no", True)

bars = {k: sum(k not in d["drift"] for d in R["tests"]) for k in ("page style", "rise", "curve")}
for k, a in zip(bars, (3, 2, 2)):
    count(f"seeds holding {k} (t288.md:{test_line})", a, bars[k], True)
    exact(f"{k} bar holds in >= 2 seeds (t288.md:{test_line})", "yes", "yes" if bars[k] >= 2 else "no", True)

holds = all(v >= 2 for v in bars.values())
call = "supported" if holds and mean <= 2 else "partial" if holds and mean < 5.0 else "not supported"
exact(f"call (t288.md:{verdict_line})", verdict_md, call, True)
exact("measures counted by S79 (F290)", 13, len(json.loads(
    (Path.home() / "Source/voynich-research/research/2026-12-19-fabrication/INTERVALLES2.json").read_text())["B"]))

styles = [d["style"] for d in R["tests"]]
draw("F290 lowest test style", "4.6", min(styles), SE_a[0], SE_b[0])
draw("F290 highest test style", "6.2", max(styles), SE_a[0], SE_b[0])
for s, a, b, d in zip((21, 22, 23), ("4.57", "4.70", "6.22"), ("+0.13", "+0.26", "+0.32"), R["tests"]):
    draw(f"F290 test seed {s} style", a, d["style"], SE_a[0], SE_b[0])
    draw(f"F290 test seed {s} rise", b, d["rise"], SE_a[-1], SE_b[-1])
    draw(f"F290 test seed {s} S79 misses", "8", len(d["missed"]), SE_miss_a, SE_miss_b)
count("F290 seeds holding rise", 2, bars["rise"])
count("F290 seeds holding curve", 2, bars["curve"])
t287 = (root / "results/t287.md").read_text()
exact("F290 T287 misses, quoted from t287.md", 5, round(float(re.search(r"S79 misses 5, 5, 5 \(mean ([\d.]+)", t287)[1])))

with open(out / "checks.csv", "w", newline="") as f:
    w = csv.writer(f, lineterminator="\n"); w.writerow(["name", "T288", "recount", "tolerance", "deciding", "pass"]); w.writerows(checks)


def summary(run):
    t = run["tests"]
    q = {"best trial": run["best_trial"]}
    for s, d in zip((21, 22, 23), t):
        q[f"seed {s} style"] = round(d["style"], 4); q[f"seed {s} rise"] = round(d["rise"], 4)
        q[f"seed {s} S79 misses"] = len(d["missed"]); q[f"seed {s} word order"] = d["measures"]["sens_ordre_des_mots_ecart"]
    for k in ("page style", "rise", "curve"):
        q[f"seeds holding {k}"] = sum(k not in d["drift"] for d in t)
    q["trials with a different miss count from hash seed 0"] = sum(
        len(a["missed"]) != len(b["missed"]) for a, b in zip(run["trials"], R["trials"]))
    return q


with open(out / "hashseeds.csv", "w", newline="") as f:
    w = csv.writer(f, lineterminator="\n"); S = {k: summary(v) for k, v in runs.items()}
    w.writerow(["name", *[f"hash seed {k}" for k in S]])
    for name in S["0"]:
        w.writerow([name, *[S[k][name] for k in S]])
dec = [c for c in checks if c[4] == "yes"]
print(len(checks), "checks,", len(dec), "deciding,", sum(c[5] == "fail" for c in checks), "failed,", sum(c[5] == "fail" for c in dec), "deciding failed")
for c in checks:
    if c[5] == "fail":
        print(c)

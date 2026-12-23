"""T1543: compare results/t286.md with a recount. Usage: t1543_check.py T286_MD COUNTS_DIR OUT_CSV"""
import csv, json, math, statistics, sys
from pathlib import Path

SEPS = [24 * 2 ** j for j in range(9)]
GM = ("glyph", "start", "end", "word")
F288_NAMES = ("debut_de_ligne_bits", "fin_de_ligne_bits", "repetition_immediate_rapport", "longueur_moyenne", "types_par_mot", "formes_existantes")

report = Path(sys.argv[1]).read_text().splitlines(); d = Path(sys.argv[2])
C = json.loads((d / "counts.json").read_text())
H = {h: json.loads((d / f"measures_hash{h}.json").read_text()) for h in range(5)}


def printed(line):
    c = [x.strip() for x in line.strip("|").split("|")]
    v = {"style": (float(c[1]), .005), "share": (float(c[2].rstrip("%")) / 100, .005)}
    v.update({f"median {k}": (float(x), .05) for k, x in zip(GM, c[3].split("/"))})
    v.update({f"D({s})": (float(x), .005) for s, x in zip(SEPS, c[4:13])}); v["rise"] = (float(c[13]), .005)
    return c[0], v


T = dict(printed(x) for x in report if x.startswith("| ") and not x.startswith("| Text"))


def mine(cell):
    v = {"style": cell["style"], "share": cell["share"], "rise": cell["rise"], **{f"median {k}": x for k, x in zip(GM, cell["gm"])}}
    v.update({f"D({s})": cell["cv"][str(s)] for s in SEPS})
    return v


summary = {x.split(":")[0].lstrip("- "): x for x in report if x.startswith("- ")}
test_names = [k for k in T if k.startswith("test seed")]
assert len(test_names) == 3 and len(T) == 18
seeds = ("12", "13", "14")
target = [T[k] for k in test_names]; own = [mine(C["test"][g]) for g in seeds]
tail = summary["Test seeds"].split("S79 misses ")[1]
target_misses = [int(x) for x in tail.split(" (")[0].split(", ")]
target_names = tail.split("(")[1].rstrip(")").split(", ")
own_misses = [len(C["test"][g]["misses"]) for g in seeds]
rows = []


def line_of(start):
    return f"results/t286.md:{next(i for i, x in enumerate(report, 1) if x.startswith(start))}"


def source(name):
    row = name.split(": ")[0]
    if row in T: return line_of(f"| {row} |")
    if "control" in row or "recover" in row: return line_of("- Controls")
    if row.startswith("fit"): return line_of("- Fit")
    return line_of("- Test seeds")


def add(name, t, r, tol, ok, decides):
    rows.append((name, t, r, tol, "yes" if ok else "no", "yes" if decides else "no", source(name)))


def near(name, t, r, se_t, se_o, half, decides):
    tol = 4 * math.hypot(se_t, se_o) + half
    add(name, f"{t:.4g}", f"{r:.4g}", f"{tol:.4g}", abs(t - r) <= tol + 1e-9, decides)


def sd(key):
    return statistics.stdev([x[key][0] for x in target]), statistics.stdev([x[key] for x in own])


for name, label in (("Voynich B (ZL, S79 loader)", "voynich"), ("Voynich B, page order shuffled", "shuffled")):
    r = mine(C[label])
    for k, (t, half) in T[name].items():
        add(f"{name}: {k}", f"{t:.4g}", f"{r[k]:.4g}", f"{half:g}", abs(t - r[k]) <= half + 1e-9, label == "voynich" and not k.startswith(("median", "share")))

single = {"planted target L 60, v 0.8, seed 99": mine(C["planted"]), **{f"seed 11, {k}": mine(c) for k, c in C["cells"].items()}}
for name, r in single.items():
    for k, (t, half) in T[name].items():
        near(f"{name}: {k}", t, r[k], *sd(k), half, False)

DECIDING = ("style", "rise", "D(24)", "D(384)", "D(6144)")
for i, name in enumerate(test_names):
    for k, (t, half) in T[name].items():
        near(f"{name}: {k}", t, own[i][k], *sd(k), half, k in DECIDING)
for k in target[0]:
    a, b = sd(k)
    near(f"test mean: {k}", statistics.mean(x[k][0] for x in target), statistics.mean(x[k] for x in own), a / 3 ** .5, b / 3 ** .5, target[0][k][1], k in DECIDING)
a, b = statistics.stdev(target_misses), statistics.stdev(own_misses)
for g, t, r in zip(seeds, target_misses, own_misses):
    near(f"test seed {g}: S79 misses", t, r, a, b, .5, True)
near("test mean: S79 misses", statistics.mean(target_misses), statistics.mean(own_misses), a / 3 ** .5, b / 3 ** .5, .5, True)

counts = {"style": "page style ", "rise": "rise ", "curve": "curve within 0.10 "}
for what, key in counts.items():
    part = summary["Test seeds"].split(key)[1]
    t = int(part.split("/3")[0][-1]); r = sum(C["passes"][what]); n = 3
    ps = (t / n, r / n)
    if any(p in (0, 1) for p in ps):
        pbar = (t + r + 1) / (2 * n + 2); ses = [math.sqrt(pbar * (1 - pbar) / n)] * 2
    else:
        ses = [math.sqrt(p * (1 - p) / n) for p in ps]
    tol = 4 * math.hypot(*ses)
    add(f"seeds passing the {what} bar", f"{t}/3", f"{r}/3", f"{tol:.3g}", abs(ps[0] - ps[1]) <= tol, False)
    add(f"{what} bar met in at least 2 of 3 seeds", t >= 2, r >= 2, "exact", (t >= 2) == (r >= 2), True)

fit = summary["Fit on seed 11"].split(": ")[1]
add("fit on seed 11", fit, C["fit"], "exact", fit == C["fit"], True)
add("drift measure control", "PASS", "PASS" if C["drift_control"] else "FAIL", "exact", C["drift_control"], True)
add("recovery control within one step", "PASS", "PASS" if C["recovered_within_one"] else "FAIL", "exact", C["recovered_within_one"], True)
add("recovered setting", "L 60, v 0.8", C["recovered"], "exact", C["recovered"] == "L 60, v 0.8", False)
add("call: drift matched", True, C["matched"], "exact", C["matched"], True)
add("call: more than 2 S79 misses in every test seed", True, min(own_misses) > 2, "exact", min(own_misses) > 2, True)
own_names = {k for g in seeds for k in C["test"][g]["misses"]}
for k in target_names:
    add(f"missed in some test seed: {k}{' (named in F288)' if k in F288_NAMES else ''}", True, k in own_names, "exact", k in own_names, False)
add("no other measure missed", "none", " ".join(sorted(own_names - set(target_names))) or "none", "exact", own_names <= set(target_names), False)
for g, t in zip(seeds, target_misses):
    got = [len(H[h][g]["misses"]) for h in H]
    same = all(H[h][g]["misses"] == H[0][g]["misses"] for h in H)
    add(f"test seed {g}: S79 misses under hash seeds 0-4", t, " ".join(map(str, got)), "same names", same, False)

with open(sys.argv[3], "w", newline="") as f:
    w = csv.writer(f, lineterminator="\n"); w.writerow(("name", "T286", "recount", "tolerance", "pass", "decides", "source")); w.writerows(rows)
bad = [r for r in rows if r[4] == "no"]
print(f"{len(rows)} checks, {len(bad)} failed, {sum(r[5] == 'yes' for r in bad)} of them deciding")
for r in bad: print("  " + " | ".join(map(str, r)))

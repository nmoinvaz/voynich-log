"""T1060: compare the T486 replay with results/t486 and recompute F564's and the reading's numbers.
Usage: t1060_compare.py LOGGED_DIR REPLAY_DIR OUTDIR"""
import csv, filecmp, json, re, statistics, sys
from pathlib import Path

old, new, out = map(Path, sys.argv[1:])
files = []
for p in sorted(old.iterdir()):
    if p.name == "plan.md": continue
    q = new / p.name
    if not q.exists(): how, ok = "missing", False
    elif filecmp.cmp(p, q, shallow=False): how, ok = "byte-identical", True
    elif p.name == "t486.md":
        ok = p.read_text().split("\n## Reading\n")[0].rstrip() == q.read_text().rstrip()
        how = "identical above the hand-written Reading section" if ok else "differs"
    elif p.suffix == ".log":
        ok = sorted(p.read_text().splitlines()) == sorted(q.read_text().splitlines())
        how = "same lines, other order" if ok else "differs"
    else: how, ok = "differs", False
    files.append((p.name, how, ok))
extra = sorted(q.name for q in new.iterdir() if not (old / q.name).exists())

d, low = json.load(open(new / "t486.json")), json.load(open(new / "low_j.json"))
md = (new / "t486.md").read_text()
E, res, lres, grid = d["voynich_edge"], d["results"], low["results"], d["grid"]
med, mean = statistics.median, statistics.mean
close = lambda e: abs(e - E["A"]) / E["A"] <= .25
vnear = dict(re.findall(r"^\| (A|B)(?: \(held out\))? \|.*\(([+-][\d.]+%)\) \|$", md, re.M))
ctrl = {L: re.search(rf"1{L}\..*misses (\[[\d, ]+\]).*byte-identical (\d+ of \d+): (\w+)", md).groups() for L in "AB"}
fitted_a = med(json.loads(ctrl["A"][0]))
r4a = sorted({k for m in lres["A"]["missed"] for k in m})
f3 = lambda x: f"{x:.3f}"
s3 = lambda x: f"{x:+.3f}"
pct = lambda x: f"{x:+.0%}"
C = []  # source, quantity, logged, replayed
add = lambda *r: C.append(r)
add("F564", "scan settings on A within 25% of edge excess", "0 of 108", f"{sum(close(g['edge']) for g in grid.values())} of {len(grid)}")
add("F564", "lowest scan edge excess", "+0.216", s3(min(g["edge"] for g in grid.values())))
add("F564", "highest scan edge excess", "+2.252", s3(max(g["edge"] for g in grid.values())))
add("F564", "chosen setting", "r2_j025_s02_jump", "{}_j{:03d}_s{:02d}_{}".format(d["chosen"]["chart"], int(d["chosen"]["j"] * 100), int(d["chosen"]["s"] * 10), d["chosen"]["move"]))
for L, m, e in (("A", "4", "0.218"), ("B", "7", "0.153")):
    add("F564", f"fixed, {L}: median misses", m, str(med(res[L]["seeds"])))
    add("F564", f"fixed, {L}: median edge excess", e, f3(res[L]["edge_median"]))
add("F564", "exploratory settings within 25% on A", "47 of 108", f"{sum(close(g['edge']) for g in low['grid'].values())} of {len(low['grid'])}")
add("F564", "exploratory chosen setting", "r4_j015_s02_jump", low["chosen"])
for L, m, e in (("A", "2", "0.147"), ("B", "7", "0.088")):
    add("F564", f"r4 j .15, {L}: median misses", m, str(med(lres[L]["seeds"])))
    add("F564", f"r4 j .15, {L}: median edge excess", e, f3(med(lres[L]["edge"])))
add("F564", "r4 traits missed on A", "drift near", " ".join(r4a))
add("F564", "Voynich B edge excess", "+0.250", s3(E["B"]))
add("F564", "near-repeats, chosen A vs Voynich A", "+127% vs +25%", f"{pct(mean(res['A']['near']))} vs {float(vnear['A'][:-1]):+.0f}%")
add("F564", "fitted chart, A median misses", "3", str(fitted_a))
add("F564", "T467 fitted chart reproduced byte for byte", "A 1 of 1, B 5 of 5", f"A {ctrl['A'][1]}, B {ctrl['B'][1]}")
add("F564", "legal words, control and all runs", "pass True", ("pass" if "Legality, control runs: pass" in md else "FAIL") + " " + str("Legality, all grid and chosen runs: True" in md))
add("Reading", "Voynich A edge excess", "+0.138", s3(E["A"]))
near = [mean(r[L]["near"]) for r in (res, lres) for L in "AB"]
add("Reading", "walk near-repeat range", "+127% to +132%", f"{pct(min(near))} to {pct(max(near))}")
add("Reading", "Voynich near-repeats A, B", "+25%, +29%", f"{float(vnear['A'][:-1]):+.0f}%, {float(vnear['B'][:-1]):+.0f}%")
add("Reading", "r4 singleton share A, B", "0.59, 0.51", f"{lres['A']['singles']:.2f}, {lres['B']['singles']:.2f}")
add("Reading", "Voynich singleton share A, B", "0.69, 0.68", ", ".join(f"{d['gates'][f'Voynich {L}']['singles']:.2f}" for L in "AB"))
add("Verdict", "T486 verdict", "refuted", d["verdict"])

out.mkdir(parents=True, exist_ok=True)
for name, head, rows in (("files.csv", ["file", "result", "match"], files),
                         ("numbers.csv", ["source", "quantity", "logged", "replayed", "match"], [(*r, r[2] == r[3]) for r in C])):
    with open(out / name, "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n"); w.writerow(head); w.writerows(rows)
    for r in rows: print(*r, sep=" | ")
print("extra files:", extra)
bad = sum(not f[2] for f in files) + sum(r[2] != r[3] for r in C)
print(f"{len(files)} files, {len(C)} numbers, {bad} mismatches")

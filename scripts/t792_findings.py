"""T792 step 2: per-finding shifted-unit shares for the pre-fix findings that reach a changed reader.
Reads results/t792/{prefix_findings,units,words}.csv and results/t763/counts.csv. Reruns nothing.
Usage: t792_findings.py"""
import csv, collections
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
R = ROOT / "results/t792"
units = {(r["transcription"], r["scope"], r["unit"]): r for r in csv.DictReader(open(R / "units.csv"))}
words = {r["transcription"]: r for r in csv.DictReader(open(R / "words.csv"))}
mapped = collections.defaultdict(list)
for r in csv.DictReader(open(ROOT / "results/t763/counts.csv")):
    mapped[r["id"]].append((r["scope"], r["unit"], r["use"]))
z = words["ZL3b"]
tok = int(z["spelled_differently"]) + int(z["only_with_letters"]) + int(z["only_without_letters"])
tok_pct = 100 * tok / int(z["token_union"])
type_pct = 100 * int(z["word_types_new_with_letters"]) / int(z["word_types_kept"])
print(f"word tokens {tok}/{z['token_union']} = {tok_pct:.2f}%, new word types {z['word_types_new_with_letters']}/{z['word_types_kept']} = {type_pct:.2f}%")

pre = list(csv.DictReader(open(R / "prefix_findings.csv")))
rows, flagged = [], []
for f in pre:
    if f["tier"] == "-": continue
    ms = mapped.get(f["id"], [])
    best, basis = None, "word token (no position unit mapped)"
    cells = []
    for scope, unit, use in ms:
        u = units.get(("ZL3b", scope, unit))
        if u and int(u["union"]): cells.append((float(u["share_pct"]), scope, unit, u))
    if cells:
        best = max(cells, key=lambda c: c[0]); basis = f"position {best[1]}/{best[2]}"
        share, shifted, union = best[0], int(best[3]["shifted"]) + int(best[3]["added"]) + int(best[3]["lost"]), best[3]["union"]
        n_units = len(cells); n_over = sum(c[0] > 2 for c in cells)
    else:
        share, shifted, union, n_units, n_over = tok_pct, tok, z["token_union"], 0, 0
    it = [units.get(("IT2a", s, u)) for s, u, _ in ms]
    it_shift = sum(int(u["shifted"]) + int(u["added"]) + int(u["lost"]) for u in it if u)
    flag = share > 2
    rows.append([f["id"], f["task"], f["verdict"], f["tier"], f["reaching_scripts"], basis, n_units, n_over,
                 shifted, union, f"{share:.2f}", it_shift, int(flag)])
    if flag: flagged.append(rows[-1])
with open(R / "finding_counts.csv", "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["id", "task", "verdict", "tier", "reaching_scripts", "basis", "mapped_units", "units_over_2", "zl_shifted", "zl_union",
                "zl_share_pct", "it2a_shifted", "flag"])
    w.writerows(rows)
with open(R / "flagged.csv", "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(["id", "task", "verdict", "tier", "reaching_scripts", "basis", "mapped_units", "units_over_2", "zl_shifted", "zl_union",
                                    "zl_share_pct", "it2a_shifted", "flag"]); w.writerows(flagged)
print("findings counted", len(rows), "flagged", len(flagged), collections.Counter(r[3] for r in flagged))
print("with position units", sum(1 for r in rows if r[6]), "word-token only", sum(1 for r in rows if not r[6]))
for r in flagged: print(r[0], r[1], r[2], r[3], r[5], r[8], "/", r[9], r[10])

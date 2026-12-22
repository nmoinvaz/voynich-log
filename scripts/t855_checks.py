"""T855: compare recount.csv with results/t848/scores.csv and write checks.csv. Usage: t855_checks.py REPO OUT"""
import csv, sys
from pathlib import Path
repo, out = Path(sys.argv[1]), Path(sys.argv[2])
ref = {r["cell"]: r for r in csv.DictReader(open(repo / "results/t848/scores.csv"))}
rec = {}
for r in csv.DictReader(open(out / "recount.csv")): rec[r["variant"], r["cell"]] = r
rows = []
def add(*a): rows.append(a)
LOC = "scripts/t848_brevity.py:45 (<[^>]*> deleted, <-> joins its neighbors; IVTFF says <-> is a word space); plan.md silent"
LOC2 = "scripts/t848_brevity.py:41,43 (page regex f\\d+[rv]\\d?; fRos has $L=B and 11 P lines in ZL3b); plan.md silent"
for v, tag in (("P", "primary reading (plan.md only)"), ("join_nofros", "reading that matches the script (exploratory)")):
    for cell in sorted(ref):
        a, b = ref[cell], rec[v, cell]
        for cid, name, e, o, ok in (
            ("C1", "tokens", a["tokens"], b["tokens"], a["tokens"] == b["tokens"]),
            ("C2", "types", a["types"], b["types"], a["types"] == b["types"]),
            ("C3", "rho 3dp", f"{float(a['rho']):.3f}", f"{float(b['rho']):.3f}", f"{float(a['rho']):.3f}" == f"{float(b['rho']):.3f}")):
            loc = "" if ok else (LOC + " | " + LOC2 if cell == "ZL3b-B" else LOC)
            add(f"{cid}[{tag.split()[0]}]", cell, name, e, o, "pass" if ok else "FAIL", loc)
for (v, cell), b in sorted(rec.items()):
    if v in ("P", "join_nofros"):
        add("C4", f"{v}:{cell}", "float rho vs Fraction-rank rho", b["rho"], b["rho_exact"], "pass" if abs(float(b["rho"]) - float(b["rho_exact"])) < 1e-9 else "FAIL", "")
        pn = float(b["p_neg"]); r = float(b["rho"])
        add("C5", f"{v}:{cell}", "p_neg (10,000 perms) <= .0005 and rho <= -.15", "<=.0005", f"{pn:.5f}", "pass" if pn <= .0005 and r <= -.15 else "FAIL", "")
add("C6", "all", "tokenization differs from plan text: <-> joined", "plan silent; IVTFF: word space", "joined", "FAIL", LOC)
add("C6", "ZL3b-A,ZL3b-B", "page filter drops fRos (ZL3b $L=B)", "plan silent; fRos is Currier B in ZL3b", "dropped", "FAIL", LOC2)
add("C6", "all", "A/B split from $L= (A,B only), P* loci only, [a:b] first branch, {..} unwrapped, ',' and '.' separate, [a-z]+ filter, ch/sh one glyph, 3+ tokens", "as plan", "same", "pass", "scripts/t848_brevity.py:28,42-46,58")
add("C6", "all", "set iteration: types sorted by (-count, word); mid-ranks make order irrelevant; input files identical (sha256) to dl/ivtff", "n/a", "no effect", "pass", "scripts/t848_brevity.py:58-59,63")
add("C7", "gates", "every gate copy uses rnd.permutation(y) before planting/testing; real rho and real pairing never enter; cell's x vector and y multiset enter by design", "no real pairing", "none", "pass", "scripts/t848_brevity.py:115,173")
add("C7", "controls", "Bible text only; stretch size constants 11,200 and 23,000 echo Voynich token counts (not rho)", "no Voynich rho", "none", "pass", "scripts/t848_brevity.py:21,245,248")
add("C7", "nullsd,score order", "nullsd permutes y; score refuses to run unless gates, controls and determinism pass", "no early rho", "none", "pass", "scripts/t848_brevity.py:153-158,287-296")
with open(out / "checks.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["id", "cell", "check", "expected", "observed", "result", "location"]); w.writerows(rows)
print(sum(r[5] == "FAIL" for r in rows), "FAIL rows;", len(rows), "rows")

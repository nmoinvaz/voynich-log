"""T1133: compare my recount (counts_CONV.json) with T463's printed table. Usage: t1133_compare.py WORK OUT
Writes OUT/checks.csv. Reads results/t463/t463_slots.md first (gating); t463_slots.json only for the extra count check."""
import sys, re, json, csv
from pathlib import Path
from decimal import Decimal, ROUND_HALF_UP
WORK, OUT = Path(sys.argv[1]), Path(sys.argv[2])
MD = WORK / "results/t463/t463_slots.md"
mdl = MD.read_text().split("\n")
ROWS = ["ZL3b all", "ZL3b A", "ZL3b B", "GC2a all", "GC2a A", "GC2a B"]
ref = {}
for i, ln in enumerate(mdl, 1):
    c = [x.strip() for x in ln.strip("|").split("|")]
    if ln.startswith("| ") and c[0] in ROWS and c[0] not in ref and len(c) == 10:
        ref[c[0]] = (i, c)
split = {}
for i, ln in enumerate(mdl, 1):
    m = re.match(r"- (ZL3b|GC2a): ([\d,]+) tokens split, ([\d,]+) readable \(([\d.]+)%\)", ln)
    if m:
        split[m[1]] = (i, m[2], m[3], m[4])
def pct(a, b): return str((Decimal(a) * 100 / Decimal(b)).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP))
cols = ["tokens", "types", "reg tok %", "sep tok %", "uns tok %", "reg typ %", "sep typ %", "uns typ %", "ver sep typ % (secondary)"]
rowsout = []
for conv in ("apriori", "reviewed"):
    d = json.load(open(OUT / f"counts_{conv}.json"))["rows"]
    for r in ROWS:
        s = d[r]; i, c = ref[r]
        mine = [f"{s['tokens']:,}", f"{s['types']:,}"] + [pct(s["tok"][k], s["tokens"]) for k in "RSU"] + \
               [pct(s["typ"][k], s["types"]) for k in "RSU"] + [pct(s["ver_sep_typ"], s["sep_typ"])]
        for j, col in enumerate(cols):
            rowsout.append([conv, r, col, mine[j], c[1 + j], f"results/t463/t463_slots.md:{i}", "match" if mine[j] == c[1 + j] else "FAIL",
                            "secondary" if j == 8 else "gating"])
    for nm in ("ZL3b", "GC2a"):
        i, a, b, p = split[nm]; s = d[nm + " all"]
        mine = [f"{s['split_tokens']:,}", pct(s["tokens"], s["split_tokens"])]
        for col, mv, rv in (("split tokens", mine[0], a), ("readable %", mine[1], p)):
            rowsout.append([conv, nm + " all", col, mv, rv, f"results/t463/t463_slots.md:{i}", "match" if mv == rv else "FAIL", "gating"])
# extra: class counts against T463's JSON (read after the counts exist)
J = json.load(open(WORK / "results/t463/t463_slots.json"))["res"]
for conv in ("apriori", "reviewed"):
    d = json.load(open(OUT / f"counts_{conv}.json"))["rows"]
    for nm in ("ZL3b", "GC2a"):
        for lg in ("all", "A", "B"):
            s = d[f"{nm} {lg}"]; t = J[nm][lg]
            mine = [s["tokens"], s["types"], s["tok"]["R"], s["tok"]["S"], s["tok"]["U"], s["typ"]["R"], s["typ"]["S"], s["typ"]["U"], s["ver_sep_typ"]]
            ref_ = [t["N"], t["T"], t["tok"]["R"], t["tok"]["S"], t["tok"]["U"], t["typ"]["R"], t["typ"]["S"], t["typ"]["U"], t["ver_typ"]]
            for n_, a, b in zip(["tokens", "types", "reg tok n", "sep tok n", "uns tok n", "reg typ n", "sep typ n", "uns typ n", "ver sep typ n"], mine, ref_):
                rowsout.append([conv, f"{nm} {lg}", n_ + " (count)", a, b, "results/t463/t463_slots.json", "match" if a == b else "FAIL", "extra"])
for i, ln in enumerate(open(WORK / "dl/ivtff/ZL3b-n.txt", encoding="utf-8"), 1):
    for m in re.finditer(r"([^.,<>\s]+)<~>([^.,<>\s]+)", ln):
        rowsout.append(["apriori", "ZL3b", "case: <~> removed, not split", m[1] + m[2], m[1] + " | " + m[2], f"dl/ivtff/ZL3b-n.txt:{i}", "FAIL", "case"])
with open(OUT / "checks.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["convention", "row", "cell", "mine", "t463", "t463_ref", "status", "kind"]); w.writerows(rowsout)
for conv in ("apriori", "reviewed"):
    for kind in ("gating", "secondary", "extra"):
        sub = [r for r in rowsout if r[0] == conv and r[7] == kind]
        print(conv, kind, len(sub), "match", sum(r[6] == "match" for r in sub), "FAIL", [f"{r[1]}:{r[2]} {r[3]} vs {r[4]} @{r[5]}" for r in sub if r[6] == "FAIL"])

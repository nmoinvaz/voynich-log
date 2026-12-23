"""T1278: compare my rows with T380's printed tables. usage: t1278_compare.py T380_DIR RUN_DIR OUT_DIR"""
import csv, math, os, re, sys

t380, run, out = sys.argv[1:4]
KIND = {"line break": "break", "plant stem": "gap"}
mine = {}
for r in csv.DictReader(open(os.path.join(run, "my_rows.csv"))):
    mine[r["tag"]] = r
DEC = {("ZL3b", "A+B", "all", "break"): "n z p5 p50", ("ZL3b", "A+B", "unmarked", "break"): "n z p5 p50",
       ("ZL3b", "A+B", "unmarked", "gap"): "n z p5 p50", ("ZL3b", "A", "unmarked", "break"): "n z",
       ("ZL3b", "B", "unmarked", "break"): "n z", ("IT2a", "A+B", "unmarked", "break"): "n z p5 p50"}
checks = []
for ed, fn in (("ZL3b", "t380_ZL3b-n.md"), ("IT2a", "t380_IT2a-n.md")):
    rel = f"results/t380/{fn}"
    for ln, line in enumerate(open(os.path.join(t380, fn), encoding="utf-8"), 1):
        m = re.match(r"\| Voynich (A\+B|A|B) \| (all|unmarked) \| (line break|plant stem) \| (\d+) \| (-?[\d.]+) \| ([\d.-]+) / ([\d.-]+) \|", line)
        if not m:
            continue
        text, pairs, kind, n, z, s5, s50 = m.groups()
        k = KIND[kind]
        d = mine[f"{ed}/{text}/{pairs}/{k}"]
        dec = DEC.get((ed, text, pairs, k), "")
        for q, theirs, my, tol in (("n", int(n), int(d["n"]), 0.0),
                                   ("z", float(z), float(d["z"]), 3 * float(d["se200"]) + 0.05),
                                   ("p5", float(s5), float(d["p5"]), 3 * float(d["se5"]) * math.sqrt(4 / 3) + 0.05),
                                   ("p50", float(s50), float(d["p50"]), 3 * float(d["se50"]) * math.sqrt(4 / 3) + 0.05)):
            ok = abs(theirs - my) <= tol + 1e-9
            checks.append(dict(edition=ed, text=text, pairs=pairs, kind=kind, quantity=q, t380=theirs, mine=round(my, 3) if q != "n" else my,
                               tolerance=round(tol, 3), deciding="yes" if q in dec.split() else "no", result="match" if ok else "FAIL",
                               location=f"{rel}:{ln}"))
# verdict rule on my ZL A+B unmarked line-break numbers
d = mine["ZL3b/A+B/unmarked/break"]
zz, med = float(d["z"]), float(d["p50"])
verdict = "undecided (no power)" if med < 4 else "supported" if zz >= 3 and zz >= float(d["p5"]) else "refuted" if zz < 2 else "undecided"
checks.append(dict(edition="ZL3b", text="A+B", pairs="unmarked", kind="line break", quantity="T380 verdict rule", t380="refuted",
                   mine=f"{verdict} (z {zz:.2f}, median {med:.2f})", tolerance="", deciding="yes", result="match" if verdict == "refuted" else "FAIL",
                   location="results/t380/t380_ZL3b-n.md:25"))
with open(os.path.join(out, "checks.csv"), "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(checks[0]), lineterminator="\n")
    w.writeheader()
    w.writerows(checks)
bad = [c for c in checks if c["result"] == "FAIL"]
dbad = [c for c in bad if c["deciding"] == "yes"]
print(len(checks), "checks;", len(bad), "fail;", len(dbad), "deciding fail")
for c in bad:
    print(c["deciding"], c["edition"], c["text"], c["pairs"], c["kind"], c["quantity"], c["t380"], c["mine"], c["tolerance"], c["location"])

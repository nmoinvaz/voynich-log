"""T957: compare the recount (recount_rev.csv, recount_guess.csv) with T942's README and reader.csv.
usage: python3 -I -B t957_checks.py T942_DIR OUT_DIR"""
import csv
import re
import sys
from decimal import Decimal, ROUND_HALF_UP

T942, OUT = sys.argv[1], sys.argv[2]

claims = {}
for n, line in enumerate(open(f"{T942}/README.md"), 1):
    m = re.match(r"\| (IT2a|ZL3b)-([AB])(?: \(info\))? \| (first|last) \| ([\d,]+) \| ([+-]\.\d+) \| (\.\d+) \|", line)
    if m:
        claims[(f"{m[1]}-{m[2]}", m[3])] = dict(line=n, lines=int(m[4].replace(",", "")), E=m[5], sd=m[6])
reader = {r["cell"]: r for r in csv.DictReader(open(f"{T942}/reader.csv"))}


def r4(x):
    return Decimal(x).quantize(Decimal("0.0001"), rounding=ROUND_HALF_UP)


out = []
for conv in ("rev", "guess"):
    rec = {(r["cell"], r["stat"]): r for r in csv.DictReader(open(f"{OUT}/recount_{conv}.csv"))}
    for (cell, stat), c in sorted(claims.items()):
        r = rec[(cell, stat)]
        loc = f"results/t942/README.md:{c['line']}"
        ok = int(r["eligible"]) == c["lines"]
        out.append((conv, "C1 eligible lines", cell, stat, c["lines"], r["eligible"], "exact", ok, "" if ok else loc))
        e = r4(r["E"])
        ok = e == Decimal(c["E"])
        out.append((conv, "C2 E", cell, stat, c["E"], f"{e:+}".replace("+0.", "+.").replace("-0.", "-."), "4 decimals", ok, "" if ok else loc))
        sd = float(r["sd_page_exact"])
        ratio = sd / float(c["sd"])
        ok = abs(ratio - 1) <= .10
        out.append((conv, "C3 null sd (within-page, exact)", cell, stat, c["sd"], f"{sd:.4f}", "within 10%", ok, "" if ok else loc))
        sdm = float(r["sd_page_mc"])
        ok = abs(sdm / float(c["sd"]) - 1) <= .10
        out.append((conv, "C3b null sd (1000 within-page shuffles)", cell, stat, c["sd"], f"{sdm:.4f}", "within 10%", ok, "" if ok else loc))
    seen = set()
    for (cell, stat), r in sorted(rec.items()):
        if cell in seen:
            continue
        seen.add(cell)
        rd = reader[cell]
        for key, rk in (("tokens", "tokens"), ("lines", "lines"), ("lines_3plus", "eligible"), ("pages", "pages")):
            ok = int(rd[key]) == int(r[rk])
            out.append((conv, f"C1b reader.csv {key}", cell, "", rd[key], r[rk], "exact", ok, "" if ok else f"results/t942/reader.csv:{2 + list(reader).index(cell)}"))
        share = int(r["hapax_tokens"]) / int(r["tokens"])
        ok = f"{share:.3f}" == rd["hapax_token_share"]
        out.append((conv, "C1b reader.csv hapax_token_share", cell, "", rd["hapax_token_share"], f"{share:.3f}", "3 decimals", ok, "" if ok else f"results/t942/reader.csv:{2 + list(reader).index(cell)}"))
with open(f"{OUT}/checks.csv", "w", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["convention", "check", "cell", "stat", "t942", "recount", "tolerance", "pass", "failing_case"])
    w.writerows(out)
for conv in ("rev", "guess"):
    rows = [o for o in out if o[0] == conv]
    print(conv, "pass", sum(o[7] for o in rows), "of", len(rows))
    for o in rows:
        if not o[7]:
            print("  FAIL", o[1:6], o[8])

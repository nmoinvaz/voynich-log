"""Check the numbers in T679's README and F763 row against the replayed tables."""
import csv
import re
from pathlib import Path

root = Path(__file__).resolve().parents[1]
tables = (root / "results/t1096/replay/tables.md").read_text()
readme = " ".join((root / "results/t679/README.md").read_text().split())
with open(root / "findings.csv", newline="") as f:
    finding = " ".join(next(r for r in csv.reader(f) if r[0] == "F763"))

cells = [[s.strip() for s in l.split("|")[1:-1]] for l in tables.splitlines() if l.startswith("|")]
conc = {(c[0], c[1]): c[2:] for c in cells if len(c) == 12 and c[1] in ("Raw", "Excess")}
tops = [c for c in cells if len(c) == 8 and c[1] == "Raw" and c[2] == "1"]
calls = dict((m[0], m[1:]) for m in re.findall(
    r"Formula calls for (\w+) · clean (\S+), planted (\S+), single ([^.]+)\.", tables))
plants = dict((m[0], m[1:]) for m in re.findall(
    r"(\w+) has (\d+) later edges\. Plant (\d+) and separately (\d+) in (\S+) \(capacity (\d+)\)", tables))

out = []


def check(where, what, logged, replayed):
    out.append((where, what, logged, replayed, "yes" if logged == replayed else "NO"))


def pct(x, n=3):
    return f"{100*float(x):.{n}f}"


for line in (root / "results/t679/README.md").read_text().splitlines():
    c = [s.strip() for s in line.split("|")[1:-1]]
    if not c or c[0] not in ("ZL3b", "IT2a", "GC2a"):
        continue
    name = c[0]
    if len(c) == 6 and c[5].startswith("0."):
        if "–" in c[4]:
            r = conc[name, "Raw"]
            check("README raw", f"{name} unique pairs", c[1], r[1])
            check("README raw", f"{name} top ten / total", c[2], f"{float(r[2]):.0f} / {float(r[3]):.0f}")
            check("README raw", f"{name} share", c[3], pct(r[4]) + "%")
            check("README raw", f"{name} central 95%", c[4], f"{pct(r[5])}–{pct(r[6])}%")
            check("README raw", f"{name} upper tail", c[5], r[8])
    if len(c) == 6 and not c[5].endswith("%") and "–" not in c[4] and "/" in c[2] and c[2][-1].isdigit() and "." in c[2]:
        r = conc[name, "Excess"]
        check("README excess", f"{name} positive types", c[1], r[1])
        check("README excess", f"{name} top ten / mass", c[2], f"{r[2]} / {r[3]}")
        check("README excess", f"{name} share", c[3], pct(r[4]) + "%")
        check("README excess", f"{name} 99th percentile", c[4], pct(r[7]) + "%")
        check("README excess", f"{name} upper tail", c[5], r[8])
    if len(c) == 6 and "call" not in c[0] and c[1].endswith("/ 20"):
        k = calls[name]
        check("README controls", f"{name} clean formula calls", c[1], k[0].replace("/", " / "))
        check("README controls", f"{name} 60% formula calls", c[2], k[1].replace("/", " / "))
        check("README controls", f"{name} single-pair target", c[3], plants[name][2])
        check("README controls", f"{name} largest class count", c[4], plants[name][4])
        check("README controls", f"{name} single-pair calls", c[5],
              "Infeasible" if k[2] == "infeasible" else k[2].replace("/", " / "))

zr, ze = conc["ZL3b", "Raw"], conc["ZL3b", "Excess"]
ir = conc["IT2a", "Raw"]
gr, ge = conc["GC2a", "Raw"], conc["GC2a", "Excess"]
top = next(c for c in tops if c[0] == "ZL3b")
for text, replayed in (
    ("26 of the 624", f"{float(zr[2]):.0f} of the {zr[0]}"),
    ("(4.2%, inside the 3.4-4.8%", f"({pct(zr[4], 1)}%, inside the {pct(zr[5], 1)}-{pct(zr[6], 1)}%"),
    ("p .36)", f"p {float(zr[8]):.2f})".replace("0.", ".")),
    ("daiin above qokaiin, occurs five times", f"{top[3]} above {top[4]}, occurs {({'5': 'five'}).get(top[5], top[5])} times"),
    ("IT2a agrees (4.0%, p .34)", f"IT2a agrees ({pct(ir[4], 1)}%, p {float(ir[8]):.2f})".replace("p 0.", "p .")),
    ("594 different word pairs among 624", f"{zr[1]} different word pairs among {zr[0]}"),
    ("positive-excess share 3.6% (99th percentile 4.2%)", f"positive-excess share {pct(ze[4], 1)}% (99th percentile {pct(ze[7], 1)}%)"),
    ("GC2a raw share 5.0% (p .031)", f"GC2a raw share {pct(gr[4], 1)}% (p {float(gr[8]):.3f})".replace("p 0.", "p .")),
    ("positive-excess share 4.5% (p .004)", f"positive-excess share {pct(ge[4], 1)}% (p {float(ge[8]):.3f})".replace("p 0.", "p .")),
):
    check("F763", text, text in finding, text == replayed)

check("F763", "plant found as formula, all readings", "20/20 x3",
      "20/20 x3" if all(calls[n][1] == "20/20" for n in calls) and len(calls) == 3 else "other")
check("F763", "unplanted false calls", "0/20 x3",
      "0/20 x3" if all(calls[n][0] == "0/20" for n in calls) else "other")
check("F763", "single 20% plant infeasible in ZL", "infeasible", calls["ZL3b"][2])

print("| Source | Number | Logged | Replayed | Match |")
print("|---|---|---|---|---|")
for where, what, logged, replayed, ok in out:
    if isinstance(logged, bool):
        logged, replayed = ("in row" if logged else "missing"), ("same" if replayed else "differs")
        ok = "yes" if (logged, replayed) == ("in row", "same") else "NO"
    print(f"| {where} | {what} | {logged} | {replayed} | {ok} |")
bad = sum(1 for r in out if not (r[4] == "yes" or (isinstance(r[2], bool) and r[2] and r[3])))
print(f"\n{len(out)} checks, {bad} mismatches.")
raise SystemExit(bool(bad))

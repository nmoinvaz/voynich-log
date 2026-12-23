"""Compare T712's report and F800 with the recount; write checks.csv."""
import csv
import json
import math
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPORT = "results/t712/t712.md"
NULL, HSIM = 10000, 10000
GATE_DRAWS = ("Cut", "Completed", "Detected", "False")

recount = json.loads(Path(sys.argv[1]).read_text())
rows = []


def add(name, where, target, own, se=None, deciding=False):
    """target is the printed string; se None means exact after rounding to the printed digits."""
    num = re.fullmatch(r"-?\d*\.?\d+", target)
    if not num:
        ok = str(own) == target
        rows.append([name, target, own, "exact", "yes" if deciding else "no", ok, ok, where])
        return
    digits = len(target.split(".")[1]) if "." in target else 0
    half = 0.5 * 10 ** -digits
    t = float(target)
    shown = f"{own:.{digits}f}" if digits else (str(int(own)) if float(own).is_integer() else f"{own:.3f}")
    if se is None:
        ok = abs(own - t) <= (half if digits else 0) + 1e-12
        rows.append([name, target, shown, "exact", "yes" if deciding else "no", ok, ok, where])
    else:
        tol, issue = 3 * se + half, 4 * math.sqrt(2) * se + half
        d = abs(own - t)
        rows.append([name, target, f"{own:.6g}", f"{tol:.6g}", "yes" if deciding else "no",
                     d <= tol + 1e-12, d <= issue + 1e-12, where])


def binom(p, n):
    return math.sqrt(p * (1 - p) / n)


def tables():
    """(reading, section, line number, cells by header) for every table row of the report."""
    reading = section = head = None
    for no, line in enumerate((ROOT / REPORT).read_text().splitlines(), 1):
        if line.startswith("#"):
            m = re.match(r"##+ (ZL3b|IT2a): (.*)", line)
            reading, section = (m[1], m[2]) if m else (None, None)
            head = None
        elif reading and line.startswith("|") and not line.startswith("|---"):
            cells = [c.strip() for c in line.strip("|").split("|")]
            if cells[0] in ("Group", "Hand"):
                head = cells
            else:
                # group labels hold a bar, so rejoin the first two cells
                if cells[0] in "123" and len(cells) > len(head):
                    cells[0:2] = [f"{cells[0]}|{cells[1]}"]
                yield reading, section, no, dict(zip(head, cells, strict=True))


for reading, section, no, c in tables():
    data = recount[reading]
    group = {f"{g['hand']}|{g['quire']}": g for g in data["groups"]}
    where = f"{REPORT}:{no}"
    if "what the test" in section:
        continue
    key = c.get("Group", c.get("Hand"))
    base = f"{reading}.{key}"
    hand1 = reading == "ZL3b" and key.startswith("1")
    if section.startswith("quires and power gate"):
        g = group[key]
        for col, field in (("Paragraphs", "paragraphs"), ("Lines", "lines"), ("Adjacent-pairs", "pairs"),
                           ("Exact-E", "E"), ("Planted", "planted"), ("Cut", "cut"), ("Completed", "completed"),
                           ("Detected", "detected"), ("False", "false")):
            if c[col] == "-":
                continue
            se = None
            if col in GATE_DRAWS:
                se = g["cut_se"] if col == "Cut" else math.sqrt(20) * binom(g[field] / 20, 1)
            add(f"{base}.gate.{col}", where, c[col], g[field], se, hand1)
        state = "testable" if g.get("testable") else "untestable" if g["gated"] else "under 20 paragraphs"
        add(f"{base}.gate.Gate", where, c["Gate"], state, deciding=hand1 or (reading == "ZL3b" and key == "3|T"))
    elif section.startswith("observed"):
        g = group[key]
        for col, field in (("Quire-number", "quire_number"), ("Folio-order", "folio_order"), ("Total-O", "O"),
                           ("Total-E", "E"), ("O/E", "OE"), ("Raw-share", "raw_share"),
                           ("Expected-share", "expected_share")):
            add(f"{base}.observed.{col}", where, c[col], g[field], deciding=hand1)
        add(f"{base}.observed.Testable", where, c["Testable"], "yes" if g["testable"] else "no", deciding=hand1)
        if c["p"] != "-":
            add(f"{base}.observed.p", where, c["p"], g["p"], binom(g["p"], NULL), hand1)
    elif section.startswith("trend"):
        h = data["hands"][key]
        deciding = hand1 and key == "1"
        base = f"{reading}.hand{key}"
        add(f"{base}.testable", where, c["Testable"], h["testable"], deciding=deciding)
        add(f"{base}.quires", where, c["Quires"], ",".join(h["quires"]) if h["testable"] >= 1 and c["Quires"] != "-" else "-",
            deciding=deciding)
        if c["Pooled-O/E"] != "-":
            add(f"{base}.pooled", where, c["Pooled-O/E"], h["pooled"], deciding=deciding)
        for col, name in (("rho-quire-number(interval)", "number"), ("rho-folio-order(interval)", "folio")):
            if c[col] == "-":
                continue
            point, lo, hi = re.findall(r"-?\d+\.\d+", c[col])
            add(f"{base}.rho_{name}", where, point, h["rho_" + name], deciding=deciding)
            for i, (end, t) in enumerate((("low", lo), ("high", hi))):
                add(f"{base}.ci_{name}.{end}", where, t, h["ci_" + name][i], h["ci_" + name + "_se"][i], deciding)
        if c["Heterogeneity"] != "-":
            stat, df, p = re.match(r"([\d.]+) on (\d+) df, p ([\d.]+)", c["Heterogeneity"]).groups()
            add(f"{base}.H", where, stat, h["H"], h["H_se"], deciding)
            add(f"{base}.H_df", where, df, h["testable"] - 1, deciding=deciding)
            add(f"{base}.H_p", where, p, h["H_p"], binom(h["H_p"], HSIM), deciding)
        add(f"{base}.call", where, c["Call"], h.get("call", "needs 4 testable quires"), deciding=deciding)
    else:
        g = group[key]
        for pair, cell in c.items():
            if pair == "Group":
                continue
            m = re.match(r"(\d+)/([\d.]+)(?: = ([\d.]+))?$", cell)
            o, e = g["per_pair"][pair]
            add(f"{base}.{pair}.O", where, m[1], o)
            if m[3]:
                add(f"{base}.{pair}.E", where, m[2], e)
                add(f"{base}.{pair}.OE", where, m[3], o / e)


def finding(name, target, own, se=None):
    add(f"F800.{name}", "findings.csv:F800", target, own, se, True)


zl, it = recount["ZL3b"], recount["IT2a"]
g = {f"{x['hand']}|{x['quire']}": x for x in zl["groups"]}
h1, h2 = zl["hands"]["1"], zl["hands"]["2"]
finding("hand1.quires", "A,B,C,D,F,G", ",".join(h1["quires"]))
for q, t in zip("ABCDFG", ("1.22", "1.29", "1.49", "1.37", "1.07", "1.45")):
    finding(f"1|{q}.OE", t, g[f"1|{q}"]["OE"])
finding("hand1.pooled", "1.334", h1["pooled"])
finding("hand1.rho", ".20", h1["rho_number"])
finding("hand1.ci.low", "-.92", h1["ci_number"][0], h1["ci_number_se"][0])
finding("hand1.ci.high", "1.00", h1["ci_number"][1], h1["ci_number_se"][1])
finding("hand1.H_p", ".31", h1["H_p"], binom(h1["H_p"], HSIM))
finding("hand1.call.ZL", "level", h1["call"])
finding("hand1.call.IT", "mixed", it["hands"]["1"]["call"])
finding("hand1.H_p.IT", ".12", it["hands"]["1"]["H_p"], binom(it["hands"]["1"]["H_p"], HSIM))
finding("1|F.paragraphs", "20", g["1|F"]["paragraphs"])
finding("1|F.p", ".40", g["1|F"]["p"], binom(g["1|F"]["p"], NULL))
finding("hand1.only_F_over_.05", "F", ",".join(q for q in "ABCDFG" if g[f"1|{q}"]["p"] >= .05))
finding("2|M.OE", "1.52", g["2|M"]["OE"])
finding("2|N.OE", "1.41", g["2|N"]["OE"])
finding("hand2.H_p", ".52", h2["H_p"], binom(h2["H_p"], HSIM))
finding("hand3.testable", "0", zl["hands"]["3"]["testable"])
ok = [g[f"1|{q}"] for q in "ABCDFG"]
finding("gate.min_detected", "20", min(x["detected"] for x in ok + [g["2|M"], g["2|N"]]), 0.0)
finding("gate.false_within_0_2", "yes", "yes" if all(0 <= x["false"] <= 2 for x in ok + [g["2|M"], g["2|N"]]) else "no")
add("report.ratio", f"{REPORT}:9", "1.3701", recount["ratio"])

dest = Path(sys.argv[2])
with dest.open("w", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["name", "T712", "recount", "tolerance", "deciding", "pass", "pass_issue", "source"])
    for r in rows:
        w.writerow(r[:5] + ["yes" if r[5] else "no", "yes" if r[6] else "no", r[7]])
dec = [r for r in rows if r[4] == "yes"]
print(f"rows {len(rows)}, deciding {len(dec)}, deciding failed {sum(not r[5] for r in dec)} "
      f"(issue allowance {sum(not r[6] for r in dec)}), other failed {sum(not r[5] for r in rows if r[4] == 'no')}")
for r in rows:
    if not (r[5] and r[6]):
        print(" ", r[0], r[1], r[2], r[3], r[4], r[5], r[6], r[7])

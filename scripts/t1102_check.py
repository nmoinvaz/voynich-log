"""Compare the numbers in T725's README and F817 row with the replayed outputs.
Usage: python3 -B scripts/t1102_check.py"""
import json
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / "results/t1102/replay"
saved = json.loads((OUT / "observed.json").read_text())
cells, later, gate = saved["cells"], saved["later"], saved["gate"]
READ = ("ZL3b", "IT2a", "GC2a")
B = [f"{n}-B" for n in READ]
words = {}
for line in (OUT / "tables.md").read_text().split("## Commonest opening words")[1].split("## Without")[0].splitlines():
    f = [x.strip() for x in line.split("|")[1:-1]]
    if len(f) == 7 and f[0] in ("First", "Final"):
        words[f[0], f[1], f[3]] = (int(f[4]), float(f[5]))
bad = []


def show(name, logged, replayed, ok=None):
    ok = logged == replayed if ok is None else ok
    bad.extend([] if ok else [name])
    print(f"| {name} | {logged} | {replayed} | {'yes' if ok else '**no**'} |")


def u(cell, unit, sample="First"):
    return cells[f"{cell} {sample}"]["units"][unit]


def ratio(v):
    return v["openers"] / v["expected"]


def num(x, d=2):
    return f"{x:.{d}f}"


def span(xs, d=2):
    return f"{min(xs):.{d}f}-{max(xs):.{d}f}"


print("| Number (README, F817) | Logged | Replayed | Match |\n|---|---|---|---|")
for unit, logged in (("aiin", "1.72 1.67 1.79"), ("ain", "1.22 1.20 1.29"), ("or", "1.95 1.91 1.98"),
                     ("ol", "1.53 1.64 1.57"), ("ar", "1.20 1.23 1.20"), ("al", "0.74 0.73 0.68"),
                     ("y", "0.80 0.80 0.77")):
    show(f"{unit} ratio ZL, IT2a, GC2a", logged, " ".join(num(ratio(u(c, unit))) for c in B))
show("air ratio GC2a; l ratio GC2a", "2.45 0.59", f"{ratio(u(B[2], 'air')):.2f} {ratio(u(B[2], 'l')):.2f}")
show("ZL length aiin ain or ol ar al y", "+.265 +.044 +.052 +.065 +.029 -.029 -.104",
     " ".join(f"{u(B[0], k)['excess']:+.3f}".replace("0.", ".") for k in "aiin ain or ol ar al y".split()))
show("aiin length of whole excess, ZL IT2a GC2a", ".265/.242 .246/.244 .246/.209",
     " ".join(f"{u(c, 'aiin')['excess']:.3f}/{cells[c + ' First']['length']:.3f}".replace("0.", ".") for c in B))
show("ar call GC2a", "ns", "ns" if u(B[2], "ar")["call"] == "—" else u(B[2], "ar")["call"])
show("one-glyph units rising in any B reading", "none", "none" if not any(
    v["call"] == "rise" and v["kind"] == "short" for c in B for v in cells[c + " First"]["units"].values()) else "some")
show("verdict", "long-unit habit", saved["verdict"])
for name, c, extra, two in zip(READ, B, (85, 80, 76), (68, 61, 54)):
    v = u(c, "aiin")
    got = sum(words["First", c, w][0] - words["First", c, w][1] for w in ("daiin", "saiin"))
    show(f"{name} extra aiin openers; from daiin and saiin", f"{extra}; {two}",
         f"{v['openers'] - v['expected']:.0f}; {got:.0f}")


def rates(names):
    return [n / e for (s, c, w), (n, e) in words.items() if s == "First" and c in B and w in names]


s = rates({"sol", "sar", "sain", "sor"})
show("sol, sar, sain, sor times their rate", "3.8-7.8", span(s, 1))
q = rates({"qokain", "qokaiin", "okaiin"})
show("qokain, qokaiin, okaiin times their rate", "0.4-1.6", span(q, 1))

cellnames = [f"{n}-{s}" for s in "BA" for n in READ]
for sample, logged in (("First", "20 20 20 20 20 20"), ("Final", "15 18 16 1 11 0")):
    show(f"gate found, {sample}, B then A", logged,
         " ".join(str(gate[f"{c} {sample}"]["found"]) for c in cellnames))
show("planted unit in all 12 cells", "aiin", " ".join(sorted({g["unit"] for g in gate.values()})))
show("ZL3b B final, noisy shuffles", "4", str(gate["ZL3b-B Final"]["noisy"]))
A = [f"{n}-A" for n in READ]
show("A: or ratio range", "1.78-1.83", span([ratio(u(c, "or")) for c in A]))
show("A: aiin ratio range", "1.08-1.13", span([ratio(u(c, "aiin")) for c in A]))
show("A: or rises, aiin does not, y falls", "yes", "yes" if all(
    (u(c, "or")["call"], u(c, "aiin")["call"], u(c, "y")["call"]) == ("rise", "—", "fall") for c in A) else "no")
show("without paragraph-first, B aiin range", "1.81-1.91", span([ratio(later[c]["units"]["aiin"]) for c in B]))
show("without paragraph-first, IT2a ain BH p", ".094", f"{later[B[1]]['units']['ain']['adj']:.3f}"[1:])
show("without paragraph-first, ar passes in", "0 readings",
     f"{sum(later[c]['units']['ar']['call'] != '—' for c in B)} readings")
show("middle units as long, verdict", "long-unit habit", saved["wide"])
show("final B: y ratio range", "1.16-1.20", span([ratio(u(c, "y", "Final")) for c in B]))
show("final B: aiin ratio range", "0.88-0.99", span([ratio(u(c, "aiin", "Final")) for c in B]))
show("final GC2a am ratio", "5.4", num(ratio(u(B[2], "am", "Final")), 1))
for c, logged in zip(B, ("25/5.6", "29/6.5")):
    am = cells[c + " Final"]["units"].get("am")
    show(f"final {c} am openers/expected", logged, f"{am['openers']}/{am['expected']:.1f}")
show("GC2a air expected openers", "12.7", num(u(B[2], "air")["expected"], 1))
print(f"\nMismatches: {len(bad)}" + "".join(f"\n- {x}" for x in bad))

"""Compare every number in results/t505 and F573 with the replay; write results/t1072/compared.csv. Usage: t1072_compare.py"""
import csv, json, re, sys
from pathlib import Path

W = Path(__file__).resolve().parent.parent
OLD, NEW = W / "results/t505", W / "results/t1072/replay/t505"
NUM = re.compile(r"(?<![\w.])[+-]?\d*\.?\d+%?(?!\w)")
rows = []


def add(src, where, old, new):
    rows.append((src, where, old, new, "yes" if old == new else "NO"))


def leaves(x, p=""):
    if isinstance(x, dict):
        for k, v in x.items(): yield from leaves(v, f"{p}.{k}")
    elif isinstance(x, list):
        for i, v in enumerate(x): yield from leaves(v, f"{p}[{i}]")
    else:
        yield p[1:], x


a, b = (dict(leaves(json.load(open(d / "t505.json")))) for d in (OLD, NEW))
assert a.keys() == b.keys()
for k in a: add("t505.json", k, a[k], b[k])

for f in ("t505.md", "t505.log", "t505_diag.log"):
    old, new = (d.joinpath(f).read_text().splitlines() for d in (OLD, NEW))
    end = old.index("## Reading") - 1 if "## Reading" in old else len(old)  # the hand-written part
    assert end == len(new), f
    for n, (x, y) in enumerate(zip(old, new), 1):
        p, q = NUM.findall(x), NUM.findall(y)
        assert len(p) == len(q), (f, n)
        for i, (u, v) in enumerate(zip(p, q)): add(f, f"line {n} number {i + 1}", u, v)

# F573 and the hand-written part of t505.md, each value rebuilt from the replay
J = json.load(open(NEW / "t505.json"))
G, R, V = J["grid"], J["results"], J["voynich"]
log = (NEW / "t505.log").read_text()
misses_b0 = sorted(json.loads(re.search(r"^B 0 (\[[^\]]*\])", log, re.M)[1]))[2]
diag = [NUM.findall(x)[-1] for x in (NEW / "t505_diag.log").read_text().splitlines()]


def bits(v):
    return f"{v:+.3f}".replace("0.", ".")


F = next(r for r in csv.DictReader(open(W / "findings.csv")) if r["id"] == "F573")
text = " ".join(F.values())


def quote(src, what, logged, value):
    assert src != "F573" or logged in text, (what, logged)
    add(src, what, logged, value)


quote("F573", "verdict", F["verdict"], J["verdict"])
for k, mi, edge in zip(G, "+.010 +.011 +.015 +.026 +.035".split(), "+.141 +.149 +.174 +.226 +.296".split()):
    quote("F573", f"A {k} word-pair MI excess", mi, bits(G[k]["wordmi"]))
    quote("F573", f"A {k} edge excess", edge, bits(G[k]["edge"]))
quote("F573", "B k 1 word-pair MI excess", "+.027", bits(R["B"]["wordmi"]))
quote("F573", "Voynich A word-pair MI excess", "+.060", bits(V["A"]["wordmi"]))
quote("F573", "Voynich B word-pair MI excess", "+.082", bits(V["B"]["wordmi"]))
quote("F573", "walk A edge excess at k 1", "+.296", bits(R["A"]["gate"]["edge"]))
quote("F573", "walk B edge excess at k 1", "+.313", bits(R["B"]["gate"]["edge"]))
quote("F573", "Voynich A edge excess", "+.138", bits(J["voynich_edge"]["A"]))
quote("F573", "Voynich B edge excess", "+.250", bits(J["voynich_edge"]["B"]))

PROSE = "t505.md prose"
quote(PROSE, "A k 1 off Voynich word-pair MI", "-42.2%", f"{R['A']['wordmi'] / V['A']['wordmi'] - 1:+.1%}")
quote(PROSE, "A median misses at k 0", "3", str(G["k000"]["misses"]))
quote(PROSE, "A median misses at k 1", "4", str(G["k100"]["misses"]))
quote(PROSE, "B median misses at k 0 (from t505.log)", "4", str(misses_b0))
quote(PROSE, "B median misses at k 1", "5", str(R["B"]["misses"]))
quote(PROSE, "A median misses at k .5", "2", str(G["k050"]["misses"]))
quote(PROSE, "A word-pair MI excess at k .5", "+.015", bits(G["k050"]["wordmi"]))
quote(PROSE, "near-repeats within 25% at every k on A", "True", str(all(c["near_ok"] for c in G.values())))
quote(PROSE, "near-repeats within 25% on B at k 1", "True", str(R["B"]["near_ok"]))
quote(PROSE, "B reaches a third of Voynich B", "0.33", f"{R['B']['wordmi'] / V['B']['wordmi']:.2f}")
for i, v in enumerate("+0.002 +0.250 +0.345 +0.222 +0.002 +0.328 +0.260 +0.333".split()):
    quote(PROSE, f"exploratory table cell {i + 1}", v, diag[i])

with open(W / "results/t1072/compared.csv", "w", newline="") as out:
    w = csv.writer(out, lineterminator="\n"); w.writerow(("source", "where", "t505", "replay", "same")); w.writerows(rows)
for src in dict.fromkeys(r[0] for r in rows):
    r = [x for x in rows if x[0] == src]
    print(f"{src}: {len(r)} compared, {sum(x[4] == 'NO' for x in r)} differ")
bad = [r for r in rows if r[4] == "NO"]
drift = [r for r in bad if re.search(r"traits\[\d\]\.drift\[[01]\]$", r[1])]
print(f"total {len(rows)}, differ {len(bad)}, of which drift {len(drift)}")

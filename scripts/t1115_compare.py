"""T1115. Compare the T829 replay with its committed results. Usage: t1115_compare.py
Writes compare.csv (quoted numbers) and prints JSON and byte comparisons.
"""
import csv
import json
from pathlib import Path

res = Path(__file__).resolve().parents[1] / "results"
old, new = res / "t829", res / "t1115/replay"
load = lambda d, n: json.loads((d / f"{n}.json").read_text())


def walk(a, b, path):
    """(path, logged, replayed) for every leaf of the replayed value."""
    if isinstance(b, dict):
        for k in b:
            yield from walk(a[k], b[k], f"{path}.{k}")
    elif isinstance(b, list):
        assert len(a) == len(b), path
        for k, v in enumerate(b):
            yield from walk(a[k], v, f"{path}.{k}")
    else:
        yield path, a, b


for n in ("fixture", "placebo", "score", "gate", "after"):
    leaves = list(walk(load(old, n), load(new, n), n))
    bad = [x for x in leaves if x[1] != x[2]]
    same = (old / f"{n}.json").read_bytes() == (new / f"{n}.json").read_bytes()
    print(f"{n}: {len(leaves)} values, {len(bad)} differ, bytes {'identical' if same else 'differ'}")
    for x in bad:
        print("  ", *x)
a, b = (old / "t829.svg").read_text().splitlines(), (new / "t829.svg").read_text().splitlines()
print(f"svg: {len(a)} and {len(b)} lines, {sum(x != y for x, y in zip(a, b))} differ")
for x, y in zip(a, b):
    if x != y:
        print("  -", x, "\n  +", y)

s, p, g, f = load(new, "score"), load(new, "placebo"), load(new, "gate"), load(new, "after")
rows = []


def q(name, logged, value, spec="+.3f"):
    got = format(value, spec)
    for zero in ("+0.", "-0.", "0."):
        if got.startswith(zero):
            got = got.replace("0.", ".", 1)
            break
    rows.append((name, logged, got, "yes" if got == logged else "NO"))


table = {("B", "ZL"): [("+.097", ".001"), ("+.043", ".001"), ("+.019", ".001"), ("+.034", ".001")],
         ("B", "IT"): [("+.093", ".001"), ("+.043", ".001"), ("+.024", ".002"), ("+.043", ".001")],
         ("A", "ZL"): [("+.066", ".001"), ("+.033", ".009"), ("+.025", ".011"), ("+.018", ".11")],
         ("A", "IT"): [("+.075", ".004"), ("+.032", ".020"), ("+.032", ".001"), ("+.032", ".020")]}
holds = ("free", "held", "two last glyphs held", "certain spaces only")
for (lang, file), cells in table.items():
    for hold, (d, pd) in zip(holds, cells):
        got = s[lang][file][hold]
        q(f"{lang} {file} {hold} D", d, got["D"])
        q(f"{lang} {file} {hold} p", pd, got["pD"], f".{len(pd) - 1}f")
for file, call in (("ZL", "supported"), ("IT", "supported")):
    q(f"B {file} call", call, s["B"][file]["call"], "s")
q("verdict", "supported", s["verdict"], "s")
q("B ZL held over free", ".44", s["B"]["ZL"]["held over free"], ".2f")
q("B IT held over free", ".46", s["B"]["IT"]["held over free"], ".2f")
q("B ZL held D (T839)", "+.0426", s["B"]["ZL"]["held"]["D"], "+.4f")
q("B IT held D (T839)", "+.0430", s["B"]["IT"]["held"]["D"], "+.4f")
q("B ZL free D (T839)", "+.0966", s["B"]["ZL"]["free"]["D"], "+.4f")
q("B IT free D (T839)", "+.0934", s["B"]["IT"]["free"]["D"], "+.4f")
q("placebo ZL D", "+.005", p["ZL"]["D"])
q("placebo IT D", "+.003", p["IT"]["D"])
q("placebo ZL p", ".32", p["ZL"]["pD"], ".2f")
q("placebo IT p", ".39", p["IT"]["pD"], ".2f")
q("B ZL movable under hold (%)", "86", 100 * s["B"]["ZL"]["held"]["movable"], ".0f")
q("B ZL E2", "+.002", s["B"]["ZL"]["held"]["E2"])
q("B ZL E3", "-.003", s["B"]["ZL"]["held"]["E3"])
arms = g["ZL"]["arms"]
q("gate ZL match supported", "200", arms["match"]["calls"]["supported"], "d")
q("gate ZL match held D", "+.073", arms["match"]["held"]["D"])
q("gate ZL match free D", "+.096", arms["match"]["free"]["D"])
q("gate ZL junction supported", "0", arms["junction"]["calls"]["supported"], "d")
q("gate ZL junction free calls", "200", arms["junction"]["free"]["called"], "d")
q("gate ZL junction held D", "+.001", arms["junction"]["held"]["D"])
q("after ZL two-glyph planted D", "+.046", f["ZL"]["held"]["D"])
with open(res / "t1115/compare.csv", "w", newline="") as out:
    w = csv.writer(out, lineterminator="\n")
    w.writerow(("quantity", "logged", "replayed", "match"))
    w.writerows(rows)
print(f"quoted: {len(rows)} numbers, {sum(r[3] == 'NO' for r in rows)} differ")
for r in rows:
    if r[3] == "NO":
        print("  ", *r)

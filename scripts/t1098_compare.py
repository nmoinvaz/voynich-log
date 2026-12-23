"""T1098: compare the replay of T701 with results/t701. Usage: t1098_compare.py OLD_DIR NEW_DIR OUT_MD"""
import json
import sys
from pathlib import Path

old, new, out = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])


def leaves(x, path=""):
    if isinstance(x, dict):
        for k, v in x.items():
            yield from leaves(v, f"{path}/{k}")
    elif isinstance(x, list):
        for i, v in enumerate(x):
            yield from leaves(v, f"{path}[{i}]")
    else:
        yield path, x


lines, bad = ["| File | Leaf values | Equal | Byte-identical |", "|---|---:|---:|---|"], 0
for f in ("gate_ZL3b.json", "gate_IT2a.json", "score_ZL3b.json", "score_IT2a.json"):
    a, b = dict(leaves(json.loads((old / f).read_text()))), dict(leaves(json.loads((new / f).read_text())))
    eq = sum(1 for k in a if k in b and a[k] == b[k] and type(a[k]) is type(b[k]))
    bad += (len(a) != eq) + (set(a) != set(b))
    lines.append(f"| {f} | {len(a)} | {eq} | {(old / f).read_bytes() == (new / f).read_bytes()} |")

zs, zg = (json.loads((new / f"{n}_ZL3b.json").read_text()) for n in ("score", "gate"))
iss = json.loads((new / "score_IT2a.json").read_text())
G = zs["groups"]


def oe(g):
    return round(G[g]["total"] / G[g]["exp_total"], 2)


f780 = [  # (what, F780 states, replay gives)
    ("ZL 1|H O/E", 1.37, oe("1|H")), ("ZL 1|P O/E", 1.42, oe("1|P")), ("ZL 2|B O/E", 1.50, oe("2|B")), ("ZL 2|H O/E", 1.41, oe("2|H")),
    ("ZL 1|H O", 239, G["1|H"]["total"]), ("ZL 1|H E", 174.4, round(G["1|H"]["exp_total"], 1)),
    ("ZL 1|P O", 38, G["1|P"]["total"]), ("ZL 1|P E", 26.8, round(G["1|P"]["exp_total"], 1)),
    ("ZL 2|B O", 158, G["2|B"]["total"]), ("ZL 2|B E", 105.2, round(G["2|B"]["exp_total"], 1)),
    ("ZL 2|H O", 31, G["2|H"]["total"]), ("ZL 2|H E", 22.0, round(G["2|H"]["exp_total"], 1)),
    ("ZL 3|S O", 116, G["3|S"]["total"]), ("ZL 3|S E", 99.3, round(G["3|S"]["exp_total"], 1)),
    ("ZL 3|S O/E", 1.17, oe("3|S")), ("ZL 3|S p", 0.0002, round(G["3|S"]["p"], 4)),
    ("ZL 2+3|H-B O/E", 1.45, oe("2+3|H-B")),
    ("ZL p, hand groups 1|H, 1|P, 2|B (floor)", 0.0001, max(round(G[g]["p"], 4) for g in ("1|H", "1|P", "2|B"))),
    ("ZL 2|H p", 0.0006, round(G["2|H"]["p"], 4)),
    ("ZL hand groups gated 20/20", 5, sum(zg["groups"][g]["detected"] == 20 for g in ("1|H", "1|P", "2|B", "2|H", "3|S"))),
    ("ZL false calls in 1|P", 1, zg["groups"]["1|P"]["false"]),
    ("ZL false calls, all other groups", 0, sum(v.get("false", 0) for g, v in zg["groups"].items() if g != "1|P" and g != "*|P")),
    ("ZL verdict", "hand 1 across sections; hand 2 across sections; hand 3 untestable", zs["verdict"]),
    ("IT2a verdict (notes.md: agrees)", "hand 1 across sections; hand 2 across sections; hand 3 untestable", iss["verdict"]),
]
bad += sum(a != b for _, a, b in f780)
lines += ["", "| F780 / notes number | Stated | Replay | Match |", "|---|---|---|---|"]
lines += [f"| {w} | {a} | {b} | {'yes' if a == b else 'NO'} |" for w, a, b in f780]

lines += ["", "| Reading | Group | O | E | O/E | p | Gate detected | Old = replay |", "|---|---|---:|---:|---:|---:|---:|---|"]
for n in ("ZL3b", "IT2a"):
    s, g = json.loads((new / f"score_{n}.json").read_text()), json.loads((new / f"gate_{n}.json").read_text())
    so = json.loads((old / f"score_{n}.json").read_text())
    for lab, v in s["groups"].items():
        same = v == so["groups"][lab] and g["groups"][lab] == json.loads((old / f"gate_{n}.json").read_text())["groups"][lab]
        lines.append(f"| {n} | {lab} | {v['total']} | {v['exp_total']:.1f} | {v['total'] / v['exp_total']:.3f} | {round(v['p'], 4) if 'p' in v else '-'} | {g['groups'][lab].get('detected', '-')} | {'yes' if same else 'NO'} |")
        bad += not same
out.write_text("\n".join(lines) + "\n")
print("\n".join(lines))
print("mismatches:", bad)
sys.exit(bad != 0)

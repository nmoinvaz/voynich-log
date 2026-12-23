"""T1073: compare the replayed T513 files and numbers with the logged ones. Usage: t1073_compare.py LOGGED REPLAY"""
import json, re, sys
from pathlib import Path

old, new = Path(sys.argv[1]), Path(sys.argv[2])
names = sorted(p.name for p in old.iterdir() if p.name != "plan.md")
same = [n for n in names if (new / n).exists() and (old / n).read_bytes() == (new / n).read_bytes()]
print(f"files byte-identical: {len(same)} of {len(names)}")
for n in names:
    if n not in same:
        a, b = (old / n).read_text().splitlines(), (new / n).read_text().splitlines()
        d = [(i + 1, x, y) for i, (x, y) in enumerate(zip(a, b)) if x != y]
        print(f"{n}: {len(a)} and {len(b)} lines, {len(d)} differ")
        for i, x, y in d[:20]:
            print(f"  line {i}\n    logged  {x[:200]}\n    replay  {y[:200]}")
NUM = re.compile(r"[-+]?(?:\d[\d,]*)?\.?\d+%?")


def val(x): return float(x.replace(",", "").rstrip("%"))


written = len((new / "t513.md").read_text().splitlines())
a, b = (NUM.findall("\n".join((d / "t513.md").read_text().splitlines()[:written])) for d in (old, new))
print(f"t513.md lines 1-{written}: {len(a)} numbers logged, {len(b)} replayed, {sum(x == y for x, y in zip(a, b))} equal")
hand = NUM.findall("\n".join((old / "t513.md").read_text().splitlines()[written:]))
seen = {val(y) for y in b}
print(f"t513.md hand-written rest: {len(hand)} numbers, no equal value in the replayed report:",
      [x for x in hand if val(x) not in seen])

R = json.load(open(new / "t513.json"))
A, B = (list(R["results"][L].values()) for L in "AB")
T510 = json.load(open(old.parent / "t510" / "t510.json"))["grid"].values()


def f(x): return f"{x:+.3f}".replace("0.", ".", 1)


rows = [
    ("A MI at k 0 to 1", "+.010/+.018/+.058/+.128/+.234", "/".join(f(c["wordmi"]) for c in A)),
    ("A edge at k 0 to 1", "+.141/+.315/+.600/+.975/+1.512", "/".join(f(c["edge"]) for c in A)),
    ("A misses at k 0 to 1", "3/6/4/5/5", "/".join(str(c["misses"]) for c in A)),
    ("A singletons, k 0 to k 1", "61.3 to 53.5%", f"{A[0]['gate']['single'] * 100:.1f} to {A[-1]['gate']['single']:.1%}"),
    ("Voynich A MI, edge", "+.060, +.138", f"{f(R['voynich']['A']['wordmi'])}, {f(R['voynich']['A']['edge'])}"),
    ("T510 best A MI (from t510.json)", "+.034", f(max(c["wordmi"] for c in T510))),
    ("B k .5 MI, edge, misses", "+.045, +.507, 6", f"{f(B[2]['wordmi'])}, {f(B[2]['edge'])}, {B[2]['misses']}"),
    ("Voynich B MI, edge", "+.082, +.250", f"{f(R['voynich']['B']['wordmi'])}, {f(R['voynich']['B']['edge'])}"),
    ("chosen k, verdict", "0.5, refuted", f"{R['chosen']}, {R['verdict']}"),
]
print("\n| F618 number | logged | replayed | match |\n|---|---|---|---|")
for n, x, y in rows:
    print(f"| {n} | {x} | {y} | {'yes' if x == y else 'NO'} |")

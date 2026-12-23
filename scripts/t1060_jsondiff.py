"""T1060: list the leaves where two JSON files differ. Usage: t1060_jsondiff.py LOGGED REPLAY OUT.csv"""
import csv, json, sys

a, b = json.load(open(sys.argv[1])), json.load(open(sys.argv[2]))
diffs, total = [], 0


def walk(x, y, path):
    global total
    if isinstance(x, dict) and isinstance(y, dict) and x.keys() == y.keys():
        for k in x: walk(x[k], y[k], f"{path}/{k}")
    elif isinstance(x, list) and isinstance(y, list) and len(x) == len(y):
        for i, (p, q) in enumerate(zip(x, y)): walk(p, q, f"{path}/{i}")
    else:
        total += 1
        if x != y:
            num = all(isinstance(v, (int, float)) for v in (x, y))
            diffs.append((path, x, y, abs(x - y) if num else ""))


walk(a, b, "")
with open(sys.argv[3], "w", newline="") as f:
    w = csv.writer(f, lineterminator="\n"); w.writerow(["path", "logged", "replayed", "abs_diff"]); w.writerows(diffs)
print(f"{len(diffs)} of {total} leaves differ; largest abs diff "
      f"{max((d[3] for d in diffs if d[3] != ''), default=0):.3g}; non-numeric {sum(d[3] == '' for d in diffs)}")
for d in diffs[:12]: print(*d, sep=" | ")
print(sorted({d[0].rsplit('/', 1)[-1] for d in diffs}))

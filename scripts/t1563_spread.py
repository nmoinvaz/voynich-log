"""Largest difference between the values of several result files. Usage: t1563_spread.py FILE..."""
import json, sys


def flat(x, k=""):
    if isinstance(x, dict):
        for n, v in x.items():
            yield from flat(v, f"{k}/{n}")
    else:
        yield k, x


runs = [dict(flat(json.load(open(f)))) for f in sys.argv[1:]]
print(f"{len(runs)} files, {len(runs[0])} values, largest difference "
      f"{max(max(r[k] for r in runs) - min(r[k] for r in runs) for k in runs[0]):.3g}")

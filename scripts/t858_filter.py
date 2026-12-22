"""T858. Does the near() filter written in T842 (retyped here, not imported) agree with a plain
edit-distance count on every pair of once-only words? Usage: t858_filter.py IVTFF_DIR OUTDIR"""
import collections, json, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from t858_recount import read, lev, FILES


def near(a, b):
    if abs(len(a) - len(b)) > 1:
        return False
    head = 0
    while head < min(len(a), len(b)) and a[head] == b[head]:
        head += 1
    if len(a) == len(b):
        return a[head + 1:] == b[head + 1:]
    short, long = sorted((a, b), key=len)
    return short[head:] == long[head + 1:]


out = {}
for name, f in FILES.items():
    types, pages = read(Path(sys.argv[1]) / f, "base")
    ws = []
    for page in pages["B"]:
        for line, *_ in page:
            for w in line:
                if types[w] == 1 and not any("?" in u for u in w):
                    ws.append(w)
    bad, n, pairs = [], 0, 0
    for i in range(len(ws)):
        for j in range(i + 1, len(ws)):
            a, b = ws[i], ws[j]
            if abs(len(a) - len(b)) > 1:
                continue
            pairs += 1
            if near(a, b) != (lev(a, b) == 1):
                bad.append(("".join(a), "".join(b)))
    out[name] = {"once words": len(ws), "pairs tested (length diff <= 1)": pairs, "disagreements": len(bad), "cases": bad[:10]}
    print(name, out[name])
Path(sys.argv[2], "filter.json").write_text(json.dumps(out, indent=1))

"""T089: endings of line-final words in long vs short B lines, with mid-line words of the same lines as baseline.
Usage: t089_end_forms.py REPO BIBLES WORK DL"""
import sys
from collections import Counter
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import vx  # noqa: E402

def cls(w):
    if w.endswith("dy"): return "-dy"
    if w.endswith("in"): return "-in"
    if w.endswith("m"): return "-m"
    if w.endswith("y"): return "other -y"
    if w[-1] in "lr": return "-l/-r"
    return "other"

if __name__ == "__main__":
    vx.setup(sys.argv[1], sys.argv[4])
    f = {"short": Counter(), "long": Counter()}; m = {"short": Counter(), "long": Counter()}
    for r in vx.lines():
        w = r["words"]
        if r["lang"] != "B" or len(w) < 3: continue
        k = "short" if len(w) <= 6 else "long" if len(w) >= 10 else None
        if not k: continue
        f[k][cls(w[-1])] += 1; m[k].update(cls(x) for x in w[1:-1])
    print("| Ending | Line-final, short lines (3-6) | Line-final, long lines (10+) | Change | Mid-line, short | Mid-line, long |\n|---|---:|---:|---:|---:|---:|")
    for c in ("-dy", "-in", "other -y", "-m", "-l/-r", "other"):
        s = lambda d, k: d[k][c] / sum(d[k].values())
        print(f"| {c} | {s(f, 'short'):.1%} | {s(f, 'long'):.1%} | {100 * (s(f, 'long') - s(f, 'short')):+.1f} pts | {s(m, 'short'):.1%} | {s(m, 'long'):.1%} |")
    print(f"lines: short {sum(f['short'].values())}, long {sum(f['long'].values())}")

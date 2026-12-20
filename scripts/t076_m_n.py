"""T076: line-final -m vs -n stems (same method as T075, mirrored), with Latin controls. Usage: t076_m_n.py REPO BIBLES WORK DL"""
import sys
from collections import Counter
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import vx  # noqa: E402
from t063_two_processes import spearman  # noqa: E402

def score(lines, a="m", b="n", unit=list):
    fin = Counter("".join(unit(l[-1])[:-1]) for l in lines if len(l) >= 3 and unit(l[-1])[-1] == a)
    mb = Counter("".join(unit(w)[:-1]) for l in lines if len(l) >= 3 for w in l[1:-1] if unit(w)[-1] == b)
    ma = Counter("".join(unit(w)[:-1]) for l in lines if len(l) >= 3 for w in l[1:-1] if unit(w)[-1] == a)
    keys = [k for k, _ in fin.most_common(20)]; v = [fin[k] for k in keys]
    rb = spearman(v, [mb[k] for k in keys]); ra = spearman(v, [ma[k] for k in keys])
    return sum(fin.values()), rb, ra, rb - ra

if __name__ == "__main__":
    vx.setup(sys.argv[1], sys.argv[4])
    lat = vx.bible("Latin")[:30000]; lines = [lat[i:i + 8] for i in range(0, len(lat), 8)]
    pos = [l[:-1] + [(l[-1][:-1] + "m") if l[-1].endswith("n") else l[-1]] for l in lines]
    print("| Text | Line-final m-words | rho with mid-line n | rho with mid-line m | Difference |\n|---|---:|---:|---:|---:|")
    for name, ls in (("Latin, line-final -n written -m (positive control)", pos), ("Latin, plain (negative control)", lines)):
        n, rb, ra, d = score(ls); print(f"| {name} | {n} | {rb:+.2f} | {ra:+.2f} | {d:+.2f} |")
    for L in "AB":
        n, rb, ra, d = score([r["words"] for r in vx.lines() if r["lang"] == L], unit=vx.glyphs)
        print(f"| Voynich {L} | {n} | {rb:+.2f} | {ra:+.2f} | {d:+.2f} |")

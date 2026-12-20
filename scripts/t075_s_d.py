"""T075: are line-initial s-words a line-start form of d-words? Usage: t075_s_d.py REPO BIBLES WORK DL"""
import sys
from collections import Counter
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import vx  # noqa: E402
from t063_two_processes import spearman  # noqa: E402

def score(lines, a="s", b="d", unit=list):
    ini = Counter("".join(unit(l[0])[1:]) for l in lines if len(l) >= 3 and unit(l[0])[0] == a)
    mb = Counter("".join(unit(w)[1:]) for l in lines if len(l) >= 3 for w in l[1:-1] if unit(w)[0] == b)
    ma = Counter("".join(unit(w)[1:]) for l in lines if len(l) >= 3 for w in l[1:-1] if unit(w)[0] == a)
    keys = [k for k, _ in ini.most_common(30)]
    v = [ini[k] for k in keys]; rb = spearman(v, [mb[k] for k in keys]); ra = spearman(v, [ma[k] for k in keys])
    return sum(ini.values()), rb, ra, rb - ra

if __name__ == "__main__":
    vx.setup(sys.argv[1], sys.argv[4])
    lat = vx.bible("Latin")[:30000]; lines = [lat[i:i + 8] for i in range(0, len(lat), 8)]
    pos = [[("s" + l[0][1:]) if l[0].startswith("d") else l[0]] + l[1:] for l in lines]
    print("| Text | Line-initial s-words | rho with mid-line d | rho with mid-line s | Difference |\n|---|---:|---:|---:|---:|")
    for name, ls, u in (("Latin, line-initial d written s (positive control)", pos, list), ("Latin, plain (negative control)", lines, list)):
        n, rb, ra, d = score(ls, unit=u); print(f"| {name} | {n} | {rb:+.2f} | {ra:+.2f} | {d:+.2f} |")
    for L in "AB":
        ls = [r["words"] for r in vx.lines() if r["lang"] == L]
        n, rb, ra, d = score(ls, unit=vx.glyphs); print(f"| Voynich {L} | {n} | {rb:+.2f} | {ra:+.2f} | {d:+.2f} |")

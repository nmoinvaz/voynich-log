"""T068: Naibbe ciphertext (Pliny) on edge coupling, stream rho, local reuse and the 8 measures.
Usage: t068_naibbe.py REPO BIBLES WORK DL"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import compare8 as c8, vx  # noqa: E401,E402
from t045_separators import coupling  # noqa: E402
from t054_selfcite import share  # noqa: E402
from t066_stream import rho  # noqa: E402

def traits(lines):
    flat = [w for l in lines for w in l]; pgs = vx.pages(flat)
    _, e = coupling(pgs, vx.glyphs); r, _ = rho([[vx.glyphs(w) for w in l] for l in lines])
    rel = share(pgs) - sum(share(vx.shuffle_within(pgs, s)) for s in range(5)) / 5
    return e, r, rel

if __name__ == "__main__":
    vx.setup(sys.argv[1], sys.argv[4]); c8.setup(sys.argv[1], sys.argv[4])
    nb = [l.split() for l in open(vx.REPO / "voynich_20261028/controls/generated/naibbe_ciphertext.txt") if l.split()]
    res = {"Naibbe (Pliny)": traits(nb)}
    for L in "AB": res[f"Voynich {L}"] = traits([r["words"] for r in vx.lines() if r["lang"] == L])
    tm = vx.timm(); res["Timm generator"] = traits([tm[i:i + 8] for i in range(0, len(tm), 8)])
    print("| Text | Edge MI excess | Stream rho | Neighbor-relative excess |\n|---|---:|---:|---:|")
    for n, (e, r, rel) in res.items(): print(f"| {n} | {e:+.3f} | {r:+.2f} | {rel:+.1%} |")
    for i, k in enumerate(("edge MI excess", "stream rho", "neighbor-relative excess")):
        a, b = res["Voynich A"][i], res["Voynich B"][i]; lo, hi = min(a, b), max(a, b); w = 0.25 * (hi - lo) if hi > lo else 0.25 * abs(hi)
        lo2, hi2 = lo - max(w, 0.25 * abs(lo)), hi + max(w, 0.25 * abs(hi)); v = res["Naibbe (Pliny)"][i]
        print(f"{k}: Naibbe {v:+.3f}; Voynich band [{lo2:+.3f}, {hi2:+.3f}] -> {'reproduced' if lo2 <= v <= hi2 else 'not reproduced'}")
    print()
    print(c8.header(), end=""); m, ok = c8.score([vx.glyphs(w) for l in nb for w in l]); print(c8.row("Naibbe (Pliny)", m, ok))

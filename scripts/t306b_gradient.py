"""T306 exploratory: the broad gradient (cos + spectral) through the herbal A sheets, by quire, from the full text and each line half.
Usage: t306b_gradient.py REPO BIBLES WORK DL"""
import random, statistics, sys
from collections import defaultdict
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx  # noqa: E402
from t282_sheets import load, MINW  # noqa: E402
from t300_nest2 import layout  # noqa: E402
from t305_seriate import line_lengths, cos_matrix, spectral, rho  # noqa: E402

PERMS = 10000

if __name__ == "__main__":
    mx.setup(sys.argv[1], sys.argv[4]); repo = Path(sys.argv[1])
    words, info, order, pos = load(repo); lay = layout(words, info, order); LL = line_lengths(repo)
    keep = [k for k in order if len(words[k]) >= MINW and info[k].get("L") in ("A", "B") and k in lay]
    units = defaultdict(list)
    for k in keep: units[(info[k]["Q"], lay[k][2])].append(k)
    for u in units: units[u].sort(key=lambda k: (lay[k][3], k[1] == "v"))
    herbal = [u for u in sorted(units, key=lambda u: order.index(units[u][0])) if all(info[k]["L"] == "A" and info[k].get("H") == "1" and info[k].get("I") == "H" for k in units[u])]
    def text(u, half):
        out = []
        for k in units[u]:
            i = 0
            for li, m in enumerate(LL[k]):
                if half is None or li % 2 == half: out += words[k][i:i + m]
                i += m
        return out
    quires = sorted({u[0] for u in herbal}, key=lambda q: min(order.index(units[u][0]) for u in herbal if u[0] == q))
    print("## T306 exploratory: broad gradient through the herbal A sheets (cos + spectral), oriented so it rises with binding order\n")
    print("| Text | |rho| with binding (sheet level) | Permutation p | " + " | ".join(f"Quire {q} mean rank" for q in quires) + " |\n|---|---:|---:|" + "---:|" * len(quires))
    for label, h in (("full text", None), ("odd lines", 0), ("even lines", 1)):
        o = [herbal[i] for i in spectral(cos_matrix([text(u, h) for u in herbal]))]
        if rho(o, herbal) < 0: o = o[::-1]
        r = rho(o, herbal); rnd = random.Random(17); ge = 0
        for _ in range(PERMS):
            s = herbal[:]; rnd.shuffle(s); ge += abs(rho(s, herbal)) >= abs(r) - 1e-12
        rk = {u: i + 1 for i, u in enumerate(o)}
        print(f"| {label} | {r:.3f} | {(ge + 1) / (PERMS + 1):.4f} | " + " | ".join(f"{statistics.mean(rk[u] for u in herbal if u[0] == q):.1f}" for q in quires) + " |")
        if h is None: full = o
    print("\nFull-text order: " + " -> ".join(f"{u[0]}{u[1]}" for u in full))

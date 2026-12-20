"""T225: strip a glyphs from the start and b from the end (0-2 each); which (a, b) gives the strongest core links?
Usage: t225_grid.py REPO BIBLES WORK DL"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx, vx  # noqa: E402
from anomaly_map import one_off  # noqa: E402
from scorecard import structure, skeleton, wrap_into, words, mean_len  # noqa: E402
from t215_217_218 import Model4, pairs_in_lines  # noqa: E402
from t221_solver2 import full_bible  # noqa: E402

GRID = [(a, b) for a in range(3) for b in range(3)]

def cut(w, a, b):
    c = w[a:len(w) - b] if b else w[a:]
    return c or ("-",)

def grid(T):
    pairs = [(x, y) for x, y in pairs_in_lines(T) if x != y and not one_off(x, y)]
    return {(a, b): mx.pair_excess([(cut(x, a, b), cut(y, a, b)) for x, y in pairs], reps=3) for a, b in GRID}, len(pairs)

if __name__ == "__main__":
    mx.setup(sys.argv[1], sys.argv[4]); V = {L: structure(L) for L in "AB"}
    bw = full_bible(Path(sys.argv[2])); n = sum(len(ln) for pg in V["B"] for para in pg for ln in para)
    m4 = Model4(V["B"], bw[200000:200000 + n], 1).generate(3, 27)
    la = [tuple(w) for w in bw[:60000]]; lat = wrap_into(la, skeleton(V["B"]), mean_len(la[:20000]) / mean_len(words(V["B"])))
    tm = wrap_into([tuple(vx.glyphs(w)) for w in vx.timm()], skeleton(V["A"]), 1.0)
    print("## T225: how many glyphs adapt at each end?\n\nMI excess of core pairs (near-copy pairs removed); a = glyphs off the start, b = off the end. Best per text in bold.\n")
    print("| Text | Pairs | " + " | ".join(f"a{a} b{b}" for a, b in GRID) + " | Best |\n|---|---:|" + "---:|" * (len(GRID) + 1))
    for name, T in [("Model 4 (control, want a1 b0)", m4), ("Latin (control, want a0 b0)", lat), ("Timm generator", tm), ("Voynich A", V["A"]), ("Voynich B", V["B"])]:
        g, n = grid(T); best = max(g, key=g.get)
        print(f"| {name} | {n:,} | " + " | ".join((f"**{g[k]:+.3f}**" if k == best else f"{g[k]:+.3f}") for k in GRID) + f" | a{best[0]} b{best[1]} |", flush=True)
    print()

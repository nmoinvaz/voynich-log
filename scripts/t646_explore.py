"""T646, exploratory, written after the GC scores: how firm are the two rows that moved most, 7b (T369) and 1b (T225)?

For ZL, IT2a and GC2a, each served in ZL's place to the scripts' own functions:
  7b  R end-end at 10 seeds; the same with one word split learned from all three readings; a 20-block page jackknife.
  1b  MI excess of a1b1 minus a1b0 with a 20-block page jackknife.
The jackknife deletes every 20th page in turn. The GC - ZL difference deletes the same pages in both.

Usage: t646_explore.py REPO BIBLES WORK DL"""
import collections, math, random, statistics, sys, tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent)); sys.dont_write_bytecode = True
REPO, DL = Path(sys.argv[1]).resolve(), sys.argv[4]
sys.argv.append("--page")
import mx  # noqa: E402
import t646_run as W  # noqa: E402
import t362_square as Q  # noqa: E402
import t368_agreement as G  # noqa: E402
import t225_grid as D  # noqa: E402
from scorecard import structure  # noqa: E402

B, SEEDS = 20, range(368, 378)


def se(full, parts):
    m = statistics.mean(parts); return math.sqrt((B - 1) / B * sum((x - m) ** 2 for x in parts))


def blocks(pages):
    p = list(dict.fromkeys(pages)); return {g: i % B for i, g in enumerate(p)}


def main():
    mx.setup(sys.argv[1], DL); data = REPO / "voynich_20261028/data"; U, S = {}, {}; import builtins, io
    real = builtins.open
    with tempfile.TemporaryDirectory() as tmp:
        f = Path(tmp) / "GC-eva.txt"; W.gc_file(DL, f)
        for n, p in (("ZL", data / "ZL3b-n.txt"), ("IT2a", data / "IT2a-n.txt"), ("GC2a", f)):
            W.swap(p)
            for l in "AB": U[n, l] = Q.layout_units(REPO, l); S[n, l] = structure(l)
            builtins.open = io.open = real
    print("## T646 exploratory: rows 7b and 1b\n\n### 7b, ending-to-ending link within page (T369's R)\n")
    print("| Layout | Text | R, mean of 10 seeds (range) | Jackknife SE | R, shared word split |\n|---|---|---:|---:|---:|"); keep = {}
    own = Q.symbols
    for l in "AB":
        pool = [u for n in ("ZL", "IT2a", "GC2a") for u in U[n, l]]; shared = own(pool)
        blk = blocks([u["page"] for u in pool])
        for n in ("ZL", "IT2a", "GC2a"):
            r = [G.ee(U[n, l], random.Random(s))[0] for s in SEEDS]
            jk = [G.ee([u for u in U[n, l] if blk[u["page"]] != b], random.Random(368))[0] for b in range(B)]
            Q.symbols = lambda units: shared
            sh = statistics.mean(G.ee(U[n, l], random.Random(s))[0] for s in SEEDS); Q.symbols = own
            keep[n, l] = (statistics.mean(r), jk)
            print(f"| {l} | {n} | {statistics.mean(r):.3f} ({min(r):.3f}-{max(r):.3f}) | {se(0, jk):.3f} | {sh:.3f} |", flush=True)
    print("\n| Layout | Difference | R | Jackknife SE | z |\n|---|---|---:|---:|---:|")
    for l in "AB":
        for a, b in (("GC2a", "ZL"), ("GC2a", "IT2a"), ("IT2a", "ZL")):
            d = keep[a, l][0] - keep[b, l][0]; s = se(0, [x - y for x, y in zip(keep[a, l][1], keep[b, l][1])]); print(f"| {l} | {a} - {b} | {d:+.3f} | {s:.3f} | {d / s:.1f} |")
    print("\n### 1b, how many glyphs adapt (T225's grid)\n\n| Layout | Text | Best cut | a1b1 - a1b0 | Jackknife SE | z |\n|---|---|---|---:|---:|---:|")
    for l in "AB":
        for n in ("ZL", "IT2a", "GC2a"):
            T = S[n, l]; g, _ = D.grid(T); d = g[1, 1] - g[1, 0]; best = max(g, key=g.get); jk = []
            for b in range(B): h, _ = D.grid([pg for i, pg in enumerate(T) if i % B != b]); jk.append(h[1, 1] - h[1, 0])
            print(f"| {l} | {n} | a{best[0]}b{best[1]} | {d:+.3f} | {se(0, jk):.3f} | {d / se(0, jk):.1f} |", flush=True)


if __name__ == "__main__":
    main()

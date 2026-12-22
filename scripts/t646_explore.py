"""T646, exploratory, written after the GC scores: how firm are the two rows that moved most, 7b (T369) and 1b (T225)?

For ZL, IT2a and GC2a, each served in ZL's place to the scripts' own functions:
  7b  R end-end at 10 seeds; the same with one word split learned from all three readings; a 20-block page jackknife.
      Then R on the lines where ZL and GC2a hold the same number of words, and on the rest: is it the spaces?
  1b  MI excess of a1b1 minus a1b0 with a 20-block page jackknife.
The jackknife deletes every 20th page in turn. The GC - ZL difference deletes the same pages in both.

Usage: t646_explore.py REPO BIBLES WORK DL"""
import builtins, io, math, random, re, statistics, sys, tempfile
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


def count(raw):
    """Words of a paragraph line as the T325 loader keeps them, or None for any other line."""
    m = re.match(r"<(f\d+[rv]\d?)\.(\d+),[@+*=~&]?P\w?>\s*(.*)", raw)
    if not m: return None
    t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", m[3]).replace("<->", ".")
    t = re.sub(r"\{([^}]*)\}", r"\1", re.sub(r"<[^>]*>", "", t)).replace(",", ".")
    return (m[1], int(m[2])), sum(bool(re.fullmatch(r"[a-z]+", w)) for w in t.split("."))


def spacing(zl, gc, tmp):
    """Units of both readings on the lines with equal and with unequal word counts."""
    C = [dict(c for c in map(count, Path(p).read_text(encoding="utf-8").splitlines()) if c) for p in (zl, gc)]
    out, n = {}, {}
    for kind, want in (("equal", True), ("unequal", False)):
        keep = {k for k in C[0].keys() & C[1].keys() if (C[0][k] == C[1][k]) == want}; n[kind] = len(keep)
        for name, p in (("ZL", zl), ("GC2a", gc)):
            L = [r for r in Path(p).read_text(encoding="utf-8").splitlines() if r.startswith("<f") and (not count(r) and "." not in r.split(">")[0] or count(r) and count(r)[0] in keep)]
            f = Path(tmp) / f"{name}-{kind}.txt"; f.write_text("\n".join(L) + "\n", encoding="utf-8"); real = builtins.open; W.swap(f)
            for l in "AB": out[name, kind, l] = Q.layout_units(REPO, l)
            builtins.open = io.open = real
    return out, n


def main():
    mx.setup(sys.argv[1], DL); data = REPO / "voynich_20261028/data"; U, S = {}, {}
    real = builtins.open
    with tempfile.TemporaryDirectory() as tmp:
        f = Path(tmp) / "GC-eva.txt"; W.gc_file(DL, f)
        for n, p in (("ZL", data / "ZL3b-n.txt"), ("IT2a", data / "IT2a-n.txt"), ("GC2a", f)):
            W.swap(p)
            for l in "AB": U[n, l] = Q.layout_units(REPO, l); S[n, l] = structure(l)
            builtins.open = io.open = real
        P, same = spacing(data / "ZL3b-n.txt", f, tmp)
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
    print(f"\nLines with the same word count in ZL and GC2a: {same['equal']}; with another count: {same['unequal']}. One word split for all, learned from the three full readings.\n")
    print("| Layout | Lines | ZL R | GC2a R | Difference | Jackknife SE | z |\n|---|---|---:|---:|---:|---:|---:|")
    for l in "AB":
        shared = own([u for m in ("ZL", "IT2a", "GC2a") for u in U[m, l]]); Q.symbols = lambda units: shared
        for kind in ("equal", "unequal"):
            a, b = P["ZL", kind, l], P["GC2a", kind, l]; blk = blocks([u["page"] for u in a + b])
            R = [statistics.mean(G.ee(x, random.Random(s))[0] for s in SEEDS) for x in (a, b)]
            jk = [G.ee([u for u in b if blk[u["page"]] != k], random.Random(368))[0] - G.ee([u for u in a if blk[u["page"]] != k], random.Random(368))[0] for k in range(B)]
            print(f"| {l} | {kind} | {R[0]:.3f} | {R[1]:.3f} | {R[1] - R[0]:+.3f} | {se(0, jk):.3f} | {(R[1] - R[0]) / se(0, jk):.1f} |", flush=True)
        Q.symbols = own
    print("\n### 1b, how many glyphs adapt (T225's grid)\n\n| Layout | Text | Best cut | a1b1 - a1b0 | Jackknife SE | z |\n|---|---|---|---:|---:|---:|")
    for l in "AB":
        for n in ("ZL", "IT2a", "GC2a"):
            T = S[n, l]; g, _ = D.grid(T); d = g[1, 1] - g[1, 0]; best = max(g, key=g.get); jk = []
            for b in range(B): h, _ = D.grid([pg for i, pg in enumerate(T) if i % B != b]); jk.append(h[1, 1] - h[1, 0])
            print(f"| {l} | {n} | a{best[0]}b{best[1]} | {d:+.3f} | {se(0, jk):.3f} | {d / se(0, jk):.1f} |", flush=True)


if __name__ == "__main__":
    main()

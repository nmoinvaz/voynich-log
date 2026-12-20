"""T247: is the Voynich vocabulary a Huffman-like code (prefix-free, length tracks rarity)?
Usage: t247_huffman.py REPO BIBLES WORK DL"""
import heapq, itertools, json, math, random, sys
from collections import Counter
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx, vx  # noqa: E402
from scorecard import structure, skeleton, words, mean_len  # noqa: E402
from codebook_models import edge_ratio  # noqa: E402
from t231_naibbe_hybrid import Naibbe  # noqa: E402
from t241_contest import plain_words, Codebook, units, generate  # noqa: E402

def huffman(freq, k=20):
    syms = [chr(ord("a") + i) for i in range(k)]; cnt = itertools.count(); h = [(f, next(cnt), [w]) for w, f in freq.items()]
    while (len(h) - 1) % (k - 1): h.append((0, next(cnt), []))
    heapq.heapify(h); code = {w: "" for w in freq}
    while len(h) > 1:
        grp = [heapq.heappop(h) for _ in range(min(k, len(h)))]
        for s, (_, _, ws) in zip(syms, grp):
            for w in ws: code[w] = s + code[w]
        heapq.heappush(h, (sum(g[0] for g in grp), next(cnt), [w for g in grp for w in g[2]]))
    return {w: tuple(c) for w, c in code.items()}

def ranks(x):
    o = sorted(range(len(x)), key=lambda i: x[i]); r = [0.0] * len(x); i = 0
    while i < len(o):
        j = i
        while j + 1 < len(o) and x[o[j + 1]] == x[o[i]]: j += 1
        for t in range(i, j + 1): r[o[t]] = (i + j) / 2
        i = j + 1
    return r

def spearman(a, b):
    ra, rb = ranks(a), ranks(b); n = len(a); ma, mb = sum(ra) / n, sum(rb) / n
    num = sum((x - ma) * (y - mb) for x, y in zip(ra, rb)); return num / (sum((x - ma) ** 2 for x in ra) * sum((y - mb) ** 2 for y in rb)) ** .5

def measure(ws):
    c = Counter(ws); T = [w for w, n in c.items() if n >= 3]; S = set(T)
    pref = sum(any(w[:i] in S for i in range(1, len(w))) for w in T)  # w has a proper prefix that is a type
    p1 = sum(1 for w in T if any(w[:i] in S for i in range(1, len(w)))) / len(T)
    rho = spearman([len(w) for w in T], [math.log(c[w]) for w in T])
    n = sum(c.values()); H = -sum(v / n * math.log2(v / n) for v in c.values()); k = len({g for w in ws for g in w})
    eff = H / (sum(len(w) for w in ws) / len(ws) * math.log2(k))
    return len(T), p1, rho, eff, k

if __name__ == "__main__":
    mx.setup(sys.argv[1], sys.argv[4]); repo, bib, dl = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[4]); res = Path(sys.argv[3]).parent / "results"
    V = {L: structure(L) for L in "AB"}; W = {L: words(V[L]) for L in "AB"}
    la = [tuple(w) for w in vx.bible("Latin")]; hc = huffman(Counter(la[:60000])); hl = [hc[w] for w in la[:60000]]
    tm = [tuple(vx.glyphs(w)) for w in vx.timm()]; nb = [tuple(vx.glyphs(w)) for l in open(repo / "voynich_20261028/controls/generated/naibbe_ciphertext.txt") for w in l.split()]
    N = Naibbe(repo / "voynich_20261028/controls/references/naibbe_tables.csv"); gw = plain_words("German", bib, dl); half = len(gw) // 2
    cfg = json.loads((res / "t241/German__W.json").read_text())["layouts"]; hyb = {}
    for L, part in (("B", gw[:half]), ("A", gw[half:])):
        CB = Codebook(V[L], N, part, 0); toks = units(part, CB.code, random.Random(20261218)); sk = skeleton(V[L]); r = edge_ratio(V[L])
        T0, _ = generate(N, CB, toks, sk, 1.0, r, 0, 0, 3, 1); sc = mean_len([w for pg in T0 for p in pg for l in p for w in l]) / mean_len(W[L])
        T, _ = generate(N, CB, toks, sk, sc, r, cfg[L]["beta"], cfg[L]["gamma"], cfg[L]["sigma"], 7); hyb[L] = [w for pg in T for p in pg for l in p for w in l]
    print("## T247: is the vocabulary a Huffman-like code?\n\nTypes used >= 3 times; equal token counts per layout.\n")
    print("| Text | Types (>= 3 uses) | P1: types that begin with another type | P2: rho, length vs log count | P3: code efficiency | Alphabet |\n|---|---:|---:|---:|---:|---:|")
    out = {}
    for L in "AB":
        n = len(W[L])
        for name, t in ((f"Control: Huffman code of Latin words ({L} size)", hl[:n]), (f"Latin ({L} size)", la[:n]), (f"Naibbe ({L} size)", nb[:n]),
                        (f"Timm ({L} size)", tm[:n]), (f"German window hybrid ({L})", hyb[L][:n]), (f"Voynich {L}", W[L])):
            k, p1, rho, eff, a = measure(t); out[name] = (p1, rho)
            print(f"| {name} | {k:,} | {p1:.1%} | {rho:+.2f} | {eff:.2f} | {a} |")
    print()
    for L in "AB":
        h = out[f"Control: Huffman code of Latin words ({L} size)"]; v = out[f"Voynich {L}"]
        verdict = "Huffman-like" if v[0] <= h[0] + .05 and v[1] <= -.5 else ("refuted" if v[0] >= .2 else "neither")
        print(f"- Voynich {L}: P1 {v[0]:.1%} (control {h[0]:.1%}), rho {v[1]:+.2f} -> {verdict}")
    print()

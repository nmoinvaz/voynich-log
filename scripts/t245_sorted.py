"""T245 (exploratory): sort the vocabulary alphabetically (and by ending) and look for patterns, with controls.
Usage: t245_sorted.py REPO BIBLES WORK DL"""
import json, random, sys
from collections import Counter
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx, vx  # noqa: E402
from scorecard import structure, skeleton, words, mean_len  # noqa: E402
from codebook_models import edge_ratio  # noqa: E402
from t231_naibbe_hybrid import Naibbe, one_edit  # noqa: E402
from t241_contest import plain_words, Codebook, units, generate  # noqa: E402

def s(w): return "".join(w)

def stats(ws):
    c = Counter(ws); types = list(c)
    fw = sorted(types); rv = sorted(types, key=lambda w: w[::-1])
    adj = lambda L: sum(one_edit(a, b) for a, b in zip(L, L[1:])) / (len(L) - 1)
    T = set(types); ext = sum(len(w) > 1 and (w[:-1] in T or w[1:] in T) for w in types) / len(types)
    lead = Counter(w[:2] for w in types); top = sum(v for _, v in lead.most_common(10)) / len(types)
    return len(types), adj(fw), adj(rv), ext, top

if __name__ == "__main__":
    mx.setup(sys.argv[1], sys.argv[4]); repo, bib, dl = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[4]); out = Path(sys.argv[3]).parent / "results"
    V = {L: structure(L) for L in "AB"}; W = {L: words(V[L]) for L in "AB"}
    for L in "AB":
        c = Counter(W[L])
        (out / f"t245_sorted_{L}.txt").write_text("\n".join(f"{s(w)}\t{n}" for w, n in sorted(c.items())) + "\n")
        (out / f"t245_by_ending_{L}.txt").write_text("\n".join(f"{s(w):>16}\t{n}" for w, n in sorted(c.items(), key=lambda x: x[0][::-1])) + "\n")
    N = Naibbe(repo / "voynich_20261028/controls/references/naibbe_tables.csv"); ws = plain_words("German", bib, dl); half = len(ws) // 2
    cfg = json.loads((out / "t241/German__W.json").read_text())["layouts"]; hyb = {}
    for L, part in (("B", ws[:half]), ("A", ws[half:])):
        CB = Codebook(V[L], N, part, 0); toks = units(part, CB.code, random.Random(20261218)); sk = skeleton(V[L]); r = edge_ratio(V[L])
        T0, _ = generate(N, CB, toks, sk, 1.0, r, 0, 0, 3, 1); sc = mean_len([w for pg in T0 for p in pg for l in p for w in l]) / mean_len(W[L])
        T, _ = generate(N, CB, toks, sk, sc, r, cfg[L]["beta"], cfg[L]["gamma"], cfg[L]["sigma"], 7); hyb[L] = [w for pg in T for p in pg for l in p for w in l]
    la = [tuple(w) for w in vx.bible("Latin")]; tm = [tuple(vx.glyphs(w)) for w in vx.timm()]
    nb = [tuple(vx.glyphs(w)) for l in open(repo / "voynich_20261028/controls/generated/naibbe_ciphertext.txt") for w in l.split()]
    print("## T245 (exploratory): the vocabulary sorted alphabetically\n\nEqual token counts per layout. Sorted lists: results/t245_sorted_{A,B}.txt and t245_by_ending_{A,B}.txt.\n")
    print("| Text | Tokens | Types | Sorted neighbors one edit apart | Same, sorted by ending | Types that extend another type by one glyph | Types under the 10 commonest 2-glyph starts |\n|---|---:|---:|---:|---:|---:|---:|")
    for L in "AB":
        n = len(W[L])
        for name, t in ((f"Voynich {L}", W[L]), ("Latin Bible", la[:n]), ("German window hybrid", hyb[L][:n]), ("Timm generator", tm[:n]), ("Naibbe", nb[:n])):
            k, a, r, e, top = stats(t); print(f"| {name} ({L} size) | {len(t):,} | {k:,} | {a:.1%} | {r:.1%} | {e:.1%} | {top:.1%} |")
    print("\n### Largest families in Voynich B (types sharing their first two glyphs; top members by count)\n")
    c = Counter(W["B"]); fam = Counter()
    for w in c: fam[w[:2]] += 1
    for p, k in fam.most_common(8):
        mem = sorted([w for w in c if w[:2] == p], key=lambda w: -c[w])[:12]
        print(f"- **{s(p)}-** ({k} types): " + ", ".join(f"{s(w)} {c[w]}" for w in sorted(mem)))
    print()

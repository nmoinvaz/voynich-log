"""T419b2 (exploratory, written after seeing T419b): is the class structure of T419b a paradigm, or the body's edge glyph?
Two worries after the run. (1) The within-page null subtracts the plug-in bias of a full table; a sparse table (each body takes few
endings, as natural stems do) has less bias, so the null over-corrects, which pushes R down and Q3 up (the class plant scored
Q3 1.22). Check: the same R and Q3 with Miller-Madow bias terms from each observed table instead of the null. (2) The Voynich's three
classes may be the body's last glyph choosing the closer (a glyph-to-glyph step inside the word, like ched-y vs cho-l), not stems
sharing a paradigm. Check: excess I(closer; body's last glyph) and I(closer; body's first glyph) as shares of excess
I(closer; body), within-page null as in T419b. In natural text the last letter of a stem says little of its declension.
Usage: t419b2_paradigm_checks.py REPO BIBLES WORK DL OUT.md"""
import collections, math, random, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx  # noqa: E402,F401
from t227_228 import bible_u  # noqa: E402
from t328_gap_junction import lines  # noqa: E402
from t356_vertical_word import pour  # noqa: E402
from t392_cv_language import norm  # noqa: E402
from t419b_paradigms import FILES, G, H, kmeans, mi, pseudo, shuffle_in, split_nat, split_voy, tokens  # noqa: E402

SEED = 41922


def mm(xs, ys):
    n = len(xs); kxy = len(set(zip(xs, ys))); kx = len(set(xs)); ky = len(set(ys))
    return mi(xs, ys) - (kxy - kx - ky + 1) / (2 * n * math.log(2))


def check(T, r, edge):
    P = [t[0] for t in T]; B = [t[1] for t in T]; C = [t[2] for t in T]; h = H(collections.Counter(C))
    nul = [shuffle_in(C, P, r) for _ in range(30)]
    ex = mi(C, B) - statistics.mean(mi(x, B) for x in nul)
    I3, a = kmeans(B, C, 3, r, 20); K = [a[b] for b in B]
    out = dict(R=ex / h, Rmm=mm(C, B) / h, Q3mm=mm(K, C) / mm(B, C))
    for name, f in (("last", lambda b: edge(b)[1]), ("first", lambda b: edge(b)[0])):
        X = [f(b) for b in B]; out[name] = (mi(C, X) - statistics.mean(mi(x, X) for x in nul)) / ex
    out["Q3"] = (I3 - statistics.mean(kmeans(B, x, 3, r, 5)[0] for x in nul[:10])) / ex
    return out


def voy_edge(b):
    u = G.findall(b); return (u[0], u[-1]) if u else ("", "")


def nat_edge(b):
    return (b[:1], b[-1:])


if __name__ == "__main__":
    repo, bib, outp = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), Path(sys.argv[5]); r = random.Random(SEED)
    LS = {k: lines(repo / f) for k, f in FILES.items()}
    nat = {lang: [w for w in (norm(x) for x in bible_u(bib, lang)) if w] for lang in ("Latin", "Italian", "German")}
    md = ["## T419b2 (exploratory): bias check and edge-glyph share of the body-closer tie\n",
          "R and Q3 as in T419b (null-corrected) and with Miller-Madow bias terms from the observed tables. Last / first: excess I(closer; body's last / first glyph) as a share of excess I(closer; body).\n",
          "| Text | R (null) | R (Miller-Madow) | Q3 (null) | Q3 (Miller-Madow) | Body's last glyph share | Body's first glyph share |", "|---|---:|---:|---:|---:|---:|---:|"]
    for lg in "AB":
        LZ = [l for l in LS["ZL"] if l[0] == lg]
        for lang, W in nat.items():
            o = check(tokens(pour(LZ, W), split_nat), r, nat_edge)
            md.append(f"| {lang} in ZL {lg} lines | {o['R']:.3f} | {o['Rmm']:.3f} | {o['Q3']:.2f} | {o['Q3mm']:.2f} | {o['last']:.2f} | {o['first']:.2f} |")
        for k in FILES:
            o = check(tokens([l for l in LS[k] if l[0] == lg], split_voy), r, voy_edge)
            md.append(f"| Voynich {k} {lg} | {o['R']:.3f} | {o['Rmm']:.3f} | {o['Q3']:.2f} | {o['Q3mm']:.2f} | {o['last']:.2f} | {o['first']:.2f} |")
        print(lg, file=sys.stderr, flush=True)
    timm = [tuple(G.findall(w)) for l in open(repo / "voynich_phase6/data/timm_generated_text.txt") if not l.startswith("#") for w in l.split() if w.isalpha()]
    naib = [tuple(G.findall(w)) for w in (repo / "voynich_20261028/controls/generated/naibbe_ciphertext.txt").read_text().split() if w.isalpha()]
    for name, W in (("Timm generator", timm), ("Naibbe cipher", naib)):
        o = check(tokens(pseudo(W), split_voy), r, voy_edge)
        md.append(f"| {name} | {o['R']:.3f} | {o['Rmm']:.3f} | {o['Q3']:.2f} | {o['Q3mm']:.2f} | {o['last']:.2f} | {o['first']:.2f} |")
    outp.parent.mkdir(parents=True, exist_ok=True); outp.write_text("\n".join(md) + "\n"); print("\n".join(md))

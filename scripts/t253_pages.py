"""T253: what differs from page to page? Feature overdispersion, what explains it, page keywords, distinctive words per page.
Usage: t253_pages.py REPO BIBLES WORK DL"""
import json, math, random, re, sys
from collections import Counter, defaultdict
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx, vx  # noqa: E402
from anomaly_map import headers  # noqa: E402
from scorecard import structure, skeleton, words, mean_len  # noqa: E402
from codebook_models import edge_ratio  # noqa: E402
from t177_183 import voy_pages  # noqa: E402
from t223_solver3 import pliny  # noqa: E402
from t231_naibbe_hybrid import Naibbe  # noqa: E402
from t241_contest import plain_words, Codebook, units, generate  # noqa: E402

def s(w): return "".join(w)

def features(allw):
    g = Counter(x for w in allw for x in w); f1 = Counter(w[0] for w in allw); fl = Counter(w[-1] for w in allw)
    st = Counter(w[:2] for w in allw if len(w) >= 2); en = Counter(w[-2:] for w in allw if len(w) >= 2); tw = Counter(allw)
    F = {}
    for x, _ in g.most_common(14): F[f"glyph {x}"] = lambda w, x=x: sum(c == x for c in w) / len(w)
    for x, _ in f1.most_common(8): F[f"starts with {x}"] = lambda w, x=x: float(w[0] == x)
    for x, _ in fl.most_common(6): F[f"ends with {x}"] = lambda w, x=x: float(w[-1] == x)
    for x, _ in st.most_common(8): F[f"start {s(x)}-"] = lambda w, x=x: float(w[:2] == x)
    for x, _ in en.most_common(8): F[f"ending -{s(x)}"] = lambda w, x=x: float(w[-2:] == x)
    for x, _ in tw.most_common(10): F[f"word {s(x)}"] = lambda w, x=x: float(w == x)
    F["word length"] = lambda w: float(len(w))
    return F

def disp(pages, groups, f):
    vals = [[f(w) for w in p] for p in pages]; means = [sum(v) / len(v) for v in vals]; n = [len(v) for v in vals]
    gm = defaultdict(lambda: [0.0, 0]);
    for g, v in zip(groups, vals): gm[g][0] += sum(v); gm[g][1] += len(v)
    return sum(k * (m - gm[g][0] / gm[g][1]) ** 2 for k, m, g in zip(n, means, groups))

def permute(pages, groups, rnd):
    pool = defaultdict(list)
    for p, g in zip(pages, groups): pool[g] += p
    for g in pool: rnd.shuffle(pool[g])
    out, pos = [], Counter()
    for p, g in zip(pages, groups): out.append(pool[g][pos[g]:pos[g] + len(p)]); pos[g] += len(p)
    return out

def eta(pages, labels, f):
    vals = [sum(f(w) for w in p) / len(p) for p in pages]; n = [len(p) for p in pages]; N = sum(n); m = sum(k * v for k, v in zip(n, vals)) / N
    tot = sum(k * (v - m) ** 2 for k, v in zip(n, vals)); gm = defaultdict(lambda: [0.0, 0])
    for l, k, v in zip(labels, n, vals): gm[l][0] += k * v; gm[l][1] += k
    return sum(gm[l][1] * (gm[l][0] / gm[l][1] - m) ** 2 for l in gm) / tot if tot else 0

def keywords(pages):
    c = Counter(w for p in pages for w in p); best = Counter()
    for p in pages:
        for w, k in Counter(p).items(): best[w] = max(best[w], k)
    return sum(1 for w, n in c.items() if n >= 4 and best[w] / n >= .5)

def kw_excess(pages, groups, reps=20, seed=5):
    rnd = random.Random(seed); obs = keywords(pages); null = sum(keywords(permute(pages, groups, rnd)) for _ in range(reps)) / reps
    return obs, null, obs / null if null else float("nan")

def cut(stream, sizes):
    out, i = [], 0
    for n in sizes: out.append(stream[i:i + n]); i += n
    return out

if __name__ == "__main__":
    mx.setup(sys.argv[1], sys.argv[4]); repo, bib, dl = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[4]); rd = Path(sys.argv[3]).parent / "results"
    H = headers(repo); fk = lambda p: (int(re.match(r"f(\d+)", p)[1]), p)
    P = []
    for L in "AB":
        by = voy_pages(L); P += [(p, L, by[p]) for p in sorted(by, key=fk) if len(by[p]) >= 30]
    pages = [w for _, _, w in P]; lab = {k: [H[p].get(k, "?") if k != "L" else L for p, L, _ in P] for k in ("L", "H", "I", "Q")}
    lang = lab["L"]; hs = [f"{a}|{b}|{c}" for a, b, c in zip(lab["L"], lab["H"], lab["I"])]; F = features([w for p in pages for w in p]); rnd = random.Random(1)
    nl = [permute(pages, lang, rnd) for _ in range(50)]; nh = [permute(pages, hs, rnd) for _ in range(50)]
    rows = []
    for name, f in F.items():
        d0 = disp(pages, lang, f); n0 = sum(disp(q, lang, f) for q in nl) / 50; d1 = disp(pages, hs, f); n1 = sum(disp(q, hs, f) for q in nh) / 50
        rows.append((d0 / n0, d1 / n1, name, {k: eta(pages, lab[k], f) for k in ("L", "H", "I", "Q")}))
    print(f"## T253: what differs from page to page?\n\n{len(pages)} pages with >= 30 words (A {lang.count('A')}, B {lang.count('B')}).\n")
    print("### Part 1 (exploratory): page-to-page variation by feature\n\nOverdispersion 1.0 = no more variation than shuffled words. Residual = after removing language x hand x section.\n")
    print("| Feature | Overdispersion | Residual (within hand and section) | Explained by language | Hand | Section | Quire |\n|---|---:|---:|---:|---:|---:|---:|")
    for o, r, name, e in sorted(rows, reverse=True)[:22]:
        print(f"| {name} | {o:.1f} | {r:.1f} | {e['L']:.0%} | {e['H']:.0%} | {e['I']:.0%} | {e['Q']:.0%} |")
    print(f"\nMedian overdispersion {sorted(r[0] for r in rows)[len(rows) // 2]:.1f}; median residual {sorted(r[1] for r in rows)[len(rows) // 2]:.1f}.\n")
    # Part 2: keywords
    V = {L: structure(L) for L in "AB"}; N = Naibbe(repo / "voynich_20261028/controls/references/naibbe_tables.csv"); ws = plain_words("German", bib, dl); half = len(ws) // 2
    pl = [tuple(w) for w in pliny(dl, set(range(20, 28)))]; tm = [tuple(vx.glyphs(w)) for w in vx.timm()]
    print("### Part 2: page keywords (used >= 4 times, at least half on one page)\n\n| Text | Pages | Keywords | Expected if words were shuffled | Excess |\n|---|---:|---:|---:|---:|")
    res = {}
    for L in "AB":
        vp = [w for (_, l, w) in P if l == L]; sizes = [len(p) for p in vp]
        cfg = json.loads((rd / "t241/German__W.json").read_text())["layouts"][L]; part = ws[:half] if L == "B" else ws[half:]
        CB = Codebook(V[L], N, part, 0); toks = units(part, CB.code, random.Random(20261218)); sk = skeleton(V[L]); r = edge_ratio(V[L])
        T0, _ = generate(N, CB, toks, sk, 1.0, r, 0, 0, 3, 1); sc = mean_len([w for pg in T0 for p in pg for l in p for w in l]) / mean_len(words(V[L]))
        mp = [[w for p in pg for l in p for w in l] for pg in generate(N, CB, toks, sk, sc, r, cfg["beta"], cfg["gamma"], cfg["sigma"], 7)[0]]
        cases = [(f"Voynich {L}", vp), (f"Pliny herbal ({L} page sizes)", cut(pl, sizes)), (f"Timm ({L} page sizes)", cut(tm, sizes)), (f"German window hybrid ({L} layout)", [p for p in mp if p])]
        for name, pg in cases:
            pg = [p for p in pg if p]; o, n, x = kw_excess(pg, ["x"] * len(pg)); res[name] = x
            print(f"| {name} | {len(pg)} | {o} | {n:.1f} | {x:.2f} |", flush=True)
    for L in "AB":
        v = res[f"Voynich {L}"]; t = res[f"Timm ({L} page sizes)"]; m = res[f"German window hybrid ({L} layout)"]
        print(f"\n- {L}: Voynich {v:.2f} vs Timm {t:.2f}, model {m:.2f} -> {'content-like page keywords' if v >= 1.5 and v - max(t, m) >= .3 else 'not content-like by the rule'}")
    # Part 3
    out = ["# T253: most distinctive words per page (log-odds vs the rest of its language; words used >= 2 times on the page)\n"]
    tot = {L: Counter(w for (_, l, p) in P if l == L for w in p) for L in "AB"}
    for (pg, L, wsp) in P:
        c = Counter(wsp); n = len(wsp); rest = tot[L]; R = sum(rest.values()) - n
        sc_ = [(math.log((c[w] + .5) / (n - c[w] + .5)) - math.log((rest[w] - c[w] + .5) / (R - rest[w] + c[w] + .5)), w) for w in c if c[w] >= 2]
        h = H.get(pg, {}); out.append(f"- **{pg}** ({L}, hand {h.get('H', '?')}, section {h.get('I', '?')}, quire {h.get('Q', '?')}, {n} words): "
                                      + ", ".join(f"{s(w)} x{c[w]}" for _, w in sorted(sc_, reverse=True)[:5]))
    (rd / "t253_page_words.md").write_text("\n".join(out) + "\n")
    print("\nPer-page distinctive words: results/t253_page_words.md\n")

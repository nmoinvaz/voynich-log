"""T177-T183: topic clustering, last-line fill, one-edit neighbors, independent halves, A vs B, hands 2 vs 3, drift.
Usage: t177_183.py REPO BIBLES WORK DL"""
import html, math, random, re, sys
from collections import Counter, defaultdict
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx, vx  # noqa: E402
from anomaly_map import headers, one_off  # noqa: E402
from t130_133 import zl_lines  # noqa: E402
from t153_odd import dioscorides  # noqa: E402
from t156_161 import voy_paras, js  # noqa: E402
from t106_verse import dante  # noqa: E402

def voy_pages(L):
    by = defaultdict(list)
    for lang, pg, ws, _, _ in zl_lines(vx.REPO):
        if lang == L: by[pg] += [tuple(w) for w in ws]
    return by

def chunks(ws, n=170): return [ws[i:i + n] for i in range(0, len(ws) - n + 1, n)]

def gens(repo):
    tm = [tuple(vx.glyphs(w)) for w in vx.timm()]
    nb = [tuple(vx.glyphs(w)) for l in open(repo / "voynich_20261028/controls/generated/naibbe_ciphertext.txt") for w in l.split()]
    return tm, nb

def spread(pages, minc=20):
    c = Counter(w for p in pages for w in p); N = sum(c.values()); df = Counter(w for p in pages for w in set(p)); r = []
    for w, v in c.items():
        if v < minc: continue
        p = v / N; r.append(df[w] / sum(1 - (1 - p) ** len(d) for d in pages))
    r.sort(); return r[len(r) // 2], len(r)

def t177(repo, dl):
    tm, nb = gens(repo); la = [tuple(w) for w in vx.bible("Latin")]
    cases = [("Voynich A", list(voy_pages("A").values())), ("Voynich B", list(voy_pages("B").values())),
             ("Latin Bible", chunks(la[:60000])), ("Dioscorides", chunks([tuple(w) for c in dioscorides(dl) for w in c][:60000])),
             ("Timm generator", chunks(tm[:40000])), ("Naibbe cipher", chunks(nb[:40000]))]
    print("## T177: do words cluster by topic across pages?\n\n| Text | Pages | Types >= 20 tokens | Median pages found / expected |\n|---|---:|---:|---:|")
    res = {}
    for name, P in cases:
        m, n = spread(P); res[name] = m; print(f"| {name} | {len(P)} | {n} | {m:.2f} |")
    print(); return res

def latin_chapters(bibles):
    raw = (bibles / "Latin.xml").read_text(encoding="utf-8"); ch = {}
    for b, c, seg in re.findall(r"""<seg id=['"]b\.(\w+)\.(\d+)\.\d+['"][^>]*>(.*?)</seg>""", raw, flags=re.S):
        ch.setdefault((b, c), []).extend(tuple(w) for w in re.findall(r"[a-z]+", html.unescape(seg).lower()))
    return list(ch.values())

def t178(bibles, dl):
    widths = [sum(len(w) for w in ln) for L in "AB" for p in voy_paras(L) for ln in p[:-1]]; rnd = random.Random(7)
    def wrap(ws):
        out, cur, W = [], [], rnd.choice(widths) * 5.4 / 4.4
        for w in ws:
            if cur and sum(len(x) for x in cur) + len(w) > W: out.append(cur); cur = []
            cur.append(w)
        return out + [cur] if cur else out
    lat = [wrap(c) for c in latin_chapters(bibles)[:300]]
    dn = [tuple(tuple(w) for w in l) for l in dante(dl)]; ter = [list(dn[i:i + 3]) for i in range(0, len(dn) - 2, 3)]
    cases = [("Latin chapters wrapped (control, want <= 0.75)", lat), ("Dante tercets (control, want >= 0.9)", ter)]
    cases += [(f"Voynich {L}", voy_paras(L)) for L in "AB"]
    print("## T178: are paragraph-final lines short?\n\n| Text | Paragraphs | Final-line glyphs / other lines |\n|---|---:|---:|")
    res = {}
    for name, P in cases:
        P = [p for p in P if len(p) >= 3]; L = lambda ln: sum(len(w) for w in ln)
        f = sum(L(p[-1]) for p in P) / len(P); o = [L(ln) for p in P for ln in p[:-1]]; r = f / (sum(o) / len(o))
        res[name] = r; print(f"| {name} | {len(P):,} | {r:.2f} |")
    print(); return res

def t179(repo):
    tm, nb = gens(repo)
    cases = [("Voynich A", [w for p in voy_pages("A").values() for w in p]), ("Voynich B", [w for p in voy_pages("B").values() for w in p]),
             ("Latin", [tuple(w) for w in vx.bible("Latin")]), ("Italian", [tuple(w) for w in vx.bible("Italian")]),
             ("Dioscorides (Greek)", [tuple(w) for c in dioscorides(Path(sys.argv[4])) for w in c]),
             ("Timm generator", tm), ("Naibbe cipher", nb)]
    print("## T179: types with a one-edit neighbor\n\n| Text | Types (>= 2 tokens) | With a neighbor |\n|---|---:|---:|")
    res = {}
    for name, ws in cases:
        c = Counter(ws[:10000]); T = [w for w, v in c.items() if v >= 2]; allt = set(c)
        bylen = defaultdict(set)
        for w in allt: bylen[len(w)].add(w)
        def has(w): return any(one_off(w, x) for l in (len(w) - 1, len(w), len(w) + 1) for x in bylen.get(l, ()) if x != w)
        s = sum(has(w) for w in T) / len(T); res[name] = s; print(f"| {name} | {len(T):,} | {s:.1%} |")
    print(); return res

def t180(repo):
    tm, nb = gens(repo)
    cases = [("Voynich A", [w for p in voy_pages("A").values() for w in p]), ("Voynich B", [w for p in voy_pages("B").values() for w in p]),
             ("Latin", [tuple(w) for w in vx.bible("Latin")[:40000]]), ("Italian", [tuple(w) for w in vx.bible("Italian")[:40000]]),
             ("Timm generator", tm[:40000]), ("Naibbe cipher", nb[:40000])]
    print("## T180: are a word's halves independent?\n\n| Text | Tokens | Excess MI / smaller entropy |\n|---|---:|---:|")
    res = {}
    for name, ws in cases:
        pr = [(w[:len(w) // 2], w[len(w) // 2:]) for w in ws if len(w) >= 4]
        def H(xs):
            c = Counter(xs); n = len(xs); return -sum(v / n * math.log2(v / n) for v in c.values())
        e = mx.pair_excess(pr); v = e / min(H([a for a, _ in pr]), H([b for _, b in pr])); res[name] = v
        print(f"| {name} | {len(pr):,} | {v:.3f} |")
    print(); return res

def t181():
    def pairs(ws): return Counter(p for w in ws for p in zip(("^",) + w, w + ("$",)))
    A = [w for p in voy_pages("A").values() for w in p]; B = [w for p in voy_pages("B").values() for w in p]
    n = min(len(A), len(B)); rnd = random.Random(3); A2, B2 = rnd.sample(A, n), rnd.sample(B, n)
    la = [tuple(w) for w in vx.bible("Latin")[:2 * n]]; it = [tuple(w) for w in vx.bible("Italian")[:n]]
    rows = [("Voynich A vs B", js(pairs(A2), pairs(B2))), ("Voynich A, two halves", js(pairs(A2[:n // 2]), pairs(A2[n // 2:]))),
            ("Voynich B, two halves", js(pairs(B2[:n // 2]), pairs(B2[n // 2:]))), ("Latin vs Italian", js(pairs(la[:n]), pairs(it))),
            ("Latin, two halves", js(pairs(la[:n // 2]), pairs(la[n // 2:n])))]
    print("## T181: do A and B differ like two languages?\n\n| Comparison | JS of glyph (letter) pairs |\n|---|---:|")
    for r in rows: print(f"| {r[0]} | {r[1]:.4f} |")
    print(); return dict(rows)

def t182(repo):
    H = headers(repo); by = voy_pages("B"); g2 = [p for p in by if H[p].get("H") == "2"]; g3 = [p for p in by if H[p].get("H") == "3"]
    def score(a, b): return js(Counter(w for p in a for w in by[p]), Counter(w for p in b for w in by[p]))
    real = score(g2, g3); pool = g2 + g3; rnd = random.Random(5); null = []
    for _ in range(200):
        rnd.shuffle(pool); null.append(score(pool[:len(g2)], pool[len(g2):]))
    p = (1 + sum(x >= real for x in null)) / 201
    secs = lambda g: dict(Counter(H[x].get("I") for x in g))
    print(f"## T182: do B's hands 2 and 3 use different words?\n\n| Hand 2 pages | Hand 3 pages | JS | Null mean | p |\n|---:|---:|---:|---:|---:|\n| {len(g2)} | {len(g3)} | {real:.3f} | {sum(null) / 200:.3f} | {p:.3f} |\n")
    print(f"Sections: hand 2 {secs(g2)}, hand 3 {secs(g3)}\n"); return real, p, secs(g2), secs(g3)

def ranks(x):
    o = sorted(range(len(x)), key=lambda i: x[i]); r = [0] * len(x)
    for k, i in enumerate(o): r[i] = k
    return r

def spearman(x, y):
    rx, ry = ranks(x), ranks(y); n = len(x); mx_, my = sum(rx) / n, sum(ry) / n
    num = sum((a - mx_) * (b - my) for a, b in zip(rx, ry)); den = (sum((a - mx_) ** 2 for a in rx) * sum((b - my) ** 2 for b in ry)) ** .5
    return num / den

def drift(pages, reps=200):
    C = [Counter(p) for p in pages]; n = len(C); M = [[js(C[i], C[j]) if i < j else 0 for j in range(n)] for i in range(n)]
    pairs = [(i, j) for i in range(n) for j in range(i + 1, n)]; d = [M[i][j] for i, j in pairs]
    real = spearman(d, [j - i for i, j in pairs]); rnd = random.Random(6); hits = 0
    for _ in range(reps):
        perm = list(range(n)); rnd.shuffle(perm); hits += spearman(d, [abs(perm[j] - perm[i]) for i, j in pairs]) >= real
    return real, (1 + hits) / (reps + 1)

def t183(repo):
    H = headers(repo); by = voy_pages("A")
    herb = sorted([p for p in by if H[p].get("I") == "H" and len(by[p]) >= 80], key=lambda p: (int(re.match(r"f(\d+)", p)[1]), p))
    la = [tuple(w) for w in vx.bible("Latin")]; tm, nb = gens(repo)
    cases = [("Latin Bible, 120 pages in order (control, must drift)", chunks(la)[:120]),
             ("Naibbe, 120 pages (control, must not)", chunks(nb)[:120]), ("Voynich herbal A", [by[p] for p in herb])]
    print("## T183: does the vocabulary drift across folios?\n\n| Text | Pages | Spearman rho (JS vs distance) | p |\n|---|---:|---:|---:|")
    res = {}
    for name, P in cases:
        r, p = drift(P); res[name] = (r, p); print(f"| {name} | {len(P)} | {r:+.3f} | {p:.3f} |")
    print(); return res

if __name__ == "__main__":
    vx.setup(sys.argv[1], sys.argv[4]); repo, bib, dl = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[4])
    print(t177(repo, dl)); print(t178(bib, dl)); print(t179(repo)); print(t180(repo)); print(t181()); print(t182(repo)); print(t183(repo))

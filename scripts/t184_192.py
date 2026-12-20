"""T184-T192: hands on herbal pages, quire steps, line-final -m, shortening by hand, word-level line link,
paragraph continuity, odd spellings by line, line-2 gradient, tall glyphs inside first-line words.
Usage: t184_192.py REPO BIBLES WORK DL DATA.json"""
import json, random, re, sys
from collections import Counter, defaultdict
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx, vx  # noqa: E402
from anomaly_map import headers  # noqa: E402
from t130_133 import zl_lines  # noqa: E402
from t156_161 import voy_paras, js  # noqa: E402
from t177_183 import voy_pages  # noqa: E402

def paras_with_page(L):
    out, last = [], None
    for lang, pg, ws, st, _ in zl_lines(vx.REPO):
        if lang != L: continue
        if st or not out or pg != last: out.append((pg, []))
        out[-1][1].append([tuple(w) for w in ws]); last = pg
    return out

def t184(H):
    by = voy_pages("B"); herb = [p for p in by if H[p].get("I") == "H"]
    g2 = [p for p in herb if H[p].get("H") == "2"]; g3 = [p for p in herb if H[p].get("H") == "3"]
    sc = lambda a, b: js(Counter(w for p in a for w in by[p]), Counter(w for p in b for w in by[p]))
    real = sc(g2, g3); pool = g2 + g3; rnd = random.Random(5); null = []
    for _ in range(200): rnd.shuffle(pool); null.append(sc(pool[:len(g2)], pool[len(g2):]))
    p = (1 + sum(x >= real for x in null)) / 201
    print(f"## T184: hands 2 and 3 on herbal B pages only\n\n| Hand 2 pages | Hand 3 pages | JS | Null mean | p |\n|---:|---:|---:|---:|---:|\n| {len(g2)} | {len(g3)} | {real:.3f} | {sum(null) / 200:.3f} | {p:.3f} |\n")
    return real, p

def t185(H):
    by = voy_pages("A"); herb = sorted([p for p in by if H[p].get("I") == "H" and len(by[p]) >= 80], key=lambda p: (int(re.match(r"f(\d+)", p)[1]), p))
    C = [Counter(by[p]) for p in herb]; q = [H[p].get("Q") for p in herb]; n = len(herb)
    J = {(i, j): js(C[i], C[j]) for i in range(n) for j in range(i + 1, min(n, i + 7))}
    def stat(lab):
        diffs = []
        for d in range(1, 7):
            s = [J[(i, i + d)] for i in range(n - d) if lab[i] == lab[i + d]]; o = [J[(i, i + d)] for i in range(n - d) if lab[i] != lab[i + d]]
            if s and o: diffs.append((sum(o) / len(o) - sum(s) / len(s), min(len(s), len(o))))
        return sum(a * w for a, w in diffs) / sum(w for _, w in diffs)
    real = stat(q); rnd = random.Random(8); null = []
    for _ in range(200):
        k = rnd.randrange(1, n); null.append(stat(q[k:] + q[:k]))
    p = (1 + sum(x >= real for x in null)) / 201
    print(f"## T185: does the herbal drift step at quire boundaries?\n\n| Pages | Quires | JS different quire minus same quire | Null mean | p |\n|---:|---:|---:|---:|---:|\n| {n} | {len(set(q))} | {real:+.4f} | {sum(null) / 200:+.4f} | {p:.3f} |\n")
    return real, p

def t186():
    fin, mid = [], []
    for lang, pg, ws, _, _ in zl_lines(vx.REPO):
        ws = [tuple(w) for w in ws]; fin.append(ws[-1]); mid += ws[:-1]
    byp = defaultdict(list)
    for w in mid:
        for k in range(1, len(w)): byp[w[:k]].append(w[k:])
    def tally(stems):
        c = Counter()
        for s in stems:
            c.update("".join(e) for e in byp.get(s, []) if 1 <= len(e) <= 4)
        return c
    ms = [w[:-1] for w in fin if len(w) >= 2 and w[-1] == "m"]; os_ = [w[:-1] for w in fin if len(w) >= 2 and w[-1] != "m"]
    a, b = tally(ms), tally(os_); na, nb = sum(a.values()), sum(b.values())
    print("## T186: is line-final -m short for a longer ending?\n\n| Ending the stem takes mid-line | Share for -m stems | Baseline share | Difference |\n|---|---:|---:|---:|")
    top = a.most_common(8)
    for e, v in top: print(f"| -{e} | {v / na:.1%} | {b[e] / nb:.1%} | {v / na - b[e] / nb:+.1%} |")
    e0 = top[0][0]; d0 = a[e0] / na - b[e0] / nb
    print(f"\n{len(ms)} line-final -m words; top ending -{e0}, {d0:+.1%} vs baseline.\n"); return e0, d0, len(ms)

def t187(H):
    rows = defaultdict(list)
    for lang, pg, ws, st, en in zl_lines(vx.REPO):
        if lang == "B" and not en and len(ws) >= 3: rows[H[pg].get("H")].append([tuple(w) for w in ws])
    print("## T187: do both B hands shorten line-final words?\n\n| Hand | Lines | Shortening | 95% range |\n|---|---:|---:|---|")
    rnd = random.Random(2); res = {}
    def shrink(ls):
        f = [len(l[-1]) for l in ls]; m = [len(w) for l in ls for w in l[1:-1]]; return 1 - (sum(f) / len(f)) / (sum(m) / len(m))
    for h in ("2", "3"):
        ls = rows[h]; s = shrink(ls); bs = sorted(shrink([rnd.choice(ls) for _ in ls]) for _ in range(200))
        res[h] = (s, bs[5], bs[194]); print(f"| {h} | {len(ls):,} | {s:+.1%} | {bs[5]:+.1%} to {bs[194]:+.1%} |")
    print(); return res

def wrap_latin(widths, rnd, n=60000):
    lines, cur, W = [], [], rnd.choice(widths) * 5.4 / 4.4
    for w in [tuple(x) for x in vx.bible("Latin")[:n]]:
        if cur and sum(len(x) for x in cur) + len(w) > W: lines.append(cur); cur = []; W = rnd.choice(widths) * 5.4 / 4.4
        cur.append(w)
    return [lines[i:i + 25] for i in range(0, len(lines), 25)]

def t188():
    rnd = random.Random(4); widths = [sum(len(w) for w in ln) for L in "AB" for p in voy_paras(L) for ln in p[:-1]]
    cases = [("Latin wrapped to Voynich widths (control)", wrap_latin(widths, rnd))]
    for L in "AB":
        by = defaultdict(list)
        for lang, pg, ws, _, _ in zl_lines(vx.REPO):
            if lang == L: by[pg].append([tuple(w) for w in ws])
        cases.append((f"Voynich {L}", list(by.values())))
    print("## T188: are lines units at the word level?\n\n| Text | Pairs across breaks | Excess across | Excess within | Ratio |\n|---|---:|---:|---:|---:|")
    res = {}
    for name, P in cases:
        wi = [(a, b) for pg in P for ln in pg for a, b in zip(ln, ln[1:])]; ac = [(x[-1], y[0]) for pg in P for x, y in zip(pg, pg[1:]) if x and y]
        n = min(len(ac), len(wi)); ea = sum(mx.pair_excess(rnd.sample(ac, n)) for _ in range(20)) / 20; ew = sum(mx.pair_excess(rnd.sample(wi, n)) for _ in range(20)) / 20
        res[name] = ea / ew; print(f"| {name} | {len(ac):,} | {ea:+.3f} | {ew:+.3f} | {ea / ew:.2f} |")
    print(); return res

def t189():
    print("## T189: do neighboring paragraphs share a topic?\n\n| Text | Consecutive pairs | JS consecutive | JS random (mean of 200 draws) | p |\n|---|---:|---:|---:|---:|")
    la = [tuple(w) for w in vx.bible("Latin")[:60000]]; lp = [la[i:i + 40] for i in range(0, len(la), 40)]
    cases = [("Latin 40-word paragraphs (control)", [(f"p{i // 5}", ws) for i, ws in enumerate(lp)])]
    for L in "AB": cases.append((f"Voynich {L}", [(pg, sum(p, [])) for pg, p in paras_with_page(L)]))
    res = {}
    for name, P in cases:
        P = [(pg, Counter(ws)) for pg, ws in P if len(ws) >= 20]
        cons = [js(a[1], b[1]) for a, b in zip(P, P[1:]) if a[0] == b[0]]; real = sum(cons) / len(cons); rnd = random.Random(7); null = []
        for _ in range(200):
            s = []
            while len(s) < 300:
                a, b = rnd.sample(P, 2)
                if a[0] != b[0]: s.append(js(a[1], b[1]))
            null.append(sum(s) / len(s))
        p = (1 + sum(x <= real for x in null)) / 201; res[name] = (real, sum(null) / 200, p)
        print(f"| {name} | {len(cons)} | {real:.3f} | {sum(null) / 200:.3f} | {p:.3f} |")
    print(); return res

def t190(D):
    toks = [t[5] for f in D["folios"] for ln in f["lines"] for t in ln]; cut = sorted(toks)[int(.95 * len(toks))]; P = []
    for f in D["folios"]:
        for ln in f["lines"]:
            if ln[0][1] == "P" or not P: P.append([])
            P[-1].append([t[5] >= cut for t in ln])
    P = [p for p in P if len(p) >= 2]
    def share(pick):
        a = [x for p, k in zip(P, pick) for x in p[k][1:]]; return sum(a) / len(a)
    real = share([0] * len(P)); rnd = random.Random(3); null = [share([rnd.randrange(len(p)) for p in P]) for _ in range(500)]
    p = (1 + sum(x >= real for x in null)) / 501
    print(f"## T190: do odd spellings gather in first lines?\n\n| Paragraphs | Odd share, first lines | Random line (mean) | p |\n|---:|---:|---:|---:|\n| {len(P)} | {real:.1%} | {sum(null) / 500:.1%} | {p:.3f} |\n")
    return real, sum(null) / 500, p

def t191():
    print("## T191: does the longer-word effect reach line 2?\n\n| Language | Paragraphs | Line 2 | Lines 3+ | Difference | p |\n|---|---:|---:|---:|---:|---:|")
    res = {}
    for L in "AB":
        P = [p for p in voy_paras(L) if len(p) >= 4]
        def diff(pick):
            a = [len(w) for p, k in zip(P, pick) for w in p[k][1:]]; b = [len(w) for p, k in zip(P, pick) for i, ln in enumerate(p[1:], 1) if i != k for w in ln[1:]]
            return sum(a) / len(a), sum(b) / len(b)
        a, b = diff([1] * len(P)); rnd = random.Random(5); null = []
        for _ in range(1000):
            x, y = diff([rnd.randrange(1, len(p)) for p in P]); null.append(x - y)
        p = (1 + sum(d >= a - b for d in null)) / 1001; res[L] = (a - b, p)
        print(f"| {L} | {len(P)} | {a:.2f} | {b:.2f} | {a - b:+.2f} | {p:.3f} |")
    print(); return res

def t192():
    print("## T192: are tall glyphs inside first-line words variants of t and k?\n\n| Language | Case | Words | Becomes a known word |\n|---|---|---:|---:|")
    res = {}
    for L in "AB":
        P = voy_paras(L); known = {w for p in P for ln in p[1:] for w in ln}
        first = [w for p in P for w in p[0][1:]]
        pf = [w for w in first if any(g in ("p", "f") for g in w[1:])]; tk = [w for w in first if any(g in ("t", "k") for g in w[1:])]
        sw = lambda w, m: tuple(m.get(g, g) for g in w)
        r1 = sum(sw(w, {"p": "t", "f": "k"}) in known for w in pf) / len(pf); r2 = sum(sw(w, {"p": "k", "f": "t"}) in known for w in pf) / len(pf)
        r0 = sum(sw(w, {"t": "k", "k": "t"}) in known for w in tk) / len(tk); raw = sum(w in known for w in tk) / len(tk)
        res[L] = (r1, r2, r0, raw)
        print(f"| {L} | p,f inside, swapped to t,k | {len(pf)} | {r1:.1%} |\n| {L} | p,f inside, swapped to k,t | {len(pf)} | {r2:.1%} |\n| {L} | t,k inside, swapped t to k (arbitrary) | {len(tk)} | {r0:.1%} |\n| {L} | t,k inside, unchanged | {len(tk)} | {raw:.1%} |")
    print(); return res

if __name__ == "__main__":
    vx.setup(sys.argv[1], sys.argv[4]); H = headers(Path(sys.argv[1])); D = json.load(open(sys.argv[5]))
    print(t184(H)); print(t185(H)); print(t186()); print(t187(H)); print(t188()); print(t189()); print(t190(D)); print(t191()); print(t192())

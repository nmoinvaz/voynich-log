"""T162-T169: glyph-matched line starts, first-line vocabulary by length, uncertain and disputed spaces,
reading disagreement and ligatures by hand and section, lone line-end glyphs, line-final shortening.
Usage: t162_169.py REPO BIBLES WORK DL"""
import math, random, re, sys
from collections import Counter, defaultdict
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx, vx  # noqa: E402
from anomaly_map import headers  # noqa: E402
from t156_161 import voy_paras, latin_paras, js  # noqa: E402

LOC = re.compile(r"<(f\d+[rv]\d?)\.(\d+),([@+*=~&]?)P\w?>\s*(.*)")

def raw_lines(path):
    """locus -> (page, [(sep_before, word or None, ligature)]); sep is '.', ',' or ''."""
    out = {}
    for raw in open(path, encoding="utf-8"):
        m = LOC.match(raw)
        if not m: continue
        t = re.sub(r"<[^>]*>", lambda x: "." if x[0] == "<->" else "", m[4])
        t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", t)
        parts = re.split(r"([.,])", t); ws, sep = [], ""
        for i, p in enumerate(parts):
            if p in (".", ","): sep = p if sep != "." else sep; continue
            if not p: continue
            c = re.sub(r"\{([^}]*)\}", r"\1", p)
            ws.append((sep, c if re.fullmatch(r"[a-z]+", c) else None, "{" in p)); sep = ""
        out[(m[1], int(m[2]))] = (m[1], ws)
    return out

def mh(strata):
    """strata: list of (a, b, c, d) = exposed yes/no, unexposed yes/no. Mantel-Haenszel OR."""
    num = sum(a * d / (a + b + c + d) for a, b, c, d in strata); den = sum(b * c / (a + b + c + d) for a, b, c, d in strata)
    return num / den if den else float("inf")

def t162():
    print("## T162: glyph-matched test of the detachable line-first glyph\n\n| Text | Strata | Mantel-Haenszel OR | 95% bootstrap CI |\n|---|---:|---:|---|")
    lat = latin_paras(); rnd = random.Random(2); inits = [w[0] for p in lat for ln in p for w in ln]
    cases = [("Latin + initial-like flourish (control)", [[[(rnd.choice(inits),) + ln[0]] + ln[1:] if i else ln for i, ln in enumerate(p)] for p in lat])]
    cases += [(f"Voynich {L}", voy_paras(L)) for L in "AB"]; res = {}
    for name, P in cases:
        mid = [w for p in P for ln in p for w in ln[1:]]; known = set(mid)
        lf = [ln[0] for p in P for ln in p[1:] if len(ln[0]) > 1]
        by = defaultdict(lambda: [[], []])
        for w in lf: by[w[0]][0].append(w[1:] in known)
        for w in mid:
            if len(w) > 1 and w[0] in by: by[w[0]][1].append(w[1:] in known)
        st = {g: v for g, v in by.items() if len(v[0]) >= 20 and len(v[1]) >= 20}
        def table(s): return [(sum(x), len(x) - sum(x), sum(y), len(y) - sum(y)) for x, y in s.values()]
        orr = mh(table(st)); boots = []
        for _ in range(200):
            bs = {g: ([rnd.choice(x) for _ in x], [rnd.choice(y) for _ in y]) for g, (x, y) in st.items()}
            boots.append(mh(table(bs)))
        boots.sort(); lo, hi = boots[5], boots[194]; res[name] = (orr, lo, hi, len(st))
        print(f"| {name} | {len(st)} | {orr:.2f} | {lo:.2f}-{hi:.2f} |")
    print(); return res

def t163():
    print("## T163: is the first-line vocabulary difference just longer words?\n\n| Text | JS within length bins | Null mean | p |\n|---|---:|---:|---:|")
    res = {}
    for name, P in [("Latin (negative control)", latin_paras())] + [(f"Voynich {L}", voy_paras(L)) for L in "AB"]:
        P = [p for p in P if len(p) >= 2]
        def score(pick):
            a, b = defaultdict(Counter), defaultdict(Counter)
            for p, k in zip(P, pick):
                for i, ln in enumerate(p):
                    for w in ln[1:]: (a if i == k else b)[min(len(w), 10)][w] += 1
            tot = sum(sum(c.values()) for c in a.values()) + sum(sum(c.values()) for c in b.values())
            return sum((sum(a[l].values()) + sum(b[l].values())) / tot * js(a[l], b[l]) for l in set(a) & set(b))
        real = score([0] * len(P)); rnd = random.Random(4); null = [score([rnd.randrange(len(p)) for p in P]) for _ in range(200)]
        p = (1 + sum(n >= real for n in null)) / 201; res[name] = (real, sum(null) / 200, p)
        print(f"| {name} | {real:.3f} | {sum(null) / 200:.3f} | {p:.3f} |")
    print(); return res

def excess(pairs, n, draws=20, seed=0):
    rnd = random.Random(seed); return sum(mx.pair_excess(rnd.sample(pairs, n)) for _ in range(draws)) / draws

def ratio(name, unc, spc, inn):
    n = min(len(unc), len(spc), len(inn)); eu, es, ei = excess(unc, n), excess(spc, n, seed=1), excess(inn, n, seed=2)
    r = (eu - es) / (ei - es)
    print(f"| {name} | {len(unc):,} | {eu:+.3f} | {es:+.3f} | {ei:+.3f} | {r:.2f} |")
    return r

def latin_marks(rnd, inside):
    ws = [tuple(w) for w in vx.bible("Latin")[:40000]]; unc, spc, inn = [], [], []
    for a, b in zip(ws, ws[1:]): spc.append((a[-1], b[0]))
    for w in ws: inn += list(zip(w, w[1:]))
    if inside: return rnd.sample(inn, 1500), spc, inn
    return rnd.sample(spc, 1500), spc, inn

def t164_165(repo):
    rnd = random.Random(11)
    print("## T164-T165: uncertain and disputed spaces\n\n| Case | Spots | Excess at spots | Clear spaces | Inside words | r |\n|---|---:|---:|---:|---:|---:|")
    c1 = ratio("Latin, marks on real spaces (control, want <= 0.15)", *latin_marks(rnd, False))
    c2 = ratio("Latin, marks inside words (control, want >= 0.85)", *latin_marks(rnd, True))
    ok = c1 <= .15 and c2 >= .85; res = {"ctl": (c1, c2, ok)}
    ZL = raw_lines(repo / "voynich_20261028/data/ZL3b-n.txt"); IT = raw_lines(repo / "voynich_20261028/data/IT2a-n.txt")
    unc, spc, inn = [], [], []
    for _, ws in ZL.values():
        for (s0, a, _), (s1, b, _) in zip(ws, ws[1:]):
            if a and b: (unc if s1 == "," else spc).append((vx.glyphs(a)[-1], vx.glyphs(b)[0]))
        for _, w, _ in ws:
            if w: g = vx.glyphs(w); inn += list(zip(g, g[1:]))
    res["T164"] = ratio("ZL uncertain spaces (commas)", unc, spc, inn)
    one, both, none = [], [], []
    for k, (_, zw) in ZL.items():
        if k not in IT: continue
        iw = IT[k][1]
        if any(w is None for _, w, _ in zw + iw): continue
        def marks(ws):
            g, b = [], set()
            for s, w, _ in ws:
                if g and s: b.add(len(g))
                g += vx.glyphs(w)
            return g, b
        gz, bz = marks(zw); gi, bi = marks(iw)
        if gz != gi: continue
        for i in range(1, len(gz)):
            pr = (gz[i - 1], gz[i]); (both if i in bz and i in bi else one if (i in bz) != (i in bi) else none).append(pr)
    res["T165"] = ratio("Spaces in one transcription only", one, both, none)
    print(f"\nControl {'passes' if ok else 'FAILS'}.\n"); return res

def perm_chi(groups, ys, pages, reps=500, seed=3):
    """groups, ys, pages: per-token label, 0/1 outcome, page. Chi-square with page-level label shuffles."""
    def chi(g):
        n = Counter(g); k = Counter(x for x, y in zip(g, ys) if y); tot = len(ys); p = sum(ys) / tot
        return sum((k[x] - n[x] * p) ** 2 / (n[x] * p * (1 - p)) for x in n if n[x])
    real = chi(groups); pl = {}
    for p, g in zip(pages, groups): pl[p] = g
    keys = list(pl); rnd = random.Random(seed); hits = 0
    for _ in range(reps):
        vals = [pl[k] for k in keys]; rnd.shuffle(vals); mp = dict(zip(keys, vals)); hits += chi([mp[p] for p in pages]) >= real
    return real, (1 + hits) / (reps + 1)

def t166_167(repo):
    H = headers(repo); ZL = raw_lines(repo / "voynich_20261028/data/ZL3b-n.txt"); IT = raw_lines(repo / "voynich_20261028/data/IT2a-n.txt")
    toks = []  # page, hand, section, position, differs, ligature
    for k, (pg, zw) in ZL.items():
        zc = [(w, l) for _, w, l in zw if w]
        iw = [w for _, w, _ in IT.get(k, (None, []))[1] if w] if k in IT else None
        h = H.get(pg, {})
        for i, (w, l) in enumerate(zc):
            pos = "first" if i == 0 else "last" if i == len(zc) - 1 else "mid"
            dif = None if iw is None or len(iw) != len(zc) else iw[i] != w
            toks.append((pg, h.get("H", "?"), h.get("I", "?"), pos, dif, l))
    res = {}
    print("## T166: reading disagreement by hand and section\n\n| Group | Words | Read differently |\n|---|---:|---:|")
    sub = [t for t in toks if t[4] is not None]
    for ix, lab in ((1, "hand"), (2, "section")):
        for g, n in sorted(Counter(t[ix] for t in sub).items()):
            if n >= 300: print(f"| {lab} {g} | {n:,} | {sum(t[4] for t in sub if t[ix] == g) / n:.1%} |")
        chi, p = perm_chi([t[ix] for t in sub], [t[4] for t in sub], [t[0] for t in sub]); res[("T166", lab)] = (chi, p)
        print(f"| *{lab}: chi-square {chi:.0f}, page-permutation p {p:.3f}* | | |")
    print("\n## T167: where ligature words sit\n\n| Group | Words | With a ligature |\n|---|---:|---:|")
    for ix, lab in ((1, "hand"), (2, "section"), (3, "position")):
        for g, n in sorted(Counter(t[ix] for t in toks).items()):
            if n >= 300: print(f"| {lab} {g} | {n:,} | {sum(t[5] for t in toks if t[ix] == g) / n:.2%} |")
        if ix < 3:
            chi, p = perm_chi([t[ix] for t in toks], [t[5] for t in toks], [t[0] for t in toks])
        else:
            rnd = random.Random(6); ys = [t[5] for t in toks]; g = [t[3] for t in toks]
            def chi2(g):
                n = Counter(g); k = Counter(x for x, y in zip(g, ys) if y); p0 = sum(ys) / len(ys)
                return sum((k[x] - n[x] * p0) ** 2 / (n[x] * p0 * (1 - p0)) for x in n)
            chi = chi2(g); hits = 0
            for _ in range(500):
                byp = defaultdict(list)
                for i, t in enumerate(toks): byp[t[0]].append(i)
                gg = g[:]
                for idx in byp.values():
                    v = [g[i] for i in idx]; rnd.shuffle(v)
                    for i, x in zip(idx, v): gg[i] = x
                hits += chi2(gg) >= chi
            p = (1 + hits) / 501
        res[("T167", lab)] = (chi, p); print(f"| *{lab}: chi-square {chi:.0f}, permutation p {p:.3f}* | | |")
    print(); return res

def t168_169():
    res = {}
    print("## T168: do lone glyphs at line ends fill short lines?\n\n| Language | Lines ending in one glyph | Glyphs before it | Other lines, same paragraph | Change | p |\n|---|---:|---:|---:|---:|---:|")
    for L in "AB":
        P = voy_paras(L); pairs = []
        for p in P:
            body = p[:-1]
            for i, ln in enumerate(body):
                if len(ln) >= 2 and len(ln[-1]) == 1:
                    others = [sum(len(w) for w in o[:-1]) for j, o in enumerate(body) if j != i and len(o) >= 2]
                    if others: pairs.append((sum(len(w) for w in ln[:-1]), sum(others) / len(others)))
        a = sum(x for x, _ in pairs) / len(pairs); b = sum(y for _, y in pairs) / len(pairs); d = [x - y for x, y in pairs]
        rnd = random.Random(1); real = sum(d) / len(d)
        null = [sum(v * rnd.choice((1, -1)) for v in d) / len(d) for _ in range(2000)]
        p = (1 + sum(abs(n) >= abs(real) for n in null)) / 2001; res[("T168", L)] = (a / b - 1, p, len(pairs))
        print(f"| {L} | {len(pairs)} | {a:.1f} | {b:.1f} | {a / b - 1:+.1%} | {p:.4f} |")
    print("\n## T169: are line-final words shortened?\n\n| Text | Line-final words | Mean glyphs | Mid-line words | Mean glyphs | Shortening | 95% CI |\n|---|---:|---:|---:|---:|---:|---|")
    widths = [sum(len(w) for w in ln) for L in "AB" for p in voy_paras(L) for ln in p[:-1]]
    lat = [tuple(w) for w in vx.bible("Latin")[:60000]]; rnd = random.Random(5); lines, cur, W = [], [], rnd.choice(widths) * 5.4 / 4.4
    for w in lat:
        if cur and sum(len(x) for x in cur) + len(w) > W: lines.append(cur); cur = []; W = rnd.choice(widths) * 5.4 / 4.4
        cur.append(w)
    cases = [("Latin wrapped to Voynich widths (control)", lines)] + [(f"Voynich {L}", [ln for p in voy_paras(L) for ln in p[:-1]]) for L in "AB"]
    for name, ls in cases:
        ls = [l for l in ls if len(l) >= 3]
        def shrink(sample):
            f = [len(l[-1]) for l in sample]; m = [len(w) for l in sample for w in l[1:-1]]
            return 1 - (sum(f) / len(f)) / (sum(m) / len(m)), sum(f) / len(f), sum(m) / len(m), len(f), len(m)
        s, f, m, nf, nm = shrink(ls); bs = sorted(shrink([rnd.choice(ls) for _ in ls])[0] for _ in range(200))
        res[("T169", name)] = (s, bs[5], bs[194])
        print(f"| {name} | {nf:,} | {f:.2f} | {nm:,} | {m:.2f} | {s:+.1%} | {bs[5]:+.1%} to {bs[194]:+.1%} |")
    print(); return res

if __name__ == "__main__":
    vx.setup(sys.argv[1], sys.argv[4]); repo = Path(sys.argv[1])
    print(t162()); print(t163()); print(t164_165(repo)); print(t166_167(repo)); print(t168_169())

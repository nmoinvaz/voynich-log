"""T170-T176: line-final endings in B, uncertain-space calibration, near repeats in generators, decay,
vertical copying, repeats by section and hand, edge coupling by hand.
Usage: t170_176.py REPO BIBLES WORK DL DATA.json"""
import json, math, random, sys
from collections import Counter, defaultdict
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx, vx  # noqa: E402
from anomaly_map import headers, one_off, rep_score  # noqa: E402
from t130_133 import zl_lines  # noqa: E402
from t156_161 import voy_paras  # noqa: E402
from t162_169 import raw_lines, excess, latin_marks  # noqa: E402

def t170():
    P = [ln for p in voy_paras("B") for ln in p[:-1] if len(ln) >= 3]
    def shrink(ls, keep):
        f = [len(l[-1]) for l in ls if keep(l[-1])]; m = [len(w) for l in ls for w in l[1:-1] if keep(w)]
        return 1 - (sum(f) / len(f)) / (sum(m) / len(m)), len(f)
    a, n = shrink(P, lambda w: True); b, k = shrink(P, lambda w: w[-1] not in ("m", "g"))
    fin = Counter(l[-1][-1] for l in P); mid = Counter(w[-1] for l in P for w in l[1:-1])
    print(f"## T170: which endings carry B's shorter line-final words?\n\n| Words kept | Line-final words | Shortening |\n|---|---:|---:|\n| all | {n:,} | {a:+.1%} |\n| without words ending in m or g | {k:,} | {b:+.1%} |\n")
    print("Last glyph, line-final vs mid-line share: " + ", ".join(f"{g} {fin[g] / sum(fin.values()):.1%}/{mid[g] / sum(mid.values()):.1%}" for g, _ in fin.most_common(6)) + "\n")
    return a, b

def t171(repo):
    rnd = random.Random(21); unc_s, spc, inn = latin_marks(rnd, False); unc_i, _, _ = latin_marks(rnd, True)
    print("## T171: how many uncertain spaces are joins?\n\n| Latin share of marks inside words | r |\n|---:|---:|")
    curve = []
    for share in (0, .10, .25, .50, .75, 1.0):
        k = int(1500 * share); marks = unc_i[:k] + unc_s[:1500 - k]
        n = min(len(marks), len(spc), len(inn)); es, ei = excess(spc, n, seed=1), excess(inn, n, seed=2)
        r = (excess(marks, n) - es) / (ei - es); curve.append((share, r)); print(f"| {share:.0%} | {r:.2f} |")
    def read(r):
        for (s0, r0), (s1, r1) in zip(curve, curve[1:]):
            if r0 <= r <= r1: return s0 + (s1 - s0) * (r - r0) / (r1 - r0)
        return float("nan")
    ZL = raw_lines(repo / "voynich_20261028/data/ZL3b-n.txt"); unc, spv, inv = [], [], []
    for _, ws in ZL.values():
        for (_, a, _), (s1, b, _) in zip(ws, ws[1:]):
            if a and b: (unc if s1 == "," else spv).append((vx.glyphs(a)[-1], vx.glyphs(b)[0]))
        for _, w, _ in ws:
            if w: g = vx.glyphs(w); inv += list(zip(g, g[1:]))
    rs = []
    for d in range(20):
        rb = random.Random(d); sub = [rb.choice(unc) for _ in unc]; n = min(len(sub), len(spv), len(inv))
        es, ei = excess(spv, n, draws=3, seed=d), excess(inv, n, draws=3, seed=d + 50)
        rs.append(read((excess(sub, n, draws=3, seed=d + 99) - es) / (ei - es)))
    rs = sorted(x for x in rs if x == x)
    print(f"\nVoynich commas: r 0.27 -> about {read(0.2746):.0%} joins (bootstrap {rs[0]:.0%}-{rs[-1]:.0%}); disputed spaces r 0.27 -> {read(0.2651):.0%}.\n")
    return read(0.2746), rs[0], rs[-1], read(0.2651), curve

def pages_of(lines, per):
    return [lines[i:i + per] for i in range(0, len(lines), per)]

def texts(repo):
    out = {}
    for L in "AB":
        by = defaultdict(list)
        for lang, pg, ws, _, _ in zl_lines(repo):
            if lang == L: by[pg].append([tuple(w) for w in ws])
        out[f"Voynich {L}"] = list(by.values())
    tm = [tuple(vx.glyphs(w)) for w in vx.timm()][:30000]
    out["Timm generator"] = pages_of([tm[i:i + 9] for i in range(0, len(tm), 9)], 20)
    nb = [[tuple(vx.glyphs(w)) for w in l.split()] for l in open(repo / "voynich_20261028/controls/generated/naibbe_ciphertext.txt")]
    out["Naibbe cipher"] = pages_of([l for l in nb if l][:3500], 20)
    la = [tuple(w) for w in vx.bible("Latin")[:30000]]
    out["Latin (negative control)"] = pages_of([la[i:i + 8] for i in range(0, len(la), 8)], 25)
    return out

def shuffled(pages, rnd):
    out = []
    for pg in pages:
        flat = [w for ln in pg for w in ln]; rnd.shuffle(flat); it = iter(flat); out.append([[next(it) for _ in ln] for ln in pg])
    return out

def rep_share(pages):
    hit = tot = 0
    for pg in pages:
        for ln in pg:
            for i in range(len(ln)): hit += rep_score(ln, i) > 0; tot += 1
    return hit / tot

def t172(T):
    print("## T172: do generators reproduce the near-repeat excess?\n\n| Text | Words | Near repeats | Shuffled | Excess |\n|---|---:|---:|---:|---:|")
    res = {}
    for name, P in T.items():
        rnd = random.Random(1); o = rep_share(P); s = sum(rep_share(shuffled(P, rnd)) for _ in range(20)) / 20
        res[name] = o / s - 1; print(f"| {name} | {sum(len(l) for p in P for l in p):,} | {o:.1%} | {s:.1%} | {o / s - 1:+.0%} |")
    print(); return res

def near(a, b): return a == b or one_off(a, b)

def t173(T):
    D = list(range(1, 21)); print("## T173: decay of word similarity with distance\n\n| Text | " + " | ".join(f"d={d}" for d in (1, 2, 3, 5, 10, 20)) + " | mean 1-3 / mean 10-20 |\n|---|" + "---:|" * 7)
    res = {}
    for name, P in T.items():
        def rates(pages):
            h, t = Counter(), Counter()
            for pg in pages:
                s = [w for ln in pg for w in ln]
                for i in range(len(s)):
                    for d in D:
                        if i >= d: t[d] += 1; h[d] += near(s[i], s[i - d])
            return {d: h[d] / t[d] for d in D}
        o = rates(P); rnd = random.Random(2); sh = [rates(shuffled(P, rnd)) for _ in range(5)]
        ex = {d: o[d] / (sum(x[d] for x in sh) / 5) - 1 for d in D}
        a = sum(ex[d] for d in (1, 2, 3)) / 3; b = sum(ex[d] for d in range(10, 21)) / 11
        res[name] = (a, b, ex)
        print(f"| {name} | " + " | ".join(f"{ex[d]:+.0%}" for d in (1, 2, 3, 5, 10, 20)) + f" | {a / b if b > 0 else float('inf'):.1f} |")
    print(); return res

def t174(T):
    print("## T174: are words copied from the line above?\n\n| Text | Words | Near match above | Shuffled | Ratio | p |\n|---|---:|---:|---:|---:|---:|")
    la = T["Latin (negative control)"]; rnd = random.Random(3)
    def variant(w):
        i = rnd.randrange(len(w)); return w[:i] + (rnd.choice("aeiourstnlm"),) + w[i + 1:]
    cp = []
    for pg in la:
        new = [pg[0]]
        for ln in pg[1:]:
            above = new[-1]; new.append([variant(above[j]) if j < len(above) and rnd.random() < .2 else w for j, w in enumerate(ln)])
        cp.append(new)
    cases = dict(T); cases["Latin with copies from above (control)"] = cp; res = {}
    for name, P in cases.items():
        def score(pages):
            h = t = 0
            for pg in pages:
                for up, ln in zip(pg, pg[1:]):
                    for j, w in enumerate(ln):
                        t += 1; h += any(near(w, up[k]) for k in range(max(0, j - 1), min(len(up), j + 2)))
            return h / t, t
        o, n = score(P); null = []
        for _ in range(50): null.append(score([[rnd.sample(ln, len(ln)) for ln in pg] for pg in P])[0])
        m = sum(null) / len(null); p = (1 + sum(x >= o for x in null)) / 51; res[name] = (o / m, p)
        print(f"| {name} | {n:,} | {o:.2%} | {m:.2%} | {o / m:.2f} | {p:.3f} |")
    print(); return res

def t175(D, repo):
    H = headers(repo); F = [f for f in D["folios"] if f["repexp"] > 0]
    print("## T175: does the repeat excess depend on section or hand?\n\n| Group | Pages | Observed / expected repeats |\n|---|---:|---:|")
    y = [math.log((f["repobs"] + .005) / (f["repexp"] + .005)) for f in F]; w = [f["n"] for f in F]; res = {}
    for key, lab in (("sec", "section"), ("hand", "hand")):
        g = [f[key] for f in F]
        def bv(g):
            m = sum(a * b for a, b in zip(y, w)) / sum(w); s = 0
            for x in set(g):
                ix = [i for i, v in enumerate(g) if v == x]; ws = sum(w[i] for i in ix); s += ws * (sum(y[i] * w[i] for i in ix) / ws - m) ** 2
            return s
        real = bv(g); rnd = random.Random(4); hits = 0
        for _ in range(1000): gg = g[:]; rnd.shuffle(gg); hits += bv(gg) >= real
        p = (1 + hits) / 1001; res[lab] = p
        for x in sorted(set(g), key=str):
            ix = [i for i, v in enumerate(g) if v == x]
            if len(ix) >= 5:
                o = sum(F[i]["repobs"] * F[i]["n"] for i in ix); e = sum(F[i]["repexp"] * F[i]["n"] for i in ix)
                print(f"| {lab} {x} | {len(ix)} | {o / e:.2f} |")
        print(f"| *{lab}: permutation p {p:.3f}* | | |")
    print(); return res

def t176(repo):
    H = headers(repo); by = defaultdict(lambda: defaultdict(list))
    for lang, pg, ws, _, _ in zl_lines(repo):
        by[(lang, H.get(pg, {}).get("H", "?"))][pg].append([tuple(w) for w in ws])
    print("## T176: is the cross-space link the same for every hand?\n\n| Language | Hand | Pairs | Edge excess | 95% range |\n|---|---|---:|---:|---|")
    groups = {k: v for k, v in by.items() if sum(len(l) - 1 for p in v.values() for l in p) >= 1500}
    n = min(sum(len(l) - 1 for p in v.values() for l in p) for v in groups.values()); res = {}
    for (L, h), pgs in sorted(groups.items()):
        pages = list(pgs.values()); vals = []
        for d in range(40):
            rnd = random.Random(d); real = [(a[-1], b[0]) for p in pages for l in p for a, b in zip(l, l[1:])]
            sh = []
            for p in pages:
                flat = [w for l in p for w in l]; rnd.shuffle(flat); it = iter(flat); q = [[next(it) for _ in l] for l in p]
                sh += [(a[-1], b[0]) for l in q for a, b in zip(l, l[1:])]
            ix = rnd.sample(range(len(real)), n)
            vals.append(mx.mi([real[i] for i in ix]) - mx.mi([sh[i] for i in ix]))
        vals.sort(); res[(L, h)] = (sum(vals) / 40, vals[1], vals[38])
        print(f"| {L} | {h} | {n:,} | {sum(vals) / 40:+.3f} | {vals[1]:+.3f} to {vals[38]:+.3f} |")
    print(); return res

if __name__ == "__main__":
    vx.setup(sys.argv[1], sys.argv[4]); repo = Path(sys.argv[1]); D = json.load(open(sys.argv[5]))
    print(t170()); print(t171(repo)); T = texts(repo); print(t172(T)); print(t173(T)); print(t174(T)); print(t175(D, repo)); print(t176(repo))

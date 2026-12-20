"""T193-T200: matched -m test, -m lines, odd first-line words without p/f, page-turn continuity, leaf vs opening,
label o- openings, zodiac label reuse, second-word epithets.
Usage: t193_200.py REPO BIBLES WORK DL DATA.json"""
import json, random, re, sys
from collections import Counter, defaultdict
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import vx  # noqa: E402
from anomaly_map import headers  # noqa: E402
from t130_133 import zl_lines  # noqa: E402
from t156_161 import voy_paras, js  # noqa: E402
from t184_192 import paras_with_page  # noqa: E402
from t093_094_145_146_148 import label_words  # noqa: E402
from t153_odd import dioscorides  # noqa: E402

def t193():
    fin, mid = [], []
    for _, _, ws, _, _ in zl_lines(vx.REPO):
        ws = [tuple(w) for w in ws]; fin.append(ws[-1]); mid += ws[:-1]
    byp = defaultdict(Counter)
    for w in mid:
        for k in range(1, len(w)): byp[w[:k]]["".join(w[k:])] += 1
    def iin(stems):
        c = Counter()
        for s in stems: c.update({e: v for e, v in byp.get(s, {}).items() if 1 <= len(e) <= 6})
        n = sum(c.values()); return (c["iin"] / n if n else float("nan")), n
    ms = [w[:-1] for w in fin if len(w) >= 2 and w[-1] == "m"]; os_ = [w[:-1] for w in fin if len(w) >= 2 and w[-1] != "m"]
    print("## T193: matched test of line-final -m and -iin\n\n| Stem ends in | -m stems | -iin share, -m stems | -iin share, other stems | Difference |\n|---|---:|---:|---:|---:|")
    wa = wb = tot = 0
    for g, n in Counter(s[-1] for s in ms).most_common():
        a, na = iin([s for s in ms if s[-1] == g]); b, nb = iin([s for s in os_ if s[-1] == g])
        if na < 20 or nb < 20: continue
        print(f"| {g} | {n} | {a:.1%} | {b:.1%} | {a - b:+.1%} |"); wa += n * a; wb += n * b; tot += n
    d = (wa - wb) / tot; print(f"\nWeighted difference {d:+.1%}.\n"); return d

def t194():
    print("## T194: do lines that end in -m run full?\n\n| Language | Lines ending in -m | Glyphs before it | Other lines | Change | p |\n|---|---:|---:|---:|---:|---:|")
    res = {}
    for L in "AB":
        pairs = []
        for p in voy_paras(L):
            body = p[:-1]
            for i, ln in enumerate(body):
                if len(ln) >= 2 and ln[-1][-1] == "m":
                    o = [sum(len(w) for w in x[:-1]) for j, x in enumerate(body) if j != i and len(x) >= 2]
                    if o: pairs.append((sum(len(w) for w in ln[:-1]), sum(o) / len(o)))
        a = sum(x for x, _ in pairs) / len(pairs); b = sum(y for _, y in pairs) / len(pairs); d = [x - y for x, y in pairs]
        rnd = random.Random(1); real = sum(d) / len(d); null = [sum(v * rnd.choice((1, -1)) for v in d) / len(d) for _ in range(2000)]
        p = (1 + sum(abs(n) >= abs(real) for n in null)) / 2001; res[L] = (a / b - 1, p)
        print(f"| {L} | {len(pairs)} | {a:.1f} | {b:.1f} | {a / b - 1:+.1%} | {p:.4f} |")
    print(); return res

def t195(D):
    toks = [t[5] for f in D["folios"] for ln in f["lines"] for t in ln]; cut = sorted(toks)[int(.95 * len(toks))]; P = []
    for f in D["folios"]:
        for ln in f["lines"]:
            if ln[0][1] == "P" or not P: P.append([])
            P[-1].append([t[5] >= cut for t in ln[1:] if "p" not in t[0] and "f" not in t[0]])
    P = [p for p in P if len(p) >= 2]
    def share(pick):
        a = [x for p, k in zip(P, pick) for x in p[k]]; return sum(a) / len(a)
    real = share([0] * len(P)); rnd = random.Random(3); null = [share([rnd.randrange(len(p)) for p in P]) for _ in range(500)]
    p = (1 + sum(x >= real for x in null)) / 501
    print(f"## T195: first-line odd spellings without p and f words\n\n| Odd share, first lines | Random line (mean) | p |\n|---:|---:|---:|\n| {real:.1%} | {sum(null) / 500:.1%} | {p:.3f} |\n")
    return real, p

def page_turns(L, order):
    P = paras_with_page(L); first, last = {}, {}
    for pg, p in P:
        ws = Counter(w for ln in p for w in ln)
        if sum(ws.values()) >= 20: first.setdefault(pg, ws); last[pg] = ws
    pairs = [(a, b) for a, b in zip(order, order[1:]) if a in last and b in first]
    pool = [(pg, Counter(w for ln in p for w in ln)) for pg, p in P if sum(len(ln) for ln in p) >= 20]
    return [(a, b, js(last[a], first[b])) for a, b in pairs], pool

def t196_200(H):
    order = list(H); print("## T196: do topics carry across page turns?\n\n| Text | Page turns | JS across the turn | Random cross-page (mean of 200) | p |\n|---|---:|---:|---:|---:|")
    la = [tuple(w) for w in vx.bible("Latin")[:60000]]; lp = [Counter(la[i:i + 40]) for i in range(0, len(la), 40)]
    pages = [lp[i:i + 5] for i in range(0, len(lp) - 5, 5)]
    lt = [js(a[-1], b[0]) for a, b in zip(pages, pages[1:])]; lpool = [(i, c) for i, pg in enumerate(pages) for c in pg]
    cases = [("Latin pages of five paragraphs (control)", lt, lpool, None)]; leaf = {}
    for L in "AB":
        tr, pool = page_turns(L, order); cases.append((f"Voynich {L}", [x for _, _, x in tr], pool, tr))
    res = {}
    for name, real, pool, tr in cases:
        m = sum(real) / len(real); rnd = random.Random(2); null = []
        for _ in range(200):
            s = []
            while len(s) < 300:
                a, b = rnd.sample(pool, 2)
                if a[0] != b[0]: s.append(js(a[1], b[1]))
            null.append(sum(s) / len(s))
        p = (1 + sum(x <= m for x in null)) / 201; res[name] = (m, sum(null) / 200, p)
        print(f"| {name} | {len(real)} | {m:.3f} | {sum(null) / 200:.3f} | {p:.3f} |")
        if tr: leaf[name] = tr
    print("\n## T200: leaf (recto to verso) vs opening (verso to next recto)\n\n| Text | Leaf turns | JS | Opening turns | JS | p |\n|---|---:|---:|---:|---:|---:|")
    for name, tr in leaf.items():
        k = lambda a, b: (re.fullmatch(r"f(\d+)r", a) and b == a[:-1] + "v")
        o = lambda a, b: (re.fullmatch(r"f(\d+)v", a) and re.fullmatch(r"f(\d+)r", b))
        lf = [x for a, b, x in tr if k(a, b)]; op = [x for a, b, x in tr if o(a, b)]
        if not lf or not op: continue
        real = sum(lf) / len(lf) - sum(op) / len(op); allv = lf + op; rnd = random.Random(4); hits = 0
        for _ in range(1000):
            rnd.shuffle(allv); hits += abs(sum(allv[:len(lf)]) / len(lf) - sum(allv[len(lf):]) / len(op)) >= abs(real)
        p = (1 + hits) / 1001; res[("T200", name)] = (sum(lf) / len(lf), sum(op) / len(op), p)
        print(f"| {name} | {len(lf)} | {sum(lf) / len(lf):.3f} | {len(op)} | {sum(op) / len(op):.3f} | {p:.3f} |")
    print(); return res

def t197():
    lab = [w for _, w in label_words()]; txt = [w for r in vx.lines() for w in r["words"]]; rnd = random.Random(1)
    def rng(ws):
        s = sorted(sum(rnd.choice(ws).startswith("o") for _ in ws) / len(ws) for _ in range(200)); return s[5], s[194]
    a, b = sum(w.startswith("o") for w in lab) / len(lab), sum(w.startswith("o") for w in txt) / len(txt)
    ra, rb = rng(lab), rng(txt)
    print(f"## T197: do labels start with o more than text?\n\n| Words | Count | Start with o | 95% range |\n|---|---:|---:|---|\n| Labels | {len(lab):,} | {a:.1%} | {ra[0]:.1%}-{ra[1]:.1%} |\n| Paragraph text | {len(txt):,} | {b:.1%} | {rb[0]:.1%}-{rb[1]:.1%} |\n")
    return a, b, ra, rb

def t198(H):
    lab = label_words(); z = [(p, w) for p, w in lab if H.get(p, {}).get("I") == "Z"]; nz = [(p, w) for p, w in lab if H.get(p, {}).get("I") != "Z"]
    def reuse(items):
        c = Counter(w for _, w in items); pg = defaultdict(set)
        for p, w in items: pg[w].add(p)
        rows = {}
        for lo, hi in ((3, 5), (6, 10**9)):
            ts = [w for w in c if lo <= c[w] <= hi]; rows[(lo, hi)] = (len(ts), sum(len(pg[w]) >= 3 for w in ts))
        return rows, len({p for p, _ in items})
    rz, nzp = reuse(z); rn, nnp = reuse(nz)
    print(f"## T198: do zodiac labels recur like day numbers?\n\n| Labels | Pages | Count band | Types | On >= 3 pages |\n|---|---:|---|---:|---:|")
    for name, r, n in (("Zodiac", rz, nzp), ("Other labels", rn, nnp)):
        for (lo, hi), (t, k) in r.items(): print(f"| {name} | {n} | {lo}{'+' if hi > 10**8 else f'-{hi}'} | {t} | {k / t:.0%} |" if t else f"| {name} | {n} | {lo}+ | 0 | - |")
    tz = sum(t for t, _ in rz.values()); kz = sum(k for _, k in rz.values()); tn = sum(t for t, _ in rn.values()); kn = sum(k for _, k in rn.values())
    top = Counter(w for _, w in z).most_common(8)
    print(f"\nZodiac {kz}/{tz}, other {kn}/{tn}. Commonest zodiac labels: " + ", ".join(f"{w} {c}" for w, c in top) + "\n")
    return (kz / tz if tz else 0), (kn / tn if tn else 0), len(z)

def t199(dl):
    print("## T199: is a paragraph's second word an epithet?\n\n| Text | Second words | One-off share | Other mid-line words | One-off share |\n|---|---:|---:|---:|---:|")
    ch = dioscorides(dl); c = Counter(w for x in ch for w in x)
    sec = [x[1] for x in ch]; oth = [w for x in ch for w in x[2:]]
    rows = [("Dioscorides (control)", sec, oth, c)]
    for L in "AB":
        P = voy_paras(L); cc = Counter(w for p in P for ln in p for w in ln)
        sec = [p[0][1] for p in P if len(p[0]) > 2]; oth = [w for p in P for i, ln in enumerate(p) for w in ln[1:-1] if not (i == 0 and ln.index(w) <= 1)]
        rows.append((f"Voynich {L}", sec, oth, cc))
    res = {}
    for name, s, o, cnt in rows:
        a = sum(cnt[w] == 1 for w in s) / len(s); b = sum(cnt[w] == 1 for w in o) / len(o); res[name] = a - b
        print(f"| {name} | {len(s):,} | {a:.1%} | {len(o):,} | {b:.1%} |")
    print(); return res

if __name__ == "__main__":
    vx.setup(sys.argv[1], sys.argv[4]); H = headers(Path(sys.argv[1])); D = json.load(open(sys.argv[5])); dl = Path(sys.argv[4])
    print(t193()); print(t194()); print(t195(D)); print(t196_200(H)); print(t197()); print(t198(H)); print(t199(dl))

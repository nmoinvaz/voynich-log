import collections, math, random, statistics, sys
from pathlib import Path
sys.path.insert(0, sys.argv[3])
import mx
from t130_133 import zl_lines
from t316_acrostic import paragraphs
from t317_acrostic_order import lev
mx.setup(sys.argv[1], sys.argv[4]); repo = Path(sys.argv[1]).resolve(); rows = zl_lines(repo)
def mi_pairs(pairs):
    c = collections.Counter(pairs); a = collections.Counter(x for x, _ in pairs); b = collections.Counter(y for _, y in pairs); n = len(pairs)
    return sum(k / n * math.log2(k * n / (a[x] * b[y])) for (x, y), k in c.items())
def views(paras):
    out = collections.defaultdict(list)
    for p in paras:
        for i in range(len(p) - 1):
            u, v = p[i][0], p[i + 1][0]
            if u[0] == v[0] or lev(u, v) <= 2: continue
            out["first word of i: first glyph -> first glyph of i+1"].append((u[0], v[0]))
            out["first word of i: last glyph -> first glyph of i+1"].append((u[-1], v[0]))
            if len(p[i]) > 1: out["second word of i: first glyph -> first glyph of i+1"].append((p[i][1][0], v[0]))
            if len(p[i + 1]) > 1: out["first glyph of i -> second word of i+1: first glyph"].append((u[0], p[i + 1][1][0]))
    return out
for lang in ("A", "B"):
    paras = paragraphs(rows, lang); v = views(paras); r = random.Random(5); nulls = collections.defaultdict(list)
    for _ in range(300):
        sh = []
        for p in paras: q = p[:]; r.shuffle(q); sh.append(q)
        for k, x in views(sh).items(): nulls[k].append(mi_pairs(x))
    print(f"\n### {lang}")
    for k in v: o = mi_pairs(v[k]); print(f"{k}: n {len(v[k])}, z {(o - statistics.mean(nulls[k])) / statistics.stdev(nulls[k]):.2f}")
    # within-line running-text reference: last glyph of word j -> first glyph of word j+1, and first->first
    ll = [l for p in paras for l in p]
    jl = [(l[j][-1], l[j + 1][0]) for l in ll for j in range(1, len(l) - 1)]; ff = [(l[j][0], l[j + 1][0]) for l in ll for j in range(1, len(l) - 1)]
    r2 = random.Random(1); nl = []; nf = []
    for _ in range(50):
        ys = [y for _, y in jl]; r2.shuffle(ys); nl.append(mi_pairs(list(zip([x for x, _ in jl], ys))))
        ys = [y for _, y in ff]; r2.shuffle(ys); nf.append(mi_pairs(list(zip([x for x, _ in ff], ys))))
    print(f"running text inside lines: last->first MI {mi_pairs(jl):.4f} (null {statistics.mean(nl):.4f}), first->first MI {mi_pairs(ff):.4f} (null {statistics.mean(nf):.4f})")
    c = collections.Counter(ff); a = collections.Counter(x for x, _ in ff); b = collections.Counter(y for _, y in ff); n = len(ff)
    print("inside lines, o->q, d->q, q->ch, q->sh ratios obs/exp: " + ", ".join(f"{x}->{y} {c[((x,),(y,)) if False else (x, y)] / (a[x] * b[y] / n):.2f}" for x, y in (("o", "q"), ("d", "q"), ("q", "ch"), ("q", "sh"), ("y", "q"))))

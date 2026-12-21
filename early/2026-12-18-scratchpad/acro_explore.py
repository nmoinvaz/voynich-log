import collections, math, random, statistics, sys
from pathlib import Path
sys.path.insert(0, sys.argv[3])
import mx
from t130_133 import zl_lines
from t316_acrostic import paragraphs
from t317_acrostic_order import lev
mx.setup(sys.argv[1], sys.argv[4]); repo = Path(sys.argv[1]).resolve(); rows = zl_lines(repo)
def keep(p, i): u, v = p[i][0], p[i + 1][0]; return u[0] != v[0] and lev(u, v) > 2
def mi_pairs(pairs):
    c = collections.Counter(pairs); a = collections.Counter(x for x, _ in pairs); b = collections.Counter(y for _, y in pairs); n = len(pairs)
    return sum(k / n * math.log2(k * n / (a[x] * b[y])) for (x, y), k in c.items())
def cmi(trip):  # I(X;Y|Z)
    by = collections.defaultdict(list)
    for x, y, z in trip: by[z].append((x, y))
    n = len(trip); return sum(len(v) / n * mi_pairs(v) for v in by.values() if len(v) > 1)
def views(paras):
    out = collections.defaultdict(list)
    for p in paras:
        for i in range(len(p) - 1):
            if not keep(p, i): continue
            F0, F1, L0 = p[i][0][0], p[i + 1][0][0], p[i][-1][-1]
            out["first(i) -> first(i+1)"].append((F0, F1)); out["last(i) -> first(i+1)"].append((L0, F1)); out["first(i) -> last(i)"].append((F0, L0))
            out["_trip"].append((F0, F1, L0))
    return out
for lang in ("A", "B"):
    paras = paragraphs(rows, lang); v = views(paras); r = random.Random(5); nulls = collections.defaultdict(list)
    for _ in range(300):
        sh = []
        for p in paras: q = p[:]; r.shuffle(q); sh.append(q)
        w = views(sh)
        for k in ("first(i) -> first(i+1)", "last(i) -> first(i+1)"): nulls[k].append(mi_pairs(w[k]))
        nulls["cmi"].append(cmi(w["_trip"]))
    print(f"\n### {lang}: {len(v['_trip'])} pairs")
    for k in ("first(i) -> first(i+1)", "last(i) -> first(i+1)"):
        o = mi_pairs(v[k]); print(f"{k}: MI {o:.4f}, null {statistics.mean(nulls[k]):.4f}, z {(o - statistics.mean(nulls[k])) / statistics.stdev(nulls[k]):.2f}")
    o = cmi(v["_trip"]); print(f"I(first(i); first(i+1) | last(i)): {o:.4f}, null {statistics.mean(nulls['cmi']):.4f}, z {(o - statistics.mean(nulls['cmi'])) / statistics.stdev(nulls['cmi']):.2f}")
    # standardized residuals of first->first against shuffled expectation
    exp = collections.Counter(); 
    for _ in range(200):
        sh = []
        for p in paras: q = p[:]; r.shuffle(q); sh.append(q)
        exp.update(views(sh)["first(i) -> first(i+1)"])
    obs = collections.Counter(v["first(i) -> first(i+1)"]); cells = []
    for k in set(obs) | set(exp):
        e = exp[k] / 200
        if e >= 2: cells.append(((obs[k] - e) / math.sqrt(e), k, obs[k], e))
    cells.sort(reverse=True)
    print("top cells (line i first glyph -> line i+1 first glyph): " + "; ".join(f"{''.join(k[0])}->{''.join(k[1])} {o} vs {e:.1f}" for z, k, o, e in cells[:8]))
    print("bottom cells: " + "; ".join(f"{''.join(k[0])}->{''.join(k[1])} {o} vs {e:.1f}" for z, k, o, e in cells[-6:]))

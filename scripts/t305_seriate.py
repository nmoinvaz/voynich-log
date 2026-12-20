"""T305: rebuild the order in which loose sheets were written, from the words they share.
Usage: t305_seriate.py REPO BIBLES WORK DL"""
import math, random, re, statistics, sys
from collections import Counter, defaultdict
from itertools import permutations
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx, vx  # noqa: E402
from t130_133 import zl_lines  # noqa: E402
from t253_pages import features  # noqa: E402
from t282_sheets import load, fill, MINW  # noqa: E402
from t295_common import Scribe  # noqa: E402
from t300_nest2 import layout, LD  # noqa: E402

SEEDS, NEG_RUNS, TOP, STARTS, PERMS = (21, 22, 23, 24, 25), 20, 30, 50, 10000
PAIRS = [(d, m) for d in ("d2", "cos") for m in ("path", "spectral")]

def line_lengths(repo):
    out = defaultdict(list)
    for _, pg, w, *_ in zl_lines(repo):
        m = re.match(r"f(\d+)([rv])", pg); out[(int(m[1]), m[2])].append(len(w))
    return out

def d2_matrix(texts):
    F = list(features([w for t in texts for w in t]).values()); memo = [dict() for _ in F]; st = []
    for t in texts:
        row = []
        for f, c in zip(F, memo):
            xs = [c[w] if w in c else c.setdefault(w, f(w)) for w in t]; row.append((sum(xs), sum(x * x for x in xs), len(xs)))
        st.append(row)
    n = len(texts); M = [[0.0] * n for _ in range(n)]
    for i in range(n):
        for j in range(i + 1, n):
            tot = used = 0
            for (s1a, s2a, na), (s1b, s2b, nb) in zip(st[i], st[j]):
                N = na + nb; m = (s1a + s1b) / N; v = (s2a + s2b) / N - m * m
                if v <= 1e-12: continue
                tot += (s1a / na - s1b / nb) ** 2 / (v * (1 / na + 1 / nb)); used += 1
            M[i][j] = M[j][i] = 1000 * (tot / used - 1) * (1 / len(texts[i]) + 1 / len(texts[j]))
    return M

def cos_matrix(texts):
    top = {w for w, _ in Counter(w for t in texts for w in t).most_common(TOP)}
    vs = [Counter(w for w in t if w not in top) for t in texts]; nm = [math.sqrt(sum(x * x for x in v.values())) for v in vs]
    n = len(texts); M = [[0.0] * n for _ in range(n)]
    for i in range(n):
        for j in range(i + 1, n):
            a, b = (vs[i], vs[j]) if len(vs[i]) < len(vs[j]) else (vs[j], vs[i])
            M[i][j] = M[j][i] = 1 - sum(x * b[w] for w, x in a.items() if w in b) / (nm[i] * nm[j])
    return M

def plen(p, M): return sum(M[p[i]][p[i + 1]] for i in range(len(p) - 1))

def improve(p, M):
    n = len(p); e = lambda a, b: 0.0 if a is None or b is None else M[a][b]
    at = lambda q, i: q[i] if 0 <= i < len(q) else None
    better = True
    while better:
        better = False
        for i in range(n - 1):
            for j in range(i + 1, n):
                if i == 0 and j == n - 1: continue
                a, b, c, d = at(p, i - 1), p[i], p[j], at(p, j + 1)
                if e(a, c) + e(b, d) < e(a, b) + e(c, d) - 1e-12: p[i:j + 1] = p[i:j + 1][::-1]; better = True
        for i in range(n):
            x = p[i]; gain = e(at(p, i - 1), x) + e(x, at(p, i + 1)) - e(at(p, i - 1), at(p, i + 1)); q = p[:i] + p[i + 1:]
            for k in range(n):
                if k == i: continue
                cost = e(at(q, k - 1), x) + e(x, at(q, k)) - e(at(q, k - 1), at(q, k))
                if cost < gain - 1e-12: p = q[:k] + [x] + q[k:]; better = True; break
    return p

def best_path(M, seed=7):
    n = len(M)
    if n <= 8: return list(min((p for p in permutations(range(n)) if p[0] < p[-1]), key=lambda p: plen(p, M)))
    rnd = random.Random(seed); best = None
    for _ in range(STARTS):
        p = list(range(n)); rnd.shuffle(p); p = improve(p, M); L = plen(p, M)
        if best is None or L < best[0] - 1e-12: best = (L, p)
    return best[1]

def jacobi(A, sweeps=100):
    n = len(A); A = [r[:] for r in A]; V = [[float(i == j) for j in range(n)] for i in range(n)]
    for _ in range(sweeps):
        if sum(A[i][j] ** 2 for i in range(n) for j in range(n) if i != j) < 1e-18: break
        for p in range(n - 1):
            for q in range(p + 1, n):
                if abs(A[p][q]) < 1e-300: continue
                th = (A[q][q] - A[p][p]) / (2 * A[p][q]); t = (1 if th >= 0 else -1) / (abs(th) + math.sqrt(th * th + 1)); c = 1 / math.sqrt(t * t + 1); s = t * c
                for k in range(n): A[k][p], A[k][q] = c * A[k][p] - s * A[k][q], s * A[k][p] + c * A[k][q]
                for k in range(n): A[p][k], A[q][k] = c * A[p][k] - s * A[q][k], s * A[p][k] + c * A[q][k]
                for k in range(n): V[k][p], V[k][q] = c * V[k][p] - s * V[k][q], s * V[k][p] + c * V[k][q]
    return [A[i][i] for i in range(n)], V

def spectral(M):
    n = len(M); off = [M[i][j] for i in range(n) for j in range(i + 1, n)]; lo = min(off); sc = (statistics.median(off) - lo) or 1.0
    S = [[0.0 if i == j else math.exp(-(M[i][j] - lo) / sc) for j in range(n)] for i in range(n)]
    Lp = [[(sum(S[i]) if i == j else 0.0) - S[i][j] for j in range(n)] for i in range(n)]
    vals, V = jacobi(Lp); f = sorted(range(n), key=lambda k: vals[k])[1]
    return sorted(range(n), key=lambda r: V[r][f])

def rho(o1, o2):
    n = len(o1); p1 = {u: i for i, u in enumerate(o1)}; p2 = {u: i for i, u in enumerate(o2)}
    return 1 - 6 * sum((p1[u] - p2[u]) ** 2 for u in p1) / (n * (n * n - 1))

def adjacency(o, truth):
    a = {frozenset(o[i:i + 2]) for i in range(len(o) - 1)}; b = {frozenset(truth[i:i + 2]) for i in range(len(truth) - 1)}
    return len(a & b) / len(b)

def chance(n, reps=20000, seed=11):
    rnd = random.Random(seed); base = list(range(n)); xs = []
    for _ in range(reps): p = base[:]; rnd.shuffle(p); xs.append(abs(rho(base, p)))
    return statistics.mean(xs)

if __name__ == "__main__":
    mx.setup(sys.argv[1], sys.argv[4]); repo = Path(sys.argv[1])
    words, info, order, pos = load(repo); lay = layout(words, info, order); LL = line_lengths(repo)
    keep = [k for k in order if len(words[k]) >= MINW and info[k].get("L") in ("A", "B") and k in lay]
    assert all(sum(LL[k]) == len(words[k]) for k in keep)
    units = defaultdict(list)
    for k in keep: units[(info[k]["Q"], lay[k][2])].append(k)
    for u in units: units[u].sort(key=lambda k: (lay[k][3], k[1] == "v"))
    bind = sorted(units, key=lambda u: order.index(units[u][0]))
    herbal = [u for u in bind if all(info[k]["L"] == "A" and info[k].get("H") == "1" and info[k].get("I") == "H" for k in units[u])]
    sizes = {k: len(words[k]) for k in keep}
    name = lambda u: f"{u[0]}{u[1]} (f{units[u][0][0]}-f{units[u][-1][0]})"

    def text(W, u, half):
        if half is None: return [w for k in units[u] for w in W[k]]
        out = []
        for k in units[u]:
            i = 0
            for li, n in enumerate(LL[k]):
                if li % 2 == half: out += W[k][i:i + n]
                i += n
        return out

    def orders(W, U, pairs=PAIRS, halves=(None, 0, 1)):
        out = {}
        for h in halves:
            T = [text(W, u, h) for u in U]; Ms = {"d2": d2_matrix(T), "cos": cos_matrix(T)}
            for d, m in pairs:
                o = best_path(Ms[d]) if m == "path" else spectral(Ms[d]); out[(d, m, h)] = [U[i] for i in o]
        return out

    sc = Scribe(repo)
    def stream(seed, need, skip=0):
        s, x = [], seed
        while len(s) < need + skip: s += [tuple(vx.glyphs(w)) for pg in sc.eva(x) for ln in pg for w in ln if w]; x += 1000
        return s[skip:skip + need]

    n = len(herbal); ch = chance(n); need = sum(sizes[k] for u in herbal for k in units[u])
    print(f"## T305: rebuilding the writing order of the {n} herbal Currier A sheets (hand 1) from the words they share\n")
    print(f"Chance |rho| for {n} sheets in random order: {ch:.3f}. Recovery = |rho| between the rebuilt and the true writing order; "
          "neighbors = share of true writing neighbors that are neighbors in the rebuilt order; split-half R = |rho| between the orders rebuilt from odd and from even lines.\n")
    pos_res = defaultdict(list)
    for seed in SEEDS:
        rnd = random.Random(seed); truth = herbal[:]; rnd.shuffle(truth)
        W = fill([k for u in truth for k in units[u]], sizes, stream(seed, need)); o = orders(W, herbal)
        for d, m in PAIRS:
            pos_res[(d, m)].append((abs(rho(o[(d, m, None)], truth)), adjacency(o[(d, m, None)], truth), abs(rho(o[(d, m, 0)], o[(d, m, 1)]))))
        print(f"positive seed {seed} done", file=sys.stderr, flush=True)
    neg_res = defaultdict(list)
    for r in range(NEG_RUNS):
        W = {}
        for i, u in enumerate(herbal): W.update(fill(units[u], sizes, stream(5000 + 100 * r + i, sum(sizes[k] for k in units[u]), skip=3000)))
        o = orders(W, herbal, halves=(0, 1))
        for d, m in PAIRS: neg_res[(d, m)].append(abs(rho(o[(d, m, 0)], o[(d, m, 1)])))
    print("negative runs done", file=sys.stderr, flush=True)
    print("### Controls\n\n| Distance | Method | Positive recovery | Positive neighbors | Positive split-half R | Negative split-half R (mean, max of 20) |\n|---|---|---:|---:|---:|---:|")
    for d, m in PAIRS:
        rs = pos_res[(d, m)]
        print(f"| {d} | {m} | {statistics.mean(x[0] for x in rs):.3f} | {statistics.mean(x[1] for x in rs):.3f} | {statistics.mean(x[2] for x in rs):.3f} | "
              f"{statistics.mean(neg_res[(d, m)]):.3f}, {max(neg_res[(d, m)]):.3f} |")
    pick = max(PAIRS, key=lambda p: statistics.mean(x[0] for x in pos_res[p])); rs = pos_res[pick]
    rec, rel, nr = statistics.mean(x[0] for x in rs), statistics.mean(x[2] for x in rs), statistics.mean(neg_res[pick])
    ok = rec >= .5 and rel >= .5 and nr <= ch + .1
    print(f"\n- Picked on the positive control: {pick[0]} + {pick[1]} (mean recovery {rec:.3f})")
    print(f"- Controls (positive recovery {rec:.3f} >= .5, split-half R {rel:.3f} >= .5; negative R {nr:.3f} <= chance + .1 = {ch + .1:.3f}): {'PASS' if ok else 'FAIL'}")
    vo = orders(words, herbal); V = {p: abs(rho(vo[(*p, 0)], vo[(*p, 1)])) for p in PAIRS}; R = V[pick]
    p = (1 + sum(x >= R - 1e-12 for x in neg_res[pick])) / (NEG_RUNS + 1)
    print("\n### Voynich\n\n| Distance | Method | Split-half R | Negative runs at or above |\n|---|---|---:|---:|")
    for q in PAIRS: print(f"| {q[0]} | {q[1]} | {V[q]:.3f} | {sum(x >= V[q] - 1e-12 for x in neg_res[q])}/{NEG_RUNS} |")
    print(f"\n- Voynich split-half R {R:.3f} ({pick[0]} + {pick[1]}), p {p:.3f} -> " + (("supported" if p < .05 else "refuted") if ok else "no verdict"))

    full = vo[(*pick, None)]; br = {u: i for i, u in enumerate(herbal)}
    rb = abs(rho(full, herbal)); rnd = random.Random(13); ge = 0
    sameq = lambda o: sum(a[0] == b[0] for a, b in zip(o, o[1:])); sq = sameq(full); geq = 0
    for _ in range(PERMS):
        s = herbal[:]; rnd.shuffle(s); ge += abs(rho(s, herbal)) >= rb - 1e-12; geq += sameq(s) >= sq
    print(f"\n### Exploratory: the rebuilt order (full text, {pick[0]} + {pick[1]})\n")
    print(" -> ".join(name(u) for u in full))
    print(f"\n- vs binding order: |rho| {rb:.3f}, permutation p {(ge + 1) / (PERMS + 1):.4f}")
    print(f"- Same-quire neighbors: {sq}/{n - 1}, permutation p {(geq + 1) / (PERMS + 1):.4f}")
    agree = {}
    for q in PAIRS:
        if q != pick: agree[q] = abs(rho(vo[(*q, None)], full))
    print("- Agreement of the other distance/method pairs with this order (|rho|): " + ", ".join(f"{d} + {m} {x:.3f}" for (d, m), x in agree.items()))

    print("\n### Exploratory: quires M and T, every path through the sheets ranked by length (1 = shortest)\n")
    print("| Quire | Distance | Paths | Shortest path (sheets) | Nesting order 1-2-...-n | Layfield-Davis table 14 | Layfield-Davis table 15 |\n|---|---|---:|---|---:|---:|---:|")
    for q in ("M", "T"):
        U = [u for u in bind if u[0] == q]; T = [text(words, u, None) for u in U]
        for d, fn in (("d2", d2_matrix), ("cos", cos_matrix)):
            M = fn(T); ps = sorted((p for p in permutations(range(len(U))) if p[0] < p[-1]), key=lambda p: plen(p, M))
            rank = lambda seq: next(i + 1 for i, p in enumerate(ps) if list(p) in (seq, seq[::-1]))
            s = [u[1] for u in U]; row = [rank(list(range(len(U))))]
            first = {units[u][0][0]: i for i, u in enumerate(U)}
            for t in ("Table 14", "Table 15"): row.append(rank([first[x] for x in LD[t]]) if q == "M" else "-")
            print(f"| {q} | {d} | {len(ps)} | {'-'.join(str(s[i]) for i in ps[0])} | " + " | ".join(map(str, row)) + " |")

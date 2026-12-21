import collections, math, random, statistics, sys
from pathlib import Path
sys.path.insert(0, sys.argv[3])
import t327_oddity_screen2 as S
T = S.T
T.mx.setup(sys.argv[1], sys.argv[4]); repo = Path(sys.argv[1]).resolve(); rows = T.zl_lines(repo); hdr = T.headers(repo)
def cmi(xs, ys, zs):
    by = collections.defaultdict(list)
    for x, y, z in zip(xs, ys, zs): by[z].append((x, y))
    n = len(xs); s = 0.0
    for v in by.values():
        c = collections.Counter(v); a = collections.Counter(x for x, _ in v); b = collections.Counter(y for _, y in v); m = len(v)
        s += m / n * sum(k / m * math.log2(k * m / (a[x] * b[y])) for (x, y), k in c.items())
    return s
for lang in "AB":
    for name, P in (("Voynich", T.build(rows, lang, hdr)), ("Latin", T.latin(T.build(rows, lang, hdr), T.pliny(Path(sys.argv[4]), range(20, 28)), 0 if lang == "A" else 60000))):
        feats, pr = S.pairings(P); p = pr["word i -> word i+1"]; A = [a for a, _, _ in p]; B = [b for _, b, _ in p]
        F, L = feats["F"], feats["L"]; r = random.Random(5)
        keyf = {"F->F given L(word i)": lambda i: L[A[i]], "L->F given F(word i)": lambda i: F[A[i]], "L->L given F(word i+1)": lambda i: F[B[i]]}
        tests = {"F->F given L(word i)": lambda bb: cmi([F[a] for a in A], [F[b] for b in bb], [L[a] for a in A]),
                 "L->F given F(word i)": lambda bb: cmi([L[a] for a in A], [F[b] for b in bb], [F[a] for a in A]),
                 "L->L given F(word i+1)": lambda bb: cmi([L[a] for a in A], [L[b] for b in bb], [F[b] for b in bb])}
        obs = {k: f(B) for k, f in tests.items()}; nul = collections.defaultdict(list)
        for k, f in tests.items():
            g = collections.defaultdict(list)
            for i, (_, _, s) in enumerate(p): g[(s[0], s[2], keyf[k](i))].append(i)
            for _ in range(200):
                nb = B[:]
                for idx in g.values():
                    v = [B[i] for i in idx]; r.shuffle(v)
                    for i, x in zip(idx, v): nb[i] = x
                nul[k].append(f(nb))
        print(lang, name, " | ".join(f"{k}: z {(obs[k] - statistics.mean(nul[k])) / statistics.pstdev(nul[k]):.1f}" for k in tests))
    P = T.build(rows, lang, hdr); feats, pr = S.pairings(P); p = pr["line start -> next line start"]; A = [a for a, _, _ in p]; B = [b for _, b, _ in p]
    g = collections.defaultdict(list)
    for i, (_, _, s) in enumerate(p): g[s].append(i)
    F = feats["F"]; r = random.Random(6); obs = collections.Counter(F[a] for a, b in zip(A, B) if F[a] == F[b]); nul = collections.defaultdict(list)
    for _ in range(500):
        nb = B[:]
        for idx in g.values():
            v = [B[i] for i in idx]; r.shuffle(v)
            for i, x in zip(idx, v): nb[i] = x
        c = collections.Counter(F[a] for a, b in zip(A, nb) if F[a] == F[b])
        for k in set(F[a] for a in A): nul[k].append(c[k])
    print(lang, "line start repeats on the next line, observed/expected:", ", ".join(f"{k} {obs[k]}/{statistics.mean(v):.1f}" for k, v in sorted(nul.items(), key=lambda kv: -statistics.mean(kv[1])) if statistics.mean(v) >= 3))

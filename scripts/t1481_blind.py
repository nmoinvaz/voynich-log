"""T1481 first pass. Usage: t1481_blind.py DL"""
import math, random, re, sys
from collections import Counter
from itertools import permutations
from pathlib import Path


def load(dl):
    pages, lines = {}, {}
    for raw in (Path(dl) / "ivtff" / "ZL3b-n.txt").read_text(encoding="utf-8", errors="replace").splitlines():
        m = re.match(r"<(f\d+[rv]\d*)>\s+<!(.*)>", raw)
        if m:
            pages[m[1]] = dict(re.findall(r"\$(\w)=(\w+)", m[2])); lines[m[1]] = []
            continue
        m = re.match(r"<(f\d+[rv]\d*)\.\d+[^,>]*,.(\w)[^>]*>\s+(.*)", raw)
        if not m or m[2] != "P": continue
        t = re.sub(r"<->|<~>", ".", m[3]); t = re.sub(r"<[^>]*>", "", t)
        t = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", t); t = re.sub(r"@\d+;|[{}]", "", t)
        w = [x for x in re.split(r"[.,\s]+", t) if re.fullmatch("[a-z]+", x)]
        if w: lines[m[1]].append(w)
    return pages, lines


def folio(p):
    m = re.match(r"f(\d+)([rv])(\d*)", p)
    return int(m[1]), m[2], int(m[3] or 0)


def sheets(pages, lines):
    by = {}
    for p, v in pages.items():
        if lines[p]: by.setdefault((v.get("Q"), int(v.get("B", 0))), []).append(p)
    out = [(k, sorted(ps, key=folio)) for k, ps in by.items()
           if all(pages[p].get("I") == "H" and pages[p].get("L") == "A" and pages[p].get("H") == "1" for p in ps)]
    return sorted(out, key=lambda s: folio(s[1][0]))


def cos_matrix(texts):
    top = {w for w, _ in Counter(w for t in texts for w in t).most_common(30)}
    vs = [Counter(w for w in t if w not in top) for t in texts]
    nm = [math.sqrt(sum(x * x for x in v.values())) for v in vs]
    n = len(texts)
    return [[0.0 if i == j else 1 - sum(x * vs[j][w] for w, x in vs[i].items()) / (nm[i] * nm[j])
             for j in range(n)] for i in range(n)]


def plen(p, M): return sum(M[a][b] for a, b in zip(p, p[1:]))


def local(p, M):
    n, best = len(p), plen(p, M)
    while True:
        found = False
        for i in range(n):
            for j in range(i + 1, n + 1):
                q = p[:i] + p[i:j][::-1] + p[j:]
                v = plen(q, M)
                if v < best - 1e-12: p, best, found = q, v, True
        for size in (1, 2, 3):
            for i in range(n - size + 1):
                seg, rest = p[i:i + size], p[:i] + p[i + size:]
                for k in range(len(rest) + 1):
                    q = rest[:k] + seg + rest[k:]
                    v = plen(q, M)
                    if v < best - 1e-12:
                        p, best, found = q, v, True
                        break
                if found: break
            if found: break
        if not found: return p, best


def path(M, seed=1):
    rng, best = random.Random(seed), None
    for _ in range(50):
        p = list(range(len(M))); rng.shuffle(p)
        r = local(p, M)
        if best is None or r[1] < best[1]: best = r
    return best[0]


def jacobi(A):
    n = len(A); A = [r[:] for r in A]; V = [[float(i == j) for j in range(n)] for i in range(n)]
    for _ in range(100):
        if sum(A[i][j] ** 2 for i in range(n) for j in range(n) if i != j) < 1e-22: break
        for p in range(n):
            for q in range(p + 1, n):
                if abs(A[p][q]) < 1e-15: continue
                th = (A[q][q] - A[p][p]) / (2 * A[p][q])
                t = math.copysign(1, th) / (abs(th) + math.sqrt(th * th + 1))
                c = 1 / math.sqrt(t * t + 1); s = t * c
                for k in range(n):
                    a, b = A[k][p], A[k][q]; A[k][p], A[k][q] = c * a - s * b, s * a + c * b
                for k in range(n):
                    a, b = A[p][k], A[q][k]; A[p][k], A[q][k] = c * a - s * b, s * a + c * b
                for k in range(n):
                    a, b = V[k][p], V[k][q]; V[k][p], V[k][q] = c * a - s * b, s * a + c * b
    return [A[i][i] for i in range(n)], V


def spectral(M):
    n = len(M); mx = max(map(max, M))
    W = [[0.0 if i == j else mx - M[i][j] for j in range(n)] for i in range(n)]
    L = [[sum(W[i]) if i == j else -W[i][j] for j in range(n)] for i in range(n)]
    vals, V = jacobi(L)
    k = sorted(range(n), key=lambda i: vals[i])[1]
    return sorted(range(n), key=lambda i: V[i][k])


def rho(a, b):
    n = len(a); pos = {s: i for i, s in enumerate(b)}
    return abs(1 - 6 * sum((i - pos[s]) ** 2 for i, s in enumerate(a)) / (n * (n * n - 1)))


def main(dl):
    pages, lines = load(dl)
    S = sheets(pages, lines)
    names = [f"{q}{b}" for (q, b), _ in S]
    n = len(S)
    print("sheets", n, " ".join(names))
    full = [[w for p in ps for ln in lines[p] for w in ln] for _, ps in S]
    half = [[[w for p in ps for ln in lines[p][h::2] for w in ln] for _, ps in S] for h in (0, 1)]
    rng = random.Random(2); base = list(range(n)); r = []
    for _ in range(10000):
        p = base[:]; rng.shuffle(p); r.append(rho(p, base))
    print("chance %.4f" % (sum(r) / len(r)))
    M = [cos_matrix(t) for t in half]
    for name, f in (("path", path), ("spectral", spectral)):
        print("cos", name, "R %.4f" % rho(f(M[0]), f(M[1])))
    order = path(cos_matrix(full))
    print("order", " ".join(names[i] for i in order))
    obs = rho(order, base); adj = lambda p: sum(S[a][0][0] == S[b][0][0] for a, b in zip(p, p[1:]))
    hit = hit2 = 0
    for _ in range(10000):
        p = base[:]; rng.shuffle(p)
        hit += rho(p, base) >= obs - 1e-12; hit2 += adj(p) >= adj(order)
    print("binding rho %.4f p %.4f" % (obs, (hit + 1) / 10001))
    print("same quire %d/%d p %.4f" % (adj(order), n - 1, (hit2 + 1) / 10001))
    by = {}
    for p, v in pages.items():
        if lines[p] and v.get("Q") in ("M", "T"): by.setdefault((v["Q"], int(v["B"])), []).append(p)
    for q in ("M", "T"):
        keys = sorted(k for k in by if k[0] == q)
        D = cos_matrix([[w for p in sorted(by[k], key=folio) for ln in lines[p] for w in ln] for k in keys])
        ids = tuple(range(len(keys)))
        ps = sorted((p for p in permutations(ids) if p[0] < p[-1]), key=lambda p: plen(p, D))
        lab = lambda p: "-".join(str(keys[i][1]) for i in p)
        print("quire", q, "sheets", lab(ids), "paths", len(ps), "shortest", lab(ps[0]), "nesting rank", ps.index(ids) + 1)

main(sys.argv[1])

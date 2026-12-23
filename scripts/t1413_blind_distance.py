import sys, re, math, itertools, time
from collections import Counter
sys.path.insert(0, 'scripts')
import t1413_recount as r

def rd(t):
    t = re.sub(r"<![^>]*>", "", t).replace("<%>", "").replace("<$>", "")
    t = t.replace("<->", ".")
    t = re.sub(r"<[^>]*>", "", t)
    t = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", t)
    t = re.sub(r"\{[^}]*\}", "", t)
    return [w for w in re.split(r"[.,\s]+", t) if re.fullmatch(r"[a-z]+", w)]

def sections(path):
    pgs = [p for p in r.pages(path) if re.match(r'f\d+', p['page'])]
    out = {'Herbal A': [], 'Herbal B': [], 'Bathing B': [], 'Pharma A': [], 'Stars B': []}
    for p in pgs:
        f = int(re.match(r'f(\d+)', p['page']).group(1)); L = p['tags'].get('$L')
        k = None
        if f <= 25 and L == 'A': k = 'Herbal A'
        elif 26 <= f <= 57 and L == 'B': k = 'Herbal B'
        elif 75 <= f <= 84 and L == 'B': k = 'Bathing B'
        elif 87 <= f <= 102 and L == 'A': k = 'Pharma A'
        elif 103 <= f <= 116 and L == 'B': k = 'Stars B'
        if k:
            for ty, t in p['lines']:
                if ty[0] == 'P': out[k].extend(rd(t))
    return out

def jacobi_eigs(a):
    n = len(a); a = [row[:] for row in a]
    for sweep in range(60):
        off = sum(a[i][j] ** 2 for i in range(n) for j in range(i + 1, n))
        if off < 1e-22: break
        for p in range(n - 1):
            for q in range(p + 1, n):
                if abs(a[p][q]) < 1e-15: continue
                th = (a[q][q] - a[p][p]) / (2 * a[p][q])
                t = (1 if th >= 0 else -1) / (abs(th) + math.sqrt(th * th + 1))
                c = 1 / math.sqrt(t * t + 1); s = t * c
                for k in range(n):
                    akp, akq = a[k][p], a[k][q]
                    a[k][p] = c * akp - s * akq; a[k][q] = s * akp + c * akq
                for k in range(n):
                    apk, aqk = a[p][k], a[q][k]
                    a[p][k] = c * apk - s * aqk; a[q][k] = s * apk + c * aqk
    return sorted(a[i][i] for i in range(n))

def norm_lap(w):
    n = len(w); d = [sum(row) for row in w]
    return [[(1.0 if i == j and d[i] > 0 else 0.0) - (w[i][j] / math.sqrt(d[i] * d[j]) if d[i] > 0 and d[j] > 0 else 0.0) for j in range(n)] for i in range(n)]

def adj_net(ws, top):
    ix = {w: i for i, w in enumerate(top)}; n = len(top)
    m = [[0.0] * n for _ in range(n)]
    for a, b in zip(ws, ws[1:]):
        if a in ix and b in ix:
            m[ix[a]][ix[b]] += 1; m[ix[b]][ix[a]] += 1
    return m

def cos_net(ws, top):
    ix = {w: i for i, w in enumerate(top)}; n = len(top)
    vec = [[0.0] * (2 * n) for _ in range(n)]
    for a, b in zip(ws, ws[1:]):
        if a in ix and b in ix:
            vec[ix[a]][n + ix[b]] += 1; vec[ix[b]][ix[a]] += 1
    m = [[0.0] * n for _ in range(n)]
    nr = [math.sqrt(sum(x * x for x in v)) for v in vec]
    for i in range(n):
        for j in range(i + 1, n):
            if nr[i] and nr[j]:
                c = sum(x * y for x, y in zip(vec[i], vec[j])) / (nr[i] * nr[j])
                m[i][j] = m[j][i] = c
    return m

if __name__ == "__main__":
    S = sections(sys.argv[1])
    N = 2500
    samp = {k: v[:N] for k, v in S.items()}
    pooled = Counter(w for v in samp.values() for w in v)
    ptop = [w for w, _ in sorted(pooled.items(), key=lambda x: (-x[1], x[0]))[:100]]
    target = {('Herbal A', 'Stars B'): .0017, ('Herbal A', 'Pharma A'): .0023, ('Pharma A', 'Stars B'): .0026,
              ('Herbal B', 'Stars B'): .0031, ('Herbal A', 'Herbal B'): .0035, ('Herbal B', 'Pharma A'): .0051,
              ('Herbal B', 'Bathing B'): .0124, ('Bathing B', 'Stars B'): .0149, ('Herbal A', 'Bathing B'): .0155,
              ('Bathing B', 'Pharma A'): .0171}
    for name, build, own in (("D1 pooled-top adjacency", adj_net, False), ("D2 own-top adjacency", adj_net, True), ("D3 own-top cosine", cos_net, True)):
        t0 = time.time(); eig = {}
        for k, v in samp.items():
            top = [w for w, _ in sorted(Counter(v).items(), key=lambda x: (-x[1], x[0]))[:100]] if own else ptop
            eig[k] = jacobi_eigs(norm_lap(build(v, top)))
        print(name, "eig time %.0fs" % (time.time() - t0))
        for (a, b), tv in target.items():
            l1 = sum(abs(x - y) for x, y in zip(eig[a], eig[b])) / 100
            l2 = math.sqrt(sum((x - y) ** 2 for x, y in zip(eig[a], eig[b])) / 100)
            print("  %-10s %-10s target %.4f  L1/n %.4f  rms %.4f" % (a, b, tv, l1, l2))

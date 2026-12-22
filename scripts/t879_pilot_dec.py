"""Pilot library for the T865 decomposition: arms N (near relatives removed), J (junction held), L (lags). Plants and controls only."""
import sys, re, numpy as np
sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
import t865_alternation as T
B = T.B
TOK = B.TOK


def glyph_list(w): return TOK.findall(w) if re.fullmatch(r'[a-z]+', w) and not GENERIC else list(w)


GENERIC = False


def near_pairs(types):
    toks = [tuple(glyph_list(w)) for w in types]; full = {g: i for i, g in enumerate(toks)}; sub = {}; out = set()
    for i, g in enumerate(toks):
        for p in range(len(g)):
            sub.setdefault(g[:p] + ("*",) + g[p + 1:], []).append(i)
            j = full.get(g[:p] + g[p + 1:])
            if j is not None: out.add((i, j)); out.add((j, i))
    for v in sub.values():
        for a in v:
            for b in v:
                if a != b: out.add((a, b))
    return out


class Arm:
    def __init__(self, c):
        self.c = c; types = sorted(set(c.ws)); tid = {w: i for i, w in enumerate(types)}; self.types = types
        self.t = np.array([tid[w] for w in c.ws]); self.T = len(types)
        self.nk = np.array(sorted(a * self.T + b for a, b in near_pairs(types)), dtype=np.int64)
        g = [glyph_list(w) for w in types]; gl = sorted({x for v in g for x in v}); gi = {x: i for i, x in enumerate(gl)}; self.G = len(gl)
        self.first = np.array([gi[v[0]] for v in g]); self.last = np.array([gi[v[-1]] for v in g])
        self.a = c.ok; pp = c.page[self.a]; ar = np.arange(c.P); self.ps = np.searchsorted(pp, ar); self.pe = np.searchsorted(pp, ar, "right")
        self.lagpairs = {k: np.nonzero(c.line[:-k] == c.line[k:])[0] for k in range(1, 6)}
        self.tok_by_pt = {}
        for i in range(c.n): self.tok_by_pt.setdefault((int(c.page[i]), int(self.t[i])), []).append(i)
        self.near_of = {}
        for a, b in near_pairs(types): self.near_of.setdefault(a, []).append(b)

    def psum(self, x):
        cs = np.concatenate([np.zeros((x.shape[0], 1)), np.cumsum(x, 1)], 1); return cs[:, self.pe] - cs[:, self.ps]

    def isnear(self, ta, tb):
        key = ta.astype(np.int64) * self.T + tb; i = np.minimum(np.searchsorted(self.nk, key), len(self.nk) - 1); return (self.nk[i] == key) | (ta == tb)

    # arm N
    def nstats(self, zz, tt):
        a = self.a; keep = ~self.isnear(tt[:, a], tt[:, a + 1]); return self.psum(zz[:, a] * zz[:, a + 1] * keep), self.psum(keep.astype(float))

    def null_n(self, rng, D, chunk=50):
        c = self.c; X = np.empty(D); N = np.empty(D); Xp = 0; Np = 0
        for s in range(0, D, chunk):
            k = min(chunk, D - s); o = c.order(rng, k); xp, npp = self.nstats(c.z[o], self.t[o]); X[s:s + k] = xp.sum(1); N[s:s + k] = npp.sum(1); Xp = Xp + xp.sum(0); Np = Np + npp.sum(0)
        self.nX, self.nEp, self.nNp, self.nEN = X, Xp / D, Np / D, float(N.mean()); self.nD = self.nEN * c.s2
        self.nnull = np.sort((X - X.mean()) / self.nD)
        return self.nnull

    def delta_n(self, z, t):
        xp, npp = self.nstats(z[None], t[None]); return float((xp.sum() - self.nX.mean()) / self.nD)

    # arm J
    def classes(self, t):
        key = self.c.page * (self.G * self.G) + self.first[t] * self.G + self.last[t]; u, inv = np.unique(key, return_inverse=True); return inv

    def j_expect(self, z, cls):
        nc = np.bincount(cls).astype(float); S = np.bincount(cls, weights=z); Q = np.bincount(cls, weights=z * z); m = S / np.maximum(nc, 1)
        a = self.a; ci, cj = cls[a], cls[a + 1]; same = ci == cj
        e = np.where(same, (S[ci] ** 2 - Q[ci]) / np.maximum(nc[ci] * (nc[ci] - 1), 1), m[ci] * m[cj]); return e

    def jstats(self, z, t):
        cls = self.classes(t); a = self.a; e = self.j_expect(z, cls); x = z[a] * z[a + 1]
        return float((x - e).sum() / (len(a) * self.c.s2)), cls

    def j_null_sd(self, z, cls, rng, D=200, chunk=50):
        n = self.c.n; sl = np.argsort(cls, kind="stable"); a = self.a; out = []
        for s in range(0, D, chunk):
            k = min(chunk, D - s); tk = np.argsort(cls[None, :] + rng.random((k, n)), axis=1); zz = np.empty((k, n)); zz[:, sl] = z[tk]; out.append((zz[:, a] * zz[:, a + 1]).sum(1))
        out = np.concatenate(out); e = self.j_expect(z, cls).sum(); return (out - e) / (len(a) * self.c.s2), e

    # arm L: pooled lags 2 to 5
    def lag_expect(self):
        c = self.c; E = 0.0; N = 0
        for k in range(2, 6):
            pk = self.lagpairs[k]; npg = np.bincount(c.page[pk], minlength=c.P).astype(float); den = np.maximum(c.n_p * (c.n_p - 1), 1); E += (npg * (c.S ** 2 - c.Q) / den).sum(); N += len(pk)
        return E, N

    def lag_x(self, z, ks=range(2, 6)):
        return sum(float((z[self.lagpairs[k]] * z[self.lagpairs[k] + k]).sum()) for k in ks)

    def lag_delta(self, z):
        E, N = self.lag_expect(); return (self.lag_x(z) - E) / (N * self.c.s2)

    def lag_null(self, rng, D, chunk=50):
        c = self.c; E, N = self.lag_expect(); out = np.empty(D)
        for s in range(0, D, chunk):
            k = min(chunk, D - s); o = c.order(rng, k); zz = c.z[o]
            out[s:s + k] = sum((zz[:, self.lagpairs[q]] * zz[:, self.lagpairs[q] + q]).sum(1) for q in range(2, 6))
        return np.sort((out - E) / (N * c.s2))


def perm_from_key(c, key):
    so = np.lexsort((key, c.page)); to = np.lexsort((c.z, c.page)); perm = np.empty(c.n, dtype=np.int64); perm[so] = to; return perm


def near_swap(c, A, perm, q, rng):
    slot = perm.copy(); inv = np.empty(c.n, dtype=np.int64); inv[slot] = np.arange(c.n); lock = np.zeros(c.n, bool); cache = {}; t = A.t; r = rng.random(c.n); pick = rng.random(c.n)
    line, page = c.line, c.page
    for j in range(c.n - 1):
        if line[j] != line[j + 1] or r[j] >= q: continue
        L = slot[j]; key = (int(page[j]), int(t[L])); u = cache.get(key)
        if u is None:
            u = []
            for b in [key[1]] + A.near_of.get(key[1], []): u += A.tok_by_pt.get((key[0], b), [])
            cache[key] = u
        if len(u) < 2: continue
        cand = u[int(pick[j] * len(u))]; s = inv[cand]
        if cand == L or s == j + 1 or s == j or lock[s]: continue
        x = slot[j + 1]; slot[j + 1] = cand; slot[s] = x; inv[cand] = j + 1; inv[x] = s; lock[j + 1] = True; lock[j] = True
    return slot


def glyph_profiles(c, A):
    z = c.z; t = A.t
    ml = np.bincount(A.last[t], weights=z, minlength=A.G) / np.maximum(np.bincount(A.last[t], minlength=A.G), 1)
    mf = np.bincount(A.first[t], weights=z, minlength=A.G) / np.maximum(np.bincount(A.first[t], minlength=A.G), 1)
    return ml, mf


def junction_swap(c, A, perm, q, K, rng, prof):
    ml, mf = prof; slot = perm.copy(); lock = np.zeros(c.n, bool); t = A.t; line, page = c.line, c.page
    pstart = np.searchsorted(page, np.arange(c.P)); pend = np.searchsorted(page, np.arange(c.P), "right"); r = rng.random(c.n); cs = rng.random((c.n, K))
    for j in range(c.n - 1):
        if line[j] != line[j + 1] or r[j] >= q: continue
        pg = page[j]; lo, hi = pstart[pg], pend[pg]; ss = lo + (cs[j] * (hi - lo)).astype(int); ss = ss[(ss != j) & (ss != j + 1) & ~lock[ss]]
        if len(ss) == 0: continue
        la = ml[A.last[t[slot[j]]]]; sc = la * mf[A.first[t[slot[ss]]]]; s = ss[int(np.argmax(sc))]
        x = slot[j + 1]; slot[j + 1] = slot[s]; slot[s] = x; lock[j + 1] = True; lock[j] = True
    return slot


def prof_std(c, A):
    ml, mf = glyph_profiles(c, A); t = A.t
    return ml / ml[A.last[t]].std(), mf / mf[A.first[t]].std()


def seq_plant(c, A, rng, K, alpha, beta, gamma, prof):
    """Greedy page-wise sequential plant: each in-line slot takes the best of K remaining page tokens by alternation (alpha), junction glyph affinity (beta) and near-relative bonus (gamma)."""
    ml, mf = prof; zs = c.z / np.sqrt(c.s2); t = A.t; n = c.n; line, page = c.line, c.page
    perm = perm_from_key(c, rng.standard_normal(n)); pstart = np.searchsorted(page, np.arange(c.P)); pend = np.searchsorted(page, np.arange(c.P), "right")
    cs = rng.random((n, K)); nz = rng.standard_normal((n, K))
    for j in range(n - 1):
        if line[j] != line[j + 1]: continue
        hi = pend[page[j]]; lo = j + 2
        if hi <= lo: continue
        ss = lo + (cs[j] * (hi - lo)).astype(int); tl = perm[j]; tc = perm[ss]; sc = nz[j][:len(ss)].copy()
        if alpha: sc -= alpha * zs[tl] * zs[tc]
        if beta: sc += beta * ml[A.last[t[tl]]] * mf[A.first[t[tc]]]
        if gamma: sc += gamma * A.isnear(np.full(len(tc), t[tl]), t[tc])
        s = ss[int(np.argmax(sc))]; perm[j + 1], perm[s] = perm[s], perm[j + 1]
    return perm

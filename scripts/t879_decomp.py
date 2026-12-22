"""T879: decompose T865's positive neighbor frequency link. Arms N (near relatives dropped), J (junction held), L (lags 2 to 5).
Plan: results/t879/plan.md.
Usage: t879_decomp.py REPO DL OUTDIR STEP [arg]
STEP: reader | nullsd | dry k | gates k:ARM | controls k/n | merge | det DIR NAME.. | score
reader, nullsd, dry, gates and controls never compute an arm statistic on a manuscript order. score refuses unless plan.sha256
matches plan.md, the gate, control and determinism files exist, and every gate and control passed."""
import csv, hashlib, math, random, re, sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t865_alternation as T
B = T.B

SEED = 879
READINGS = T.READINGS
PS = T.PS
DRAWS, CTRL_D, GBOOT, BOOT = 10000, 2000, 1000, 10000
LBAR, GATE_COPIES, J_COPIES, CAL_COPIES, REF_COPIES = .02, 1000, 500, 8, 200
NSCR, JNULL = 10, 200
N_NEED, N_CROSS, N_FALSE = 900, 800, 30
J_NEED, J_CROSS, J_FALSE = 450, 400, 15
L_NEED, L_CONF, L_FALSE, L_REF = 900, 800, 30, 160
C_N, C_J, C_FALSE = 152, 133, 57
J_Z = 3.5
NATJ_M1 = .4
NAT_BASE = -.15
T865 = HERE.parent / "results/t865"


def prand(label): return random.Random(f"{SEED}:{label}")
def nrng(label): return np.random.default_rng(prand(label).getrandbits(64))
def q_upper(x): return .5 * math.erfc(x / math.sqrt(2))


def glyph_list(w, generic):
    return list(w) if generic or not re.fullmatch(r"[a-z]+", w) else B.TOK.findall(w)


def near_types(toks):
    """Pairs of type indices at glyph edit distance 1: one substitution, insertion or deletion."""
    full = {g: i for i, g in enumerate(toks)}; sub = {}; out = set()
    for i, g in enumerate(toks):
        for p in range(len(g)):
            sub.setdefault(g[:p] + ("*",) + g[p + 1:], []).append(i)
            j = full.get(g[:p] + g[p + 1:])
            if j is not None and j != i: out.add((i, j)); out.add((j, i))
    for v in sub.values():
        for a in v:
            for b in v:
                if a != b: out.add((a, b))
    return sorted(out)


class Arm:
    def __init__(self, c, generic=False):
        self.c = c; self.types = sorted(set(c.ws)); tid = {w: i for i, w in enumerate(self.types)}
        self.t = np.array([tid[w] for w in c.ws]); self.T = len(self.types)
        toks = [tuple(glyph_list(w, generic)) for w in self.types]; self.pairs = near_types(toks)
        self.nk = np.array(sorted(a * self.T + b for a, b in self.pairs), dtype=np.int64)
        gl = sorted({x for g in toks for x in g}); gi = {x: i for i, x in enumerate(gl)}; self.G = len(gl)
        self.first = np.array([gi[g[0]] for g in toks]); self.last = np.array([gi[g[-1]] for g in toks])
        self.a = c.ok; pp = c.page[self.a]; ar = np.arange(c.P); self.ps = np.searchsorted(pp, ar); self.pe = np.searchsorted(pp, ar, "right")
        self.lagpairs = {k: np.nonzero(c.line[:-k] == c.line[k:])[0] for k in range(1, 6)}
        self.tok_by_pt = {}
        for i in range(c.n): self.tok_by_pt.setdefault((int(c.page[i]), int(self.t[i])), []).append(i)
        self.near_of = {}
        for a, b in self.pairs: self.near_of.setdefault(a, []).append(b)
        self.nD = None

    def psum(self, x):
        cs = np.concatenate([np.zeros((x.shape[0], 1)), np.cumsum(x, 1)], 1); return cs[:, self.pe] - cs[:, self.ps]

    def isnear(self, ta, tb):
        key = ta.astype(np.int64) * self.T + tb
        if not len(self.nk): return ta == tb
        i = np.minimum(np.searchsorted(self.nk, key), len(self.nk) - 1); return (self.nk[i] == key) | (ta == tb)

    # arm N: near pairs dropped after the order is fixed
    def nstats(self, zz, tt):
        a = self.a; keep = ~self.isnear(tt[:, a], tt[:, a + 1]); return self.psum(zz[:, a] * zz[:, a + 1] * keep), self.psum(keep.astype(float))

    def null_n(self, rng, D, chunk=50):
        c = self.c; X = np.empty(D); N = np.empty(D)
        for s in range(0, D, chunk):
            k = min(chunk, D - s); o = c.order(rng, k); xp, npp = self.nstats(c.z[o], self.t[o]); X[s:s + k] = xp.sum(1); N[s:s + k] = npp.sum(1)
        self.nX = float(X.mean()); self.nD = float(N.mean()) * c.s2; self.nnull = np.sort((X - X.mean()) / self.nD); return self.nnull

    def delta_n(self, z, t):
        xp, _ = self.nstats(z[None], t[None]); return float((xp.sum() - self.nX) / self.nD)

    # arm J: exchanges only among tokens with the same page, first glyph and last glyph
    def classes(self, t):
        key = self.c.page * (self.G * self.G) + self.first[t] * self.G + self.last[t]; return np.unique(key, return_inverse=True)[1]

    def j_expect(self, z, cls):
        nc = np.bincount(cls).astype(float); S = np.bincount(cls, weights=z); Q = np.bincount(cls, weights=z * z); m = S / np.maximum(nc, 1)
        a = self.a; ci, cj = cls[a], cls[a + 1]
        return np.where(ci == cj, (S[ci] ** 2 - Q[ci]) / np.maximum(nc[ci] * (nc[ci] - 1), 1), m[ci] * m[cj])

    def jstats(self, z, t):
        cls = self.classes(t); a = self.a; e = self.j_expect(z, cls)
        return float((z[a] * z[a + 1] - e).sum() / (len(a) * self.c.s2)), cls

    def j_null(self, z, t, cls, rng, D, chunk=50, near=False):
        """Per-draw (sum over pairs - analytic expectation) / (pairs s2) under class exchange; with near, the kept-pair sums and counts."""
        n = self.c.n; sl = np.argsort(cls, kind="stable"); a = self.a; out = []; kept = []
        for s in range(0, D, chunk):
            k = min(chunk, D - s); tk = np.argsort(cls[None, :] + rng.random((k, n)), axis=1); zz = np.empty((k, n)); zz[:, sl] = z[tk]
            if near:
                tt = np.empty((k, n), dtype=t.dtype); tt[:, sl] = t[tk]; keep = ~self.isnear(tt[:, a], tt[:, a + 1])
                out.append((zz[:, a] * zz[:, a + 1] * keep).sum(1)); kept.append(keep.sum(1))
            else: out.append((zz[:, a] * zz[:, a + 1]).sum(1))
        out = np.concatenate(out)
        if near: return out, np.concatenate(kept)
        return (out - self.j_expect(z, cls).sum()) / (len(a) * self.c.s2)

    # arm L: lags 1 to 5 inside a line
    def lag_expect(self):
        c = self.c; den = np.maximum(c.n_p * (c.n_p - 1), 1); base = (c.S ** 2 - c.Q) / den; self.lagN = np.zeros(6); self.lagE = np.zeros(6); self.lagEp = {}; self.lagNp = {}
        for k in range(1, 6):
            pk = self.lagpairs[k]; npg = np.bincount(c.page[pk], minlength=c.P).astype(float); self.lagNp[k] = npg; self.lagEp[k] = npg * base; self.lagN[k] = len(pk); self.lagE[k] = float((npg * base).sum())

    def lag_x(self, z, ks):
        return sum(float((z[self.lagpairs[k]] * z[self.lagpairs[k] + k]).sum()) for k in ks)

    def lag_delta(self, z, ks=(2, 3, 4, 5)):
        return (self.lag_x(z, ks) - sum(self.lagE[k] for k in ks)) / (sum(self.lagN[k] for k in ks) * self.c.s2)

    def lag_null(self, rng, D, chunk=50):
        """D x 5 raw sums for lags 1 to 5 under within-page shuffles."""
        c = self.c; out = np.empty((D, 5))
        for s in range(0, D, chunk):
            k = min(chunk, D - s); zz = c.z[c.order(rng, k)]
            for q in range(1, 6): out[s:s + k, q - 1] = (zz[:, self.lagpairs[q]] * zz[:, self.lagpairs[q] + q]).sum(1)
        return out

    def pooled_null(self, raw, ks=(2, 3, 4, 5)):
        idx = [k - 1 for k in ks]; return np.sort((raw[:, idx].sum(1) - sum(self.lagE[k] for k in ks)) / (sum(self.lagN[k] for k in ks) * self.c.s2))

    def lag_pages(self, z, ks=(2, 3, 4, 5)):
        c = self.c; num = np.zeros(c.P); den = np.zeros(c.P)
        for k in ks:
            pk = self.lagpairs[k]; num += np.bincount(c.page[pk], weights=z[pk] * z[pk + k], minlength=c.P) - self.lagEp[k]; den += self.lagNp[k]
        return num, den

    def lag_boot(self, rng, z, Bn, ks=(2, 3, 4, 5)):
        num, den = self.lag_pages(z, ks); w = rng.multinomial(self.c.P, np.full(self.c.P, 1 / self.c.P), size=Bn).astype(float); return (w @ num) / ((w @ den) * self.c.s2)


def mk_arm(c, generic=False):
    A = Arm(c, generic); A.lag_expect(); return A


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


def class_mean(c, A):
    """Per token: mean z of its (first glyph, last glyph) class over the cell. Order does not enter."""
    key = A.first[A.t] * A.G + A.last[A.t]; inv = np.unique(key, return_inverse=True)[1]; return (np.bincount(inv, weights=c.z) / np.bincount(inv))[inv]


def class_deal(c, cm, m, rng):
    """Junction-only plant: tokens ranked by class mean are matched to slots keyed by a random sign per line, so neighbors share a class level and nothing else."""
    g, u = T.plant_inputs(c, "same", rng, 1); sk = np.sqrt(1 - m) * g[0] + np.sqrt(m) * u[0]; tk = cm / cm.std() + 1e-3 * rng.standard_normal(c.n)
    so = np.lexsort((sk, c.page)); to = np.lexsort((tk, c.page)); perm = np.empty(c.n, dtype=np.int64); perm[so] = to; return perm


def class_alt(c, A, perm1, m, rng):
    """Keeps the junction classes of perm1 and re-deals the tokens inside each (page, first glyph, last glyph) class by alternation at strength m."""
    cls = A.classes(A.t[perm1]); g, u = T.plant_inputs(c, "alt", rng, 1); key = np.sqrt(1 - m) * g[0] + np.sqrt(m) * u[0]
    so = np.lexsort((key, cls)); to = np.lexsort((c.z[perm1], cls)); new = np.empty(c.n, dtype=np.int64); new[so] = perm1[to]; return new


def mk_natj(c, A, cm, m, rng): return class_alt(c, A, class_deal(c, cm, NATJ_M1, rng), m, rng)


def ma_key(c, W, m, rng):
    n = c.n; e = rng.standard_normal(n + W); cs = np.concatenate([[0.0], np.cumsum(e)]); w = (cs[W:W + n] - cs[:n]) / np.sqrt(W)
    return np.sqrt(1 - m) * rng.standard_normal(n) + np.sqrt(m) * w


def mk_scr(c, rng): return perm_from_key(c, rng.standard_normal(c.n))


def mk_key(c, kind, m, rng):
    g, u = T.plant_inputs(c, kind, rng, 1); return perm_from_key(c, np.sqrt(1 - m) * g[0] + np.sqrt(m) * u[0])


def exact(c, perm): return bool(np.array_equal(np.sort(perm), np.arange(c.n)) and np.array_equal(c.page[perm], c.page))


def bisect(f, lo, hi, target, steps, rising):
    """f(param) is a mean delta that rises (or falls) with the param; the direction is stated by the caller, never inferred from the target."""
    for _ in range(steps):
        mid = (lo + hi) / 2
        if (f(mid) < target) == rising: lo = mid
        else: hi = mid
    return (lo + hi) / 2


def mean_full(c, make, seeds): return float(np.mean([c.delta(c.z[make(np.random.default_rng(s))]) for s in seeds]))


def nrange(label, k): return [int(x) for x in nrng(label).integers(0, 2 ** 62, k)]


def ncall(d, nls, h):
    D = len(nls); ppos = (1 + D - np.searchsorted(nls, d, "left")) / (1 + D)
    if d <= h and ppos > PS: return "accounts"
    if d > h and ppos <= PS: return "remains"
    return "undecided"


def nneg(d, nls):
    D = len(nls); return d < 0 and (1 + np.searchsorted(nls, d, "right")) / (1 + D) <= PS


def jcall(d, sd, h):
    ppos = q_upper(d / sd)
    if d <= h and ppos > PS: return "accounts"
    if d > h and ppos <= PS: return "remains"
    return "undecided"


def jneg(d, sd): return d < 0 and q_upper(-d / sd) <= PS


def lcall(d, nls, hi=None):
    D = len(nls); ppos = (1 + D - np.searchsorted(nls, d, "left")) / (1 + D)
    if d >= LBAR and ppos <= PS: return "reaches"
    if hi is not None and hi < LBAR: return "confined"
    return "undecided"


def filed():
    return {r["cell"]: float(r["delta"]) for r in csv.DictReader(open(T865 / "scores.csv")) if r["cell"] != "FINDING"}


def t865_nullsd():
    return {r["cell"]: (float(r["perm_sd"]), float(r["target_delta"])) for r in csv.DictReader(open(T865 / "nullsd.csv"))}


def hbar(): f = filed(); return float(np.mean([v / 2 for v in f.values()]))


def cells(P): return {f"{r}-{L}": T.Cell(P[r][0][L]) for r in READINGS for L in ("A", "B")}


def cmd_reader(P, out):
    rows = [["cell", "tokens", "types", "pages", "lines", "pairs_lag1", "pairs_lag2", "pairs_lag3", "pairs_lag4", "pairs_lag5", "near_type_pairs", "junction_classes"]]
    for name, c in cells(P).items():
        A = mk_arm(c); rows.append([name, c.n, A.T, c.P, int(c.line.max()) + 1] + [len(A.lagpairs[k]) for k in range(1, 6)] + [len(A.pairs) // 2, len(set(zip(c.page.tolist(), A.first[A.t].tolist(), A.last[A.t].tolist())))])
    with (out / "reader.csv").open("w", newline="") as f: csv.writer(f).writerows(rows)
    for r in rows: print(",".join(map(str, r)), flush=True)


def cmd_nullsd(P, out):
    rows = [["cell", "full_sd", "armN_sd", "armJ_sd", "lags2-5_sd", "filed_delta", "h", "t865_target", "lag_plant_target"]]; fl = filed(); tg = t865_nullsd()
    for name, c in cells(P).items():
        A = mk_arm(c); rng = nrng(f"nullsd:{name}"); sdf = float(c.nulls(rng, CTRL_D).std(ddof=1)); nn = A.null_n(rng, CTRL_D); sdn = float(nn.std(ddof=1)); sj = []
        for i in range(3):
            o = mk_scr(c, rng); z = c.z[o]; t = A.t[o]; _, cls = A.jstats(z, t); sj.append(float(A.j_null(z, t, cls, rng, JNULL).std(ddof=1)))
        sdl = float(A.pooled_null(A.lag_null(rng, CTRL_D)).std(ddof=1))
        rows.append([name, f"{sdf:.5f}", f"{sdn:.5f}", f"{np.mean(sj):.5f}", f"{sdl:.5f}", f"{fl[name]:.4f}", f"{fl[name] / 2:.5f}", f"{tg[name][1]:.4f}", f"{LBAR + 2 * sdl:.4f}"])
        print(",".join(rows[-1]), flush=True)
    with (out / "nullsd.csv").open("w", newline="") as f: csv.writer(f).writerows(rows)


def ctx(P, name):
    r, L = name.split("-"); c = T.Cell(P[r][0][L]); A = mk_arm(c); fl = filed()[name]
    nr = {x["cell"]: x for x in csv.DictReader(open(OUTDIR / "nullsd.csv"))}[name]
    return c, A, fl, fl / 2, float(nr["t865_target"]), float(nr["lag_plant_target"])


def plants(c, A, cm, tgt, fl, rng, label):
    """Calibrated plant parameters: near swap, junction swap, generic, natural-side N (base -.15, full at the filed delta), natural-side J (junction-class link plus within-class alternation, full at the filed delta)."""
    par = {}; seeds = nrange(f"{label}:cal", CAL_COPIES); seeds = [s for s in seeds]
    par["near"] = bisect(lambda q: mean_full(c, lambda r: near_swap(c, A, mk_scr(c, r), q, r), seeds), 0, 1, tgt, 14, True)
    par["junc"] = bisect(lambda m: mean_full(c, lambda r: class_deal(c, cm, m, r), seeds), 0, 1, tgt, 22, True)
    par["gen"] = bisect(lambda m: mean_full(c, lambda r: mk_key(c, "same", m, r), seeds), 0, 1, tgt, 24, True)
    par["alt"] = bisect(lambda m: mean_full(c, lambda r: mk_key(c, "alt", m, r), seeds), 0, 1, NAT_BASE, 24, False)
    par["natN"] = bisect(lambda q: mean_full(c, lambda r: near_swap(c, A, mk_key(c, "alt", par["alt"], r), q, r), seeds), 0, 1, fl, 14, True)
    par["natJ"] = bisect(lambda m: mean_full(c, lambda r: mk_natj(c, A, cm, m, r), seeds), 0, 1, fl, 22, False)
    return par


def cmd_dry(P, out, arg):
    names = sorted(cells(P)); name = names[int(arg)]; c, A, fl, h, tgt, ltgt = ctx(P, name); rng = nrng(f"dry:{name}"); cm = class_mean(c, A); par = plants(c, A, cm, tgt, fl, rng, f"dry:{name}")
    print(name, "params", {k: round(v, 4) for k, v in par.items()}, "full", fl, "h", h, "target", tgt, flush=True)
    nn = A.null_n(rng, 1000)
    mk = {"near": lambda r: near_swap(c, A, mk_scr(c, r), par["near"], r), "junc": lambda r: class_deal(c, cm, par["junc"], r), "gen": lambda r: mk_key(c, "same", par["gen"], r),
          "natN": lambda r: near_swap(c, A, mk_key(c, "alt", par["alt"], r), par["natN"], r), "natJ": lambda r: mk_natj(c, A, cm, par["natJ"], r)}
    for k, f in mk.items():
        res = []
        for _ in range(12):
            p = f(rng); z = c.z[p]; t = A.t[p]; dj, cls = A.jstats(z, t); sd = float(A.j_null(z, t, cls, rng, JNULL).std(ddof=1)); res.append([c.delta(z), A.delta_n(z, t), dj, dj / sd, A.lag_delta(z), exact(c, p)])
        r = np.array(res, float); print(f"  {k}: full {r[:, 0].mean():+.4f} armN {r[:, 1].mean():+.4f} (sd {nn.std():.4f}) armJ {r[:, 2].mean():+.4f} z {r[:, 3].mean():+.2f} lags {r[:, 4].mean():+.4f} exact {int(r[:, 5].min())}", flush=True)


def row(name, arm, gate, detail, count, of, bar, ok): return [name, arm, gate, detail, count, of, bar, "pass" if ok else "FAIL"]


def gates_n(P, name, out):
    c, A, fl, h, tgt, ltgt = ctx(P, name); rng = nrng(f"gates:{name}:N:null"); cm = class_mean(c, A); nn = A.null_n(rng, DRAWS); par = plants(c, A, cm, tgt, fl, rng, f"gates:{name}:N")
    rows = []; K = GATE_COPIES; r = nrng(f"gates:{name}:N:plants"); acc = rem_j = ex = 0
    for i in range(K):
        p = near_swap(c, A, mk_scr(c, r), par["near"], r); z = c.z[p]; t = A.t[p]; acc += ncall(A.delta_n(z, t), nn, h) == "accounts"
        dj, cls = A.jstats(z, t); sd = float(A.j_null(z, t, cls, r, JNULL).std(ddof=1)); rem_j += jcall(dj, sd, h) == "remains"; ex += (i >= 10) or exact(c, p)
    rows += [row(name, "N", "near-plant-accounts", f"q={par['near']:.4f}", acc, K, N_NEED, acc >= N_NEED), row(name, "N", "near-plant-leaves-J-remains", "", rem_j, K, N_CROSS, rem_j >= N_CROSS), row(name, "N", "swap-near", "", int(ex == K), 1, 1, ex == K)]
    neg = ex = 0
    for i in range(K):
        p = near_swap(c, A, mk_key(c, "alt", par["alt"], r), par["natN"], r); neg += nneg(A.delta_n(c.z[p], A.t[p]), nn); ex += (i >= 10) or exact(c, p)
    rows += [row(name, "N", "natural-side-negative", f"m={par['alt']:.4f} q={par['natN']:.4f}", neg, K, N_NEED, neg >= N_NEED), row(name, "N", "swap-natural", "", int(ex == K), 1, 1, ex == K)]
    rem = ex = 0
    for i in range(K):
        p = mk_key(c, "same", par["gen"], r); rem += ncall(A.delta_n(c.z[p], A.t[p]), nn, h) == "remains"; ex += (i >= 10) or exact(c, p)
    rows += [row(name, "N", "generic-plant-remains", f"m={par['gen']:.4f}", rem, K, N_NEED, rem >= N_NEED), row(name, "N", "swap-generic", "", int(ex == K), 1, 1, ex == K)]
    fr = 0
    for i in range(K): p = mk_scr(c, r); fr += ncall(A.delta_n(c.z[p], A.t[p]), nn, h) == "remains"
    rows.append(row(name, "N", "scramble-false-remains", "", fr, K, N_FALSE, fr <= N_FALSE)); return rows


def jstat_copy(A, p, rng, D=JNULL):
    z = A.c.z[p]; t = A.t[p]; dj, cls = A.jstats(z, t); sd = float(A.j_null(z, t, cls, rng, D).std(ddof=1)); return dj, sd


def gates_j(P, name, out):
    c, A, fl, h, tgt, ltgt = ctx(P, name); rng = nrng(f"gates:{name}:J:null"); cm = class_mean(c, A); nn = A.null_n(rng, DRAWS); par = plants(c, A, cm, tgt, fl, rng, f"gates:{name}:J")
    rows = []; K = J_COPIES; r = nrng(f"gates:{name}:J:plants"); acc = rem_n = ex = 0
    for i in range(K):
        p = class_deal(c, cm, par["junc"], r); dj, sd = jstat_copy(A, p, r); acc += jcall(dj, sd, h) == "accounts"; rem_n += ncall(A.delta_n(c.z[p], A.t[p]), nn, h) == "remains"; ex += (i >= 10) or exact(c, p)
    rows += [row(name, "J", "junction-plant-accounts", f"m={par['junc']:.4f}", acc, K, J_NEED, acc >= J_NEED), row(name, "J", "junction-plant-leaves-N-remains", "", rem_n, K, J_CROSS, rem_n >= J_CROSS), row(name, "J", "swap-junction", "", int(ex == K), 1, 1, ex == K)]
    neg = ex = 0
    for i in range(K):
        p = mk_natj(c, A, cm, par["natJ"], r); dj, sd = jstat_copy(A, p, r); neg += jneg(dj, sd); ex += (i >= 10) or exact(c, p)
    rows += [row(name, "J", "natural-side-negative", f"m1={NATJ_M1} m={par['natJ']:.4f}", neg, K, J_NEED, neg >= J_NEED), row(name, "J", "swap-natural", "", int(ex == K), 1, 1, ex == K)]
    rem = ex = 0
    for i in range(K):
        p = mk_key(c, "same", par["gen"], r); dj, sd = jstat_copy(A, p, r); rem += jcall(dj, sd, h) == "remains"; ex += (i >= 10) or exact(c, p)
    rows += [row(name, "J", "generic-plant-remains", f"m={par['gen']:.4f}", rem, K, J_NEED, rem >= J_NEED), row(name, "J", "swap-generic", "", int(ex == K), 1, 1, ex == K)]
    fr = 0; zs = []
    for i in range(K):
        p = mk_scr(c, r); dj, sd = jstat_copy(A, p, r); fr += jcall(dj, sd, h) == "remains"
        if i < 3:
            z = c.z[p]; t = A.t[p]; _, cls = A.jstats(z, t); v = A.j_null(z, t, cls, r, JNULL); zs.append(float(v.mean() / (v.std(ddof=1) / np.sqrt(JNULL))))
    rows += [row(name, "J", "scramble-false-remains", "", fr, K, J_FALSE, fr <= J_FALSE), row(name, "J", "analytic-expectation-check", "max |z| of 3 scrambles, 200 draws", f"{max(abs(x) for x in zs):.2f}", "", J_Z, max(abs(x) for x in zs) <= J_Z)]
    return rows


def gates_l(P, name, out):
    c, A, fl, h, tgt, ltgt = ctx(P, name); rng = nrng(f"gates:{name}:L:null"); raw = A.lag_null(rng, DRAWS); nls = A.pooled_null(raw); seeds = nrange(f"gates:{name}:L:cal", CAL_COPIES)
    def win(W, m, r): return perm_from_key(c, ma_key(c, W, m, r))
    m6 = bisect(lambda m: float(np.mean([A.lag_delta(c.z[win(6, m, np.random.default_rng(s))]) for s in seeds])), 0, 1, ltgt, 20, True)
    m2 = bisect(lambda m: mean_full(c, lambda r: win(2, m, r), seeds), 0, 1, fl, 20, True)
    rows = []; K = GATE_COPIES; r = nrng(f"gates:{name}:L:plants"); hit = ex = 0
    for i in range(K):
        p = win(6, m6, r); hit += lcall(A.lag_delta(c.z[p]), nls) == "reaches"; ex += (i >= 10) or exact(c, p)
    rows += [row(name, "L", "window-6-plant-reaches", f"m={m6:.4f} target={ltgt:.4f}", hit, K, L_NEED, hit >= L_NEED), row(name, "L", "swap-window6", "", int(ex == K), 1, 1, ex == K)]
    hit = ex = 0
    for i in range(K):
        p = win(2, m2, r); z = c.z[p]; hi = float(np.quantile(A.lag_boot(r, z, GBOOT), .975)); hit += lcall(A.lag_delta(z), nls, hi) == "confined"; ex += (i >= 10) or exact(c, p)
    rows += [row(name, "L", "window-2-plant-confined", f"m={m2:.4f} lag-1 target={fl:.4f}", hit, K, L_CONF, hit >= L_CONF), row(name, "L", "swap-window2", "", int(ex == K), 1, 1, ex == K)]
    fr = 0
    for i in range(K): p = mk_scr(c, r); fr += lcall(A.lag_delta(c.z[p]), nls) == "reaches"
    rows.append(row(name, "L", "scramble-false-reaches", "", fr, K, L_FALSE, fr <= L_FALSE)); ref = 0
    for i in range(REF_COPIES):
        p = mk_scr(c, r); z = c.z[p]; hi = float(np.quantile(A.lag_boot(r, z, GBOOT), .975)); ref += lcall(A.lag_delta(z), nls, hi) == "confined"
    rows.append(row(name, "L", "confined-reachable", "", ref, REF_COPIES, L_REF, ref >= L_REF)); return rows


def cmd_gates(P, out, arg):
    k, arm = arg.split(":"); name = sorted(cells(P))[int(k)]; rows = {"N": gates_n, "J": gates_j, "L": gates_l}[arm](P, name, out)
    with (out / f"gates_{name}_{arm}.csv").open("w", newline="") as f: csv.writer(f).writerows(rows)
    for r in rows: print(",".join(map(str, r)), flush=True)


def merge_gates(out):
    rows = [r for p in sorted(out.glob("gates_*-*_*.csv")) for r in csv.reader(open(p))]
    with (out / "gates.csv").open("w", newline="") as f: w = csv.writer(f); w.writerow(["cell", "arm", "gate", "detail", "count", "of", "bar", "result"]); w.writerows(rows)
    bad = [r for r in rows if r[-1] != "pass"]; print(len(rows), "gate rows,", len(bad), "not pass"); [print(r) for r in bad]


def cmd_controls(arg, DL, out):
    k, n = map(int, arg.split("/")); h = hbar(); items = sorted(B.stretch_list(DL), key=lambda t: (t[0], t[1], t[2])); rows = []
    for j, (lang, size, i, ws, st) in enumerate(items):
        if j % n != k: continue
        c = T.Cell(T.pagify(T.bible_lines(ws, st))); A = mk_arm(c, True); lab = f"{lang}-{size}-{i}"; rng = nrng(f"ctl:{lab}")
        nn = A.null_n(rng, CTRL_D); dn = A.delta_n(c.z, A.t); dj, cls = A.jstats(c.z, A.t); vj = np.sort(A.j_null(c.z, A.t, cls, rng, CTRL_D)); raw = A.lag_null(rng, CTRL_D); ln = A.pooled_null(raw); d25 = A.lag_delta(c.z)
        fn = fj = fl = 0
        for _ in range(NSCR):
            p = mk_scr(c, rng); z = c.z[p]; t = A.t[p]; fn += ncall(A.delta_n(z, t), nn, h) == "remains"; d, sd = jstat_copy(A, p, rng); fj += jcall(d, sd, h) == "remains"; fl += lcall(A.lag_delta(z), ln) == "reaches"
        rows.append([lang, size, i, f"{dn:.4f}", int(nneg(dn, nn)), f"{dj:.4f}", int(nneg(dj, vj)), f"{d25:.4f}", fn, fj, fl, f"{nn.std():.5f}", f"{vj.std():.5f}"]); print(",".join(map(str, rows[-1])), flush=True)
    with (OUTDIR / f"controls_part{k}of{n}.csv").open("w", newline="") as f: csv.writer(f).writerows(rows)


def merge_controls(out):
    rows = [r for p in sorted(out.glob("controls_part*of*.csv")) for r in csv.reader(open(p))]
    with (out / "controls_stretches.csv").open("w", newline="") as f: w = csv.writer(f); w.writerow(["lang", "size", "stretch", "dN", "N_natural_negative", "dJ", "J_natural_negative", "d25", "N_false_remains", "J_false_remains", "L_false_reaches", "N_sd", "J_sd"]); w.writerows(rows)
    cn = sum(int(r[4]) for r in rows); cj = sum(int(r[6]) for r in rows); fn = sum(int(r[8]) for r in rows); fj = sum(int(r[9]) for r in rows); fl = sum(int(r[10]) for r in rows); u = len(rows) * NSCR
    ck = [["arm-N-natural-negative", len(rows), cn, C_N, "pass" if cn >= C_N else "FAIL"], ["arm-J-natural-negative", len(rows), cj, C_J, "pass" if cj >= C_J else "FAIL"],
          ["arm-N-shuffled-false-remains", u, fn, C_FALSE, "pass" if fn <= C_FALSE else "FAIL"], ["arm-J-shuffled-false-remains", u, fj, C_FALSE, "pass" if fj <= C_FALSE else "FAIL"],
          ["arm-L-shuffled-false-reaches", u, fl, C_FALSE, "pass" if fl <= C_FALSE else "FAIL"]]
    for name, col in (("bible-median-dN", 3), ("bible-median-dJ", 5), ("bible-median-d25", 7)): ck.append([name, len(rows), f"{float(np.median([float(r[col]) for r in rows])):.4f}", "", "info"])
    with (out / "controls.csv").open("w", newline="") as f: w = csv.writer(f); w.writerow(["control", "units", "calls", "bar", "result"]); w.writerows(ck)
    for r in ck: print(",".join(map(str, r)))


def cmd_det(out, other, names):
    rows = [["check", "files", "result"]]
    for nm in names: same = (out / nm).read_bytes() == (Path(other) / nm).read_bytes(); rows.append([f"{nm} under python -I with random hash seed", nm, "pass" if same else "FAIL"])
    with (out / "determinism.csv").open("w", newline="") as f: csv.writer(f).writerows(rows)
    for r in rows: print(",".join(r))


def arms_obs(c, A, rng, D, near_joint=False):
    """Observed order: arm N, arm J, pooled lags 2-5 and the lags singly, with empirical nulls of D draws."""
    out = {}; nn = A.null_n(rng, D); dn = A.delta_n(c.z, A.t); out["N"] = (dn, (1 + D - np.searchsorted(nn, dn, "left")) / (1 + D), (1 + np.searchsorted(nn, dn, "right")) / (1 + D))
    dj, cls = A.jstats(c.z, A.t); vj = np.sort(A.j_null(c.z, A.t, cls, rng, D)); out["J"] = (dj, (1 + D - np.searchsorted(vj, dj, "left")) / (1 + D), (1 + np.searchsorted(vj, dj, "right")) / (1 + D))
    raw = A.lag_null(rng, D); ln = A.pooled_null(raw); dl = A.lag_delta(c.z); out["L"] = (dl, (1 + D - np.searchsorted(ln, dl, "left")) / (1 + D), (1 + np.searchsorted(ln, dl, "right")) / (1 + D))
    for k in range(2, 6):
        nk = np.sort((raw[:, k - 1] - A.lagE[k]) / (A.lagN[k] * c.s2)); d = A.lag_delta(c.z, (k,)); out[f"lag{k}"] = (d, (1 + D - np.searchsorted(nk, d, "left")) / (1 + D), (1 + np.searchsorted(nk, d, "right")) / (1 + D))
    if near_joint:
        o, kept = A.j_null(c.z, A.t, cls, rng, D, near=True); a = A.a; keep = ~A.isnear(A.t[a], A.t[a + 1]); x = float((c.z[a] * c.z[a + 1] * keep).sum()); den = float(kept.mean()) * c.s2
        nj = np.sort((o - o.mean()) / den); d = (x - o.mean()) / den; out["NJ"] = (d, (1 + D - np.searchsorted(nj, d, "left")) / (1 + D), (1 + np.searchsorted(nj, d, "right")) / (1 + D))
    return out, nn, vj, ln


def cmd_score(P, out, repo, DL):
    if (out / "plan.sha256").read_text().split()[0] != hashlib.sha256((out / "plan.md").read_bytes()).hexdigest(): sys.exit("plan changed")
    for f in ("gates.csv", "controls.csv", "determinism.csv"):
        if not (out / f).exists(): sys.exit(f"missing {f}")
    bad = [r for f in ("gates.csv", "controls.csv", "determinism.csv") for r in csv.DictReader(open(out / f)) if r["result"] not in ("pass", "info")]
    armfail = {}
    for r in bad: armfail.setdefault(r.get("arm") or ("N" if "arm-N" in r.get("control", "") else "J" if "arm-J" in r.get("control", "") else "L" if "arm-L" in r.get("control", "") else "all"), []).append(r)
    if "all" in armfail: sys.exit(f"determinism or shared control failed, no arm statistic computed: {armfail['all']}")
    fl = filed(); rows = [["cell", "arm", "tokens", "pairs", "delta", "p_pos", "p_neg", "upper_97.5", "bar", "call"]]; calls = {a: [] for a in "NJL"}
    for name, c in cells(P).items():
        A = mk_arm(c); h = fl[name] / 2; rng = nrng(f"score:{name}"); o, nn, vj, ln = arms_obs(c, A, rng, DRAWS)
        for arm in "NJ":
            if arm in armfail: rows.append([name, arm, c.n, "", "", "", "", "", f"{h:.4f}", "control-failed"]); calls[arm].append("control-failed"); continue
            d, pp, pn = o[arm]; call = "accounts" if d <= h and pp > PS else "remains" if d > h and pp <= PS else "undecided"; calls[arm].append(call)
            rows.append([name, arm, c.n, int(A.lagN[1]), f"{d:.4f}", f"{pp:.5f}", f"{pn:.5f}", "", f"{h:.4f}", call])
        if "L" in armfail: rows.append([name, "L", c.n, "", "", "", "", "", f"{LBAR:.4f}", "control-failed"]); calls["L"].append("control-failed"); continue
        d, pp, pn = o["L"]; hi = float(np.quantile(A.lag_boot(rng, c.z, BOOT), .975)); call = lcall(d, ln, hi); calls["L"].append(call)
        rows.append([name, "L", c.n, int(sum(A.lagN[2:])), f"{d:.4f}", f"{pp:.5f}", f"{pn:.5f}", f"{hi:.4f}", f"{LBAR:.4f}", call])
    def verdict(v, yes, no): return "control-failed" if "control-failed" in v else "supported" if all(x == yes for x in v) else "refuted" if all(x == no for x in v) else "undecided"
    rows.append(["V1", "", "", "", "", "", "", "", "", verdict(calls["N"], "accounts", "remains") + " (near relatives account for the reversal)"])
    rows.append(["V2", "", "", "", "", "", "", "", "", verdict(calls["J"], "accounts", "remains") + " (the junction accounts for the reversal)"])
    rows.append(["V3", "", "", "", "", "", "", "", "", verdict(calls["L"], "reaches", "confined") + " (the link reaches beyond neighbors)"])
    with (out / "scores.csv").open("w", newline="") as f: csv.writer(f).writerows(rows)
    for r in rows: print(",".join(map(str, r)), flush=True)
    be = [["variant", "text", "delta", "p_pos", "p_neg"]]
    for name, c in cells(P).items():
        A = mk_arm(c); rng = nrng(f"beside:{name}"); o, *_ = arms_obs(c, A, rng, DRAWS, near_joint=True)
        for key in ("lag2", "lag3", "lag4", "lag5", "NJ"): be.append(["lag " + key[3:] if key.startswith("lag") else "arm N and J together", name] + [f"{o[key][0]:.4f}", f"{o[key][1]:.5f}", f"{o[key][2]:.5f}"])
    texts = [(f"timm-{k:02d}", [l for l in t if l]) for k, t in enumerate(B.timm())] + [("naibbe", [l for l in B.naibbe(repo) if l])]
    for name, lines in texts:
        c = T.Cell(T.pagify(lines)); A = mk_arm(c); rng = nrng(f"beside:{name}"); o, *_ = arms_obs(c, A, rng, CTRL_D)
        for arm, lab in (("N", "arm N"), ("J", "arm J"), ("L", "arm L lags 2-5")): be.append([lab, name] + [f"{o[arm][0]:.4f}", f"{o[arm][1]:.5f}", f"{o[arm][2]:.5f}"])
    with (out / "beside.csv").open("w", newline="") as f: csv.writer(f).writerows(be)
    for r in be: print(",".join(r), flush=True)


if __name__ == "__main__":
    repo, DL, out, step = sys.argv[1:5]; out = OUTDIR = Path(out); out.mkdir(parents=True, exist_ok=True)
    if step == "controls": cmd_controls(sys.argv[5], DL, out); sys.exit()
    if step == "merge": merge_gates(out); merge_controls(out); sys.exit()
    if step == "det": cmd_det(out, sys.argv[5], sys.argv[6:]); sys.exit()
    P = T.load(repo)
    if step == "reader": cmd_reader(P, out)
    elif step == "nullsd": cmd_nullsd(P, out)
    elif step == "dry": cmd_dry(P, out, sys.argv[5])
    elif step == "gates": cmd_gates(P, out, sys.argv[5])
    elif step == "score": cmd_score(P, out, repo, DL)

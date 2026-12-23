"""T976: do edge-glyph junctions alone give T951's unrestricted likeness? Plan: results/t976/plan.md.
Usage: t976_run.py DL OUTDIR STEP
STEP: gate | score | beside. score computes no plant N unless every gate row passed."""
import csv, hashlib, itertools, math, random, sys
from collections import Counter
from pathlib import Path

import numba
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t951_run as T

READINGS = ("ZL3b", "IT2a")
SWEEPS, ROUNDS, AVG, NPLANT, NTRUTH, NSUB = 30, 30, 4, 999, 20, 99
MI_TOL, SHARE_TOL, FALSE_MAX, POWER_NEED, ADD, FREQ = .05, .01, 2, 16, .007, 5


def seed(label): return random.Random(f"976:{label}").getrandbits(32)


@numba.njit
def draw(order, starts, sizes, L, R, cell, lw, A, B, C, D, f1, l1, near, typ, lnear, cls, G, sweeps, sd):
    """Shuffle each line, then Metropolis word swaps. order[position] = token."""
    np.random.seed(sd)

    def pair(x, y):
        return lw[cell[L[x], R[y]]] + lnear * near[typ[x], typ[y]] + G[cls[x], cls[y]]

    for s in range(len(sizes)):
        a, n = starts[s], sizes[s]
        for i in range(n): order[a + i] = a + i
        if n < 2: continue
        for i in range(n - 1, 0, -1):
            j = np.random.randint(0, i + 1)
            order[a + i], order[a + j] = order[a + j], order[a + i]
        for _ in range(sweeps * n):
            i = np.random.randint(0, n); j = np.random.randint(0, n - 1)
            if j >= i: j += 1
            lo, hi = min(i, j), max(i, j)
            e = np.zeros(2)
            for side in range(2):
                for t, k in enumerate((lo, lo + 1, hi, hi + 1)):
                    if 1 <= k < n and not (t == 2 and hi == lo + 1):
                        e[side] += pair(order[a + k - 1], order[a + k])
                if lo == 0: e[side] += A[f1[order[a]]] + B[l1[order[a]]]
                if hi == n - 1: e[side] += C[f1[order[a + n - 1]]] + D[l1[order[a + n - 1]]]
                order[a + i], order[a + j] = order[a + j], order[a + i]
            if e[1] >= e[0] or np.random.random() < np.exp(e[1] - e[0]):
                order[a + i], order[a + j] = order[a + j], order[a + i]
    return order


class Text:
    def __init__(self, lines):
        ws = [w for l in lines for w in l]; n = self.n = len(ws)
        self.sizes = np.array([len(l) for l in lines]); self.starts = np.concatenate([[0], np.cumsum(self.sizes)[:-1]])
        self.lid = np.repeat(np.arange(len(lines)), self.sizes)
        at = np.arange(n) - self.starts[self.lid]; ln = self.sizes[self.lid]
        self.key = np.minimum(at, 5) * 4 + np.minimum(ln - 1 - at, 3)
        vocab = [w for w, _ in Counter(ws).most_common()]; ix = {w: i for i, w in enumerate(vocab)}
        self.typ = np.array([ix[w] for w in ws])
        self.u = [tuple(T.units(w)) for w in vocab]
        units = {g: i for i, g in enumerate(sorted({g for u in self.u for g in u}))}; self.nu = len(units)
        self.first = np.array([units[u[0]] for u in self.u]); self.last = np.array([units[u[-1]] for u in self.u])
        self.f1, self.l1 = self.first[self.typ], self.last[self.typ]
        self.k = min(T.K, len(vocab))
        self.t = np.minimum(self.typ, self.k); self.f = np.minimum(self.t, T.F)
        long = self.sizes >= 2
        self.heads, self.tails = self.starts[long], (self.starts + self.sizes - 1)[long]
        self.within = np.flatnonzero(self.lid[1:] == self.lid[:-1])

    def stat(self, order):
        k, C = self.k, T.F + 1
        t, f = self.t[order], self.f[order]
        left = self.within; right = left + 1

        def resid(a, c, p):
            m = a < k; a, c, p = a[m], c[m], p[m]
            M = np.bincount(a * C + c, minlength=k * C).reshape(k, C).astype(float)
            Q = np.bincount(p * C + c, minlength=24 * C).reshape(24, C).astype(float); Q /= Q.sum(1, keepdims=True) + 1e-12
            E = np.bincount(a * 24 + p, minlength=k * 24).reshape(k, 24) @ Q
            X = (M - E) / np.sqrt(E + .5)
            X = X / (np.linalg.norm(X, axis=1, keepdims=True) + 1e-12); return X @ X.T

        SL = resid(t[right], f[left], self.key[right]); SR = resid(t[left], f[right], self.key[left])
        el = ~np.eye(k, dtype=bool)

        def near(A, D):
            j = np.argsort(-np.where(el, A, -9.), axis=1, kind="stable")[:, :T.NEAR]
            return np.mean(np.take_along_axis(D, j, 1).mean(1) - (D * el).sum(1) / el.sum(1))

        return (near(SL, SR) + near(SR, SL)) / 2

    def pairs(self, order): return order[self.within], order[self.within + 1]

    def mi(self, order):
        x, y = self.pairs(order)
        J = np.bincount(self.l1[x] * self.nu + self.f1[y], minlength=self.nu ** 2).reshape(self.nu, self.nu) / len(x)
        P = np.outer(J.sum(1), J.sum(0)); m = J > 0
        return (J[m] * np.log2(J[m] / P[m])).sum()

    def mi_shuffle(self, label):
        rng = np.random.default_rng(seed(label))
        return np.mean([self.mi(np.lexsort((rng.random(self.n), self.lid))) for _ in range(200)])

    def shares(self, order):
        return np.concatenate([np.bincount(v[order[at]], minlength=self.nu) / len(at)
                               for at in (self.heads, self.tails) for v in (self.f1, self.l1)])


def near_matrix(text):
    V = len(text.u); ix = {u: i for i, u in enumerate(text.u)}
    near = np.eye(V, dtype=np.uint8); holes = {}
    for i, u in enumerate(text.u):
        for p in range(len(u)):
            d = u[:p] + u[p + 1:]
            if d in ix: near[i, ix[d]] = near[ix[d], i] = 1
            holes.setdefault((p, d), []).append(i)
    for group in holes.values():
        for i, j in itertools.combinations(group, 2): near[i, j] = near[j, i] = 1
    return near


class Model:
    """Which log weight each adjacent pair takes, plus line-edge weights, fitted to one order."""
    def __init__(self, text, obs_order, kind="one", near=None):
        self.x = x = text; nu = x.nu
        self.near = np.zeros((1, 1), np.uint8) if near is None else near
        self.ntyp = np.zeros(x.n, np.int64) if near is None else x.typ
        self.use_near = near is not None
        if kind == "one":
            self.L, self.R = x.l1, x.f1
            self.cell = np.arange(nu * nu).reshape(nu, nu)
        else:
            left, right = {}, {}
            tl = np.array([left.setdefault(u[-2:], len(left)) for u in x.u])
            tr = np.array([right.setdefault(u[:2], len(right)) for u in x.u])
            self.L, self.R = tl[x.typ], tr[x.typ]
            a, b = x.pairs(obs_order)
            seen = np.zeros((len(left), len(right))); np.add.at(seen, (self.L[a], self.R[b]), 1)
            fl = np.zeros(len(left), int); fr = np.zeros(len(right), int)
            fl[self.L] = x.l1; fr[self.R] = x.f1
            self.cell = fl[:, None] * nu + fr[None, :]
            often = seen >= FREQ
            self.cell[often] = nu * nu + np.arange(often.sum())
        self.ncell = int(self.cell.max()) + 1
        self.cls, self.G = np.zeros(x.n, np.int64), np.zeros((1, 1))

    def counts(self, order):
        x = self.x; a, b = x.pairs(order)
        out = [np.bincount(self.cell[self.L[a], self.R[b]], minlength=self.ncell).astype(float)]
        for at in (x.heads, x.tails):
            for v in (x.f1, x.l1): out.append(np.bincount(v[order[at]], minlength=x.nu).astype(float))
        out.append(np.array([self.near[self.ntyp[a], self.ntyp[b]].sum()], float))
        return out

    def expected(self):
        """Exact counts expected under a uniform shuffle of each line."""
        x = self.x
        out = [np.zeros(self.ncell)] + [np.zeros(x.nu) for _ in range(4)] + [np.zeros(1)]
        for s, n in zip(x.starts, x.sizes):
            if n < 2: continue
            i = np.arange(s, s + n); a, b = np.repeat(i, n), np.tile(i, n); m = a != b; a, b = a[m], b[m]
            np.add.at(out[0], self.cell[self.L[a], self.R[b]], 1 / n)
            for slot, v in zip((1, 2, 3, 4), (x.f1, x.l1, x.f1, x.l1)): np.add.at(out[slot], v[i], 1 / n)
            out[5][0] += self.near[self.ntyp[a], self.ntyp[b]].sum() / n
        return out

    def draw(self, label, sweeps=SWEEPS):
        x = self.x; w = self.w
        return draw(np.zeros(x.n, np.int64), x.starts, x.sizes, self.L, self.R, self.cell, w[0], w[1], w[2], w[3], w[4],
                    x.f1, x.l1, self.near, self.ntyp, float(w[5][0]) if self.use_near else 0.0, self.cls, self.G,
                    sweeps, seed(label))

    def fit(self, obs_order, tag):
        obs = self.counts(obs_order)
        self.w = [np.log((o + .5) / (e + .5)) for o, e in zip(obs, self.expected())]
        for r in range(ROUNDS):
            drawn = [np.mean(c, 0) for c in zip(*(self.counts(self.draw(f"fit:{tag}:{r}:{i}")) for i in range(AVG)))]
            self.w = [w + np.log((o + .5) / (d + .5)) for w, o, d in zip(self.w, obs, drawn)]
        return self

    def plant_N(self, tag, n):
        return np.array([self.x.stat(self.draw(f"plant:{tag}:{i}")) for i in range(n)])


def check_sampler():
    """One line of four words: draw frequencies against the exact distribution."""
    rng = np.random.default_rng(seed("check"))
    L = R = f = np.arange(4); cell = np.arange(16).reshape(4, 4)
    lw = rng.normal(0, .7, 16); A, B, C, D = rng.normal(0, .5, (4, 4))
    perms = list(itertools.permutations(range(4)))
    p = np.array([math.exp(sum(lw[cell[a, b]] for a, b in zip(q, q[1:])) + A[q[0]] + B[q[0]] + C[q[3]] + D[q[3]]) for q in perms])
    p /= p.sum(); got = Counter(); n = 40000
    for i in range(n):
        o = draw(np.zeros(4, np.int64), np.array([0]), np.array([4]), L, R, cell, lw, A, B, C, D, f, f,
                 np.zeros((1, 1), np.uint8), np.zeros(4, np.int64), 0.0, np.zeros(4, np.int64), np.zeros((1, 1)), SWEEPS, i)
        got[tuple(o)] += 1
    tv = sum(abs(got[q] / n - v) for q, v in zip(perms, p)) / 2
    assert tv < .02, tv
    print(f"sampler check: total variation {tv:.4f}")


def write(path, rows):
    with open(path, "w", newline="") as fh:
        w = csv.DictWriter(fh, rows[0].keys(), lineterminator="\n"); w.writeheader(); w.writerows(rows)


def load(dl, reading):
    x = Text(T.voynich(dl, reading, "B"))
    return x, np.arange(x.n)


def with_classes(model, i, reading):
    x = model.x; rng = random.Random(f"976:classes:{reading}:{i}")
    lab = x.first * 3 + np.array([rng.randrange(3) for _ in x.u])
    table = np.array([rng.gauss(0, 1) for _ in range((3 * x.nu) ** 2)]).reshape(3 * x.nu, 3 * x.nu)
    return lab[x.typ], table


def truth_rows(x, order, tag):
    N = x.stat(order)
    plants = Model(x, order).fit(order, tag).plant_N(tag, NSUB)
    reach = int((plants >= N).sum())
    return N, {"N": f"{N:.5f}", "plant_median": f"{np.median(plants):.5f}", "plant_max": f"{plants.max():.5f}",
               "reach": reach, "flagged": int(reach == 0)}


def gate(dl, out):
    check_sampler()
    with open(HERE.parent / "results/t951/explore.csv") as fh:
        known = {r["reading"]: r["N"] for r in csv.DictReader(fh) if r["row"] == "manuscript"}
    rows, summary = [], []
    for reading in READINGS:
        x, ms = load(dl, reading)
        assert f"{x.stat(ms):.5f}" == known[reading]
        model = Model(x, ms).fit(ms, f"ms:{reading}")
        base = x.mi_shuffle(f"mi:{reading}"); target = x.mi(ms) - base; share = x.shares(ms)
        mis, shares, mis60 = [], 0, []
        for i in range(NPLANT):
            o = model.draw(f"plant:{reading}:{i}"); mis.append(x.mi(o)); shares = shares + x.shares(o)
            mis60.append(x.mi(model.draw(f"plant:{reading}:{i}", 2 * SWEEPS)))
        e30, e60 = np.mean(mis) - base, np.mean(mis60) - base
        gap = np.abs(shares / NPLANT - share).max()
        def add(name, value, needs, ok):
            summary.append({"gate": name, "reading": reading, "value": value, "needs": needs, "pass": int(ok)})
            print(*summary[-1].values(), flush=True)
        add("fit-mi", f"{e30 / target:.4f}", "1 +- .05", abs(e30 / target - 1) <= MI_TOL)
        add("fit-share", f"{gap:.4f}", "<= .01", gap <= SHARE_TOL)
        add("fit-sweeps", f"{e60 / e30:.4f}", "1 +- .05", abs(e60 / e30 - 1) <= MI_TOL)

        base_N, flags = [], 0
        for i in range(NTRUTH):
            N, row = truth_rows(x, model.draw(f"truth:{reading}:{i}"), f"false:{reading}:{i}")
            base_N.append(N); flags += row["flagged"]
            rows.append({"truth": "junction", "reading": reading, "i": i, "g": "0.0", **row})
        add("false-alarm", flags, "<= 2", flags <= FALSE_MAX)

        for step in range(1, 61):
            g = step / 10; orders = []
            for i in range(NTRUTH):
                model.cls, table = with_classes(model, i, reading); model.G = g * table
                orders.append(model.draw(f"truth:{reading}:{i}"))
            added = np.mean([x.stat(o) for o in orders]) - np.mean(base_N)
            if added >= ADD: break
        model.cls, model.G = np.zeros(x.n, np.int64), np.zeros((1, 1))
        flags = 0
        for i, o in enumerate(orders):
            _, row = truth_rows(x, o, f"power:{reading}:{i}"); flags += row["flagged"]
            rows.append({"truth": "classes", "reading": reading, "i": i, "g": f"{g:.1f}", **row})
        add("power-added", f"{added:.5f}", f">= .007 (g {g:.1f})", added >= ADD)
        add("power", flags, ">= 16", flags >= POWER_NEED)
    write(out / "gate.csv", rows); write(out / "gate_summary.csv", summary)


def score_model(x, ms, model, tag):
    N = x.stat(ms); plants = model.plant_N(tag, NPLANT)
    reach = int((plants >= N).sum())
    return plants, {"N": f"{N:.5f}", "plant_median": f"{np.median(plants):.5f}", "plant_q99": f"{np.quantile(plants, .99):.5f}",
                    "plant_max": f"{plants.max():.5f}", "reach": reach, "p": f"{(1 + reach) / (1 + NPLANT):.3f}"}


def score(dl, out):
    with open(out / "gate_summary.csv") as fh: gates = list(csv.DictReader(fh))
    assert len(gates) == 12
    if not all(g["pass"] == "1" for g in gates): verdict = "control-failed"
    else:
        rows, plants = [], []
        for reading in READINGS:
            x, ms = load(dl, reading)
            values, row = score_model(x, ms, Model(x, ms).fit(ms, f"ms:{reading}"), reading)
            rows.append({"reading": reading, **row})
            plants += [{"reading": reading, "i": i, "N": f"{v:.5f}"} for i, v in enumerate(values)]
        write(out / "results.csv", rows); write(out / "plants.csv", plants)
        for r in rows: print(*r.values())
        p = [float(r["p"]) for r in rows]
        verdict = "supported" if min(p) >= .05 else "refuted" if max(p) <= .01 else "undecided"
    (out / "verdict.txt").write_text(verdict + "\n"); print(verdict)


def beside(dl, out):
    rows = []
    for reading in READINGS:
        x, ms = load(dl, reading)
        near = near_matrix(x); base = x.mi_shuffle(f"mi:{reading}")
        def near_pairs(order):
            a, b = x.pairs(order); return near[x.typ[a], x.typ[b]].sum()
        for name, kw in (("two-unit", {"kind": "two"}), ("near-copy", {"near": near})):
            model = Model(x, ms, **kw).fit(ms, f"{name}:{reading}")
            _, row = score_model(x, ms, model, f"{name}:{reading}")
            orders = [model.draw(f"plant:{name}:{reading}:{i}") for i in range(NSUB)]
            rows.append({"arm": name, "reading": reading, **row,
                         "mi_ratio": f"{(np.mean([x.mi(o) for o in orders]) - base) / (x.mi(ms) - base):.4f}",
                         "near_ms": int(near_pairs(ms)), "near_plants": f"{np.mean([near_pairs(o) for o in orders]):.1f}"})
            print(*rows[-1].values(), flush=True)
    write(out / "beside.csv", rows)


def main():
    dl, out, step = sys.argv[1], Path(sys.argv[2]), sys.argv[3]
    assert hashlib.sha256((out / "plan.md").read_bytes()).hexdigest() == (out / "plan.sha256").read_text().strip()
    {"gate": gate, "score": score, "beside": beside}[step](dl, out)


if __name__ == "__main__": main()

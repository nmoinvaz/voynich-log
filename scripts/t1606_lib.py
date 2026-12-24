"""T1606: page counts of the vowel after ch/sh, and one- and two-state beta-binomial fits.

The rules are in results/t1606/plan.md. Run as a script for the self-test.
"""
import hashlib, json, math, random, re, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t442_ivtff as V  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
FILES = {"ZL3b": "bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc",
         "GC2a": "b09570cb6c993bc2d87134d115e60a978650a8a6495483ddbb1f6005a586096f"}
VOWEL = re.compile(r"(?:ch|sh)(o|e)")
MIN_N, MIN_PAGES, SEED = 20, 15, 1606
MU_LO, MU_HI, RHO_LO, RHO_HI = 0.001, 0.999, 0.0001, 0.99
TOL, ROUNDS = 1e-7, 2000


def logit(p): return math.log(p / (1 - p))
def expit(x): return 1 / (1 + math.exp(-x))


BOUNDS = ((logit(MU_LO), logit(MU_HI)), (logit(RHO_LO), logit(RHO_HI)))


def load(dl, name):
    """Eligible pages of one file in file order: dicts with page, k, n and the header fields."""
    path = Path(dl) / "ivtff" / f"{name}-n.txt"
    if hashlib.sha256(path.read_bytes()).hexdigest() != FILES[name]:
        raise SystemExit(f"{name}: unexpected SHA-256")
    table = json.loads((ROOT / "results/t442/t442b_tables.json").read_text())["GC"] if name == "GC2a" else None
    meta, loci = V.read(path)
    counts = {}
    for l in loci:
        if l["ltype"][0] not in "PL": continue
        c = counts.setdefault(l["page"], [0, 0])
        for t in l["toks"]:
            word = V.eva_word(t, table) if table else "".join(t)
            for v in VOWEL.findall(word):
                c[0] += v == "o"; c[1] += 1
    return [dict(page=p, k=k, n=n, **{f: meta[p].get(f) for f in "LHIQ"}) for p, (k, n) in counts.items() if n >= MIN_N]


def group(data):
    """Distinct (k, n) pairs with their page counts, in first-seen order, and each page's index."""
    index, pairs, mult, where = {}, [], [], []
    for d in data:
        if d not in index: index[d] = len(pairs); pairs.append(d); mult.append(0)
        mult[index[d]] += 1; where.append(index[d])
    return pairs, mult, where


def logpmf(pairs, mu, rho):
    a, b = mu * (1 - rho) / rho, (1 - mu) * (1 - rho) / rho
    lg = math.lgamma
    base = lg(a + b) - lg(a) - lg(b)
    return [lg(n + 1) - lg(k + 1) - lg(n - k + 1) + lg(k + a) + lg(n - k + b) - lg(n + a + b) + base for k, n in pairs]


def q_value(pairs, w, x, y):
    return sum(wi * v for wi, v in zip(w, logpmf(pairs, expit(x), expit(y))))


def newton(pairs, w, x, h=1e-3):
    """One damped Newton step up the weighted log likelihood in (logit mu, logit rho)."""
    f = lambda a, b: q_value(pairs, w, a, b)
    f0 = f(*x)
    fp = [f(x[0] + h, x[1]), f(x[0], x[1] + h)]
    fm = [f(x[0] - h, x[1]), f(x[0], x[1] - h)]
    g = [(fp[i] - fm[i]) / (2 * h) for i in range(2)]
    d = [(fp[i] - 2 * f0 + fm[i]) / h ** 2 for i in range(2)]
    free = [i for i in range(2)
            if not (x[i] <= BOUNDS[i][0] and g[i] <= 0) and not (x[i] >= BOUNDS[i][1] and g[i] >= 0)]
    step = [0.0, 0.0]
    for i in free: step[i] = g[i] / (abs(d[i]) + 1e-9)
    if len(free) == 2:
        c = (f(x[0] + h, x[1] + h) - fp[0] - fp[1] + f0) / h ** 2
        det = d[0] * d[1] - c * c
        if d[0] < 0 and det > 0:
            step = [-(d[1] * g[0] - c * g[1]) / det, -(d[0] * g[1] - c * g[0]) / det]
    step = [max(-2.0, min(2.0, s)) for s in step]
    for _ in range(30):
        new = [max(BOUNDS[i][0], min(BOUNDS[i][1], x[i] + step[i])) for i in range(2)]
        if new != x and f(*new) > f0: return new
        step = [s / 2 for s in step]
    return x


def starts():
    r = random.Random(SEED)
    return [dict(w=r.uniform(.2, .8), comps=[(r.uniform(.05, .95), r.uniform(.01, .3)) for _ in range(2)])
            for _ in range(20)]


STARTS = starts()


def fit_one(data):
    pairs, mult, _ = group(data)
    best = None
    for s in STARTS:
        x = [logit(s["comps"][0][0]), logit(s["comps"][0][1])]
        ll = q_value(pairs, mult, *x)
        for _ in range(ROUNDS):
            x = newton(pairs, mult, x)
            new = q_value(pairs, mult, *x)
            done, ll = new - ll < TOL, new
            if done: break
        if best is None or ll > best["ll"]: best = dict(ll=ll, mu=expit(x[0]), rho=expit(x[1]))
    best["bic"] = -2 * best["ll"] + 2 * math.log(len(data))
    return best


def mix(pairs, mult, w, xs):
    """Log likelihood of the mixture and each pair's posterior for state 0."""
    l0, l1 = (logpmf(pairs, expit(x[0]), expit(x[1])) for x in xs)
    lw0, lw1 = math.log(w), math.log1p(-w)
    ll, post = 0.0, []
    for m, a, b in zip(mult, l0, l1):
        a += lw0; b += lw1
        top = max(a, b)
        total = top + math.log(math.exp(a - top) + math.exp(b - top))
        ll += m * total; post.append(math.exp(a - total))
    return ll, post


def shared_step(pairs, weights, xs, h=1e-3):
    """Coordinate-wise Newton over (logit mu0, logit mu1, shared logit rho)."""
    def f(v): return q_value(pairs, weights[0], v[0], v[2]) + q_value(pairs, weights[1], v[1], v[2])
    v = [xs[0][0], xs[1][0], xs[0][1]]
    for i in range(3):
        lo, hi = BOUNDS[i // 2]
        at = lambda t: f(v[:i] + [t] + v[i + 1:])
        f0, fp, fm = at(v[i]), at(v[i] + h), at(v[i] - h)
        g, d = (fp - fm) / (2 * h), (fp - 2 * f0 + fm) / h ** 2
        step = max(-2.0, min(2.0, g / (abs(d) + 1e-9)))
        for _ in range(30):
            new = max(lo, min(hi, v[i] + step))
            if new != v[i] and at(new) > f0: v[i] = new; break
            step /= 2
    return [[v[0], v[2]], [v[1], v[2]]]


def fit_two(data, shared=False):
    pairs, mult, where = group(data)
    best, capped = None, 0
    for s in STARTS:
        w = s["w"]
        xs = [[logit(m), logit(r)] for m, r in s["comps"]]
        if shared: xs[1][1] = xs[0][1]
        ll, post = mix(pairs, mult, w, xs)
        for _ in range(ROUNDS):
            r0 = [m * p for m, p in zip(mult, post)]
            r1 = [m * (1 - p) for m, p in zip(mult, post)]
            w = min(1 - 1e-9, max(1e-9, sum(r0) / len(data)))
            xs = shared_step(pairs, (r0, r1), xs) if shared else [newton(pairs, r0, xs[0]), newton(pairs, r1, xs[1])]
            new, post = mix(pairs, mult, w, xs)
            if new < ll - 1e-6: raise SystemExit(f"EM went down: {ll} -> {new}")
            done, ll = new - ll < TOL, new
            if done: break
        else:
            capped += 1
        if best is None or ll > best[0]: best = (ll, w, xs, post)
    ll, w, xs, post = best
    mu, rho = [expit(x[0]) for x in xs], [expit(x[1]) for x in xs]
    post = [post[i] for i in where]
    if mu[0] > mu[1]:
        mu, rho, w, post = mu[::-1], rho[::-1], 1 - w, [1 - p for p in post]
    return dict(ll=ll, bic=-2 * ll + (4 if shared else 5) * math.log(len(data)), weight=w, mu=mu, rho=rho,
                state=[0 if p > .5 else 1 for p in post], capped_starts=capped)


def draw(r, n, mu, rho):
    return r.binomialvariate(n, r.betavariate(mu * (1 - rho) / rho, (1 - mu) * (1 - rho) / rho))


def ari(a, b):
    """Adjusted Rand index of two labelings."""
    c = lambda m: m * (m - 1) / 2
    cells, ra, rb = {}, {}, {}
    for x, y in zip(a, b):
        cells[x, y] = cells.get((x, y), 0) + 1; ra[x] = ra.get(x, 0) + 1; rb[y] = rb.get(y, 0) + 1
    i = sum(map(c, cells.values())); sa = sum(map(c, ra.values())); sb = sum(map(c, rb.values()))
    e = sa * sb / c(len(a))
    top = (sa + sb) / 2
    return 0.0 if top == e else (i - e) / (top - e)


def selftest():
    for mu, rho, n in ((.3, .1, 25), (.9, .0001, 60), (.5, .9, 7)):
        total = sum(map(math.exp, logpmf([(k, n) for k in range(n + 1)], mu, rho)))
        assert abs(total - 1) < 1e-8, total
    binom = math.log(math.comb(30, 9)) + 9 * math.log(.3) + 21 * math.log(.7)
    assert abs(logpmf([(9, 30)], .3, 1e-7)[0] - binom) < 1e-3
    assert VOWEL.findall("chocthosheeckhocphochecthhoch'oshsho") == ["o", "e", "e", "o"]
    assert ari([0, 0, 1, 1], ["a", "a", "b", "b"]) == 1.0
    r = random.Random(1)
    data = []
    for i in range(80):
        n = r.randint(20, 90)
        data.append((draw(r, n, .15 if i < 48 else .8, .03), n))
    one, two = fit_one(data), fit_two(data)
    pairs, mult, _ = group(data)
    # no compass-search move from either optimum should gain
    x = [logit(one["mu"]), logit(one["rho"])]
    y = [logit(two["weight"])] + [logit(v) for m, p in zip(two["mu"], two["rho"]) for v in (m, p)]
    full = lambda v: mix(pairs, mult, expit(v[0]), [v[1:3], v[3:5]])[0]
    for v, f, best in ((x, lambda v: q_value(pairs, mult, *v), one["ll"]), (y, full, two["ll"])):
        for i in range(len(v)):
            for d in (.02, -.02, .002, -.002):
                assert f(v[:i] + [v[i] + d] + v[i + 1:]) <= best + 1e-4, (i, d)
    assert one["bic"] - two["bic"] > 10 and abs(two["mu"][0] - .15) < .05 and abs(two["mu"][1] - .8) < .05, two
    shared = fit_two(data, shared=True)
    assert shared["rho"][0] == shared["rho"][1] and shared["ll"] <= two["ll"] + 1e-6 and shared["ll"] > two["ll"] - 3
    print("self-test passed")


if __name__ == "__main__":
    selftest()

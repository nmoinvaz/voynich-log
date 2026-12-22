"""T951: do Voynich word types form word classes? Plan: results/t951/plan.md.
Usage: t951_run.py DL REPO OUTDIR STEP
STEP: gate | score | beside. score computes no manuscript z unless every gate row passed."""
import csv, hashlib, random, sys
from collections import Counter
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t859_surprisal as B
import t865_alternation as P865
import t884_reader as R

SEED, READINGS, UNITS = 951, ("ZL3b", "IT2a"), {"eva": B.TOK, "runs": B.re.compile(r"ch|sh|e+|i+|[a-z]")}
K, F, NEAR, SHUFFLES, NSEED = 300, 80, 10, 100, 20
NAT_NEED, FALSE_MAX, CLASS_NEED, TIE, RATIO = 67, 2, 16, .12, 1.2


def prand(label): return random.Random(f"{SEED}:{label}")
def nrng(label): return np.random.default_rng(prand(label).getrandbits(64))
def units(w, tok="eva"): return UNITS[tok].findall(w) if w.isascii() else list(w)


def measure(lines, label, tok="eva", strict=True):
    """z of the two forms: Pearson residuals, and plain differences."""
    ws = [w for l in lines for w in l]; n = len(ws)
    sizes = [len(l) for l in lines]
    lid = np.repeat(np.arange(len(lines)), sizes)
    at = np.concatenate([np.arange(s) for s in sizes]); ln = np.repeat(sizes, sizes)
    key = np.minimum(at, 5) * 4 + np.minimum(ln - 1 - at, 3)
    top = [w for w, _ in Counter(ws).most_common(K)]; ix = {w: i for i, w in enumerate(top)}; k = len(top)
    t = np.array([ix.get(w, k) for w in ws]); f = np.minimum(t, F); C = F + 1
    u = [units(w, tok) for w in top]; codes = {}
    g1 = np.array([codes.setdefault(x[0], len(codes)) for x in u]); g2 = np.array([codes.setdefault(x[-1], len(codes)) for x in u])
    el = (g1[:, None] != g1[None, :]) & (g2[:, None] != g2[None, :])
    if not strict: el = ~np.eye(k, dtype=bool)
    assert el.sum(1).min() >= NEAR

    def resid(a, c, p):
        m = a < k; a, c, p = a[m], c[m], p[m]
        M = np.bincount(a * C + c, minlength=k * C).reshape(k, C).astype(float)
        Q = np.bincount(p * C + c, minlength=24 * C).reshape(24, C).astype(float); Q /= Q.sum(1, keepdims=True) + 1e-12
        E = np.bincount(a * 24 + p, minlength=k * 24).reshape(k, 24) @ Q
        return (M - E) / np.sqrt(E + .5), M - E

    def cos(X):
        X = X / (np.linalg.norm(X, axis=1, keepdims=True) + 1e-12); return X @ X.T

    def near(A, D):
        j = np.argsort(-np.where(el, A, -9.), axis=1, kind="stable")[:, :NEAR]
        return np.mean(np.take_along_axis(D, j, 1).mean(1) - (D * el).sum(1) / el.sum(1))

    def stat(order):
        x, fx = t[order], f[order]
        left = np.flatnonzero(lid[1:] == lid[:-1]); right = left + 1
        out = []
        for ml, mr in zip(resid(x[right], fx[left], key[right]), resid(x[left], fx[right], key[left])):
            SL, SR = cos(ml), cos(mr); out.append((near(SL, SR) + near(SR, SL)) / 2)
        return out

    rng = nrng(f"shuffle:{label}")
    obs = np.array(stat(np.arange(n)))
    null = np.array([stat(np.lexsort((rng.random(n), lid))) for _ in range(SHUFFLES)])
    z = (obs - null.mean(0)) / null.std(0)
    return {"N": f"{obs[0]:.5f}", "null_mean": f"{null.mean(0)[0]:.5f}", "null_sd": f"{null.std(0)[0]:.5f}",
            "z": f"{z[0]:.3f}", "z_literal": f"{z[1]:.3f}"}


def voynich(dl, reading, lang):
    pages = P865.parse((Path(dl) / f"ivtff/{reading}-n.txt").read_text(encoding="utf-8"))[0][lang]
    return [l for p in pages for l in p]


def lay(words, lengths):
    assert len(words) >= sum(lengths)
    out, a = [], 0
    for s in lengths: out.append(words[a:a + s]); a += s
    return out


def flat(lines): return [w for l in lines for w in l]
def shuffled(lines, rng): return [rng.sample(l, len(l)) for l in lines]


def greedy(lines, weight, rng):
    out = []
    for l in lines:
        rest = l[:]; new = [rest.pop()]
        while rest:
            i = rng.choices(range(len(rest)), [weight(new[-1], x) for x in rest])[0]; new.append(rest.pop(i))
        out.append(new)
    return out


def table(rng):
    T = {}
    def look(k):
        if k not in T: T[k] = rng.gauss(0, 1)
        return T[k]
    return look


def gallows(w): return "p" if ("p" in w or "f" in w) else "t" if "t" in w else "k" if "k" in w else ""


def lencorr(lines):
    a = [(len(units(x)), len(units(y))) for l in lines for x, y in zip(l, l[1:])]
    return np.corrcoef(*np.array(a).T)[0, 1]


def galshare(lines):
    a = [gallows(x) == gallows(y) for l in lines for x, y in zip(l, l[1:]) if gallows(x) and gallows(y)]
    return sum(a) / len(a)


def over_shuffle(fn, lines, label):
    rng = prand(label)
    return np.mean([fn(shuffled(lines, rng)) for _ in range(20)])


def plant(kind, lines, label, beta=None):
    rng = prand(label); base = shuffled(lines, rng)
    if kind == "junction":
        T = table(rng); return greedy(base, lambda a, b: np.exp(1.5 * T((units(a)[-1], units(b)[0]))), rng)
    if kind == "place":
        g = table(rng); return [sorted(l, key=lambda w: g(w) + rng.gauss(0, 1.0)) for l in base]
    if kind == "length": return greedy(base, lambda a, b: np.exp(-beta * abs(len(units(a)) - len(units(b)))), rng)
    if kind == "gallows": return greedy(base, lambda a, b: np.exp(beta * (gallows(a) != "" and gallows(a) == gallows(b))), rng)
    cl, T = {}, table(rng)
    def c(w):
        if w not in cl: cl[w] = rng.randrange(8)
        return cl[w]
    return greedy(base, lambda a, b: np.exp(1.5 * T((c(a), c(b)))), rng)


def calibrate(kind, lines, reading):
    """Smallest step of .05 whose mean tie or ratio reaches the filed size; no z is computed."""
    base = over_shuffle(lencorr if kind == "length" else galshare, lines, f"base:{reading}:{kind}")
    for step in range(1, 101):
        beta = step / 20
        ps = [plant(kind, lines, f"{kind}:{reading}:{i}", beta) for i in range(NSEED)]
        v = np.mean([lencorr(p) - base if kind == "length" else galshare(p) / base for p in ps])
        if v >= (TIE if kind == "length" else RATIO): return beta, v, ps
    raise SystemExit(f"{kind} {reading}: no beta reaches the size")


def natural(dl, n):
    for lang in B.NAT:
        ws, st = R.bible_tokens(dl, lang)
        for i, (a, _) in enumerate(B.stretches(ws, st, n)): yield lang, i, a


def write(path, rows):
    with open(path, "w", newline="") as fh:
        w = csv.DictWriter(fh, rows[0].keys(), lineterminator="\n"); w.writeheader(); w.writerows(rows)


def gate(dl, out):
    zl = voynich(dl, "ZL3b", "B"); lengths = [len(l) for l in zl]; n = sum(lengths)
    rows, calib = [], []
    def add(row, reading, text, lines):
        label = f"{row}:{reading}:{text}"
        rows.append({"row": row, "reading": reading, "text": text, **measure(lines, label)})
    for lang, i, ws in natural(dl, n): add("natural", "-", f"{lang}{i}", lay(ws, lengths))
    print("natural done", flush=True)
    timm = B.timm(); assert len(timm) == NSEED
    for i, l in enumerate(timm): add("timm", "-", str(i), lay(flat(l), lengths))
    print("timm done", flush=True)
    for reading in READINGS:
        lines = voynich(dl, reading, "B")
        for kind in ("junction", "place", "length", "gallows", "classes"):
            if kind in ("length", "gallows"):
                beta, v, ps = calibrate(kind, lines, reading)
                calib.append({"reading": reading, "plant": kind, "beta": beta, "size": f"{v:.4f}"})
            else: ps = [plant(kind, lines, f"{kind}:{reading}:{i}") for i in range(NSEED)]
            for i, p in enumerate(ps): add(kind, reading, str(i), p)
            print(reading, kind, "done", flush=True)
    write(out / "gate.csv", rows); write(out / "calib.csv", calib)
    summary = []
    for row, reading in dict.fromkeys((r["row"], r["reading"]) for r in rows):
        z = [float(r["z"]) for r in rows if (r["row"], r["reading"]) == (row, reading)]
        need, most = {"natural": (NAT_NEED, None), "classes": (CLASS_NEED, None)}.get(row, (None, FALSE_MAX))
        hit = sum(v >= 3 for v in z)
        assert len(z) == (95 if row == "natural" else NSEED)
        summary.append({"row": row, "reading": reading, "n": len(z), "z_ge3": hit, "z_lt2": sum(v < 2 for v in z),
                        "needs": f">={need}" if need else f"<={most}", "pass": int(hit >= need if need else hit <= most)})
    write(out / "gate_summary.csv", summary)
    for s in summary: print(*s.values())


def score(dl, out):
    with open(out / "gate_summary.csv") as fh: gates = list(csv.DictReader(fh))
    assert len(gates) == 12
    if not all(g["pass"] == "1" for g in gates): verdict = "control-failed"
    else:
        rows = []
        for reading in READINGS:
            lines = voynich(dl, reading, "B")
            m = measure(lines, f"manuscript:{reading}:B:eva"); z = float(m["z"])
            rows.append({"reading": reading, "lang": "B", "units": "eva", "lines": len(lines), "tokens": len(flat(lines)), **m,
                         "call": "ge3" if z >= 3 else "lt2" if z < 2 else "between"})
        write(out / "results.csv", rows)
        for r in rows: print(*r.values())
        calls = {r["call"] for r in rows}
        verdict = "supported" if calls == {"ge3"} else "refuted" if calls == {"lt2"} else "undecided"
    (out / "verdict.txt").write_text(verdict + "\n"); print(verdict)


def beside(dl, repo, out):
    rows = []
    def add(row, reading, text, lines, tok="eva"):
        m = measure(lines, f"beside:{row}:{reading}:{text}", tok)
        rows.append({"row": row, "reading": reading, "text": text, "tokens": len(flat(lines)), **m})
    for reading in READINGS:
        add("currier-a", reading, "eva", voynich(dl, reading, "A"))
        add("currier-a-runs", reading, "runs", voynich(dl, reading, "A"), "runs")
        add("currier-b-runs", reading, "runs", voynich(dl, reading, "B"), "runs")
    lengths = [len(l) for l in voynich(dl, "ZL3b", "B")]; n = sum(lengths)
    nai = flat(B.naibbe(repo))
    for i, (a, _) in enumerate(B.stretches(nai, [False] * len(nai), n)): add("naibbe", "-", str(i), lay(a, lengths))
    for lang, i, ws in natural(dl, n):
        if i != 2: continue
        for name, weights in (("homophones-flat", (1, 1, 1)), ("homophones-631", (6, 3, 1))):
            rng = prand(f"{name}:{lang}")
            add(name, "-", lang, lay([w + rng.choices("qxz", weights)[0] for w in ws], lengths))
    for i, l in enumerate(B.timm()):
        lines, c = [], 0
        for x in l:
            if x and c < n: lines.append(x); c += len(x)
        add("timm-own-lines", "-", str(i), lines)
    write(out / "beside.csv", rows)


def main():
    dl, repo, out, step = sys.argv[1], sys.argv[2], Path(sys.argv[3]), sys.argv[4]
    assert hashlib.sha256((out / "plan.md").read_bytes()).hexdigest() == (out / "plan.sha256").read_text().strip()
    if step == "gate": gate(dl, out)
    elif step == "score": score(dl, out)
    else: beside(dl, repo, out)


if __name__ == "__main__": main()

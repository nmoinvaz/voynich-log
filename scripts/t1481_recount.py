"""T1481 second pass: T305 recounted under its conventions, with no project imports.
Usage: t1481_recount.py REPO OUTDIR"""
import csv, math, random, re, statistics, sys
from collections import Counter, defaultdict
from itertools import permutations
from pathlib import Path

GLYPH = re.compile(r"cth|ckh|cph|cfh|ch|sh|[a-z]")
BEST = dict(haut=0.013301853025000561, gauche=0.058541988311086486, page=0.32892691907481036, tel_quel=0.5366996019084022,
            deux_retouches=0.21820374076429747, marque_debut=0.98, marque_fin=0.3466925582439685, accord=0.626016378321292,
            suite=0.3169532607899566, coupure=0.23628795930373034, reserve=147)
EDITS = [("e", "ee"), ("ee", "e"), ("ee", "eee"), ("ch", "sh"), ("sh", "ch"), ("k", "t"), ("t", "k"), ("a", "o"), ("o", "a"),
         ("ol", "or"), ("or", "ol"), ("al", "ar"), ("ar", "al"), ("ol", "al"), ("or", "ar"), ("dy$", "y$"), ("y$", "dy$"),
         ("aiin", "ain"), ("ain", "aiin"), ("^o", "^qo"), ("^qo", "^o"), ("^", "^o"), ("^ch", "^"), ("^", "^ch"), ("^", "^l"),
         ("ch", "che"), ("che", "ch"), ("k", "ckh"), ("t", "cth"), ("y$", "$"), ("$", "y$"), ("d", "l"), ("l", "r"), ("r", "l"),
         ("edy$", "ey$"), ("ey$", "edy$"), ("in$", "r$"), ("^d", "^"), ("^", "^d"), ("^s", "^"), ("^y", "^"), ("p", "t"), ("f", "k")]
INITIALS = ["d", "s", "y", "p", "t", "o", "q", "k"]
CUTS = ["aiin", "ain", "ar", "or", "al", "ol", "am", "dy", "s", "y"]
FINALS = [("y", "am"), ("in", "m"), ("r", "m"), ("l", "m"), ("", "g")]
LD = {"14": (77, 78, 75, 76, 79), "15": (76, 77, 79, 75, 78)}
PAIRS = [(d, m) for d in ("d2", "cos") for m in ("path", "spectral")]


def read_zl(path):
    head, words, lens, order = {}, defaultdict(list), defaultdict(list), []
    for raw in open(path, encoding="utf-8"):
        h = re.match(r"<(f\d+[rv]\d?)>\s*<!(.*)>", raw)
        if h:
            m = re.match(r"f(\d+)([rv])", h[1])
            head.setdefault((int(m[1]), m[2]), dict(re.findall(r"\$(\w)=(\w+)", h[2])))
            continue
        x = re.match(r"<(f\d+[rv]\d?)\.(\d+),[@+*=~&]?P\w?>\s*(.*)", raw)
        if not x: continue
        t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", x[3]).replace("<->", ".")
        t = re.sub(r"\{([^}]*)\}", r"\1", re.sub(r"<[^>]*>", "", t)).replace(",", ".")
        w = [tuple(GLYPH.findall(v)) for v in t.split(".") if re.fullmatch("[a-z]+", v)]
        if not w: continue
        m = re.match(r"f(\d+)([rv])", x[1]); k = (int(m[1]), m[2])
        if k not in words: order.append(k)
        words[k] += w; lens[k].append(len(w))
    return head, words, lens, order


def scribe_layout(path):
    """Line lengths and common words of the B pages, with the copying procedure's own reader."""
    pages, page = [], None
    for raw in open(path, encoding="latin-1"):
        line = raw.rstrip("\n")
        if not line.startswith("<"): continue
        m = re.match(r"<(f\w+)>\s+<!(.*)>", line)
        if m:
            lang = re.search(r"\$L=(\w)", m[2])
            page = (lang[1] if lang else "?", []); pages.append(page); continue
        m = re.match(r"<(f\w+)\.(\d+\w*),([^>]*)>\s*(.*)", line)
        if not m or page is None or m[3][1:2] != "P": continue
        t = re.sub(r"<![^>]*>", "", m[4]); t = re.sub(r"<[^>]*>", " ", t)
        t = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", t).replace("{", "").replace("}", "")
        t = re.sub(r"@\d+;?", "?", t).replace(",", " "); t = re.sub(r"[.\s]+", " ", t).strip()
        ws = []
        for w in t.split(" "):
            w = w.replace("!", "").replace("%", "")
            if w: ws.append(w if re.fullmatch("[a-z]+", w) else None)
        if ws: page[1].append(ws)
    B = [p for lang, p in pages if lang == "B" and p]
    mep = [[len([w for w in l if w]) for l in p] for p in B]
    mep = [[n for n in p if n] for p in mep]; mep = [p for p in mep if len(p) >= 2]
    c = Counter(w for p in B for l in p for w in l if w)
    return mep, c.most_common(BEST["reserve"])


def edit(w, r):
    for _ in range(8):
        a, b = r.choice(EDITS); s = "^" + w + "$"
        pos = [i for i in range(len(s)) if s.startswith(a, i)]
        if not pos: continue
        i = r.choice(pos); n = (s[:i] + b + s[i + len(a):]).replace("^", "").replace("$", "")
        if 1 <= len(n) <= 12 and n != w: return n
    return w


def copy_scribe(mep, res, seed, v=0.8, L=60):
    r = random.Random(seed); R = BEST; vocab = [w for w, _ in res]; weight = [n for _, n in res]; prev = []; out = []
    for page_lengths in mep:
        page, done, thread = [], [], None
        for n in page_lengths:
            line = []
            while len(line) < n:
                j = len(line); u = r.random(); src = None; near = False
                if thread is not None and thread + 1 < len(done) - 1 and r.random() < R["suite"]:
                    thread += 1; src = done[thread]
                elif page and u < R["haut"]:
                    above = page[-1]; src = above[min(len(above) - 1, max(0, j + r.choice((-1, 0, 0, 1))))]
                elif line and u < R["haut"] + R["gauche"]:
                    src = line[-r.choice((1, 1, 2, 3)) if len(line) >= 3 else -1]; near = True
                elif done and u < R["haut"] + R["gauche"] + R["page"]:
                    thread = max(0, len(done) - 1 - int(r.expovariate(1 / L))); src = done[thread]
                if src is None:
                    src = r.choice(prev) if prev and r.random() < v else r.choices(vocab, weight)[0]
                w = src
                if near or r.random() > R["tel_quel"]:
                    w = edit(w, r)
                    if r.random() < R["deux_retouches"]: w = edit(w, r)
                if line and r.random() < R["accord"]:
                    p = line[-1]
                    if p.endswith("y") and w.startswith("o"): w = "q" + w
                    elif p[-1] in "rlns" and w.startswith("qo"): w = w[1:]
                    elif p[-1] in "rl" and w.startswith("d") and len(w) > 2: w = w[1:]
                if j == 0 and r.random() < R["marque_debut"]:
                    w = r.choice(INITIALS) + (w[1:] if r.random() < 0.5 and len(w) > 2 else w)
                if j == n - 1 and n > 1 and r.random() < R["marque_fin"]:
                    for a, b in r.sample(FINALS, len(FINALS)):
                        if w.endswith(a) and len(w) > len(a): w = w[:len(w) - len(a)] + b; break
                if j < n - 1 and len(w) >= 4 and r.random() < R["coupure"]:
                    for g in r.sample(CUTS, len(CUTS)):
                        k = w.rfind(g)
                        if k >= 2 and k + len(g) == len(w):
                            line.append(w[:k]); done.append(w[:k]); w = g; break
                line.append(w); done.append(w)
            page.append(line)
        out.append(page); prev = done
    return out


def features(allw):
    g = Counter(x for w in allw for x in w)
    tops = [(g, 14, lambda w, x: sum(c == x for c in w) / len(w)),
            (Counter(w[0] for w in allw), 8, lambda w, x: float(w[0] == x)),
            (Counter(w[-1] for w in allw), 6, lambda w, x: float(w[-1] == x)),
            (Counter(w[:2] for w in allw if len(w) >= 2), 8, lambda w, x: float(w[:2] == x)),
            (Counter(w[-2:] for w in allw if len(w) >= 2), 8, lambda w, x: float(w[-2:] == x)),
            (Counter(allw), 10, lambda w, x: float(w == x))]
    F = [lambda w, x=x, f=f: f(w, x) for c, k, f in tops for x, _ in c.most_common(k)]
    return F + [lambda w: float(len(w))]


def d2_matrix(texts):
    F = features([w for t in texts for w in t]); memo = [{} for _ in F]; stat = []
    for t in texts:
        row = []
        for f, c in zip(F, memo):
            xs = [c[w] if w in c else c.setdefault(w, f(w)) for w in t]
            row.append((sum(xs), sum(x * x for x in xs), len(xs)))
        stat.append(row)
    n = len(texts); M = [[0.0] * n for _ in range(n)]
    for i in range(n):
        for j in range(i + 1, n):
            tot = used = 0
            for (a1, a2, na), (b1, b2, nb) in zip(stat[i], stat[j]):
                N = na + nb; m = (a1 + b1) / N; v = (a2 + b2) / N - m * m
                if v <= 1e-12: continue
                tot += (a1 / na - b1 / nb) ** 2 / (v * (1 / na + 1 / nb)); used += 1
            M[i][j] = M[j][i] = 1000 * (tot / used - 1) * (1 / len(texts[i]) + 1 / len(texts[j]))
    return M, len(F)


def cos_matrix(texts):
    top = {w for w, _ in Counter(w for t in texts for w in t).most_common(30)}
    vs = [Counter(w for w in t if w not in top) for t in texts]
    norm = [math.sqrt(sum(x * x for x in v.values())) for v in vs]
    n = len(texts); M = [[0.0] * n for _ in range(n)]
    for i in range(n):
        for j in range(i + 1, n):
            a, b = (vs[i], vs[j]) if len(vs[i]) < len(vs[j]) else (vs[j], vs[i])
            M[i][j] = M[j][i] = 1 - sum(x * b[w] for w, x in a.items() if w in b) / (norm[i] * norm[j])
    return M


def plen(p, M): return sum(M[p[i]][p[i + 1]] for i in range(len(p) - 1))


def improve(p, M):
    n = len(p)
    def e(a, b): return 0.0 if a is None or b is None else M[a][b]
    def at(q, i): return q[i] if 0 <= i < len(q) else None
    better = True
    while better:
        better = False
        for i in range(n - 1):
            for j in range(i + 1, n):
                if i == 0 and j == n - 1: continue
                a, b, c, d = at(p, i - 1), p[i], p[j], at(p, j + 1)
                if e(a, c) + e(b, d) < e(a, b) + e(c, d) - 1e-12: p[i:j + 1] = p[i:j + 1][::-1]; better = True
        for i in range(n):
            x = p[i]; q = p[:i] + p[i + 1:]
            gain = e(at(p, i - 1), x) + e(x, at(p, i + 1)) - e(at(p, i - 1), at(p, i + 1))
            for k in range(n):
                if k == i: continue
                cost = e(at(q, k - 1), x) + e(x, at(q, k)) - e(at(q, k - 1), at(q, k))
                if cost < gain - 1e-12: p = q[:k] + [x] + q[k:]; better = True; break
    return p


def path(M, seed=7):
    n = len(M); r = random.Random(seed); best = None
    for _ in range(50):
        p = list(range(n)); r.shuffle(p); p = improve(p, M); length = plen(p, M)
        if best is None or length < best[0] - 1e-12: best = (length, p)
    return best[1]


def jacobi(A):
    n = len(A); A = [row[:] for row in A]; V = [[float(i == j) for j in range(n)] for i in range(n)]
    for _ in range(100):
        if sum(A[i][j] ** 2 for i in range(n) for j in range(n) if i != j) < 1e-18: break
        for p in range(n - 1):
            for q in range(p + 1, n):
                if abs(A[p][q]) < 1e-300: continue
                th = (A[q][q] - A[p][p]) / (2 * A[p][q])
                t = (1 if th >= 0 else -1) / (abs(th) + math.sqrt(th * th + 1)); c = 1 / math.sqrt(t * t + 1); s = t * c
                for k in range(n): A[k][p], A[k][q] = c * A[k][p] - s * A[k][q], s * A[k][p] + c * A[k][q]
                for k in range(n): A[p][k], A[q][k] = c * A[p][k] - s * A[q][k], s * A[p][k] + c * A[q][k]
                for k in range(n): V[k][p], V[k][q] = c * V[k][p] - s * V[k][q], s * V[k][p] + c * V[k][q]
    return [A[i][i] for i in range(n)], V


def spectral(M):
    n = len(M); off = [M[i][j] for i in range(n) for j in range(i + 1, n)]
    lo = min(off); scale = (statistics.median(off) - lo) or 1.0
    S = [[0.0 if i == j else math.exp(-(M[i][j] - lo) / scale) for j in range(n)] for i in range(n)]
    L = [[(sum(S[i]) if i == j else 0.0) - S[i][j] for j in range(n)] for i in range(n)]
    vals, V = jacobi(L); f = sorted(range(n), key=lambda k: vals[k])[1]
    return sorted(range(n), key=lambda i: V[i][f])


def rho(a, b):
    n = len(a); pa = {u: i for i, u in enumerate(a)}; pb = {u: i for i, u in enumerate(b)}
    return 1 - 6 * sum((pa[u] - pb[u]) ** 2 for u in pa) / (n * (n * n - 1))


def neighbors(o, truth):
    a = {frozenset(o[i:i + 2]) for i in range(len(o) - 1)}; b = {frozenset(truth[i:i + 2]) for i in range(len(truth) - 1)}
    return len(a & b) / len(b)


def main(repo, outdir):
    zl = Path(repo) / "voynich_20261028/data/ZL3b-n.txt"; out = Path(outdir); log = []
    say = lambda *a: log.append(" ".join(map(str, a)))
    head, words, lens, order = read_zl(zl)
    lay = {}
    for k in order:
        h = head[k]
        if h.get("L") not in ("A", "B") or len(words[k]) < 30 or "B" not in h: continue
        half = 0 if h["F"] in "abcdef" else 1 if h["F"] in "uvwxyz" else None
        if half is not None: lay[k] = (h["Q"], int(h["B"]), half)
    units = defaultdict(list)
    for k in order:
        if k in lay: units[(lay[k][0], lay[k][1])].append(k)
    for u in units: units[u].sort(key=lambda k: (lay[k][2], k[1] == "v"))
    bind = sorted(units, key=lambda u: order.index(units[u][0]))
    herbal = [u for u in bind if all(head[k]["L"] == "A" and head[k].get("H") == "1" and head[k].get("I") == "H" for k in units[u])]
    sizes = {k: len(words[k]) for k in lay}; n = len(herbal)
    label = lambda u: f"{u[0]}{u[1]}"
    name = lambda u: f"{label(u)} (f{units[u][0][0]}-f{units[u][-1][0]})"
    say("sheets", n, " ".join(map(name, herbal)))
    say("words", sum(sizes[k] for u in herbal for k in units[u]))

    def text(W, u, half):
        out_ = []
        for k in units[u]:
            if half is None: out_ += W[k]; continue
            i = 0
            for li, c in enumerate(lens[k]):
                if li % 2 == half: out_ += W[k][i:i + c]
                i += c
        return out_

    def matrices(W, U, half):
        T = [text(W, u, half) for u in U]; d, nf = d2_matrix(T)
        return {"d2": d, "cos": cos_matrix(T)}, nf

    def orders(W, halves):
        res = {}
        for h in halves:
            Ms, _ = matrices(W, herbal, h)
            for d, m in PAIRS:
                f = path if m == "path" else spectral
                res[(d, m, h)] = [herbal[i] for i in f(Ms[d])]
        return res

    mep, res = scribe_layout(zl)

    def stream(seed, need, skip=0):
        s = []
        while len(s) < need + skip:
            s += [tuple(GLYPH.findall(w)) for pg in copy_scribe(mep, res, seed) for ln in pg for w in ln if w]; seed += 1000
        return s[skip:skip + need]

    def fill(keys, s):
        W, i = {}, 0
        for k in keys: W[k] = s[i:i + sizes[k]]; i += sizes[k]
        return W

    r = random.Random(11); base = list(range(n)); xs = []
    for _ in range(20000):
        p = base[:]; r.shuffle(p); xs.append(abs(rho(base, p)))
    chance = statistics.mean(xs); say("chance %.6f sd %.6f" % (chance, statistics.pstdev(xs)))
    say("features", matrices(words, herbal, None)[1])

    need = sum(sizes[k] for u in herbal for k in units[u])
    pos = defaultdict(list)
    for seed in (21, 22, 23, 24, 25):
        r = random.Random(seed); truth = herbal[:]; r.shuffle(truth)
        o = orders(fill([k for u in truth for k in units[u]], stream(seed, need)), (None, 0, 1))
        for q in PAIRS:
            v = (abs(rho(o[(*q, None)], truth)), neighbors(o[(*q, None)], truth), abs(rho(o[(*q, 0)], o[(*q, 1)])))
            pos[q].append(v); say("positive", seed, *q, "%.4f %.4f %.4f" % v)
    neg = defaultdict(list)
    for run in range(20):
        W = {}
        for i, u in enumerate(herbal): W.update(fill(units[u], stream(5000 + 100 * run + i, sum(sizes[k] for k in units[u]), 3000)))
        o = orders(W, (0, 1))
        for q in PAIRS: neg[q].append(abs(rho(o[(*q, 0)], o[(*q, 1)])))
        say("negative", run, *("%.4f" % neg[q][-1] for q in PAIRS))
    vo = orders(words, (None, 0, 1))
    V = {q: abs(rho(vo[(*q, 0)], vo[(*q, 1)])) for q in PAIRS}
    mean = statistics.mean
    pick = max(PAIRS, key=lambda q: mean(x[0] for x in pos[q]))
    rec, rel, nm = mean(x[0] for x in pos[pick]), mean(x[2] for x in pos[pick]), mean(neg[pick])
    gate = "PASS" if rec >= .5 and rel >= .5 and nm <= chance + .1 else "FAIL"
    hits = {q: sum(x >= V[q] - 1e-12 for x in neg[q]) for q in PAIRS}
    pval = (1 + hits[pick]) / 21
    call = ("supported" if pval < .05 else "refuted") if gate == "PASS" else "no verdict"

    full = vo[(*pick, None)]
    same = lambda o: sum(a[0] == b[0] for a, b in zip(o, o[1:]))
    rb = abs(rho(full, herbal)); sq = same(full); r = random.Random(13); ge = geq = 0
    for _ in range(10000):
        s = herbal[:]; r.shuffle(s); ge += abs(rho(s, herbal)) >= rb - 1e-12; geq += same(s) >= sq
    agree = {q: abs(rho(vo[(*q, None)], full)) for q in PAIRS if q != pick}
    say("order", " -> ".join(map(name, full)))

    # spread over 20 restart seeds for the values that come from one path search
    half_M = [matrices(words, herbal, h)[0] for h in (0, 1)]; full_M = matrices(words, herbal, None)[0]
    restart = defaultdict(list)
    for seed in range(20):
        fo = {d: [herbal[i] for i in path(full_M[d], seed)] for d in ("d2", "cos")}
        for d in ("d2", "cos"):
            restart["R", d].append(abs(rho([herbal[i] for i in path(half_M[0][d], seed)], [herbal[i] for i in path(half_M[1][d], seed)])))
        restart["binding"].append(abs(rho(fo["cos"], herbal)))
        restart["same"].append(same(fo["cos"]))
        restart["agree", "d2", "path"].append(abs(rho(fo["d2"], fo["cos"])))
        restart["agree", "d2", "spectral"].append(abs(rho(vo[("d2", "spectral", None)], fo["cos"])))
        restart["agree", "cos", "spectral"].append(abs(rho(vo[("cos", "spectral", None)], fo["cos"])))
    for k, v in restart.items(): say("restarts", k, "values", sorted(Counter(round(x, 4) for x in v).items()))
    say("restarts cos path negatives at or above", sorted(Counter(sum(x >= y - 1e-12 for x in neg[("cos", "path")]) for y in restart["R", "cos"]).items()))

    quire = {}
    for q in "MT":
        U = [u for u in bind if u[0] == q]; Ms = matrices(words, U, None)[0]
        for d in ("d2", "cos"):
            ps = sorted((p for p in permutations(range(len(U))) if p[0] < p[-1]), key=lambda p: plen(p, Ms[d]))
            rank = lambda seq: next(i + 1 for i, p in enumerate(ps) if list(p) in (seq, seq[::-1]))
            row = dict(paths=len(ps), shortest="-".join(str(U[i][1]) for i in ps[0]), nesting=rank(list(range(len(U)))))
            if q == "M":
                first = {units[u][0][0]: i for i, u in enumerate(U)}
                for t in LD: row["ld" + t] = rank([first[x] for x in LD[t]])
            quire[q, d] = row; say("quire", q, d, row)

    rows = []
    def add(key, target, own, tol, deciding, ok):
        rows.append([key, target, own, tol, "yes" if deciding else "no", "pass" if ok else "FAIL"])
    def exact(key, target, own, deciding): add(key, target, own, "exact", deciding, str(target) == str(own))
    def near(key, target, own, se_o, se_t, digits, deciding):
        tol = 4 * math.hypot(se_o, se_t) + 0.5 * 10 ** -digits
        add(key, f"{target:.{digits}f}", f"{own:.{digits + 1}f}", f"{tol:.4f}", deciding, abs(float(target) - own) <= tol + 1e-12)
    def mean_row(key, target, vals, deciding):
        se = statistics.stdev(vals) / math.sqrt(len(vals)); near(key, target, mean(vals), se, se, 3, deciding)
    def share_row(key, th, tn, oh, on, target, own, digits, deciding):
        ps = (th / tn, oh / on)
        if any(p in (0, 1) for p in ps) or th == 1 or oh == 1:
            p = (th + oh + 1) / (tn + on + 2); ps = (p, p)
        se = [math.sqrt(p * (1 - p) / m) for p, m in zip(ps, (tn, on))]
        near(key, target, own, se[1], se[0], digits, deciding)

    exact("sheets", 23, n, True)
    se = statistics.pstdev(xs) / math.sqrt(20000); near("chance", .172, chance, se, se, 3, True)
    table = {("d2", "path"): (.243, .691, .833, .313, .774), ("d2", "spectral"): (.223, .191, .815, .687, .964),
             ("cos", "path"): (.999, .973, .680, .190, .550), ("cos", "spectral"): (.416, .318, .476, .192, .457)}
    for q, t in table.items():
        tag = "+".join(q)
        for i, what in enumerate(("recovery", "neighbors", "R")):
            mean_row(f"positive {what} {tag}", t[i], [x[i] for x in pos[q]], True)
        mean_row(f"negative R mean {tag}", t[3], neg[q], True)
        r = random.Random(1); boot = [max(r.choices(neg[q], k=20)) for _ in range(2000)]
        se = statistics.pstdev(boot); near(f"negative R max {tag}", t[4], max(neg[q]), se, se, 3, True)
    exact("pick", "cos+path", "+".join(pick), True)
    exact("control gate", "PASS", gate, True)
    exact("gate threshold", ".272", ("%.3f" % (chance + .1))[1:], True)
    voy = {("d2", "path"): (.697, 3), ("d2", "spectral"): (.811, 6), ("cos", "path"): (.230, 9), ("cos", "spectral"): (.512, 0)}
    for q, (t, h) in voy.items():
        tag = "+".join(q); dec = q == pick
        if q[1] == "path":
            sd = statistics.pstdev(restart["R", q[0]]); near(f"Voynich R {tag}", t, V[q], sd, sd, 3, dec)
        else: exact(f"Voynich R {tag}", "%.3f" % t, "%.3f" % V[q], dec)
        share_row(f"negatives at or above {tag}", h, 20, hits[q], 20, h / 20, hits[q] / 20, 2, dec)
    share_row("p", 10, 21, hits[pick] + 1, 21, .476, pval, 3, True)
    exact("call", "refuted", call, True)
    target_order = "G4 G3 Q1 O1 A2 D3 G1 B3 B1 F4 C4 D4 B2 E4 C3 B4 C2 C1 A3 E3 F2 A4 D1".split()
    exact("full order cos+path", " ".join(target_order), " ".join(map(label, full)), False)
    sd = statistics.pstdev(restart["binding"]); near("binding rho", .435, rb, sd, sd, 3, False)
    share_row("binding p", 383, 10000, ge, 10000, .0384, (ge + 1) / 10001, 4, False)
    sd = statistics.pstdev(restart["same"]); near("same-quire neighbors (of 22)", 3, sq, sd, sd, 0, False)
    share_row("same-quire p", 3187, 10000, geq, 10000, .3188, (geq + 1) / 10001, 4, False)
    for k, t in ((("d2", "path"), .272), (("d2", "spectral"), .387), (("cos", "spectral"), .374)):
        sd = statistics.pstdev(restart[("agree", *k)]); near("agreement " + "+".join(k), t, agree[k], sd, sd, 3, False)
    want = {("M", "d2"): dict(paths=60, shortest="3-2-1-4-5", nesting=21, ld14=25, ld15=8),
            ("M", "cos"): dict(paths=60, shortest="1-4-2-5-3", nesting=36, ld14=13, ld15=12),
            ("T", "d2"): dict(paths=360, shortest="1-6-5-4-2-3", nesting=51),
            ("T", "cos"): dict(paths=360, shortest="1-6-5-4-2-3", nesting=45)}
    for k, row in want.items():
        for what, t in row.items(): exact(f"quire {k[0]} {k[1]} {what}", t, quire[k][what], False)
    with open(out / "checks.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n"); w.writerow(["name", "T305", "recount", "tolerance", "deciding", "pass"]); w.writerows(rows)
    say("checks", len(rows), "failing", sum(x[5] != "pass" for x in rows), "deciding", sum(x[4] == "yes" for x in rows),
        "deciding failing", sum(x[4] == "yes" and x[5] != "pass" for x in rows))
    (out / "run.txt").write_text("\n".join(log) + "\n")
    print(log[-1])


main(sys.argv[1], sys.argv[2])

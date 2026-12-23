"""Recount of the block-difference curve, three fits and two controls, under the reviewed conventions.
Usage: t1439_recount.py ZL_FILE NAIBBE_CSV BIBLE_DIR OUT_DIR"""
import csv, html, json, math, random, re, statistics, sys, unicodedata
from collections import Counter
from pathlib import Path

B = 24
SEPS = [24 * 2**j for j in range(10)]
PAIRS = 3000
SEEDS = range(1000, 1200)
CARDS = [("alpha", 20), ("beta1", 8), ("beta2", 8), ("beta3", 8), ("gamma1", 4), ("gamma2", 4)]
GLYPH = re.compile(r"cth|ckh|cph|cfh|ch|sh|[a-z]")

def glyphs(s):
    return tuple(GLYPH.findall(s))

def layout(path, keep_braces, page=r"f\d+[rv]\d?"):
    """B pages -> paragraphs -> lines -> words."""
    lang, pages, last = {}, [], None
    for raw in open(path, encoding="utf-8"):
        head = re.match(rf"<({page})>\s.*\$L=([AB])", raw)
        if head:
            lang[head[1]] = head[2]
            continue
        m = re.match(rf"<({page})\.(\d+),([@+*=~&]?)P\w?>\s*(.*)", raw)
        if not m or lang.get(m[1]) != "B":
            continue
        t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", m[4]).replace("<->", ".")
        starts = "<%>" in t or m[3] == "@"
        t = re.sub(r"<[^>]*>", "", t)
        t = re.sub(r"\{([^}]*)\}", r"\1" if keep_braces else "", t).replace(",", ".")
        ws = [glyphs(x) for x in t.split(".") if re.fullmatch(r"[a-z]+", x)]
        if not ws:
            continue
        if m[1] != last:
            pages.append([])
            last = m[1]
        if starts or not pages[-1]:
            pages[-1].append([])
        pages[-1][-1].append(ws)
    return pages

def flat(T):
    return [w for pg in T for para in pg for ln in para for w in ln]

def stream(T):
    return [w for pg in T for para in pg for ln in [l for l in para if l][1:] for w in ln]

def mean_len(ws):
    return sum(map(len, ws)) / len(ws)

def tables(path):
    g = {}
    for r in csv.DictReader(open(path, encoding="utf-8-sig")):
        slot, table, letters = r["code"].split("_")
        g[slot, table, letters] = glyphs(r["glyphs"])
    uni = {v for k, v in g.items() if k[0] == "unigram"}
    readings = {}
    for (s1, _, a), p in g.items():
        for (s2, _, b), q in g.items():
            if s1 == "prefix" and s2 == "suffix":
                readings.setdefault(p + q, set()).add((a, b))
    return g, uni, readings

def options(tab, tok):
    g, uni, readings = tab
    if len(tok) == 1:
        return [(g["unigram", t, tok], (k,)) for k, (t, _) in enumerate(CARDS)]
    out = []
    for i, (t1, _) in enumerate(CARDS):
        for j, (t2, _) in enumerate(CARDS):
            w = g["prefix", t1, tok[0]] + g["suffix", t2, tok[1]]
            if w not in uni and readings[w] == {(tok[0], tok[1])}:
                out.append((w, (i, j)))
    return out or [(g["prefix", "alpha", tok[0]] + g["suffix", "alpha", tok[1]], (0, 0))]

def plaintext(bibles):
    """Letter units of the first half of the German text from word 30,000 on."""
    raw = (Path(bibles) / "German.xml").read_text(encoding="utf-8")
    words = []
    for seg in re.findall(r"""<seg id=['"]b\.\w+\.\d+\.\d+['"][^>]*>(.*?)</seg>""", raw, flags=re.S):
        words += re.findall(r"[^\W\d_]+", html.unescape(seg).lower())
    swaps = {"æ": "ae", "œ": "oe", "ð": "d", "þ": "th", "ł": "l", "ß": "ss", "ø": "o"}

    def clean(w):
        w = "".join(c for c in unicodedata.normalize("NFD", w) if unicodedata.category(c) != "Mn")
        w = "".join(swaps.get(c, c) for c in w.lower())
        return "".join(c for c in w if c.isalpha()).replace("w", "uu").replace("j", "i").replace("k", "c")

    words = [c for c in map(clean, words[30000:]) if c]
    s = "".join(words[:len(words) // 2])
    rnd, out, i = random.Random(20261218), [], 0
    while i < len(s):
        step = 1 if i == len(s) - 1 or rnd.random() < 17 / 36 else 2
        out.append(s[i:i + step])
        i += step
    return out

def one_edit(a, b):
    if a == b:
        return True
    if len(a) == len(b):
        return sum(x != y for x, y in zip(a, b)) == 1
    if abs(len(a) - len(b)) > 1:
        return False
    a, b = sorted((a, b), key=len)
    i = 0
    while i < len(a) and a[i] == b[i]:
        i += 1
    return a[i:] == b[i + 1:]

def junction(V):
    c = Counter((a[-1], b[0]) for pg in V for para in pg for ln in para for a, b in zip(ln, ln[1:]))
    n = sum(c.values())
    left, right = Counter(), Counter()
    for (x, y), v in c.items():
        left[x] += v
        right[y] += v
    return lambda x, y: (c[x, y] + .5) * n / ((left[x] + 1) * (right[y] + 1))

def generate(tab, toks, skel, scale, ratio, beta, gamma, sigma, seed, delta=1, lam=1, phi=1, tcs=(), sd=.8):
    rnd, drift = random.Random(seed), random.Random(seed + 1000)
    xs = [drift.gauss(0, sd) for _ in tcs]
    T, i, cache = [], 0, {}

    def choose(tok, line, centre, first_line, prev_open, room):
        if tok not in cache:
            cache[tok] = options(tab, tok)
        ws = []
        for w, tt in cache[tok]:
            v = 1.0
            for t in tt:
                v *= CARDS[t][1] * math.exp(-(t - centre) ** 2 / (2 * sigma ** 2))
            if line:
                v *= ratio(line[-1][-1], w[0]) ** beta
                if gamma and any(one_edit(w, p) for p in line[-3:]):
                    v *= 1 + gamma
                if len(w) > room:
                    v *= phi
            elif prev_open is not None and w[0] == prev_open:
                v *= delta
            if first_line:
                v *= lam ** len(w)
            ws.append(v)
        return rnd.choices(cache[tok], ws)[0][0]

    for page in skel:
        if i + sum(n for n, _ in page) > len(toks):
            break
        pg, prev_open = [], None
        for n, mean_width in page:
            lines, line, used, width = [], [], 0, mean_width * scale
            for tok in toks[i:i + n]:
                centre = 2.5 + sum(xs)
                y = choose(tok, line, centre, not lines, None if line else prev_open, width - used)
                if line and used + len(y) > width:
                    lines.append(line)
                    prev_open = line[0][0]
                    line, used = [], 0
                    y = choose(tok, line, centre, False, prev_open, width)
                line.append(y)
                used += len(y)
                xs = [x - x / tc + drift.gauss(0, sd * math.sqrt(2 / tc)) for x, tc in zip(xs, tcs)]
            lines.append(line)
            prev_open = line[0][0] if line else prev_open
            pg.append(lines)
            i += n
        T.append(pg)
    return T

def features(ws):
    funcs = [lambda w, x=x: sum(c == x for c in w) / len(w)
             for x, _ in Counter(c for w in ws for c in w).most_common(14)]
    for part, k, sel in ((lambda w: w[0], 8, None), (lambda w: w[-1], 6, None),
                         (lambda w: w[:2], 8, 2), (lambda w: w[-2:], 8, 2), (lambda w: w, 10, None)):
        for x, _ in Counter(part(w) for w in ws if sel is None or len(w) >= sel).most_common(k):
            funcs.append(lambda w, x=x, part=part: float(part(w) == x))
    funcs.append(lambda w: float(len(w)))
    return funcs

class Windows:
    """Every 24-word window of a stream, features scaled by their stream-wide SD."""
    def __init__(self, st):
        funcs = features(st)
        vec = {w: [f(w) for f in funcs] for w in set(st)}
        sd = [math.sqrt(statistics.pvariance([vec[w][j] for w in st]) or 1) for j in range(len(funcs))]
        z = {w: [x / s for x, s in zip(v, sd)] for w, v in vec.items()}
        cols = list(zip(*(z[w] for w in st)))
        self.n = len(st)
        acc = [[0.0] for _ in cols]
        sq = [0.0]
        for w in st:
            sq.append(sq[-1] + sum(x * x for x in z[w]))
        for a, c in zip(acc, cols):
            for x in c:
                a.append(a[-1] + x)
        self.mean = [[(a[i + B] - a[i]) / B for a in acc] for i in range(self.n - B + 1)]
        self.msq = [(sq[i + B] - sq[i]) / B for i in range(self.n - B + 1)]
        self.norm = [math.sumprod(m, m) for m in self.mean]

    def curve(self, seed):
        rnd, out = random.Random(seed), []
        m, q, nm = self.mean, self.msq, self.norm
        for s in SEPS:
            obs = null = 0.0
            for _ in range(PAIRS):
                i = rnd.randrange(0, self.n - s - B)
                j = i + s
                cross = math.sumprod(m[i], m[j])
                obs += nm[i] + nm[j] - 2 * cross
                pooled_var = (q[i] + q[j]) / 2 - (nm[i] + nm[j] + 2 * cross) / 4
                null += 4 * pooled_var / (2 * B - 1)
            out.append(obs / null)
        return out

def lstsq(cols, y):
    X = list(zip(*([[1.0] * len(y)] + cols)))
    k = len(X[0])
    M = [[sum(r[i] * r[j] for r in X) for j in range(k)] + [sum(r[i] * v for r, v in zip(X, y))] for i in range(k)]
    for i in range(k):
        for j in range(k):
            if j != i:
                f = M[j][i] / M[i][i]
                M[j] = [a - f * b for a, b in zip(M[j], M[i])]
    coef = [M[i][k] / M[i][i] for i in range(k)]
    return coef, sum((v - math.sumprod(r, coef)) ** 2 for r, v in zip(X, y))

def sat(c):
    return [1 - math.exp(-s / c) for s in SEPS]

ONE_GRID = [(c, sat(c)) for c in (10 ** (1 + 3.5 * k / 70) for k in range(71))]
TWO_GRID = [(a, b, sat(a), sat(b)) for a in (10 ** (1 + 2 * k / 20) for k in range(21))
            for b in (10 ** (2.5 + 2 * k / 20) for k in range(21)) if b > 2 * a]

def fits(d):
    x = [math.log10(s) for s in SEPS]
    coef, rss_log = lstsq([x], d)
    low = lstsq([x[:5]], d[:5])[0][1]
    high = lstsq([x[4:]], d[4:])[0][1]
    rss_one, c_one = min((lstsq([v], d)[1], c) for c, v in ONE_GRID)
    _, c1, c2 = min((lstsq([u, v], d)[1], a, b) for a, b, u, v in TWO_GRID)
    free = rss_log <= .5 * rss_one and abs(low - high) <= .5 * abs(low + high) / 2
    return {"slope": coef[1], "low": low, "high": high, "rss_log": rss_log, "rss_one": rss_one,
            "c_one": c_one, "c1": c1, "c2": c2, "scale_free": free}

def values(d):
    out = {f"D{s}": v for s, v in zip(SEPS, d)}
    out.update(fits(d))
    out["Dmax"] = max(d)
    return out

def streams(zl, tab, bibles, keep):
    V = layout(zl, keep)
    skel = [[(sum(map(len, p)), sum(sum(map(len, l)) for l in body) / len(body))
             for p in pg for body in [p[:-1] if len(p) > 1 else p]] for pg in V]
    ratio, toks = junction(V), plaintext(bibles)
    plain = generate(tab, toks, skel, 1.0, ratio, 0, 0, 3, 1)
    scale = mean_len(flat(plain)) / mean_len(flat(V))
    habits = dict(delta=.3, lam=1.3, phi=.05)
    args = (tab, toks, skel, scale, ratio, 1.5, 1, 1, 7)
    info = {"pages": len(V), "paragraphs": sum(map(len, V)), "words_all": len(flat(V))}
    return info, {"voynich": stream(V), "one": stream(generate(*args, tcs=(118,), sd=1.4, **habits)),
                  "multi": stream(generate(*args, tcs=(30, 300, 3000), sd=.8, **habits))}

def main():
    zl, table_csv, bibles, out = sys.argv[1:5]
    tab, res = tables(table_csv), {}
    for loader, keep in (("braces_kept", True), ("braces_deleted", False)):
        info, texts = streams(zl, tab, bibles, keep)
        res[loader] = {"info": info, "texts": {}}
        for name, st in texts.items():
            win = Windows(st)
            runs = [values(win.curve(seed)) for seed in SEEDS]
            res[loader]["texts"][name] = {
                "words": len(st), "seed4": values(win.curve(4)), "fresh": values(win.curve(1439)),
                "se": {k: statistics.stdev(float(r[k]) for r in runs) for k in runs[0]},
                "free_of_200": sum(r["scale_free"] for r in runs)}
    Path(out, "recount.json").write_text(json.dumps(res, indent=1) + "\n")

if __name__ == "__main__":
    main()

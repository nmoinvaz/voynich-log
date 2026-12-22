"""T944: independent recount of T938's frequency-spelling link. Plan: results/t944/plan.md.
Usage: t944_recount.py DL OUTDIR STEP [options]   STEP: controls | score | sens
Written from results/t938/plan.md and README.md only; reads no T938 script."""
import csv, math, random, re, sys, unicodedata
from collections import Counter, defaultdict
from pathlib import Path
import numpy as np

LOCUS = re.compile(r"^<(f\w+)\.(\d+),([@+*=&])(P\w)>\s*(.*)$")
HEAD = re.compile(r"^<(f\w+)>\s+<!(.*)>")
UNIT = {"eva2": re.compile(r"ch|sh|[a-z]"), "runs2": re.compile(r"ch|sh|e+|i+|[a-z]"),
        "eva": re.compile(r"c[tkpf]h|ch|sh|@\d+;|."),
        "runs": re.compile(r"c[tkpf]h|ch|sh|@\d+;|e+|i+|.")}


def parse(path, conv="mine"):
    """words (strings, markup resolved) of P loci on A and B pages."""
    lang, words = {}, []
    for raw in open(path, encoding="utf-8"):
        raw = raw.rstrip("\n")
        h = HEAD.match(raw)
        if h:
            lang[h[1]] = dict(re.findall(r"\$(\w)=([^\s>]+)", h[2])).get("L"); continue
        m = LOCUS.match(raw)
        if not m or lang.get(m[1]) not in ("A", "B"): continue
        s = m[5]
        if conv == "code":
            s = re.sub(r"<[-~]>", ".", s); s = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", s); s = re.sub(r"<[^>]*>", "", s)
            s = re.sub(r"\{([^}]*)\}", r"\1", s)
            words += [x for x in s.replace(",", ".").split(".") if re.fullmatch(r"[a-z]+", x)]; continue
        s = re.sub(r"<[-~]>", " ", s)
        s = re.sub(r"<[^>]*>", "", s)
        s = re.sub(r"\[([^:\]]*):[^\]]*\]", lambda x: x[1], s)
        s = s.replace("{", "").replace("}", "").replace("'", "")
        s = s.replace(",", " ").replace(".", " ")
        words += s.split()
    return words


def units(words, kind): return [tuple(UNIT[kind].findall(w)) for w in words]


class Counts:
    def __init__(self):
        self.tri = defaultdict(Counter); self.bi = defaultdict(Counter); self.uni = Counter()

    def add(self, t, sign=1):
        s = ("<", "<") + t + (">",)
        for i in range(2, len(s)):
            for d, k in ((self.tri, (s[i - 2], s[i - 1])), (self.bi, (s[i - 1],))):
                d[k][s[i]] += sign
            self.uni[s[i]] += sign


def prob(C, a, b, g, V, scheme):
    """p(g | a b) under scheme."""
    u = C.uni
    if scheme == "wb":
        p = 1.0 / V
        p = (u[g] + C.nuni * p) / (C.total + C.nuni)
        c = C.bi.get((b,))
        if c:
            n, t = C.bn[(b,)], C.bt[(b,)]
            p = (c.get(g, 0) + t * p) / (n + t)
        c = C.tri.get((a, b))
        if c:
            n, t = C.tn[(a, b)], C.tt[(a, b)]
            p = (c.get(g, 0) + t * p) / (n + t)
        return p
    if scheme == "interp":
        p = (u[g] + .1) / (C.total + .1 * V)
        c = C.bi.get((b,))
        if c: p = (c.get(g, 0) + p) / (C.bn[(b,)] + 1)
        c = C.tri.get((a, b))
        if c: p = (c.get(g, 0) + p) / (C.tn[(a, b)] + 1)
        return p
    if scheme == "stupid":
        c = C.tri.get((a, b))
        if c and c.get(g, 0) > 0: return c[g] / C.tn[(a, b)]
        c = C.bi.get((b,))
        if c and c.get(g, 0) > 0: return .4 * c[g] / C.bn[(b,)]
        return .16 * (u[g] + .5) / (C.total + .5 * V)
    raise ValueError(scheme)


def finalize(C):
    C.total = sum(C.uni.values()); C.nuni = sum(1 for v in C.uni.values() if v > 0)
    C.tn = {k: sum(v.values()) for k, v in C.tri.items()}; C.tt = {k: sum(1 for x in v.values() if x > 0) for k, v in C.tri.items()}
    C.bn = {k: sum(v.values()) for k, v in C.bi.items()}; C.bt = {k: sum(1 for x in v.values() if x > 0) for k, v in C.bi.items()}
    return C


def score_types(types, seed, scheme="wb", folds=10, base=None):
    """mean log prob per unit (end included) of every type, each scored by a chain trained on the other folds."""
    types = sorted(types); random.Random(seed).shuffle(types)
    fold = {t: i % folds for i, t in enumerate(types)}
    alpha = {g for t in types for g in t} | {">"}; V = len(alpha)
    per = [Counts() for _ in range(folds)]
    for t in types: per[fold[t]].add(t)
    out = {}
    for k in range(folds):
        C = Counts()
        for j in range(folds):
            if j == k: continue
            for src, dst in ((per[j].tri, C.tri), (per[j].bi, C.bi)):
                for key, cnt in src.items(): dst[key].update(cnt)
            C.uni.update(per[j].uni)
        finalize(C)
        for t in types:
            if fold[t] != k: continue
            s = ("<", "<") + t + (">",)
            lp = sum(math.log(prob(C, s[i - 2], s[i - 1], s[i], V, scheme)) for i in range(2, len(s)))
            out[t] = lp / (len(t) + 1)
    return out


def avg_rank(x):
    o = np.argsort(x, kind="mergesort"); r = np.empty(len(x)); xs = np.asarray(x)[o]
    i = 0
    while i < len(x):
        j = i
        while j + 1 < len(x) and xs[j + 1] == xs[i]: j += 1
        r[o[i:j + 1]] = (i + j) / 2 + 1; i = j + 1
    return r


def spearman(c, s):
    a, b = avg_rank(c), avg_rank(s)
    a, b = a - a.mean(), b - b.mean(); d = math.sqrt((a * a).sum() * (b * b).sum())
    return float((a * b).sum() / d) if d else float("nan")


def pooled(groups, weight=lambda n: n):
    num = den = 0.0
    for c, s in groups:
        r = spearman(c, s)
        if r == r: num += weight(len(c)) * r; den += weight(len(c))
    return num / den if den else float("nan")


def cell(tokens, seed, scheme="wb", nboot=200, minn=20, bseed=None):
    cnt = Counter(tokens); sc = score_types(list(cnt), seed, scheme)
    bylen = defaultdict(list)
    for t, c in cnt.items(): bylen[len(t)].append((c, sc[t]))
    G = [(np.array([c for c, _ in v], float), np.array([s for _, s in v])) for L, v in sorted(bylen.items()) if len(v) >= minn]
    rho = pooled(G)
    rng = np.random.default_rng(random.Random(bseed or f"{seed}:boot").getrandbits(64))
    bs = []
    for _ in range(nboot):
        bs.append(pooled([(c[i], s[i]) for c, s in G for i in [rng.integers(0, len(c), len(c))]]))
    se = float(np.std(bs, ddof=1)) if len(bs) > 1 else 0.0
    call = "high" if rho - 2 * se > .45 else "low" if rho + 2 * se < .45 else "neither"
    return dict(tokens=len(tokens), types=len(cnt), lengths=len(G), rho=rho, se=se, call=call)


def bible(dl, lang, n):
    txt = re.sub(r"<[^>]*>", " ", open(Path(dl) / "bible" / f"{lang}.xml", encoding="utf-8").read())
    txt = unicodedata.normalize("NFD", txt.lower())
    w = [re.sub(r"[^a-z]", "", x) for x in txt.split()]
    return [x for x in w if x][:n]


def chain_text(types_tokens, ntok, seed, mode="tokens"):
    """words drawn glyph by glyph from a trigram chain trained on the types (each type once)."""
    C = Counts()
    for t in (types_tokens if mode == "tokens" else sorted(set(types_tokens))): C.add(t)
    rng = random.Random(seed); out = []
    while len(out) < ntok:
        a = b = "<"; w = []
        while True:
            c = C.tri.get((a, b))
            if not c: c = C.bi[(b,)]
            g = rng.choices(list(c), list(c.values()))[0]
            if g == ">" or len(w) > 30: break
            w.append(g); a, b = b, g
        if w: out.append(tuple(w))
    return out


def main():
    dl, out, step = sys.argv[1:4]; out = Path(out); out.mkdir(parents=True, exist_ok=True)
    files = {"ZL3b": Path(dl) / "ivtff/ZL3b-n.txt", "IT2a": Path(dl) / "ivtff/IT2a-n.txt"}
    rows = []
    if step == "controls":
        n = 34233
        for lang in ("Latin", "English", "German"):
            w = bible(dl, lang, n)
            r = cell([tuple(x) for x in w], f"944:bible-{lang}"); rows.append(dict(control=f"bible-{lang}", **r)); print(rows[-1], flush=True)
        t = units(parse(files["ZL3b"]), "eva")
        for i in range(3):
            r = cell(chain_text(t, n, f"944:chain{i}"), f"944:chaincell{i}"); rows.append(dict(control=f"chain-{i}", **r)); print(rows[-1], flush=True)
        keys = ["control", "tokens", "types", "lengths", "rho", "se", "call"]
    elif step == "score":
        for rd in ("ZL3b", "IT2a"):
            w = parse(files[rd])
            for u in ("eva", "runs"):
                r = cell(units(w, u), f"944:{rd}:{u}"); rows.append(dict(reading=rd, units=u, **r)); print(rows[-1], flush=True)
        keys = ["reading", "units", "tokens", "types", "lengths", "rho", "se", "call"]
    elif step in ("grid", "final", "seeds"):
        for rd in ("ZL3b", "IT2a"):
            for pc in (("mine", "code") if step == "grid" else ("code",)):
                w = parse(files[rd], pc)
                for u in ("eva", "runs"):
                    for ug in ((u, u + "2") if step == "grid" else (u + "2",)):
                        T = units(w, ug)
                        for sch in (("wb", "interp", "stupid") if step == "grid" else ("interp",)):
                            seedlist = [("mine", f"944:{rd}:{u}", None), ("code", f"938:fold:{rd}:{u}", f"938:boot:{rd}:{u}")] if step != "seeds" else [(f"s{i}", f"944:s{i}:{rd}:{u}", None) for i in range(8)]
                            for sn, fs, bs in seedlist:
                                r = cell(T, fs, sch, nboot=200 if step != "grid" else 0, bseed=bs) if step != "grid" else dict(tokens=len(T), types=len(set(T)), lengths=0, rho=cell(T, fs, sch, nboot=0, bseed=bs)["rho"], se=0.0, call="")
                                rows.append(dict(reading=rd, units=u, parse=pc, glyph="6gl" if ug == u else "ch-sh", chain=sch, seed=sn, **r)); print(rows[-1], flush=True)
        keys = ["reading", "units", "parse", "glyph", "chain", "seed", "tokens", "types", "lengths", "rho", "se", "call"]
    with open(out / f"{step}.csv", "w", newline="") as f:
        wr = csv.DictWriter(f, keys); wr.writeheader()
        for r in rows: wr.writerow({k: (f"{r[k]:.5f}" if isinstance(r[k], float) else r[k]) for k in keys})


if __name__ == "__main__": main()

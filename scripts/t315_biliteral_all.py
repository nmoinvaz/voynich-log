"""T315: biliteral message in any paired variant choice, group sizes 4-6, global or page-restarted phase? B.
Usage: t315_biliteral_all.py REPO BIBLES WORK DL [FEATURE ...]"""
import collections, json, math, random, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx  # noqa: E402
import t311_fresh_message as T311  # noqa: E402
from t223_solver3 import pliny  # noqa: E402

GS, JIT, NNULL, NNULL_NEG, THRESH = (4, 5, 6), 50, 200, 100, 4.0
NEG = range(101, 121)
ALPHA = "abcdefghiklmnopqrstuwxyz"


def first_in(w, glyphs, bench=False):
    for i, g in enumerate(w):
        if g in glyphs and not (bench and i > 0 and w[i - 1] == "c"): return i
    return None


def run_at(w, g):
    i = w.find(g)
    if i < 0: return None
    j = i
    while j < len(w) and w[j] == g: j += 1
    return i, j - i


def swap(glyphs, bench=False):
    a, b = glyphs
    def get(w):
        i = first_in(w, glyphs, bench); return None if i is None else int(w[i] == b)
    def put(w, bit):
        i = first_in(w, glyphs, bench); return w[:i] + (b if bit else a) + w[i + 1:]
    return get, put


def chsh():
    def idx(w):
        for i in range(len(w) - 1):
            if w[i] in "cs" and w[i + 1] == "h": return i
        return None
    return (lambda w: None if idx(w) is None else int(w[idx(w)] == "s"),
            lambda w, bit: w[:idx(w)] + ("s" if bit else "c") + w[idx(w) + 1:])


def runlen(g):
    def get(w):
        r = run_at(w, g); return None if r is None or r[1] > 2 else r[1] - 1
    def put(w, bit):
        i, n = run_at(w, g); return w[:i] + g * (bit + 1) + w[i + n:]
    return get, put


def final_rl():
    get = lambda w: int(w[-1] == "l") if len(w) > 1 and w[-1] in "rl" else None
    return get, lambda w, bit: w[:-1] + ("l" if bit else "r")


def dy():
    def stem(w): return w[:-2] if w.endswith("dy") else w[:-1]
    get = lambda w: int(w.endswith("dy")) if w.endswith("y") and len(stem(w)) >= 2 else None
    return get, lambda w, bit: stem(w) + ("dy" if bit else "y")


def q():
    get = lambda w: 1 if w.startswith("qo") else 0 if w.startswith("o") else None
    return get, lambda w, bit: ("q" if bit else "") + (w[1:] if w.startswith("q") else w)


FEATURES = {"ch/sh": chsh(), "k/t": swap("kt", True), "p/f": swap("pf", True), "a/o": swap("ao"), "final r/l": final_rl(),
            "e/ee": runlen("e"), "i/ii": runlen("i"), "y/dy": dy(), "o/qo": q()}


def pages_bits(pages, get):
    return [[b for l in pg for w in l if w for b in [get(w)] if b is not None] for pg in pages]


def plant(pages, f, letters, seed, flip, g, per_page):
    get, put = FEATURES[f]; r = random.Random(seed); i = r.randrange(len(letters)); code = {c: format(k % 2 ** g, f"0{g}b") for k, c in enumerate(ALPHA)}
    def more():
        nonlocal i
        x = [int(c) ^ (r.random() < flip) for c in code[letters[i % len(letters)]]]; i += 1; return x
    out = []; buf = []
    for pg in pages:
        if per_page: buf = []
        np_ = []
        for l in pg:
            nl = []
            for w in l:
                if w and get(w) is not None:
                    if not buf: buf = more()
                    w = put(w, buf.pop(0))
                nl.append(w)
            np_.append(nl)
        out.append(np_)
    return out


def ent(c):
    n = sum(c.values()); return -sum(v / n * math.log2(v / n) for v in c.values())


def dstat(ss, g):
    hs = [ent(collections.Counter(tuple(s[i:i + g]) for s in ss for i in range(p, len(s) - g + 1, g)) or {(): 1}) for p in range(g)]
    return statistics.mean(sorted(hs)[1:]) - min(hs)


def null_draw(ss, r, per_page):
    if per_page:
        out = []
        for s in ss:
            k = r.randrange(len(s)) if s else 0; out.append(s[k:] + s[:k])
        return out
    s = [b for x in ss for b in x]; o = []
    for b in s:
        o.append(b)
        if r.random() < 1 / JIT: o.append(r.randrange(2))
    return [o]


def score(pages, f, g, per_page, seed, nnull):
    ss = pages_bits(pages, FEATURES[f][0])
    if not per_page: ss = [[b for x in ss for b in x]]
    r = random.Random(seed); d = dstat(ss, g); null = [dstat(null_draw(ss, r, per_page), g) for _ in range(nnull)]
    return (d - statistics.mean(null)) / (statistics.stdev(null) or 1e-9), sum(map(len, ss))


if __name__ == "__main__":
    mx.setup(sys.argv[1], sys.argv[4]); repo = Path(sys.argv[1]).resolve(); dl = Path(sys.argv[4])
    fab = repo / "research/2026-12-19-fabrication"; sys.path.insert(0, str(fab)); argv = sys.argv; sys.argv = [argv[0]]
    import fabriquer as F1; LOCAL = F1.retoucher; import fabriquer2 as F2, fabriquer3 as F3  # noqa: E402,E401
    F1.retoucher = LOCAL; feats = argv[5:] or list(FEATURES); sys.argv = argv
    T311.SETTINGS = json.loads(next(l for l in (Path(__file__).parent.parent / "results/t310.md").read_text().splitlines() if l.startswith("Best settings: "))[15:])
    V = F3.B.voynich("ZL", "B"); mep, res, _ = F2.section("B", T311.SETTINGS["reserve"])
    letters = [c for c in "".join(pliny(dl, range(20, 28))) if c in ALPHA]
    for w in ("qokchedy", "shaiin", "otal", "cheey", "daiin", "okedy", "pchor"):
        for f, (get, put) in FEATURES.items():
            b = get(w)
            if b is not None: assert get(put(w, 1 - b)) == 1 - b and put(put(w, 1 - b), b) == w, (f, w)
    covers = [T311.write(F1, mep, res, s) for s in NEG]
    for f in feats:
        for pp in (False, True):
            for g in GS:
                zv, n = score(V, f, g, pp, 7, NNULL); zp, _ = score(plant(V, f, letters, 7, 0.1, g, pp), f, g, pp, 7, NNULL)
                zn = [score(c, f, g, pp, s, NNULL_NEG)[0] for c, s in zip(covers, NEG)]
                print(json.dumps(dict(feature=f, page=pp, g=g, bits=n, voynich=round(zv, 2), planted=round(zp, 2), neg_max=round(max(zn), 2), neg_hits=sum(z >= THRESH for z in zn))), flush=True)
